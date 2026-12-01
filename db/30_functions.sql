-- ============================================================================
-- 30. Fungsi & trigger function
-- Dihasilkan dari skema kanonik. Jangan diedit manual tanpa memperbarui tes.
-- ============================================================================
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SET check_function_bodies = false;
SET client_min_messages = warning;
SET row_security = off;
SELECT pg_catalog.set_config('search_path', '', false);

--
-- allocate_stock(bigint, bigint, character varying, bigint, bigint, numeric)
--
CREATE FUNCTION erp.allocate_stock(p_tenant bigint, p_harvest bigint, p_ref_type character varying, p_ref_id bigint, p_ref_line_id bigint, p_quantity numeric) RETURNS bigint
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
DECLARE
    v_available numeric(15,4);
    v_id        bigint;
BEGIN
    PERFORM assert_tenant(p_tenant);
    IF p_quantity <= 0 THEN
        RAISE EXCEPTION 'Jumlah alokasi harus > 0';
    END IF;
    SELECT available_quantity INTO v_available
      FROM harvest
     WHERE tenant_id = p_tenant AND id = p_harvest
     FOR UPDATE;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Harvest % tidak ditemukan untuk tenant %', p_harvest, p_tenant;
    END IF;
    IF v_available < p_quantity THEN
        RAISE EXCEPTION 'Stok harvest % tidak cukup: tersedia %, diminta %',
            p_harvest, v_available, p_quantity;
    END IF;
    INSERT INTO stock_allocation
        (tenant_id, harvest_id, ref_type, ref_id, ref_line_id, quantity_kg)
    VALUES
        (p_tenant, p_harvest, p_ref_type, p_ref_id, p_ref_line_id, p_quantity)
    RETURNING id INTO v_id;
    UPDATE harvest
       SET allocated_quantity = allocated_quantity + p_quantity
     WHERE tenant_id = p_tenant AND id = p_harvest;
    RETURN v_id;
END $$;

--
-- assert_tenant(bigint)
--
CREATE FUNCTION erp.assert_tenant(p_tenant bigint DEFAULT NULL::bigint) RETURNS bigint
    LANGUAGE plpgsql STABLE
    SET search_path TO 'erp', 'public'
    AS $$
DECLARE
    v_ctx bigint := current_tenant_id();
BEGIN
    IF v_ctx IS NULL THEN
        RETURN COALESCE(p_tenant, 0);
    END IF;
    IF p_tenant IS NOT NULL AND p_tenant <> v_ctx THEN
        RAISE EXCEPTION 'Akses lintas tenant ditolak: tenant % di luar konteks %',
            p_tenant, v_ctx;
    END IF;
    RETURN v_ctx;
END $$;

--
-- assert_transition(text, text, text)
--
CREATE FUNCTION erp.assert_transition(p_entity text, p_from text, p_to text) RETURNS void
    LANGUAGE plpgsql IMMUTABLE
    SET search_path TO 'erp', 'public'
    AS $$
DECLARE
    v_ok boolean;
BEGIN
    v_ok := CASE p_entity
        WHEN 'sales_order' THEN (p_from, p_to) IN (
            ('draft','confirmed'),
            ('confirmed','partially_invoiced'),
            ('confirmed','invoiced'),
            ('partially_invoiced','invoiced'),
            ('invoiced','closed'),
            -- Reverse transitions are produced when an invoice is voided.
            ('invoiced','partially_invoiced'),
            ('invoiced','confirmed'),
            ('partially_invoiced','confirmed'),
            ('draft','cancelled'),
            ('confirmed','cancelled'))
        WHEN 'invoice' THEN (p_from, p_to) IN (
            ('draft','issued'),
            ('issued','partially_paid'),
            ('issued','paid'),
            ('issued','overdue'),
            ('partially_paid','paid'),
            ('partially_paid','overdue'),
            ('overdue','partially_paid'),
            ('overdue','paid'),
            -- Reverse transitions are produced by payment reversal/void.
            ('paid','partially_paid'),
            ('paid','issued'),
            ('paid','overdue'),
            ('partially_paid','issued'),
            ('overdue','issued'),
            ('draft','void'),
            ('issued','void'),
            ('partially_paid','void'),
            ('overdue','void'))
        WHEN 'pos_sale' THEN (p_from, p_to) IN (
            ('draft','posted'),
            ('draft','cancelled'),
            ('posted','void'))
        ELSE false
    END;
    IF NOT v_ok THEN
        RAISE EXCEPTION 'Transisi % tidak sah: % -> %', p_entity, p_from, p_to;
    END IF;
END $$;

--
-- audit_changes(jsonb, jsonb)
--
CREATE FUNCTION erp.audit_changes(p_old jsonb, p_new jsonb) RETURNS jsonb
    LANGUAGE sql IMMUTABLE
    SET search_path TO 'erp', 'public'
    AS $$
    SELECT COALESCE(jsonb_object_agg(COALESCE(n.key, o.key),
                     jsonb_build_object('old', o.value, 'new', n.value)), '{}'::jsonb)
      FROM jsonb_each(p_old) o
      FULL JOIN jsonb_each(p_new) n USING (key)
     WHERE COALESCE(n.key, o.key) NOT IN ('updated_at','version','public_id')
       AND o.value IS DISTINCT FROM n.value
$$;

--
-- cancel_sales_order(bigint)
--
CREATE FUNCTION erp.cancel_sales_order(p_order_id bigint) RETURNS void
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
DECLARE
    v_tenant bigint;
    v_status varchar(20);
BEGIN
    SELECT tenant_id, status INTO v_tenant, v_status
      FROM sales_order WHERE id = p_order_id FOR UPDATE;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Sales order % tidak ditemukan', p_order_id;
    END IF;
    PERFORM assert_tenant(v_tenant);
    IF v_status NOT IN ('draft','confirmed') THEN
        RAISE EXCEPTION 'Sales order % berstatus %, hanya draft/confirmed yang bisa dibatalkan',
            p_order_id, v_status;
    END IF;
    IF EXISTS (SELECT 1 FROM sales_order_line
                WHERE tenant_id = v_tenant AND sales_order_id = p_order_id
                  AND invoiced_quantity > 0) THEN
        RAISE EXCEPTION 'Sales order % sudah memiliki kuantitas tertagih; batalkan invoice terlebih dahulu',
            p_order_id;
    END IF;
    PERFORM assert_transition('sales_order', v_status, 'cancelled');

    UPDATE harvest h
       SET allocated_quantity = h.allocated_quantity - s.remaining
      FROM (SELECT harvest_id, sum(quantity_kg - consumed_quantity) AS remaining
              FROM stock_allocation
             WHERE tenant_id = v_tenant AND ref_type = 'sales_order_line'
               AND ref_id = p_order_id AND state = 'active'
             GROUP BY harvest_id) s
     WHERE h.tenant_id = v_tenant AND h.id = s.harvest_id;

    UPDATE stock_allocation
       SET state = 'released', updated_at = now()
     WHERE tenant_id = v_tenant AND ref_type = 'sales_order_line'
       AND ref_id = p_order_id AND state = 'active';

    UPDATE sales_order_line SET reserved_quantity = 0 WHERE sales_order_id = p_order_id;
    UPDATE sales_order SET status = 'cancelled', cancelled_at = now() WHERE id = p_order_id;
END $$;

--
-- confirm_sales_order(bigint)
--
CREATE FUNCTION erp.confirm_sales_order(p_order_id bigint) RETURNS void
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
DECLARE
    v_tenant bigint;
    v_status varchar(20);
    r        record;
BEGIN
    SELECT tenant_id, status INTO v_tenant, v_status
      FROM sales_order WHERE id = p_order_id FOR UPDATE;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Sales order % tidak ditemukan', p_order_id;
    END IF;
    PERFORM assert_tenant(v_tenant);
    IF v_status <> 'draft' THEN
        RAISE EXCEPTION 'Sales order % berstatus %, hanya draft yang bisa dikonfirmasi',
            p_order_id, v_status;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM sales_order_line
                    WHERE tenant_id = v_tenant AND sales_order_id = p_order_id) THEN
        RAISE EXCEPTION 'Sales order % tidak punya baris', p_order_id;
    END IF;

    FOR r IN SELECT id, harvest_id, quantity_kg
               FROM sales_order_line
              WHERE tenant_id = v_tenant AND sales_order_id = p_order_id
              ORDER BY id
    LOOP
        PERFORM allocate_stock(v_tenant, r.harvest_id, 'sales_order_line',
                               p_order_id, r.id, r.quantity_kg);
        UPDATE sales_order_line SET reserved_quantity = r.quantity_kg WHERE id = r.id;
    END LOOP;

    UPDATE sales_order SET status = 'confirmed', confirmed_at = now() WHERE id = p_order_id;
END $$;

--
-- consume_reservation(bigint, bigint, numeric)
--
CREATE FUNCTION erp.consume_reservation(p_tenant bigint, p_order_line_id bigint, p_quantity numeric) RETURNS void
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
DECLARE
    v_alloc     stock_allocation%ROWTYPE;
    v_remaining numeric(15,4);
BEGIN
    PERFORM assert_tenant(p_tenant);
    IF p_quantity IS NULL OR p_quantity <= 0 THEN
        RAISE EXCEPTION 'Jumlah konsumsi reservasi harus > 0';
    END IF;
    SELECT * INTO v_alloc FROM stock_allocation
     WHERE tenant_id = p_tenant
       AND ref_type = 'sales_order_line'
       AND ref_line_id = p_order_line_id
       AND state = 'active'
     FOR UPDATE;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Tidak ada reservasi aktif untuk baris order %', p_order_line_id;
    END IF;
    v_remaining := v_alloc.quantity_kg - v_alloc.consumed_quantity;
    IF p_quantity > v_remaining THEN
        RAISE EXCEPTION 'Reservasi baris order % tidak cukup: sisa %, diminta %',
            p_order_line_id, v_remaining, p_quantity;
    END IF;
    UPDATE stock_allocation
       SET consumed_quantity = consumed_quantity + p_quantity,
           state = CASE WHEN consumed_quantity + p_quantity >= quantity_kg
                        THEN 'consumed' ELSE 'active' END,
           updated_at = now()
     WHERE id = v_alloc.id;
    UPDATE harvest
       SET allocated_quantity = allocated_quantity - p_quantity,
           sold_quantity      = sold_quantity + p_quantity
     WHERE tenant_id = p_tenant AND id = v_alloc.harvest_id;
END $$;

--
-- current_tenant_id()
--
CREATE FUNCTION erp.current_tenant_id() RETURNS bigint
    LANGUAGE sql STABLE
    SET search_path TO 'erp', 'public'
    AS $$
    SELECT NULLIF(current_setting('app.tenant_id', true), '')::bigint
$$;

--
-- current_user_id()
--
CREATE FUNCTION erp.current_user_id() RETURNS bigint
    LANGUAGE sql STABLE
    SET search_path TO 'erp', 'public'
    AS $$
    SELECT NULLIF(current_setting('app.user_id', true), '')::bigint
$$;

--
-- ensure_monthly_partitions(regclass, integer)
--
CREATE FUNCTION erp.ensure_monthly_partitions(p_parent regclass, p_months_ahead integer DEFAULT 6) RETURNS integer
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
DECLARE
    v_month       date;
    v_start       timestamptz;
    v_end         timestamptz;
    v_name        text;
    v_parent_name text;
    v_schema      text;
    v_table       text;
    v_default     text;
    v_seq         text;
    v_has_tenant  boolean;
    v_count       int := 0;
    i             int;
BEGIN
    IF p_months_ahead IS NULL OR p_months_ahead < 0 OR p_months_ahead > 120 THEN
        RAISE EXCEPTION 'p_months_ahead harus berada di antara 0 dan 120';
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_partitioned_table WHERE partrelid = p_parent) THEN
        RAISE EXCEPTION '% bukan tabel partisi', p_parent;
    END IF;

    SELECT n.nspname, c.relname
      INTO v_schema, v_table
      FROM pg_class c
      JOIN pg_namespace n ON n.oid = c.relnamespace
     WHERE c.oid = p_parent;
    v_parent_name := format('%I.%I', v_schema, v_table);

    SELECT EXISTS (
        SELECT 1 FROM pg_attribute
         WHERE attrelid = p_parent AND attname = 'tenant_id' AND NOT attisdropped
    ) INTO v_has_tenant;

    -- Preserve the parent's id default on newly created partitions (works for
    -- both serial/sequence defaults and identity columns).
    SELECT pg_get_expr(d.adbin, d.adrelid)
      INTO v_default
      FROM pg_attrdef d
      JOIN pg_attribute a ON a.attrelid = d.adrelid AND a.attnum = d.adnum
     WHERE d.adrelid = p_parent AND a.attname = 'id' AND NOT a.attisdropped;
    IF v_default IS NULL THEN
        SELECT pg_get_serial_sequence(p_parent::text, 'id') INTO v_seq;
        IF v_seq IS NOT NULL THEN
            v_default := format('nextval(%L::regclass)', v_seq);
        END IF;
    END IF;

    FOR i IN 0..p_months_ahead LOOP
        -- Partition bounds must use the canonical application timezone.
        v_month := (date_trunc('month', now() AT TIME ZONE 'Asia/Jakarta')
                    + make_interval(months => i))::date;
        v_start := v_month::timestamp AT TIME ZONE 'Asia/Jakarta';
        v_end   := (v_month + interval '1 month')::timestamp AT TIME ZONE 'Asia/Jakarta';
        v_name  := format('%I.%I', v_schema, v_table || '_' || to_char(v_month, 'YYYY_MM'));

        IF to_regclass(v_name) IS NULL THEN
            EXECUTE format('CREATE TABLE %s PARTITION OF %s FOR VALUES FROM (%L) TO (%L)',
                           v_name, v_parent_name, v_start, v_end);

            IF v_has_tenant THEN
                EXECUTE format('ALTER TABLE %s ENABLE ROW LEVEL SECURITY', v_name);
                EXECUTE format('ALTER TABLE %s FORCE ROW LEVEL SECURITY', v_name);
                EXECUTE format('CREATE POLICY tenant_isolation ON %s USING (tenant_id = erp.current_tenant_id()) WITH CHECK (tenant_id = erp.current_tenant_id())', v_name);
            END IF;

            IF v_default IS NOT NULL THEN
                EXECUTE format('ALTER TABLE %s ALTER COLUMN id SET DEFAULT %s', v_name, v_default);
            END IF;

            v_count := v_count + 1;
        END IF;
    END LOOP;
    RETURN v_count;
END $$;

--
-- issue_invoice(bigint)
--
CREATE FUNCTION erp.issue_invoice(p_invoice_id bigint) RETURNS void
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
DECLARE
    v_inv   invoice%ROWTYPE;
    v_avail numeric(15,4);
    r       record;
BEGIN
    SELECT * INTO v_inv FROM invoice WHERE id = p_invoice_id FOR UPDATE;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Invoice % tidak ditemukan', p_invoice_id;
    END IF;
    PERFORM assert_tenant(v_inv.tenant_id);
    IF v_inv.status <> 'draft' THEN
        RAISE EXCEPTION 'Invoice % berstatus %, hanya draft yang bisa diterbitkan', p_invoice_id, v_inv.status;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM invoice_line WHERE invoice_id = p_invoice_id) THEN
        RAISE EXCEPTION 'Invoice % tidak punya baris', p_invoice_id;
    END IF;

    FOR r IN SELECT sales_order_line_id, quantity_kg
               FROM invoice_line
              WHERE invoice_id = p_invoice_id
              ORDER BY id
    LOOP
        IF r.sales_order_line_id IS NOT NULL THEN
            PERFORM consume_reservation(v_inv.tenant_id, r.sales_order_line_id, r.quantity_kg);
        END IF;
    END LOOP;

    -- Invoice manual yang langsung menunjuk harvest
    FOR r IN SELECT harvest_id, quantity_kg
               FROM invoice_line
              WHERE invoice_id = p_invoice_id
                AND sales_order_line_id IS NULL
                AND pos_sale_line_id IS NULL
                AND harvest_id IS NOT NULL
    LOOP
        SELECT available_quantity INTO v_avail
          FROM harvest
         WHERE tenant_id = v_inv.tenant_id AND id = r.harvest_id
         FOR UPDATE;
        IF NOT FOUND THEN
            RAISE EXCEPTION 'Harvest % tidak ditemukan untuk tenant %',
                r.harvest_id, v_inv.tenant_id;
        END IF;
        IF v_avail < r.quantity_kg THEN
            RAISE EXCEPTION 'Stok harvest % tidak cukup: tersedia %, diminta %',
                r.harvest_id, v_avail, r.quantity_kg;
        END IF;
        UPDATE harvest SET sold_quantity = sold_quantity + r.quantity_kg
         WHERE tenant_id = v_inv.tenant_id AND id = r.harvest_id;
    END LOOP;

    UPDATE invoice SET status = 'issued', issued_at = now() WHERE id = p_invoice_id;

    IF v_inv.sales_order_id IS NOT NULL THEN
        UPDATE sales_order_line sol
           SET invoiced_quantity = COALESCE((
                SELECT sum(il.quantity_kg)
                  FROM invoice_line il
                  JOIN invoice i ON i.id = il.invoice_id AND i.tenant_id = il.tenant_id
                 WHERE il.tenant_id = sol.tenant_id
                   AND il.sales_order_line_id = sol.id
                   AND i.status <> 'void'), 0),
               reserved_quantity = GREATEST(sol.reserved_quantity - COALESCE((
                SELECT sum(il.quantity_kg) FROM invoice_line il
                 WHERE il.tenant_id = sol.tenant_id
                   AND il.sales_order_line_id = sol.id
                   AND il.invoice_id = p_invoice_id), 0), 0)
         WHERE sol.tenant_id = v_inv.tenant_id
           AND sol.sales_order_id = v_inv.sales_order_id;

        UPDATE sales_order o
           SET status = CASE
                    WHEN NOT EXISTS (SELECT 1 FROM sales_order_line l
                                      WHERE l.sales_order_id = o.id
                                        AND l.invoiced_quantity < l.quantity_kg)
                         THEN 'invoiced'
                    ELSE 'partially_invoiced'
                END
         WHERE o.id = v_inv.sales_order_id
           AND o.status IN ('confirmed','partially_invoiced');
    END IF;
END $$;

--
-- lot_recompute_costs(bigint)
--
CREATE FUNCTION erp.lot_recompute_costs(p_lot_id bigint) RETURNS void
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
DECLARE
    v_material_cost numeric(19,4);
    v_material_oh   numeric(19,4);
    v_machine_oh    numeric(19,4);
    v_total         numeric(19,4);
    v_output        integer;
BEGIN
    SELECT COALESCE(sum(lm.quantity * lm.unit_price), 0) INTO v_material_cost
      FROM lot_material lm WHERE lm.lot_id = p_lot_id;

    SELECT COALESCE(sum(pmu.line_total), 0) INTO v_material_oh
      FROM phase_material_usage pmu WHERE pmu.source_lot_id = p_lot_id;

    SELECT COALESCE(sum(mu.total_cost), 0) INTO v_machine_oh
      FROM machine_usage mu WHERE mu.lot_id = p_lot_id;

    SELECT l.output_quantity INTO v_output FROM lot l WHERE l.id = p_lot_id;
    v_total := v_material_cost + v_material_oh + v_machine_oh
             + (SELECT COALESCE(loss_memo, 0) FROM lot WHERE id = p_lot_id);

    UPDATE lot SET
        material_cost     = v_material_cost,
        material_overhead = v_material_oh,
        machine_overhead  = v_machine_oh,
        total_cost        = v_total,
        unit_cost         = CASE WHEN v_output > 0 THEN v_total / v_output ELSE 0 END
    WHERE id = p_lot_id;
END $$;

--
-- next_doc_number(bigint, character varying, date)
--
CREATE FUNCTION erp.next_doc_number(p_tenant bigint, p_doc_type character varying, p_at date DEFAULT CURRENT_DATE) RETURNS character varying
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
DECLARE
    v_prefix varchar(10);
    v_seq    bigint;
BEGIN
    PERFORM assert_tenant(p_tenant);
    UPDATE doc_sequence
       SET next_seq = next_seq + 1,
           updated_at = now()
     WHERE tenant_id = p_tenant AND doc_type = p_doc_type
     RETURNING prefix, next_seq - 1 INTO v_prefix, v_seq;

    IF v_seq IS NULL THEN
        RAISE EXCEPTION 'Sequence dokumen % untuk tenant % tidak ditemukan', p_doc_type, p_tenant;
    END IF;

    RETURN v_prefix || '-' || to_char(p_at, 'YYYYMM') || '-' || lpad(v_seq::text, 5, '0');
END $$;

--
-- post_pos_sale(bigint)
--
CREATE FUNCTION erp.post_pos_sale(p_sale_id bigint) RETURNS void
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
DECLARE
    v_tenant bigint;
    v_status varchar(12);
    v_avail  numeric(15,4);
    r        record;
BEGIN
    SELECT tenant_id, status INTO v_tenant, v_status
      FROM pos_sale WHERE id = p_sale_id FOR UPDATE;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'POS sale % tidak ditemukan', p_sale_id;
    END IF;
    PERFORM assert_tenant(v_tenant);
    IF v_status <> 'draft' THEN
        RAISE EXCEPTION 'POS sale % berstatus %, hanya draft yang bisa diposting', p_sale_id, v_status;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pos_sale_line
                    WHERE tenant_id = v_tenant AND pos_sale_id = p_sale_id) THEN
        RAISE EXCEPTION 'POS sale % tidak punya baris', p_sale_id;
    END IF;

    FOR r IN SELECT id, harvest_id, quantity_kg
               FROM pos_sale_line
              WHERE tenant_id = v_tenant AND pos_sale_id = p_sale_id
              ORDER BY id
    LOOP
        SELECT available_quantity INTO v_avail
          FROM harvest
         WHERE tenant_id = v_tenant AND id = r.harvest_id
         FOR UPDATE;
        IF NOT FOUND THEN
            RAISE EXCEPTION 'Harvest % tidak ditemukan', r.harvest_id;
        END IF;
        IF v_avail < r.quantity_kg THEN
            RAISE EXCEPTION 'Stok harvest % tidak cukup: tersedia %, diminta %',
                r.harvest_id, v_avail, r.quantity_kg;
        END IF;
        UPDATE harvest
           SET sold_quantity = sold_quantity + r.quantity_kg
         WHERE tenant_id = v_tenant AND id = r.harvest_id;
    END LOOP;

    UPDATE pos_sale SET status = 'posted', posted_at = now() WHERE id = p_sale_id;
END $$;

--
-- void_pos_sale(bigint)
--
CREATE FUNCTION erp.void_pos_sale(p_sale_id bigint) RETURNS void
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
DECLARE
    v_tenant bigint;
    v_status varchar(12);
    r        record;
BEGIN
    SELECT tenant_id, status INTO v_tenant, v_status
      FROM pos_sale WHERE id = p_sale_id FOR UPDATE;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'POS sale % tidak ditemukan', p_sale_id;
    END IF;
    PERFORM assert_tenant(v_tenant);
    IF v_status <> 'posted' THEN
        RAISE EXCEPTION 'POS sale % berstatus %, hanya posted yang bisa di-void', p_sale_id, v_status;
    END IF;
    IF EXISTS (SELECT 1 FROM invoice
                WHERE tenant_id = v_tenant
                  AND pos_sale_id = p_sale_id
                  AND status <> 'void') THEN
        RAISE EXCEPTION 'POS sale % masih memiliki invoice aktif; void invoice terlebih dahulu', p_sale_id;
    END IF;

    FOR r IN SELECT harvest_id, quantity_kg
               FROM pos_sale_line
              WHERE tenant_id = v_tenant AND pos_sale_id = p_sale_id
              ORDER BY id
    LOOP
        UPDATE harvest
           SET sold_quantity = sold_quantity - r.quantity_kg
         WHERE tenant_id = v_tenant
           AND id = r.harvest_id
           AND sold_quantity >= r.quantity_kg;
        IF NOT FOUND THEN
            RAISE EXCEPTION 'Stok terjual harvest % tidak cukup untuk void POS sale %',
                r.harvest_id, p_sale_id;
        END IF;
    END LOOP;

    UPDATE pos_sale SET status = 'void', cancelled_at = now() WHERE id = p_sale_id;
END $$;

--
-- provision_tenant(text, text, bigint)
--
CREATE FUNCTION erp.provision_tenant(p_slug text, p_name text, p_owner_user_id bigint DEFAULT NULL::bigint) RETURNS bigint
    LANGUAGE plpgsql SECURITY DEFINER
    SET search_path TO 'erp', 'public'
    AS $$
DECLARE
    v_tenant      bigint;
    v_prev_tenant text := current_setting('app.tenant_id', true);
BEGIN
    INSERT INTO tenant (slug, name, status)
    VALUES (p_slug, p_name, 'approved')
    RETURNING id INTO v_tenant;

    PERFORM set_config('app.tenant_id', v_tenant::text, true);

    INSERT INTO grade (tenant_id, code, name, sort_order) VALUES
        (v_tenant, 'A',      'Grade A', 1),
        (v_tenant, 'B',      'Grade B', 2),
        (v_tenant, 'C',      'Grade C', 3),
        (v_tenant, 'REJECT', 'Reject',  4);

    INSERT INTO uom (tenant_id, code, name, factor) VALUES
        (v_tenant, 'kg',     'Kilogram', 1),
        (v_tenant, 'g',      'Gram',     0.001),
        (v_tenant, 'liter',  'Liter',    1),
        (v_tenant, 'ml',     'Mililiter',0.001),
        (v_tenant, 'pcs',    'Pieces',   1),
        (v_tenant, 'baglog', 'Baglog',   1);

    UPDATE uom SET base_uom_id = (SELECT id FROM uom WHERE tenant_id = v_tenant AND code = 'kg'), factor = 0.001
     WHERE tenant_id = v_tenant AND code = 'g';
    UPDATE uom SET base_uom_id = (SELECT id FROM uom WHERE tenant_id = v_tenant AND code = 'liter'), factor = 0.001
     WHERE tenant_id = v_tenant AND code = 'ml';

    INSERT INTO production_phase (tenant_id, code, name, sequence) VALUES
        (v_tenant, 'mixing',        'Mixing',      1),
        (v_tenant, 'sterilization', 'Sterilisasi', 2),
        (v_tenant, 'inoculation',   'Inokulasi',   3),
        (v_tenant, 'incubation',    'Inkubasi',    4),
        (v_tenant, 'fruiting',      'Fruiting',    5),
        (v_tenant, 'harvesting',    'Panen',       6),
        (v_tenant, 'logging',       'Logging',     7),
        (v_tenant, 'other',         'Lainnya',     8);

    INSERT INTO doc_sequence (tenant_id, doc_type, prefix) VALUES
        (v_tenant, 'invoice',    'INV'),
        (v_tenant, 'sales_order','SO'),
        (v_tenant, 'pos_sale',   'SA'),
        (v_tenant, 'purchase',   'PO'),
        (v_tenant, 'baglog',     'BGL'),
        (v_tenant, 'lot',        'LOT'),
        (v_tenant, 'delivery',   'SJ');

    IF p_owner_user_id IS NOT NULL THEN
        INSERT INTO membership (user_id, tenant_id, is_admin, status)
        VALUES (p_owner_user_id, v_tenant, true, 'active');
        INSERT INTO user_role (user_id, role_id, tenant_id)
        SELECT p_owner_user_id, r.id, v_tenant
          FROM role r
         WHERE r.code = 'tenant_owner' AND r.tenant_id IS NULL;
    END IF;

    -- Do not leak the new tenant context into the caller's transaction.
    PERFORM set_config('app.tenant_id', COALESCE(v_prev_tenant, ''), true);

    RETURN v_tenant;
END $$;

--
-- recompute_invoice_totals()
--
CREATE FUNCTION erp.recompute_invoice_totals() RETURNS trigger
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
DECLARE
    r     record;
    v_sub numeric(19,4);
BEGIN
    IF TG_OP = 'INSERT' THEN
        FOR r IN SELECT DISTINCT tenant_id, invoice_id FROM new_rows
                  WHERE invoice_id IS NOT NULL LOOP
            SELECT COALESCE(sum(line_total), 0) INTO v_sub FROM invoice_line
             WHERE tenant_id = r.tenant_id AND invoice_id = r.invoice_id;
            UPDATE invoice SET subtotal_amount = v_sub
             WHERE tenant_id = r.tenant_id AND id = r.invoice_id;
        END LOOP;
    ELSIF TG_OP = 'DELETE' THEN
        FOR r IN SELECT DISTINCT tenant_id, invoice_id FROM old_rows
                  WHERE invoice_id IS NOT NULL LOOP
            SELECT COALESCE(sum(line_total), 0) INTO v_sub FROM invoice_line
             WHERE tenant_id = r.tenant_id AND invoice_id = r.invoice_id;
            UPDATE invoice SET subtotal_amount = v_sub
             WHERE tenant_id = r.tenant_id AND id = r.invoice_id;
        END LOOP;
    ELSE
        FOR r IN SELECT DISTINCT tenant_id, invoice_id FROM (
                    SELECT tenant_id, invoice_id FROM old_rows
                    UNION
                    SELECT tenant_id, invoice_id FROM new_rows) u
                  WHERE invoice_id IS NOT NULL LOOP
            SELECT COALESCE(sum(line_total), 0) INTO v_sub FROM invoice_line
             WHERE tenant_id = r.tenant_id AND invoice_id = r.invoice_id;
            UPDATE invoice SET subtotal_amount = v_sub
             WHERE tenant_id = r.tenant_id AND id = r.invoice_id;
        END LOOP;
    END IF;
    RETURN NULL;
END $$;

--
-- recompute_pos_sale_totals()
--
CREATE FUNCTION erp.recompute_pos_sale_totals() RETURNS trigger
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
DECLARE
    r     record;
    v_sub numeric(19,4);
BEGIN
    IF TG_OP = 'INSERT' THEN
        FOR r IN SELECT DISTINCT tenant_id, pos_sale_id FROM new_rows
                  WHERE pos_sale_id IS NOT NULL LOOP
            SELECT COALESCE(sum(line_total), 0) INTO v_sub FROM pos_sale_line
             WHERE tenant_id = r.tenant_id AND pos_sale_id = r.pos_sale_id;
            UPDATE pos_sale SET subtotal_amount = v_sub
             WHERE tenant_id = r.tenant_id AND id = r.pos_sale_id;
        END LOOP;
    ELSIF TG_OP = 'DELETE' THEN
        FOR r IN SELECT DISTINCT tenant_id, pos_sale_id FROM old_rows
                  WHERE pos_sale_id IS NOT NULL LOOP
            SELECT COALESCE(sum(line_total), 0) INTO v_sub FROM pos_sale_line
             WHERE tenant_id = r.tenant_id AND pos_sale_id = r.pos_sale_id;
            UPDATE pos_sale SET subtotal_amount = v_sub
             WHERE tenant_id = r.tenant_id AND id = r.pos_sale_id;
        END LOOP;
    ELSE
        FOR r IN SELECT DISTINCT tenant_id, pos_sale_id FROM (
                    SELECT tenant_id, pos_sale_id FROM old_rows
                    UNION
                    SELECT tenant_id, pos_sale_id FROM new_rows) u
                  WHERE pos_sale_id IS NOT NULL LOOP
            SELECT COALESCE(sum(line_total), 0) INTO v_sub FROM pos_sale_line
             WHERE tenant_id = r.tenant_id AND pos_sale_id = r.pos_sale_id;
            UPDATE pos_sale SET subtotal_amount = v_sub
             WHERE tenant_id = r.tenant_id AND id = r.pos_sale_id;
        END LOOP;
    END IF;
    RETURN NULL;
END $$;

--
-- recompute_sales_order_totals()
--
CREATE FUNCTION erp.recompute_sales_order_totals() RETURNS trigger
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
DECLARE
    r     record;
    v_sub numeric(19,4);
BEGIN
    IF TG_OP = 'INSERT' THEN
        FOR r IN SELECT DISTINCT tenant_id, sales_order_id FROM new_rows
                  WHERE sales_order_id IS NOT NULL LOOP
            SELECT COALESCE(sum(line_total), 0) INTO v_sub FROM sales_order_line
             WHERE tenant_id = r.tenant_id AND sales_order_id = r.sales_order_id;
            UPDATE sales_order SET subtotal_amount = v_sub
             WHERE tenant_id = r.tenant_id AND id = r.sales_order_id;
        END LOOP;
    ELSIF TG_OP = 'DELETE' THEN
        FOR r IN SELECT DISTINCT tenant_id, sales_order_id FROM old_rows
                  WHERE sales_order_id IS NOT NULL LOOP
            SELECT COALESCE(sum(line_total), 0) INTO v_sub FROM sales_order_line
             WHERE tenant_id = r.tenant_id AND sales_order_id = r.sales_order_id;
            UPDATE sales_order SET subtotal_amount = v_sub
             WHERE tenant_id = r.tenant_id AND id = r.sales_order_id;
        END LOOP;
    ELSE
        FOR r IN SELECT DISTINCT tenant_id, sales_order_id FROM (
                    SELECT tenant_id, sales_order_id FROM old_rows
                    UNION
                    SELECT tenant_id, sales_order_id FROM new_rows) u
                  WHERE sales_order_id IS NOT NULL LOOP
            SELECT COALESCE(sum(line_total), 0) INTO v_sub FROM sales_order_line
             WHERE tenant_id = r.tenant_id AND sales_order_id = r.sales_order_id;
            UPDATE sales_order SET subtotal_amount = v_sub
             WHERE tenant_id = r.tenant_id AND id = r.sales_order_id;
        END LOOP;
    END IF;
    RETURN NULL;
END $$;

--
-- trg_audit__capture()
--
CREATE FUNCTION erp.trg_audit__capture() RETURNS trigger
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
DECLARE
    v_old     jsonb;
    v_new     jsonb;
    v_changes jsonb;
    v_action  varchar(20);
    v_repr    text;
BEGIN
    v_old := CASE WHEN TG_OP = 'INSERT' THEN '{}'::jsonb ELSE to_jsonb(OLD) END;
    v_new := CASE WHEN TG_OP = 'DELETE' THEN '{}'::jsonb ELSE to_jsonb(NEW) END;
    v_changes := audit_changes(v_old, v_new);
    IF TG_OP = 'UPDATE' AND v_changes = '{}'::jsonb THEN
        RETURN NULL;
    END IF;
    v_action := CASE TG_OP WHEN 'INSERT' THEN 'create'
                           WHEN 'UPDATE' THEN 'update'
                           ELSE 'delete' END;
    v_repr := COALESCE(v_new->>'reference', v_new->>'code', v_new->>'name',
                       v_new->>'slug', v_new->>'public_id', v_new->>'id',
                       v_new->>'tenant_id',
                       v_old->>'reference', v_old->>'code', v_old->>'name',
                       v_old->>'slug', v_old->>'public_id', v_old->>'id',
                       v_old->>'tenant_id', TG_TABLE_NAME);
    INSERT INTO audit_log (tenant_id, user_id, action, entity_type, entity_id, entity_repr, changes)
    VALUES (
        COALESCE((v_new->>'tenant_id')::bigint, (v_old->>'tenant_id')::bigint),
        current_user_id(), v_action, TG_TABLE_NAME,
        COALESCE((v_new->>'id')::bigint, (v_old->>'id')::bigint),
        left(v_repr, 200), v_changes);
    RETURN NULL;
END $$;

--
-- trg_append_only()
--
CREATE FUNCTION erp.trg_append_only() RETURNS trigger
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
BEGIN
    RAISE EXCEPTION '% bersifat append-only: % tidak diizinkan', TG_TABLE_NAME, TG_OP;
END $$;

--
-- trg_document__status_guard()
--
CREATE FUNCTION erp.trg_document__status_guard() RETURNS trigger
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
BEGIN
    IF NEW.status IS DISTINCT FROM OLD.status THEN
        PERFORM assert_transition(TG_TABLE_NAME, OLD.status, NEW.status);
    END IF;
    RETURN NEW;
END $$;

--
-- trg_document__sync_total()
--
CREATE FUNCTION erp.trg_document__sync_total() RETURNS trigger
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
BEGIN
    NEW.total_amount := NEW.subtotal_amount - NEW.discount_amount + NEW.tax_amount;
    RETURN NEW;
END $$;

--
-- trg_document_line__immutable()
--
CREATE FUNCTION erp.trg_document_line__immutable() RETURNS trigger
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
DECLARE
    v_status varchar(20);
    v_doc_id bigint;
BEGIN
    IF TG_TABLE_NAME = 'sales_order_line' THEN
        v_doc_id := CASE WHEN TG_OP = 'DELETE' THEN OLD.sales_order_id ELSE NEW.sales_order_id END;
        SELECT status INTO v_status FROM sales_order WHERE id = v_doc_id;
        IF NOT FOUND OR v_status IS DISTINCT FROM 'draft' THEN
            RAISE EXCEPTION 'Baris sales order tidak bisa diubah/dihapus saat status %', COALESCE(v_status,'tidak ditemukan');
        END IF;
        IF TG_OP = 'UPDATE' AND NEW.sales_order_id IS DISTINCT FROM OLD.sales_order_id THEN
            SELECT status INTO v_status FROM sales_order WHERE id = OLD.sales_order_id;
            IF NOT FOUND OR v_status IS DISTINCT FROM 'draft' THEN
                RAISE EXCEPTION 'Baris tidak bisa dipindah dari sales order berstatus %', COALESCE(v_status,'tidak ditemukan');
            END IF;
        END IF;
    ELSIF TG_TABLE_NAME = 'pos_sale_line' THEN
        v_doc_id := CASE WHEN TG_OP = 'DELETE' THEN OLD.pos_sale_id ELSE NEW.pos_sale_id END;
        SELECT status INTO v_status FROM pos_sale WHERE id = v_doc_id;
        IF NOT FOUND OR v_status IS DISTINCT FROM 'draft' THEN
            RAISE EXCEPTION 'Baris POS tidak bisa diubah/dihapus saat status %', COALESCE(v_status,'tidak ditemukan');
        END IF;
        IF TG_OP = 'UPDATE' AND NEW.pos_sale_id IS DISTINCT FROM OLD.pos_sale_id THEN
            SELECT status INTO v_status FROM pos_sale WHERE id = OLD.pos_sale_id;
            IF NOT FOUND OR v_status IS DISTINCT FROM 'draft' THEN
                RAISE EXCEPTION 'Baris tidak bisa dipindah dari POS sale berstatus %', COALESCE(v_status,'tidak ditemukan');
            END IF;
        END IF;
    END IF;
    IF TG_OP = 'DELETE' THEN
        RETURN OLD;
    END IF;
    RETURN NEW;
END $$;

--
-- trg_harvest__validate()
--
CREATE FUNCTION erp.trg_harvest__validate() RETURNS trigger
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
DECLARE
    v_lot     lot%ROWTYPE;
    v_max     smallint;
    v_used    integer;
BEGIN
    PERFORM assert_tenant(NEW.tenant_id);

    SELECT * INTO v_lot FROM lot
     WHERE tenant_id = NEW.tenant_id AND id = NEW.lot_id;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Lot % tidak ditemukan untuk tenant %', NEW.lot_id, NEW.tenant_id;
    END IF;
    IF v_lot.phase NOT IN ('fruiting','harvested') THEN
        RAISE EXCEPTION 'Lot % berfase %, panen hanya boleh saat fruiting/harvested',
            NEW.lot_id, v_lot.phase;
    END IF;
    SELECT COALESCE(sum(baglog_count), 0) INTO v_used
      FROM harvest
     WHERE tenant_id = NEW.tenant_id AND lot_id = NEW.lot_id
       AND id IS DISTINCT FROM NEW.id;
    IF v_used + NEW.baglog_count > v_lot.output_quantity THEN
        RAISE EXCEPTION 'Baglog dipanen kumulatif (%) melebihi baglog lot % (%)',
            v_used + NEW.baglog_count, NEW.lot_id, v_lot.output_quantity;
    END IF;

    IF TG_OP = 'INSERT' THEN
        SELECT COALESCE(max(flush_no), 0) INTO v_max
          FROM harvest
         WHERE tenant_id = NEW.tenant_id AND lot_id = NEW.lot_id;
        IF NEW.flush_no > v_max + 1 THEN
            RAISE EXCEPTION 'Flush % melompati urutan (flush terakhir lot % = %)',
                NEW.flush_no, NEW.lot_id, v_max;
        END IF;
        IF v_lot.phase = 'fruiting' THEN
            UPDATE lot SET phase = 'harvested' WHERE id = v_lot.id;
        END IF;
    ELSE
        IF NEW.lot_id <> OLD.lot_id OR NEW.flush_no <> OLD.flush_no THEN
            RAISE EXCEPTION 'lot_id dan flush_no pada harvest tidak boleh diubah';
        END IF;
    END IF;
    RETURN NEW;
END $$;

--
-- trg_inocbatch_check_source()
--
CREATE FUNCTION erp.trg_inocbatch_check_source() RETURNS trigger
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
DECLARE
    v_source_lot bigint;
    v_available  integer;
    v_used       integer;
BEGIN
    SELECT source_lot_id INTO v_source_lot
      FROM inoculation_run
     WHERE id = NEW.run_id AND tenant_id = NEW.tenant_id;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Inoculation run % tidak ditemukan untuk tenant %', NEW.run_id, NEW.tenant_id;
    END IF;

    SELECT output_quantity INTO v_available
      FROM lot
     WHERE tenant_id = NEW.tenant_id AND id = v_source_lot
     FOR UPDATE;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Lot sumber % tidak ditemukan untuk tenant %', v_source_lot, NEW.tenant_id;
    END IF;

    SELECT COALESCE(sum(b.input_quantity), 0) INTO v_used
      FROM inoculation_batch b
     WHERE b.tenant_id = NEW.tenant_id AND b.run_id = NEW.run_id
       AND b.id IS DISTINCT FROM NEW.id;

    IF (v_used + NEW.input_quantity) > v_available THEN
        RAISE EXCEPTION 'Inokulasi melebihi stok lot %: tersedia %, diminta total %',
            v_source_lot, v_available, v_used + NEW.input_quantity;
    END IF;
    RETURN NEW;
END $$;

--
-- trg_invoice_line__validate()
--
CREATE FUNCTION erp.trg_invoice_line__validate() RETURNS trigger
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
DECLARE
    v_inv      invoice%ROWTYPE;
    v_old_inv  invoice%ROWTYPE;
    v_line     sales_order_line%ROWTYPE;
    v_invoiced numeric(15,4);
    v_pos_qty  numeric(15,4);
BEGIN
    IF TG_OP = 'DELETE' THEN
        PERFORM assert_tenant(OLD.tenant_id);
        SELECT * INTO v_inv FROM invoice
         WHERE tenant_id = OLD.tenant_id AND id = OLD.invoice_id;
        IF NOT FOUND OR v_inv.status IS DISTINCT FROM 'draft' THEN
            RAISE EXCEPTION 'Invoice berstatus %, baris tidak bisa dihapus', COALESCE(v_inv.status,'tidak ditemukan');
        END IF;
        RETURN OLD;
    END IF;

    PERFORM assert_tenant(NEW.tenant_id);
    SELECT * INTO v_inv FROM invoice
     WHERE tenant_id = NEW.tenant_id AND id = NEW.invoice_id;
    IF NOT FOUND OR v_inv.status IS DISTINCT FROM 'draft' THEN
        RAISE EXCEPTION 'Invoice % berstatus %, baris tidak bisa diubah', NEW.invoice_id, COALESCE(v_inv.status,'tidak ditemukan');
    END IF;

    IF TG_OP = 'UPDATE' AND NEW.invoice_id IS DISTINCT FROM OLD.invoice_id THEN
        SELECT * INTO v_old_inv FROM invoice
         WHERE tenant_id = OLD.tenant_id AND id = OLD.invoice_id;
        IF NOT FOUND OR v_old_inv.status IS DISTINCT FROM 'draft' THEN
            RAISE EXCEPTION 'Baris tidak bisa dipindah dari invoice berstatus %', COALESCE(v_old_inv.status,'tidak ditemukan');
        END IF;
    END IF;

    IF NEW.sales_order_line_id IS NOT NULL THEN
        SELECT * INTO v_line FROM sales_order_line
         WHERE tenant_id = NEW.tenant_id AND id = NEW.sales_order_line_id;
        IF NOT FOUND THEN
            RAISE EXCEPTION 'Baris sales order % tidak ditemukan untuk tenant %',
                NEW.sales_order_line_id, NEW.tenant_id;
        END IF;
        IF v_inv.sales_order_id IS NULL OR v_line.sales_order_id <> v_inv.sales_order_id THEN
            RAISE EXCEPTION 'Baris invoice harus berasal dari sales order %', v_inv.sales_order_id;
        END IF;
        SELECT COALESCE(sum(il.quantity_kg), 0) INTO v_invoiced
          FROM invoice_line il
          JOIN invoice i
            ON i.id = il.invoice_id
           AND i.tenant_id = il.tenant_id
         WHERE il.tenant_id = NEW.tenant_id
           AND il.sales_order_line_id = NEW.sales_order_line_id
           AND il.id IS DISTINCT FROM NEW.id
           AND i.status <> 'void';
        IF v_invoiced + NEW.quantity_kg > v_line.quantity_kg THEN
            RAISE EXCEPTION 'Invoice melebihi jumlah order: dipesan %, sudah ditagih %, baru %',
                v_line.quantity_kg, v_invoiced, NEW.quantity_kg;
        END IF;
    END IF;

    IF NEW.pos_sale_line_id IS NOT NULL THEN
        SELECT pl.quantity_kg INTO v_pos_qty
          FROM pos_sale_line pl
         WHERE pl.tenant_id = NEW.tenant_id
           AND pl.id = NEW.pos_sale_line_id
           AND pl.pos_sale_id = v_inv.pos_sale_id;
        IF NOT FOUND THEN
            RAISE EXCEPTION 'Baris invoice tidak cocok dengan POS sale invoice';
        END IF;
        SELECT COALESCE(sum(il.quantity_kg), 0) INTO v_invoiced
          FROM invoice_line il
          JOIN invoice i
            ON i.id = il.invoice_id
           AND i.tenant_id = il.tenant_id
         WHERE il.tenant_id = NEW.tenant_id
           AND il.pos_sale_line_id = NEW.pos_sale_line_id
           AND il.id IS DISTINCT FROM NEW.id
           AND i.status <> 'void';
        IF v_invoiced + NEW.quantity_kg > v_pos_qty THEN
            RAISE EXCEPTION 'Invoice melebihi jumlah POS: terjual %, sudah ditagih %, baru %',
                v_pos_qty, v_invoiced, NEW.quantity_kg;
        END IF;
    END IF;

    RETURN NEW;
END $$;

--
-- trg_lot__phase_guard()
--
CREATE FUNCTION erp.trg_lot__phase_guard() RETURNS trigger
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
DECLARE
    v_order text[] := ARRAY['mixing','logged','sterilized','inoculated','incubated','fruiting','harvested','contaminated','disposed'];
    v_from  int;
    v_to    int;
BEGIN
    IF NEW.phase IS NOT DISTINCT FROM OLD.phase THEN
        RETURN NEW;
    END IF;
    IF NEW.phase = 'contaminated' THEN
        RETURN NEW;
    END IF;
    v_from := array_position(v_order, OLD.phase);
    v_to   := array_position(v_order, NEW.phase);
    IF v_from IS NULL OR v_to IS NULL OR v_to <> v_from + 1 THEN
        RAISE EXCEPTION 'Transisi fase lot tidak sah: % -> %', OLD.phase, NEW.phase;
    END IF;
    RETURN NEW;
END $$;

--
-- trg_lot__recompute_self()
--
CREATE FUNCTION erp.trg_lot__recompute_self() RETURNS trigger
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
DECLARE
    v_material_cost numeric(19,4);
    v_material_oh   numeric(19,4);
    v_machine_oh    numeric(19,4);
    v_total         numeric(19,4);
    v_output        integer;
BEGIN
    v_output := NEW.input_quantity - NEW.reject_quantity;

    SELECT COALESCE(sum(lm.quantity * lm.unit_price), 0) INTO v_material_cost
      FROM lot_material lm WHERE lm.lot_id = NEW.id;

    SELECT COALESCE(sum(pmu.line_total), 0) INTO v_material_oh
      FROM phase_material_usage pmu WHERE pmu.source_lot_id = NEW.id;

    SELECT COALESCE(sum(mu.total_cost), 0) INTO v_machine_oh
      FROM machine_usage mu WHERE mu.lot_id = NEW.id;

    v_total := v_material_cost + v_material_oh + v_machine_oh
             + COALESCE(NEW.loss_memo, 0);

    NEW.material_cost     := v_material_cost;
    NEW.material_overhead := v_material_oh;
    NEW.machine_overhead  := v_machine_oh;
    NEW.total_cost        := v_total;
    NEW.unit_cost         := CASE WHEN v_output > 0 THEN v_total / v_output ELSE 0 END;
    RETURN NEW;
END $$;

--
-- trg_lot_row__recompute()
--
CREATE FUNCTION erp.trg_lot_row__recompute() RETURNS trigger
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
DECLARE
    v_lot_id bigint;
BEGIN
    v_lot_id := CASE WHEN TG_OP = 'DELETE' THEN OLD.lot_id ELSE NEW.lot_id END;
    IF v_lot_id IS NOT NULL THEN
        PERFORM lot_recompute_costs(v_lot_id);
    END IF;
    IF TG_OP = 'UPDATE' AND OLD.lot_id IS DISTINCT FROM NEW.lot_id AND OLD.lot_id IS NOT NULL THEN
        PERFORM lot_recompute_costs(OLD.lot_id);
    END IF;
    RETURN NULL;
END $$;

--
-- trg_phase_material_usage__recompute()
--
CREATE FUNCTION erp.trg_phase_material_usage__recompute() RETURNS trigger
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
DECLARE
    v_lot_id bigint;
BEGIN
    v_lot_id := CASE WHEN TG_OP = 'DELETE' THEN OLD.source_lot_id ELSE NEW.source_lot_id END;
    IF v_lot_id IS NOT NULL THEN
        PERFORM lot_recompute_costs(v_lot_id);
    END IF;
    IF TG_OP = 'UPDATE' AND OLD.source_lot_id IS DISTINCT FROM NEW.source_lot_id
       AND OLD.source_lot_id IS NOT NULL THEN
        PERFORM lot_recompute_costs(OLD.source_lot_id);
    END IF;
    RETURN NULL;
END $$;

--
-- trg_lotmaterial_after()
--
CREATE FUNCTION erp.trg_lotmaterial_after() RETURNS trigger
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
BEGIN
    IF COALESCE(NEW.lot_id, OLD.lot_id) IS NOT NULL THEN
        PERFORM lot_recompute_costs(COALESCE(NEW.lot_id, OLD.lot_id));
    END IF;
    RETURN NULL;
END $$;

--
-- trg_machineusage_after()
--
CREATE FUNCTION erp.trg_machineusage_after() RETURNS trigger
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
BEGIN
    IF COALESCE(NEW.lot_id, OLD.lot_id) IS NOT NULL THEN
        PERFORM lot_recompute_costs(COALESCE(NEW.lot_id, OLD.lot_id));
    END IF;
    RETURN NULL;
END $$;

--
-- trg_matmov_apply()
--
CREATE FUNCTION erp.trg_matmov_apply() RETURNS trigger
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
DECLARE
    v_old_qty   numeric(19,4);
    v_old_avg   numeric(19,4);
    v_new_qty   numeric(19,4);
    v_new_avg   numeric(19,4);
    v_new_value numeric(19,4);
BEGIN
    -- Pastikan baris balance ada sebelum dikunci (mencegah race pembelian pertama)
    INSERT INTO material_balance (tenant_id, material_id, on_hand_quantity, average_unit_cost, inventory_value)
    VALUES (NEW.tenant_id, NEW.material_id, 0, 0, 0)
    ON CONFLICT (tenant_id, material_id) DO NOTHING;

    SELECT on_hand_quantity, average_unit_cost
      INTO v_old_qty, v_old_avg
      FROM material_balance
     WHERE tenant_id = NEW.tenant_id AND material_id = NEW.material_id
     FOR UPDATE;

    v_old_qty := COALESCE(v_old_qty, 0);
    v_old_avg := COALESCE(v_old_avg, 0);

    IF NEW.kind IN ('opening','purchase','adjustment_in') THEN
        v_new_qty   := v_old_qty + NEW.quantity_delta;
        v_new_value := (v_old_qty * v_old_avg) + (NEW.quantity_delta * NEW.unit_cost);
        v_new_avg   := CASE WHEN v_new_qty > 0 THEN v_new_value / v_new_qty ELSE 0 END;
        NEW.value_delta := NEW.quantity_delta * NEW.unit_cost;
    ELSIF NEW.kind IN ('consumption','adjustment_out') THEN
        IF (v_old_qty + NEW.quantity_delta) < 0 THEN
            RAISE EXCEPTION 'Stok bahan % tidak cukup: tersedia %, diminta %',
                NEW.material_id, v_old_qty, -NEW.quantity_delta;
        END IF;
        NEW.unit_cost   := v_old_avg;
        NEW.value_delta := NEW.quantity_delta * v_old_avg;
        v_new_qty       := v_old_qty + NEW.quantity_delta;
        v_new_avg       := v_old_avg;
        v_new_value     := v_new_qty * v_new_avg;
    ELSIF NEW.kind = 'reversal' THEN
        IF (v_old_qty + NEW.quantity_delta) < 0 THEN
            RAISE EXCEPTION 'Reversal menyebabkan stok negatif untuk bahan %', NEW.material_id;
        END IF;
        v_new_qty   := v_old_qty + NEW.quantity_delta;
        v_new_value := v_old_qty * v_old_avg + NEW.value_delta;
        v_new_avg   := CASE WHEN v_new_qty > 0 THEN v_new_value / v_new_qty ELSE v_old_avg END;
    END IF;

    UPDATE material_balance
       SET on_hand_quantity = v_new_qty,
           average_unit_cost = v_new_avg,
           inventory_value   = v_new_value,
           updated_at        = now()
     WHERE tenant_id = NEW.tenant_id AND material_id = NEW.material_id;

    RETURN NEW;
END $$;

--
-- trg_matmov_immutable()
--
CREATE FUNCTION erp.trg_matmov_immutable() RETURNS trigger
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
BEGIN
    RAISE EXCEPTION 'materialmovement bersifat immutable; gunakan reversal';
END $$;

--
-- trg_payment__guard()
--
CREATE FUNCTION erp.trg_payment__guard() RETURNS trigger
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
DECLARE
    v_inv  invoice%ROWTYPE;
    v_paid numeric(19,4);
BEGIN
    PERFORM assert_tenant(NEW.tenant_id);
    SELECT * INTO v_inv FROM invoice
     WHERE tenant_id = NEW.tenant_id AND id = NEW.invoice_id
     FOR UPDATE;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Invoice % tidak ditemukan', NEW.invoice_id;
    END IF;
    IF NEW.status <> 'posted' THEN
        RETURN NEW;
    END IF;
    IF v_inv.status NOT IN ('issued','partially_paid','overdue') THEN
        RAISE EXCEPTION 'Invoice % berstatus %, tidak bisa dibayar', NEW.invoice_id, v_inv.status;
    END IF;
    SELECT COALESCE(sum(amount), 0) INTO v_paid
      FROM payment
     WHERE tenant_id = NEW.tenant_id
       AND invoice_id = NEW.invoice_id
       AND status = 'posted'
       AND id IS DISTINCT FROM NEW.id;
    IF v_paid + NEW.amount > v_inv.total_amount THEN
        RAISE EXCEPTION 'Pembayaran melebihi invoice %: total %, sudah %, baru %',
            NEW.invoice_id, v_inv.total_amount, v_paid, NEW.amount;
    END IF;
    RETURN NEW;
END $$;

--
-- trg_payment__recompute()
--
CREATE FUNCTION erp.trg_payment__recompute() RETURNS trigger
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
DECLARE
    v_tenant  bigint := COALESCE(NEW.tenant_id, OLD.tenant_id);
    v_invoice bigint := COALESCE(NEW.invoice_id, OLD.invoice_id);
    v_paid    numeric(19,4);
BEGIN
    SELECT COALESCE(sum(amount), 0) INTO v_paid
      FROM payment
     WHERE tenant_id = v_tenant AND invoice_id = v_invoice AND status = 'posted';

    UPDATE invoice i
       SET paid_amount = v_paid,
           status = CASE
                        WHEN i.status IN ('void','draft') THEN i.status
                        WHEN v_paid >= i.total_amount THEN 'paid'
                        WHEN v_paid > 0 THEN 'partially_paid'
                        WHEN i.due_date < CURRENT_DATE THEN 'overdue'
                        ELSE 'issued'
                    END,
           paid_at = CASE WHEN v_paid >= i.total_amount THEN COALESCE(i.paid_at, now()) ELSE NULL END
     WHERE i.tenant_id = v_tenant AND i.id = v_invoice;
    RETURN NULL;
END $$;

--
-- trg_seedmov_apply()
--
CREATE FUNCTION erp.trg_seedmov_apply() RETURNS trigger
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
DECLARE
    v_old_qty   numeric(19,4);
    v_old_avg   numeric(19,4);
    v_new_qty   numeric(19,4);
    v_new_avg   numeric(19,4);
    v_new_value numeric(19,4);
BEGIN
    INSERT INTO seed_balance (tenant_id, seed_lot_id, on_hand_quantity, average_unit_cost, inventory_value)
    VALUES (NEW.tenant_id, NEW.seed_lot_id, 0, 0, 0)
    ON CONFLICT (tenant_id, seed_lot_id) DO NOTHING;

    SELECT on_hand_quantity, average_unit_cost
      INTO v_old_qty, v_old_avg
      FROM seed_balance
     WHERE tenant_id = NEW.tenant_id AND seed_lot_id = NEW.seed_lot_id
     FOR UPDATE;
    v_old_qty := COALESCE(v_old_qty, 0);
    v_old_avg := COALESCE(v_old_avg, 0);

    IF NEW.kind IN ('opening','purchase','production','adjustment_in') THEN
        v_new_qty   := v_old_qty + NEW.quantity_delta;
        v_new_value := v_old_qty * v_old_avg + NEW.quantity_delta * NEW.unit_cost;
        v_new_avg   := CASE WHEN v_new_qty > 0 THEN v_new_value / v_new_qty ELSE 0 END;
        NEW.value_delta := NEW.quantity_delta * NEW.unit_cost;
    ELSE
        IF (v_old_qty + NEW.quantity_delta) < 0 THEN
            RAISE EXCEPTION 'Stok bibit % tidak cukup: tersedia %, diminta %',
                NEW.seed_lot_id, v_old_qty, -NEW.quantity_delta;
        END IF;
        IF NEW.kind IN ('consumption','adjustment_out') THEN
            NEW.unit_cost   := v_old_avg;
            NEW.value_delta := NEW.quantity_delta * v_old_avg;
            v_new_qty       := v_old_qty + NEW.quantity_delta;
            v_new_value     := v_new_qty * v_old_avg;
            v_new_avg       := v_old_avg;
        ELSIF NEW.kind = 'reversal' THEN
            v_new_qty   := v_old_qty + NEW.quantity_delta;
            v_new_value := v_old_qty * v_old_avg + NEW.value_delta;
            v_new_avg   := CASE WHEN v_new_qty > 0 THEN v_new_value / v_new_qty ELSE v_old_avg END;
        ELSE
            RAISE EXCEPTION 'Jenis pergerakan bibit tidak dikenal: %', NEW.kind;
        END IF;
    END IF;

    UPDATE seed_balance
       SET on_hand_quantity  = v_new_qty,
           average_unit_cost = v_new_avg,
           inventory_value   = v_new_value,
           updated_at        = now()
     WHERE tenant_id = NEW.tenant_id AND seed_lot_id = NEW.seed_lot_id;

    RETURN NEW;
END $$;

--
-- trg_seedmov_immutable()
--
CREATE FUNCTION erp.trg_seedmov_immutable() RETURNS trigger
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
BEGIN RAISE EXCEPTION 'seedmovement bersifat immutable; gunakan reversal'; END $$;

--
-- trg_set_updated_at()
--
CREATE FUNCTION erp.trg_set_updated_at() RETURNS trigger
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
BEGIN
    NEW.updated_at := now();
    RETURN NEW;
END $$;

--
-- assert_sterun_inputs(bigint, bigint)
--
CREATE FUNCTION erp.assert_sterun_inputs(p_run_id bigint, p_tenant bigint) RETURNS void
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
DECLARE
    v_sum_input integer;
    v_qty_in    integer;
    v_status    varchar(12);
BEGIN
    SELECT input_quantity, status INTO v_qty_in, v_status
      FROM sterilization_run
     WHERE tenant_id = p_tenant AND id = p_run_id;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Sterilization run % tidak ditemukan untuk tenant %', p_run_id, p_tenant;
    END IF;

    SELECT COALESCE(sum(quantity), 0) INTO v_sum_input
      FROM sterilization_input
     WHERE tenant_id = p_tenant AND run_id = p_run_id;

    IF v_status = 'completed' AND v_sum_input <> v_qty_in THEN
        RAISE EXCEPTION 'Sterilization run % completed: sum input (%) <> input_quantity (%)',
            p_run_id, v_sum_input, v_qty_in;
    END IF;
END $$;

--
-- trg_sterun_check_inputs()
--
CREATE FUNCTION erp.trg_sterun_check_inputs() RETURNS trigger
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
BEGIN
    IF TG_OP = 'DELETE' THEN
        PERFORM assert_sterun_inputs(OLD.run_id, OLD.tenant_id);
        RETURN NULL;
    END IF;

    PERFORM assert_sterun_inputs(NEW.run_id, NEW.tenant_id);
    IF TG_OP = 'UPDATE' AND OLD.run_id IS DISTINCT FROM NEW.run_id THEN
        PERFORM assert_sterun_inputs(OLD.run_id, OLD.tenant_id);
    END IF;
    RETURN NULL;
END $$;

--
-- trg_sterun_validate_complete()
--
CREATE FUNCTION erp.trg_sterun_validate_complete() RETURNS trigger
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
DECLARE
    v_sum_input integer;
BEGIN
    IF NEW.status = 'completed' THEN
        SELECT COALESCE(sum(quantity), 0) INTO v_sum_input
          FROM sterilization_input
         WHERE tenant_id = NEW.tenant_id AND run_id = NEW.id;
        IF v_sum_input <> NEW.input_quantity THEN
            RAISE EXCEPTION 'Sterilization run % completed: sum input (%) <> input_quantity (%)',
                NEW.id, v_sum_input, NEW.input_quantity;
        END IF;
    END IF;
    RETURN NEW;
END $$;

--
-- trg_sync__bump_version()
--
CREATE FUNCTION erp.trg_sync__bump_version() RETURNS trigger
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
BEGIN
    NEW.version := COALESCE(OLD.version, 0) + 1;
    RETURN NEW;
END $$;

--
-- trg_sync__capture()
--
CREATE FUNCTION erp.trg_sync__capture() RETURNS trigger
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
DECLARE
    v_new jsonb;
    v_old jsonb;
BEGIN
    v_new := CASE WHEN TG_OP = 'DELETE' THEN '{}'::jsonb ELSE to_jsonb(NEW) END;
    v_old := CASE WHEN TG_OP = 'INSERT' THEN '{}'::jsonb ELSE to_jsonb(OLD) END;
    INSERT INTO sync_change_log (tenant_id, entity_type, entity_id, operation, payload, changed_by_id)
    VALUES (
        COALESCE((v_new->>'tenant_id')::bigint, (v_old->>'tenant_id')::bigint),
        TG_TABLE_NAME,
        COALESCE((v_new->>'id')::bigint, (v_old->>'id')::bigint),
        lower(TG_OP),
        CASE WHEN TG_OP = 'DELETE' THEN v_old ELSE v_new END,
        current_user_id());
    RETURN NULL;
END $$;

--
-- void_invoice(bigint)
--
CREATE FUNCTION erp.void_invoice(p_invoice_id bigint) RETURNS void
    LANGUAGE plpgsql
    SET search_path TO 'erp', 'public'
    AS $$
DECLARE
    v_inv   invoice%ROWTYPE;
    v_order bigint;
    r       record;
BEGIN
    SELECT * INTO v_inv FROM invoice WHERE id = p_invoice_id FOR UPDATE;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Invoice % tidak ditemukan', p_invoice_id;
    END IF;
    PERFORM assert_tenant(v_inv.tenant_id);
    IF v_inv.status = 'void' THEN
        RAISE EXCEPTION 'Invoice % sudah void', p_invoice_id;
    END IF;
    IF v_inv.paid_amount > 0 THEN
        RAISE EXCEPTION 'Invoice % sudah dibayar %, tidak bisa di-void', p_invoice_id, v_inv.paid_amount;
    END IF;

    v_order := v_inv.sales_order_id;

    IF v_inv.status <> 'draft' THEN
        -- Sales-order lines: put the stock back into sold -> allocated and
        -- restore the reservation so the order can be re-invoiced.
        FOR r IN SELECT il.sales_order_line_id,
                        il.quantity_kg,
                        sol.harvest_id
                   FROM invoice_line il
                   JOIN sales_order_line sol
                     ON sol.id = il.sales_order_line_id
                    AND sol.tenant_id = il.tenant_id
                  WHERE il.invoice_id = p_invoice_id
                    AND il.sales_order_line_id IS NOT NULL
        LOOP
            UPDATE harvest
               SET sold_quantity      = sold_quantity - r.quantity_kg,
                   allocated_quantity = allocated_quantity + r.quantity_kg
             WHERE tenant_id = v_inv.tenant_id AND id = r.harvest_id;

            UPDATE stock_allocation
               SET consumed_quantity = GREATEST(consumed_quantity - r.quantity_kg, 0),
                   state = 'active',
                   updated_at = now()
             WHERE tenant_id = v_inv.tenant_id
               AND ref_type = 'sales_order_line'
               AND ref_line_id = r.sales_order_line_id
               AND id = (SELECT sa.id
                           FROM stock_allocation sa
                          WHERE sa.tenant_id = v_inv.tenant_id
                            AND sa.ref_type = 'sales_order_line'
                            AND sa.ref_line_id = r.sales_order_line_id
                          ORDER BY (sa.consumed_quantity > 0) DESC, sa.id DESC
                          LIMIT 1);
            IF NOT FOUND THEN
                RAISE EXCEPTION 'Reservasi untuk baris order % tidak ditemukan saat void invoice %',
                    r.sales_order_line_id, p_invoice_id;
            END IF;

            UPDATE sales_order_line
               SET reserved_quantity = LEAST(reserved_quantity + r.quantity_kg, quantity_kg)
             WHERE tenant_id = v_inv.tenant_id AND id = r.sales_order_line_id;
        END LOOP;

        -- Manual invoice lines that point directly at a harvest.
        FOR r IN SELECT harvest_id, quantity_kg
                   FROM invoice_line
                  WHERE invoice_id = p_invoice_id
                    AND sales_order_line_id IS NULL
                    AND pos_sale_line_id IS NULL
                    AND harvest_id IS NOT NULL
        LOOP
            UPDATE harvest SET sold_quantity = sold_quantity - r.quantity_kg
             WHERE tenant_id = v_inv.tenant_id AND id = r.harvest_id;
        END LOOP;
    END IF;

    UPDATE invoice SET status = 'void', cancelled_at = now() WHERE id = p_invoice_id;

    IF v_order IS NOT NULL THEN
        UPDATE sales_order_line sol
           SET invoiced_quantity = COALESCE((
                SELECT sum(il.quantity_kg)
                  FROM invoice_line il
                  JOIN invoice i ON i.id = il.invoice_id AND i.tenant_id = il.tenant_id
                 WHERE il.tenant_id = sol.tenant_id
                   AND il.sales_order_line_id = sol.id
                   AND i.status <> 'void'), 0)
         WHERE sol.tenant_id = v_inv.tenant_id AND sol.sales_order_id = v_order;

        UPDATE sales_order o
           SET status = CASE
                    WHEN NOT EXISTS (SELECT 1 FROM sales_order_line l
                                      WHERE l.sales_order_id = o.id
                                        AND l.invoiced_quantity < l.quantity_kg)
                         THEN 'invoiced'
                    WHEN EXISTS (SELECT 1 FROM sales_order_line l
                                  WHERE l.sales_order_id = o.id
                                    AND l.invoiced_quantity > 0)
                         THEN 'partially_invoiced'
                    ELSE 'confirmed'
                END
         WHERE o.id = v_order
           AND o.status IN ('confirmed','partially_invoiced','invoiced');
    END IF;
END $$;


SET default_tablespace = '';

SET default_table_access_method = heap;

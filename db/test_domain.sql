-- ============================================================
-- Comprehensive domain logic tests.
--
-- Run against a migrated test database:
--   psql -X -v ON_ERROR_STOP=1 -d testdb -f db/test_domain.sql
-- ============================================================
\set ON_ERROR_STOP on
SET search_path TO erp, public;

DO $test$
DECLARE
    v_suffix      text := substr(md5(random()::text), 1, 8);

    v_t1          bigint;
    v_t2          bigint;
    v_t3          bigint;
    v_owner       bigint;

    v_variety     bigint;
    v_recipe      bigint;
    v_recipe_ver  bigint;
    v_location    bigint;
    v_buyer       bigint;
    v_grade       bigint;

    v_lot         bigint;
    v_sale_lot    bigint;
    v_bad_lot     bigint;
    v_harvest1    bigint;
    v_harvest2    bigint;
    v_sale_h      bigint;

    v_so          bigint;
    v_sol         bigint;
    v_pos         bigint;
    v_posl        bigint;
    v_pos2        bigint;
    v_inv_pos     bigint;
    v_inv_so      bigint;
    v_inv_so2     bigint;
    v_pay         bigint;

    v_doc1        varchar(40);
    v_doc2        varchar(40);
    v_phase       varchar(15);
    v_status      varchar(20);
    v_state       varchar(10);
    v_consumed    numeric(15,4);
    v_allocated   numeric(15,4);
    v_sold        numeric(15,4);
    v_available   numeric(15,4);
    v_total       numeric(19,4);
    v_invoiced    numeric(15,4);
    v_reserved    numeric(15,4);
    v_count       integer;
    v_rejected    boolean;
    v_err         text;
    v_part_name   text;
    v_is_admin    boolean;
BEGIN
    -- -------------------------------------------------------
    -- TEST 1: tenant provisioning and seed data
    -- -------------------------------------------------------
    v_t1 := provision_tenant('test-t1-' || v_suffix, 'Test Tenant 1', NULL);
    v_t2 := provision_tenant('test-t2-' || v_suffix, 'Test Tenant 2', NULL);
    IF v_t1 IS NULL OR v_t2 IS NULL OR v_t1 = v_t2 THEN
        RAISE EXCEPTION 'TEST 1 FAILED: provision_tenant did not create distinct tenants';
    END IF;

    PERFORM set_config('app.tenant_id', v_t1::text, true);

    IF (SELECT count(*) FROM grade WHERE tenant_id = v_t1) <> 4 THEN
        RAISE EXCEPTION 'TEST 1 FAILED: grade seed count';
    END IF;
    IF (SELECT count(*) FROM uom WHERE tenant_id = v_t1) <> 6 THEN
        RAISE EXCEPTION 'TEST 1 FAILED: uom seed count';
    END IF;
    IF (SELECT count(*) FROM production_phase WHERE tenant_id = v_t1) <> 8 THEN
        RAISE EXCEPTION 'TEST 1 FAILED: production_phase seed count';
    END IF;
    IF (SELECT count(*) FROM doc_sequence WHERE tenant_id = v_t1) <> 7 THEN
        RAISE EXCEPTION 'TEST 1 FAILED: doc_sequence seed count';
    END IF;

    SELECT id INTO v_grade FROM grade WHERE tenant_id = v_t1 AND code = 'A';
    IF NOT FOUND THEN
        RAISE EXCEPTION 'TEST 1 FAILED: grade A was not seeded';
    END IF;

    INSERT INTO variety (tenant_id, name, description)
    VALUES (v_t1, 'Oyster Tiram', 'OT variety')
    RETURNING id INTO v_variety;

    INSERT INTO recipe (tenant_id, variety_id, name, standard_baglog_count)
    VALUES (v_t1, v_variety, 'OT Recipe', 1000)
    RETURNING id INTO v_recipe;

    INSERT INTO recipe_version (tenant_id, recipe_id, version_number, effective_from)
    VALUES (v_t1, v_recipe, 1, CURRENT_DATE)
    RETURNING id INTO v_recipe_ver;

    INSERT INTO location (tenant_id, name, location_type, capacity)
    VALUES (v_t1, 'Gudang 1', 'gudang', 10000)
    RETURNING id INTO v_location;

    INSERT INTO buyer (tenant_id, name)
    VALUES (v_t1, 'Buyer 1')
    RETURNING id INTO v_buyer;

    v_doc1 := next_doc_number(v_t1, 'invoice', CURRENT_DATE);
    v_doc2 := next_doc_number(v_t1, 'invoice', CURRENT_DATE);
    IF v_doc1 NOT LIKE 'INV-%' OR v_doc2 NOT LIKE 'INV-%' OR v_doc1 = v_doc2 THEN
        RAISE EXCEPTION 'TEST 1 FAILED: next_doc_number returned %, %', v_doc1, v_doc2;
    END IF;

    -- -------------------------------------------------------
    -- TEST 2: multi-flush harvest and lot phase advancement
    -- -------------------------------------------------------
    INSERT INTO lot (tenant_id, code, phase, mixed_date, input_quantity,
                     variety_id, recipe_version_id)
    VALUES (v_t1, 'LOT-MULTI-' || v_suffix, 'fruiting', CURRENT_DATE, 200,
            v_variety, v_recipe_ver)
    RETURNING id INTO v_lot;

    INSERT INTO harvest (tenant_id, lot_id, harvest_date, quantity_kg,
                         baglog_count, grade_id, location_id, flush_no)
    VALUES (v_t1, v_lot, CURRENT_DATE, 60, 60, v_grade, v_location, 1)
    RETURNING id INTO v_harvest1;

    SELECT phase INTO v_phase FROM lot WHERE id = v_lot;
    IF v_phase <> 'harvested' THEN
        RAISE EXCEPTION 'TEST 2 FAILED: first harvest did not advance lot phase (got %)', v_phase;
    END IF;

    INSERT INTO harvest (tenant_id, lot_id, harvest_date, quantity_kg,
                         baglog_count, grade_id, location_id, flush_no)
    VALUES (v_t1, v_lot, CURRENT_DATE + 1, 45, 45, v_grade, v_location, 2)
    RETURNING id INTO v_harvest2;

    IF (SELECT flush_no FROM harvest WHERE id = v_harvest2) <> 2 THEN
        RAISE EXCEPTION 'TEST 2 FAILED: second flush number';
    END IF;
    IF (SELECT available_quantity FROM harvest WHERE id = v_harvest1) <> 60 THEN
        RAISE EXCEPTION 'TEST 2 FAILED: flush 1 available quantity';
    END IF;

    -- -------------------------------------------------------
    -- TEST 3: reservations vs. direct sale (no double counting)
    -- -------------------------------------------------------
    INSERT INTO lot (tenant_id, code, phase, mixed_date, input_quantity,
                     variety_id, recipe_version_id)
    VALUES (v_t1, 'LOT-SALE-' || v_suffix, 'fruiting', CURRENT_DATE, 100,
            v_variety, v_recipe_ver)
    RETURNING id INTO v_sale_lot;

    INSERT INTO harvest (tenant_id, lot_id, harvest_date, quantity_kg,
                         baglog_count, grade_id, location_id)
    VALUES (v_t1, v_sale_lot, CURRENT_DATE, 100, 100, v_grade, v_location)
    RETURNING id INTO v_sale_h;

    INSERT INTO sales_order (tenant_id, buyer_id, status, order_date, reference)
    VALUES (v_t1, v_buyer, 'draft', CURRENT_DATE, 'SO-' || v_suffix)
    RETURNING id INTO v_so;

    INSERT INTO sales_order_line (tenant_id, sales_order_id, harvest_id,
                                  quantity_kg, price_per_kg, discount_amount)
    VALUES (v_t1, v_so, v_sale_h, 60, 25000, 0)
    RETURNING id INTO v_sol;

    PERFORM confirm_sales_order(v_so);

    SELECT allocated_quantity, sold_quantity, available_quantity
      INTO v_allocated, v_sold, v_available
      FROM harvest WHERE id = v_sale_h;
    IF v_allocated IS DISTINCT FROM 60 OR v_sold IS DISTINCT FROM 0 OR v_available IS DISTINCT FROM 40 THEN
        RAISE EXCEPTION 'TEST 3 FAILED: after confirm allocated=%, sold=%, available=%',
            v_allocated, v_sold, v_available;
    END IF;

    SELECT count(*) INTO v_count
      FROM stock_allocation
     WHERE tenant_id = v_t1 AND ref_type = 'sales_order_line'
       AND ref_id = v_so AND state = 'active';
    IF v_count <> 1 THEN
        RAISE EXCEPTION 'TEST 3 FAILED: expected one active reservation, got %', v_count;
    END IF;

    INSERT INTO pos_sale (tenant_id, buyer_id, status, sale_date, reference)
    VALUES (v_t1, v_buyer, 'draft', CURRENT_DATE, 'POS-' || v_suffix)
    RETURNING id INTO v_pos;

    INSERT INTO pos_sale_line (tenant_id, pos_sale_id, harvest_id, quantity_kg,
                               price_per_kg, discount_amount)
    VALUES (v_t1, v_pos, v_sale_h, 40, 25000, 0)
    RETURNING id INTO v_posl;

    PERFORM post_pos_sale(v_pos);

    SELECT allocated_quantity, sold_quantity, available_quantity
      INTO v_allocated, v_sold, v_available
      FROM harvest WHERE id = v_sale_h;
    IF v_allocated IS DISTINCT FROM 60 OR v_sold IS DISTINCT FROM 40 OR v_available IS DISTINCT FROM 0 THEN
        RAISE EXCEPTION 'TEST 3 FAILED: after POS allocated=%, sold=%, available=%',
            v_allocated, v_sold, v_available;
    END IF;

    -- -------------------------------------------------------
    -- TEST 4: payment guard and status recomputation
    -- -------------------------------------------------------
    INSERT INTO invoice (tenant_id, buyer_id, pos_sale_id, invoice_date,
                         due_date, reference, status, currency)
    VALUES (v_t1, v_buyer, v_pos, CURRENT_DATE, CURRENT_DATE + 30,
            'INV-POS-' || v_suffix, 'draft', 'IDR')
    RETURNING id INTO v_inv_pos;

    INSERT INTO invoice_line (tenant_id, invoice_id, pos_sale_line_id,
                              quantity_kg, price_per_kg, discount_amount)
    VALUES (v_t1, v_inv_pos, v_posl, 40, 25000, 0);

    SELECT total_amount INTO v_total FROM invoice WHERE id = v_inv_pos;
    IF v_total IS DISTINCT FROM 1000000 THEN
        RAISE EXCEPTION 'TEST 4 FAILED: invoice total %, expected 1000000', v_total;
    END IF;

    -- Payment on a draft invoice must be rejected.
    v_rejected := false;
    v_err := NULL;
    BEGIN
        INSERT INTO payment (tenant_id, invoice_id, payment_date, method,
                             amount, status)
        VALUES (v_t1, v_inv_pos, CURRENT_DATE, 'cash', 1000000, 'posted');
    EXCEPTION WHEN OTHERS THEN
        v_rejected := true;
        v_err := SQLERRM;
    END;
    IF NOT v_rejected OR v_err NOT LIKE '%tidak bisa dibayar%' THEN
        RAISE EXCEPTION 'TEST 4 FAILED: payment on draft accepted (%)', COALESCE(v_err, 'no error');
    END IF;

    PERFORM issue_invoice(v_inv_pos);
    SELECT status INTO v_status FROM invoice WHERE id = v_inv_pos;
    IF v_status IS DISTINCT FROM 'issued' THEN
        RAISE EXCEPTION 'TEST 4 FAILED: invoice status after issue is %', v_status;
    END IF;

    INSERT INTO payment (tenant_id, invoice_id, payment_date, method, amount, status)
    VALUES (v_t1, v_inv_pos, CURRENT_DATE, 'cash', 1000000, 'posted')
    RETURNING id INTO v_pay;

    SELECT status INTO v_status FROM invoice WHERE id = v_inv_pos;
    IF v_status IS DISTINCT FROM 'paid' THEN
        RAISE EXCEPTION 'TEST 4 FAILED: invoice status after full payment is %', v_status;
    END IF;

    UPDATE payment SET status = 'voided' WHERE id = v_pay;
    SELECT status INTO v_status FROM invoice WHERE id = v_inv_pos;
    IF v_status IS DISTINCT FROM 'issued' THEN
        RAISE EXCEPTION 'TEST 4 FAILED: invoice status after payment void is %', v_status;
    END IF;

    INSERT INTO payment (tenant_id, invoice_id, payment_date, method, amount, status)
    VALUES (v_t1, v_inv_pos, CURRENT_DATE, 'transfer', 400000, 'posted');
    SELECT status INTO v_status FROM invoice WHERE id = v_inv_pos;
    IF v_status IS DISTINCT FROM 'partially_paid' THEN
        RAISE EXCEPTION 'TEST 4 FAILED: invoice status after partial payment is %', v_status;
    END IF;

    INSERT INTO payment (tenant_id, invoice_id, payment_date, method, amount, status)
    VALUES (v_t1, v_inv_pos, CURRENT_DATE, 'transfer', 600000, 'posted');
    SELECT status INTO v_status FROM invoice WHERE id = v_inv_pos;
    IF v_status IS DISTINCT FROM 'paid' THEN
        RAISE EXCEPTION 'TEST 4 FAILED: invoice status after final payment is %', v_status;
    END IF;

    -- -------------------------------------------------------
    -- TEST 5: lot phase guard rejects mixing -> harvested
    -- -------------------------------------------------------
    INSERT INTO lot (tenant_id, code, phase, mixed_date, input_quantity,
                     variety_id, recipe_version_id)
    VALUES (v_t1, 'LOT-BAD-' || v_suffix, 'mixing', CURRENT_DATE, 10,
            v_variety, v_recipe_ver)
    RETURNING id INTO v_bad_lot;

    v_rejected := false;
    BEGIN
        UPDATE lot SET phase = 'harvested' WHERE id = v_bad_lot;
    EXCEPTION WHEN OTHERS THEN
        v_rejected := true;
    END;
    IF NOT v_rejected THEN
        RAISE EXCEPTION 'TEST 5 FAILED: invalid phase transition accepted';
    END IF;

    -- -------------------------------------------------------
    -- TEST 6: invoice polymorphic source constraint
    -- -------------------------------------------------------
    v_rejected := false;
    BEGIN
        INSERT INTO invoice (tenant_id, buyer_id, sales_order_id, pos_sale_id,
                             invoice_date, due_date, reference, status, currency)
        VALUES (v_t1, v_buyer, v_so, v_pos, CURRENT_DATE, CURRENT_DATE + 30,
                'INV-BOTH-' || v_suffix, 'draft', 'IDR');
    EXCEPTION WHEN check_violation THEN
        v_rejected := true;
    END;
    IF NOT v_rejected THEN
        RAISE EXCEPTION 'TEST 6 FAILED: invoice accepted both sales_order_id and pos_sale_id';
    END IF;

    -- -------------------------------------------------------
    -- TEST 7: sales-order invoice consumes reservation, void restores it
    -- -------------------------------------------------------
    INSERT INTO invoice (tenant_id, buyer_id, sales_order_id, invoice_date,
                         due_date, reference, status, currency)
    VALUES (v_t1, v_buyer, v_so, CURRENT_DATE, CURRENT_DATE + 30,
            'INV-SO-' || v_suffix, 'draft', 'IDR')
    RETURNING id INTO v_inv_so;

    INSERT INTO invoice_line (tenant_id, invoice_id, sales_order_line_id,
                              quantity_kg, price_per_kg, discount_amount)
    VALUES (v_t1, v_inv_so, v_sol, 60, 25000, 0);

    PERFORM issue_invoice(v_inv_so);

    SELECT state, consumed_quantity INTO v_state, v_consumed
      FROM stock_allocation
     WHERE tenant_id = v_t1 AND ref_type = 'sales_order_line'
       AND ref_line_id = v_sol
     ORDER BY id DESC LIMIT 1;
    SELECT allocated_quantity, sold_quantity, available_quantity
      INTO v_allocated, v_sold, v_available
      FROM harvest WHERE id = v_sale_h;
    SELECT invoiced_quantity, reserved_quantity INTO v_invoiced, v_reserved
      FROM sales_order_line WHERE id = v_sol;
    SELECT status INTO v_status FROM sales_order WHERE id = v_so;

    IF v_state IS DISTINCT FROM 'consumed' OR v_consumed IS DISTINCT FROM 60 THEN
        RAISE EXCEPTION 'TEST 7 FAILED: allocation state=%, consumed=%', v_state, v_consumed;
    END IF;
    IF v_allocated IS DISTINCT FROM 0 OR v_sold IS DISTINCT FROM 100 OR v_available IS DISTINCT FROM 0 THEN
        RAISE EXCEPTION 'TEST 7 FAILED: after issue allocated=%, sold=%, available=%',
            v_allocated, v_sold, v_available;
    END IF;
    IF v_invoiced IS DISTINCT FROM 60 OR v_reserved IS DISTINCT FROM 0 OR v_status IS DISTINCT FROM 'invoiced' THEN
        RAISE EXCEPTION 'TEST 7 FAILED: invoiced=%, reserved=%, status=%',
            v_invoiced, v_reserved, v_status;
    END IF;

    PERFORM void_invoice(v_inv_so);

    SELECT state, consumed_quantity INTO v_state, v_consumed
      FROM stock_allocation
     WHERE tenant_id = v_t1 AND ref_type = 'sales_order_line'
       AND ref_line_id = v_sol
     ORDER BY id DESC LIMIT 1;
    SELECT allocated_quantity, sold_quantity, available_quantity
      INTO v_allocated, v_sold, v_available
      FROM harvest WHERE id = v_sale_h;
    SELECT invoiced_quantity, reserved_quantity INTO v_invoiced, v_reserved
      FROM sales_order_line WHERE id = v_sol;
    SELECT status INTO v_status FROM sales_order WHERE id = v_so;

    IF v_state IS DISTINCT FROM 'active' OR v_consumed IS DISTINCT FROM 0 THEN
        RAISE EXCEPTION 'TEST 7 FAILED: allocation after void state=%, consumed=%',
            v_state, v_consumed;
    END IF;
    IF v_allocated IS DISTINCT FROM 60 OR v_sold IS DISTINCT FROM 40 OR v_available IS DISTINCT FROM 0 THEN
        RAISE EXCEPTION 'TEST 7 FAILED: after void allocated=%, sold=%, available=%',
            v_allocated, v_sold, v_available;
    END IF;
    IF v_invoiced IS DISTINCT FROM 0 OR v_reserved IS DISTINCT FROM 60 OR v_status IS DISTINCT FROM 'confirmed' THEN
        RAISE EXCEPTION 'TEST 7 FAILED: after void invoiced=%, reserved=%, status=%',
            v_invoiced, v_reserved, v_status;
    END IF;

    -- A voided invoice must not block a replacement invoice for the same line.
    INSERT INTO invoice (tenant_id, buyer_id, sales_order_id, invoice_date,
                         due_date, reference, status, currency)
    VALUES (v_t1, v_buyer, v_so, CURRENT_DATE, CURRENT_DATE + 30,
            'INV2-SO-' || v_suffix, 'draft', 'IDR')
    RETURNING id INTO v_inv_so2;

    INSERT INTO invoice_line (tenant_id, invoice_id, sales_order_line_id,
                              quantity_kg, price_per_kg, discount_amount)
    VALUES (v_t1, v_inv_so2, v_sol, 60, 25000, 0);

    PERFORM issue_invoice(v_inv_so2);

    SELECT allocated_quantity, sold_quantity INTO v_allocated, v_sold
      FROM harvest WHERE id = v_sale_h;
    SELECT invoiced_quantity, reserved_quantity INTO v_invoiced, v_reserved
      FROM sales_order_line WHERE id = v_sol;
    SELECT status INTO v_status FROM sales_order WHERE id = v_so;
    IF v_allocated IS DISTINCT FROM 0 OR v_sold IS DISTINCT FROM 100
       OR v_invoiced IS DISTINCT FROM 60 OR v_reserved IS DISTINCT FROM 0
       OR v_status IS DISTINCT FROM 'invoiced' THEN
        RAISE EXCEPTION 'TEST 7 FAILED: re-invoice allocated=%, sold=%, invoiced=%, reserved=%, status=%',
            v_allocated, v_sold, v_invoiced, v_reserved, v_status;
    END IF;

    PERFORM void_invoice(v_inv_so2);

    SELECT allocated_quantity, sold_quantity INTO v_allocated, v_sold
      FROM harvest WHERE id = v_sale_h;
    SELECT invoiced_quantity, reserved_quantity INTO v_invoiced, v_reserved
      FROM sales_order_line WHERE id = v_sol;
    SELECT status INTO v_status FROM sales_order WHERE id = v_so;
    IF v_allocated IS DISTINCT FROM 60 OR v_sold IS DISTINCT FROM 40
       OR v_invoiced IS DISTINCT FROM 0 OR v_reserved IS DISTINCT FROM 60
       OR v_status IS DISTINCT FROM 'confirmed' THEN
        RAISE EXCEPTION 'TEST 7 FAILED: second void allocated=%, sold=%, invoiced=%, reserved=%, status=%',
            v_allocated, v_sold, v_invoiced, v_reserved, v_status;
    END IF;

    -- -------------------------------------------------------
    -- TEST 8: membership audit trigger (entity_repr must not be null)
    -- -------------------------------------------------------
    INSERT INTO app_user (username, email)
    VALUES ('test-owner-' || v_suffix, 'test-owner-' || v_suffix || '@example.com')
    RETURNING id INTO v_owner;

    v_t3 := provision_tenant('test-t3-' || v_suffix, 'Test Tenant 3', v_owner);

    SELECT is_admin INTO v_is_admin
      FROM membership WHERE tenant_id = v_t3 AND user_id = v_owner;
    IF NOT FOUND OR NOT v_is_admin THEN
        RAISE EXCEPTION 'TEST 8 FAILED: owner membership missing or not admin';
    END IF;

    SELECT count(*) INTO v_count
      FROM audit_log
     WHERE tenant_id = v_t3 AND entity_type = 'membership';
    IF v_count < 1 THEN
        RAISE EXCEPTION 'TEST 8 FAILED: membership audit row not written';
    END IF;

    IF current_tenant_id() IS DISTINCT FROM v_t1 THEN
        RAISE EXCEPTION 'TEST 8 FAILED: provision_tenant leaked app.tenant_id (%)', current_tenant_id();
    END IF;

    -- -------------------------------------------------------
    -- TEST 9: monthly partition creation (timezone-safe, RLS inherited)
    -- -------------------------------------------------------
    PERFORM ensure_monthly_partitions('erp.audit_log'::regclass, 14);
    v_part_name := 'erp.audit_log_' || to_char(
        (date_trunc('month', now() AT TIME ZONE 'Asia/Jakarta') + make_interval(months => 14))::date,
        'YYYY_MM');
    IF to_regclass(v_part_name) IS NULL THEN
        RAISE EXCEPTION 'TEST 9 FAILED: partition % was not created', v_part_name;
    END IF;
    IF NOT EXISTS (
        SELECT 1 FROM pg_tables
         WHERE schemaname = 'erp' AND tablename::text = substr(v_part_name, 5)
           AND rowsecurity
    ) THEN
        RAISE EXCEPTION 'TEST 9 FAILED: new partition % does not have RLS enabled', v_part_name;
    END IF;

    -- -------------------------------------------------------
    -- TEST 10: sync columns exist
    -- -------------------------------------------------------
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
         WHERE table_schema = 'erp' AND table_name = 'harvest'
           AND column_name = 'public_id'
    ) OR NOT EXISTS (
        SELECT 1 FROM information_schema.columns
         WHERE table_schema = 'erp' AND table_name = 'harvest'
           AND column_name = 'version'
    ) OR NOT EXISTS (
        SELECT 1 FROM information_schema.columns
         WHERE table_schema = 'erp' AND table_name = 'harvest'
           AND column_name = 'updated_at'
    ) THEN
        RAISE EXCEPTION 'TEST 10 FAILED: harvest sync columns missing';
    END IF;

    -- -------------------------------------------------------
    -- TEST 11: POS void reverses sold stock
    -- -------------------------------------------------------
    PERFORM cancel_sales_order(v_so);

    INSERT INTO pos_sale (tenant_id, buyer_id, status, sale_date, reference)
    VALUES (v_t1, v_buyer, 'draft', CURRENT_DATE, 'POS2-' || v_suffix)
    RETURNING id INTO v_pos2;

    INSERT INTO pos_sale_line (tenant_id, pos_sale_id, harvest_id, quantity_kg,
                               price_per_kg, discount_amount)
    VALUES (v_t1, v_pos2, v_sale_h, 10, 25000, 0);

    PERFORM post_pos_sale(v_pos2);
    SELECT sold_quantity INTO v_sold FROM harvest WHERE id = v_sale_h;
    IF v_sold IS DISTINCT FROM 50 THEN
        RAISE EXCEPTION 'TEST 11 FAILED: expected sold=50 after POS post, got %', v_sold;
    END IF;

    PERFORM void_pos_sale(v_pos2);
    SELECT sold_quantity INTO v_sold FROM harvest WHERE id = v_sale_h;
    SELECT status INTO v_status FROM pos_sale WHERE id = v_pos2;
    IF v_sold IS DISTINCT FROM 40 OR v_status IS DISTINCT FROM 'void' THEN
        RAISE EXCEPTION 'TEST 11 FAILED: sold=% status=% after POS void', v_sold, v_status;
    END IF;

    RAISE NOTICE 'ALL DOMAIN TESTS PASSED (tenant1=%, tenant2=%, tenant3=%)',
        v_t1, v_t2, v_t3;
END
$test$;

SELECT 'ALL TESTS COMPLETE' AS status;

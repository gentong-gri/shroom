-- ============================================================================
-- 10. Tabel domain (schema erp)
-- Dihasilkan dari skema kanonik. Jangan diedit manual tanpa memperbarui tes.
-- ============================================================================
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SET check_function_bodies = false;
SET client_min_messages = warning;
SET row_security = off;
SELECT pg_catalog.set_config('search_path', '', false);

--
-- app_user
--
CREATE TABLE erp.app_user (
    id bigint CONSTRAINT nn_app_user__id NOT NULL,
    password character varying(128) DEFAULT ''::character varying CONSTRAINT nn_app_user__password NOT NULL,
    last_login timestamp with time zone,
    is_superuser boolean DEFAULT false CONSTRAINT nn_app_user__is_superuser NOT NULL,
    username character varying(150) CONSTRAINT nn_app_user__username NOT NULL,
    first_name character varying(150) DEFAULT ''::character varying CONSTRAINT nn_app_user__first_name NOT NULL,
    last_name character varying(150) DEFAULT ''::character varying CONSTRAINT nn_app_user__last_name NOT NULL,
    email character varying(254) CONSTRAINT nn_app_user__email NOT NULL,
    is_staff boolean DEFAULT false CONSTRAINT nn_app_user__is_staff NOT NULL,
    is_active boolean DEFAULT true CONSTRAINT nn_app_user__is_active NOT NULL,
    date_joined timestamp with time zone DEFAULT now() CONSTRAINT nn_app_user__date_joined NOT NULL,
    deleted_at timestamp with time zone,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_app_user__updated_at NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_app_user__public_id NOT NULL,
    version integer DEFAULT 1 CONSTRAINT nn_app_user__version NOT NULL,
    CONSTRAINT ck_app_user__email CHECK (((email)::text ~* '^[^@\s]+@[^@\s]+\.[^@\s]+$'::text))
);

--
-- attendance
--
CREATE TABLE erp.attendance (
    id bigint CONSTRAINT nn_attendance__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_attendance__tenant_id NOT NULL,
    employee_id bigint CONSTRAINT nn_attendance__employee_id NOT NULL,
    date date CONSTRAINT nn_attendance__date NOT NULL,
    status character varying(15) CONSTRAINT nn_attendance__status NOT NULL,
    check_in time without time zone,
    check_out time without time zone,
    notes character varying(240),
    source character varying(20) DEFAULT 'manual'::character varying CONSTRAINT nn_attendance__source NOT NULL,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_attendance__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_attendance__updated_at NOT NULL,
    CONSTRAINT ck_attendance__check_out_check_in CHECK (((check_out IS NULL) OR (check_in IS NULL) OR (check_out > check_in))),
    CONSTRAINT ck_attendance__source CHECK (((source)::text = ANY ((ARRAY['manual'::character varying, 'fingerprint'::character varying, 'import'::character varying, 'api'::character varying])::text[]))),
    CONSTRAINT ck_attendance__status CHECK (((status)::text = ANY ((ARRAY['present'::character varying, 'absent'::character varying, 'late'::character varying, 'half_day'::character varying, 'leave'::character varying, 'holiday'::character varying, 'sick'::character varying])::text[])))
);

ALTER TABLE ONLY erp.attendance FORCE ROW LEVEL SECURITY;

--
-- audit_log
--
CREATE TABLE erp.audit_log (
    id bigint CONSTRAINT nn_audit_log__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_audit_log__tenant_id NOT NULL,
    user_id bigint,
    action character varying(20) CONSTRAINT nn_audit_log__action NOT NULL,
    entity_type character varying(60) CONSTRAINT nn_audit_log__entity_type NOT NULL,
    entity_id bigint,
    entity_repr character varying(200) CONSTRAINT nn_audit_log__entity_repr NOT NULL,
    changes jsonb,
    ip_address inet,
    user_agent text,
    request_id uuid,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_audit_log__created_at NOT NULL,
    CONSTRAINT ck_audit_log__action CHECK (((action)::text = ANY ((ARRAY['create'::character varying, 'update'::character varying, 'delete'::character varying, 'restore'::character varying, 'login'::character varying, 'logout'::character varying, 'export'::character varying, 'import'::character varying, 'view'::character varying])::text[])))
)
PARTITION BY RANGE (created_at);

ALTER TABLE ONLY erp.audit_log FORCE ROW LEVEL SECURITY;

--
-- audit_log_2026_11
--
CREATE TABLE erp.audit_log_2026_11 (
    id bigint CONSTRAINT nn_audit_log__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_audit_log__tenant_id NOT NULL,
    user_id bigint,
    action character varying(20) CONSTRAINT nn_audit_log__action NOT NULL,
    entity_type character varying(60) CONSTRAINT nn_audit_log__entity_type NOT NULL,
    entity_id bigint,
    entity_repr character varying(200) CONSTRAINT nn_audit_log__entity_repr NOT NULL,
    changes jsonb,
    ip_address inet,
    user_agent text,
    request_id uuid,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_audit_log__created_at NOT NULL,
    CONSTRAINT ck_audit_log__action CHECK (((action)::text = ANY ((ARRAY['create'::character varying, 'update'::character varying, 'delete'::character varying, 'restore'::character varying, 'login'::character varying, 'logout'::character varying, 'export'::character varying, 'import'::character varying, 'view'::character varying])::text[])))
);

ALTER TABLE ONLY erp.audit_log_2026_11 FORCE ROW LEVEL SECURITY;

--
-- audit_log_2026_12
--
CREATE TABLE erp.audit_log_2026_12 (
    id bigint CONSTRAINT nn_audit_log__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_audit_log__tenant_id NOT NULL,
    user_id bigint,
    action character varying(20) CONSTRAINT nn_audit_log__action NOT NULL,
    entity_type character varying(60) CONSTRAINT nn_audit_log__entity_type NOT NULL,
    entity_id bigint,
    entity_repr character varying(200) CONSTRAINT nn_audit_log__entity_repr NOT NULL,
    changes jsonb,
    ip_address inet,
    user_agent text,
    request_id uuid,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_audit_log__created_at NOT NULL,
    CONSTRAINT ck_audit_log__action CHECK (((action)::text = ANY ((ARRAY['create'::character varying, 'update'::character varying, 'delete'::character varying, 'restore'::character varying, 'login'::character varying, 'logout'::character varying, 'export'::character varying, 'import'::character varying, 'view'::character varying])::text[])))
);

ALTER TABLE ONLY erp.audit_log_2026_12 FORCE ROW LEVEL SECURITY;

--
-- audit_log_2027_01
--
CREATE TABLE erp.audit_log_2027_01 (
    id bigint CONSTRAINT nn_audit_log__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_audit_log__tenant_id NOT NULL,
    user_id bigint,
    action character varying(20) CONSTRAINT nn_audit_log__action NOT NULL,
    entity_type character varying(60) CONSTRAINT nn_audit_log__entity_type NOT NULL,
    entity_id bigint,
    entity_repr character varying(200) CONSTRAINT nn_audit_log__entity_repr NOT NULL,
    changes jsonb,
    ip_address inet,
    user_agent text,
    request_id uuid,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_audit_log__created_at NOT NULL,
    CONSTRAINT ck_audit_log__action CHECK (((action)::text = ANY ((ARRAY['create'::character varying, 'update'::character varying, 'delete'::character varying, 'restore'::character varying, 'login'::character varying, 'logout'::character varying, 'export'::character varying, 'import'::character varying, 'view'::character varying])::text[])))
);

ALTER TABLE ONLY erp.audit_log_2027_01 FORCE ROW LEVEL SECURITY;

--
-- audit_log_2027_02
--
CREATE TABLE erp.audit_log_2027_02 (
    id bigint CONSTRAINT nn_audit_log__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_audit_log__tenant_id NOT NULL,
    user_id bigint,
    action character varying(20) CONSTRAINT nn_audit_log__action NOT NULL,
    entity_type character varying(60) CONSTRAINT nn_audit_log__entity_type NOT NULL,
    entity_id bigint,
    entity_repr character varying(200) CONSTRAINT nn_audit_log__entity_repr NOT NULL,
    changes jsonb,
    ip_address inet,
    user_agent text,
    request_id uuid,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_audit_log__created_at NOT NULL,
    CONSTRAINT ck_audit_log__action CHECK (((action)::text = ANY ((ARRAY['create'::character varying, 'update'::character varying, 'delete'::character varying, 'restore'::character varying, 'login'::character varying, 'logout'::character varying, 'export'::character varying, 'import'::character varying, 'view'::character varying])::text[])))
);

ALTER TABLE ONLY erp.audit_log_2027_02 FORCE ROW LEVEL SECURITY;

--
-- audit_log_2027_03
--
CREATE TABLE erp.audit_log_2027_03 (
    id bigint CONSTRAINT nn_audit_log__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_audit_log__tenant_id NOT NULL,
    user_id bigint,
    action character varying(20) CONSTRAINT nn_audit_log__action NOT NULL,
    entity_type character varying(60) CONSTRAINT nn_audit_log__entity_type NOT NULL,
    entity_id bigint,
    entity_repr character varying(200) CONSTRAINT nn_audit_log__entity_repr NOT NULL,
    changes jsonb,
    ip_address inet,
    user_agent text,
    request_id uuid,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_audit_log__created_at NOT NULL,
    CONSTRAINT ck_audit_log__action CHECK (((action)::text = ANY ((ARRAY['create'::character varying, 'update'::character varying, 'delete'::character varying, 'restore'::character varying, 'login'::character varying, 'logout'::character varying, 'export'::character varying, 'import'::character varying, 'view'::character varying])::text[])))
);

ALTER TABLE ONLY erp.audit_log_2027_03 FORCE ROW LEVEL SECURITY;

--
-- audit_log_2027_04
--
CREATE TABLE erp.audit_log_2027_04 (
    id bigint CONSTRAINT nn_audit_log__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_audit_log__tenant_id NOT NULL,
    user_id bigint,
    action character varying(20) CONSTRAINT nn_audit_log__action NOT NULL,
    entity_type character varying(60) CONSTRAINT nn_audit_log__entity_type NOT NULL,
    entity_id bigint,
    entity_repr character varying(200) CONSTRAINT nn_audit_log__entity_repr NOT NULL,
    changes jsonb,
    ip_address inet,
    user_agent text,
    request_id uuid,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_audit_log__created_at NOT NULL,
    CONSTRAINT ck_audit_log__action CHECK (((action)::text = ANY ((ARRAY['create'::character varying, 'update'::character varying, 'delete'::character varying, 'restore'::character varying, 'login'::character varying, 'logout'::character varying, 'export'::character varying, 'import'::character varying, 'view'::character varying])::text[])))
);

ALTER TABLE ONLY erp.audit_log_2027_04 FORCE ROW LEVEL SECURITY;

--
-- audit_log_2027_05
--
CREATE TABLE erp.audit_log_2027_05 (
    id bigint CONSTRAINT nn_audit_log__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_audit_log__tenant_id NOT NULL,
    user_id bigint,
    action character varying(20) CONSTRAINT nn_audit_log__action NOT NULL,
    entity_type character varying(60) CONSTRAINT nn_audit_log__entity_type NOT NULL,
    entity_id bigint,
    entity_repr character varying(200) CONSTRAINT nn_audit_log__entity_repr NOT NULL,
    changes jsonb,
    ip_address inet,
    user_agent text,
    request_id uuid,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_audit_log__created_at NOT NULL,
    CONSTRAINT ck_audit_log__action CHECK (((action)::text = ANY ((ARRAY['create'::character varying, 'update'::character varying, 'delete'::character varying, 'restore'::character varying, 'login'::character varying, 'logout'::character varying, 'export'::character varying, 'import'::character varying, 'view'::character varying])::text[])))
);

ALTER TABLE ONLY erp.audit_log_2027_05 FORCE ROW LEVEL SECURITY;

--
-- audit_log_2027_06
--
CREATE TABLE erp.audit_log_2027_06 (
    id bigint CONSTRAINT nn_audit_log__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_audit_log__tenant_id NOT NULL,
    user_id bigint,
    action character varying(20) CONSTRAINT nn_audit_log__action NOT NULL,
    entity_type character varying(60) CONSTRAINT nn_audit_log__entity_type NOT NULL,
    entity_id bigint,
    entity_repr character varying(200) CONSTRAINT nn_audit_log__entity_repr NOT NULL,
    changes jsonb,
    ip_address inet,
    user_agent text,
    request_id uuid,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_audit_log__created_at NOT NULL,
    CONSTRAINT ck_audit_log__action CHECK (((action)::text = ANY ((ARRAY['create'::character varying, 'update'::character varying, 'delete'::character varying, 'restore'::character varying, 'login'::character varying, 'logout'::character varying, 'export'::character varying, 'import'::character varying, 'view'::character varying])::text[])))
);

ALTER TABLE ONLY erp.audit_log_2027_06 FORCE ROW LEVEL SECURITY;

--
-- audit_log_2027_07
--
CREATE TABLE erp.audit_log_2027_07 (
    id bigint CONSTRAINT nn_audit_log__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_audit_log__tenant_id NOT NULL,
    user_id bigint,
    action character varying(20) CONSTRAINT nn_audit_log__action NOT NULL,
    entity_type character varying(60) CONSTRAINT nn_audit_log__entity_type NOT NULL,
    entity_id bigint,
    entity_repr character varying(200) CONSTRAINT nn_audit_log__entity_repr NOT NULL,
    changes jsonb,
    ip_address inet,
    user_agent text,
    request_id uuid,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_audit_log__created_at NOT NULL,
    CONSTRAINT ck_audit_log__action CHECK (((action)::text = ANY ((ARRAY['create'::character varying, 'update'::character varying, 'delete'::character varying, 'restore'::character varying, 'login'::character varying, 'logout'::character varying, 'export'::character varying, 'import'::character varying, 'view'::character varying])::text[])))
);

ALTER TABLE ONLY erp.audit_log_2027_07 FORCE ROW LEVEL SECURITY;

--
-- audit_log_2027_08
--
CREATE TABLE erp.audit_log_2027_08 (
    id bigint CONSTRAINT nn_audit_log__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_audit_log__tenant_id NOT NULL,
    user_id bigint,
    action character varying(20) CONSTRAINT nn_audit_log__action NOT NULL,
    entity_type character varying(60) CONSTRAINT nn_audit_log__entity_type NOT NULL,
    entity_id bigint,
    entity_repr character varying(200) CONSTRAINT nn_audit_log__entity_repr NOT NULL,
    changes jsonb,
    ip_address inet,
    user_agent text,
    request_id uuid,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_audit_log__created_at NOT NULL,
    CONSTRAINT ck_audit_log__action CHECK (((action)::text = ANY ((ARRAY['create'::character varying, 'update'::character varying, 'delete'::character varying, 'restore'::character varying, 'login'::character varying, 'logout'::character varying, 'export'::character varying, 'import'::character varying, 'view'::character varying])::text[])))
);

ALTER TABLE ONLY erp.audit_log_2027_08 FORCE ROW LEVEL SECURITY;

--
-- audit_log_2027_09
--
CREATE TABLE erp.audit_log_2027_09 (
    id bigint CONSTRAINT nn_audit_log__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_audit_log__tenant_id NOT NULL,
    user_id bigint,
    action character varying(20) CONSTRAINT nn_audit_log__action NOT NULL,
    entity_type character varying(60) CONSTRAINT nn_audit_log__entity_type NOT NULL,
    entity_id bigint,
    entity_repr character varying(200) CONSTRAINT nn_audit_log__entity_repr NOT NULL,
    changes jsonb,
    ip_address inet,
    user_agent text,
    request_id uuid,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_audit_log__created_at NOT NULL,
    CONSTRAINT ck_audit_log__action CHECK (((action)::text = ANY ((ARRAY['create'::character varying, 'update'::character varying, 'delete'::character varying, 'restore'::character varying, 'login'::character varying, 'logout'::character varying, 'export'::character varying, 'import'::character varying, 'view'::character varying])::text[])))
);

ALTER TABLE ONLY erp.audit_log_2027_09 FORCE ROW LEVEL SECURITY;

--
-- audit_log_2027_10
--
CREATE TABLE erp.audit_log_2027_10 (
    id bigint CONSTRAINT nn_audit_log__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_audit_log__tenant_id NOT NULL,
    user_id bigint,
    action character varying(20) CONSTRAINT nn_audit_log__action NOT NULL,
    entity_type character varying(60) CONSTRAINT nn_audit_log__entity_type NOT NULL,
    entity_id bigint,
    entity_repr character varying(200) CONSTRAINT nn_audit_log__entity_repr NOT NULL,
    changes jsonb,
    ip_address inet,
    user_agent text,
    request_id uuid,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_audit_log__created_at NOT NULL,
    CONSTRAINT ck_audit_log__action CHECK (((action)::text = ANY ((ARRAY['create'::character varying, 'update'::character varying, 'delete'::character varying, 'restore'::character varying, 'login'::character varying, 'logout'::character varying, 'export'::character varying, 'import'::character varying, 'view'::character varying])::text[])))
);

ALTER TABLE ONLY erp.audit_log_2027_10 FORCE ROW LEVEL SECURITY;

--
-- audit_log_2027_11
--
CREATE TABLE erp.audit_log_2027_11 (
    id bigint CONSTRAINT nn_audit_log__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_audit_log__tenant_id NOT NULL,
    user_id bigint,
    action character varying(20) CONSTRAINT nn_audit_log__action NOT NULL,
    entity_type character varying(60) CONSTRAINT nn_audit_log__entity_type NOT NULL,
    entity_id bigint,
    entity_repr character varying(200) CONSTRAINT nn_audit_log__entity_repr NOT NULL,
    changes jsonb,
    ip_address inet,
    user_agent text,
    request_id uuid,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_audit_log__created_at NOT NULL,
    CONSTRAINT ck_audit_log__action CHECK (((action)::text = ANY ((ARRAY['create'::character varying, 'update'::character varying, 'delete'::character varying, 'restore'::character varying, 'login'::character varying, 'logout'::character varying, 'export'::character varying, 'import'::character varying, 'view'::character varying])::text[])))
);

ALTER TABLE ONLY erp.audit_log_2027_11 FORCE ROW LEVEL SECURITY;

--
-- baglog_log
--
CREATE TABLE erp.baglog_log (
    id bigint CONSTRAINT nn_baglog_log__id NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_baglog_log__public_id NOT NULL,
    tenant_id bigint CONSTRAINT nn_baglog_log__tenant_id NOT NULL,
    code character varying(30) CONSTRAINT nn_baglog_log__code NOT NULL,
    logging_date date CONSTRAINT nn_baglog_log__logging_date NOT NULL,
    mixing_lot_id bigint CONSTRAINT nn_baglog_log__mixing_lot_id NOT NULL,
    plastic_preset_id bigint,
    qty_baglog integer CONSTRAINT nn_baglog_log__qty_baglog NOT NULL,
    reject_quantity integer DEFAULT 0 CONSTRAINT nn_baglog_log__reject_quantity NOT NULL,
    output_quantity integer GENERATED ALWAYS AS ((qty_baglog - reject_quantity)) STORED,
    material_quantity numeric(15,4) DEFAULT 0 CONSTRAINT nn_baglog_log__material_quantity NOT NULL,
    material_unit_price numeric(19,4) DEFAULT 0 CONSTRAINT nn_baglog_log__material_unit_price NOT NULL,
    material_cost numeric(19,4) DEFAULT 0 CONSTRAINT nn_baglog_log__material_cost NOT NULL,
    base_material_cost numeric(19,4) DEFAULT 0 CONSTRAINT nn_baglog_log__base_material_cost NOT NULL,
    material_overhead numeric(19,4) DEFAULT 0 CONSTRAINT nn_baglog_log__material_overhead NOT NULL,
    machine_overhead numeric(19,4) DEFAULT 0 CONSTRAINT nn_baglog_log__machine_overhead NOT NULL,
    mixing_total_cost numeric(19,4) DEFAULT 0 CONSTRAINT nn_baglog_log__mixing_total_cost NOT NULL,
    total_cost numeric(19,4) DEFAULT 0 CONSTRAINT nn_baglog_log__total_cost NOT NULL,
    unit_cost numeric(19,4) GENERATED ALWAYS AS (
CASE
    WHEN ((qty_baglog - reject_quantity) > 0) THEN (total_cost / ((qty_baglog - reject_quantity))::numeric)
    ELSE (0)::numeric
END) STORED,
    currency character(3) DEFAULT 'IDR'::bpchar CONSTRAINT nn_baglog_log__currency NOT NULL,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_baglog_log__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_baglog_log__updated_at NOT NULL,
    version integer DEFAULT 1 CONSTRAINT nn_baglog_log__version NOT NULL,
    CONSTRAINT ck_baglog_log__base_material_cost CHECK ((base_material_cost >= (0)::numeric)),
    CONSTRAINT ck_baglog_log__machine_overhead CHECK ((machine_overhead >= (0)::numeric)),
    CONSTRAINT ck_baglog_log__material_cost CHECK ((material_cost >= (0)::numeric)),
    CONSTRAINT ck_baglog_log__material_overhead CHECK ((material_overhead >= (0)::numeric)),
    CONSTRAINT ck_baglog_log__material_qty CHECK ((material_quantity >= (0)::numeric)),
    CONSTRAINT ck_baglog_log__material_unit_price CHECK ((material_unit_price >= (0)::numeric)),
    CONSTRAINT ck_baglog_log__mixing_total_cost CHECK ((mixing_total_cost >= (0)::numeric)),
    CONSTRAINT ck_baglog_log__qty_baglog CHECK ((qty_baglog > 0)),
    CONSTRAINT ck_baglog_log__reject_quantity_qty_baglog CHECK (((reject_quantity >= 0) AND (reject_quantity < qty_baglog))),
    CONSTRAINT ck_baglog_log__total_cost CHECK ((total_cost >= (0)::numeric))
);

ALTER TABLE ONLY erp.baglog_log FORCE ROW LEVEL SECURITY;

--
-- buyer
--
CREATE TABLE erp.buyer (
    id bigint CONSTRAINT nn_buyer__id NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_buyer__public_id NOT NULL,
    tenant_id bigint CONSTRAINT nn_buyer__tenant_id NOT NULL,
    name character varying(120) CONSTRAINT nn_buyer__name NOT NULL,
    contact character varying(160),
    phone character varying(30),
    email character varying(254),
    address text,
    is_active boolean DEFAULT true CONSTRAINT nn_buyer__is_active NOT NULL,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_buyer__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_buyer__updated_at NOT NULL,
    deleted_at timestamp with time zone,
    version integer DEFAULT 1 CONSTRAINT nn_buyer__version NOT NULL
);

ALTER TABLE ONLY erp.buyer FORCE ROW LEVEL SECURITY;

--
-- cost_adjustment
--
CREATE TABLE erp.cost_adjustment (
    id bigint CONSTRAINT nn_cost_adjustment__id NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_cost_adjustment__public_id NOT NULL,
    tenant_id bigint CONSTRAINT nn_cost_adjustment__tenant_id NOT NULL,
    amount numeric(19,4) CONSTRAINT nn_cost_adjustment__amount NOT NULL,
    capitalized_amount numeric(19,4) DEFAULT 0 CONSTRAINT nn_cost_adjustment__capitalized_amount NOT NULL,
    expensed_amount numeric(19,4) DEFAULT 0 CONSTRAINT nn_cost_adjustment__expensed_amount NOT NULL,
    stock_quantity integer DEFAULT 0 CONSTRAINT nn_cost_adjustment__stock_quantity NOT NULL,
    processed_quantity integer DEFAULT 0 CONSTRAINT nn_cost_adjustment__processed_quantity NOT NULL,
    currency character(3) DEFAULT 'IDR'::bpchar CONSTRAINT nn_cost_adjustment__currency NOT NULL,
    reason character varying(240) CONSTRAINT nn_cost_adjustment__reason NOT NULL,
    reference character varying(120) CONSTRAINT nn_cost_adjustment__reference NOT NULL,
    occurred_on date CONSTRAINT nn_cost_adjustment__occurred_on NOT NULL,
    recognized_on date CONSTRAINT nn_cost_adjustment__recognized_on NOT NULL,
    target_type character varying(20) CONSTRAINT nn_cost_adjustment__target_type NOT NULL,
    target_id bigint CONSTRAINT nn_cost_adjustment__target_id NOT NULL,
    recorded_at timestamp with time zone DEFAULT now() CONSTRAINT nn_cost_adjustment__recorded_at NOT NULL,
    recorded_by_id bigint,
    CONSTRAINT ck_cost_adjustment__amount CHECK ((amount <> (0)::numeric)),
    CONSTRAINT ck_cost_adjustment__capitalized_amount_expensed_amount_amount CHECK (((capitalized_amount + expensed_amount) = amount)),
    CONSTRAINT ck_cost_adjustment__check1 CHECK ((((amount > (0)::numeric) AND (capitalized_amount >= (0)::numeric) AND (expensed_amount >= (0)::numeric)) OR ((amount < (0)::numeric) AND (capitalized_amount <= (0)::numeric) AND (expensed_amount <= (0)::numeric)))),
    CONSTRAINT ck_cost_adjustment__processed_quantity CHECK ((processed_quantity >= 0)),
    CONSTRAINT ck_cost_adjustment__stock_quantity CHECK ((stock_quantity >= 0)),
    CONSTRAINT ck_cost_adjustment__target_type CHECK (((target_type)::text = ANY ((ARRAY['lot'::character varying, 'baglog_logging'::character varying, 'harvest'::character varying, 'sterilization_input'::character varying, 'overhead_month'::character varying])::text[])))
);

ALTER TABLE ONLY erp.cost_adjustment FORCE ROW LEVEL SECURITY;

--
-- customer_access
--
CREATE TABLE erp.customer_access (
    id bigint CONSTRAINT nn_customer_access__id NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_customer_access__public_id NOT NULL,
    tenant_id bigint CONSTRAINT nn_customer_access__tenant_id NOT NULL,
    buyer_id bigint CONSTRAINT nn_customer_access__buyer_id NOT NULL,
    user_id bigint,
    status character varying(12) DEFAULT 'invited'::character varying CONSTRAINT nn_customer_access__status NOT NULL,
    invitation_token_hash character(64),
    invitation_expires_at timestamp with time zone,
    invitation_accepted_at timestamp with time zone,
    granted_at timestamp with time zone DEFAULT now() CONSTRAINT nn_customer_access__granted_at NOT NULL,
    granted_by_id bigint,
    revoked_at timestamp with time zone,
    CONSTRAINT ck_customer_access__status CHECK (((status)::text = ANY ((ARRAY['invited'::character varying, 'active'::character varying, 'suspended'::character varying, 'revoked'::character varying])::text[])))
);

ALTER TABLE ONLY erp.customer_access FORCE ROW LEVEL SECURITY;

--
-- customer_price
--
CREATE TABLE erp.customer_price (
    id bigint CONSTRAINT nn_customer_price__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_customer_price__tenant_id NOT NULL,
    buyer_id bigint CONSTRAINT nn_customer_price__buyer_id NOT NULL,
    variety_id bigint,
    price_per_kg numeric(19,4) CONSTRAINT nn_customer_price__price_per_kg NOT NULL,
    currency character(3) DEFAULT 'IDR'::bpchar CONSTRAINT nn_customer_price__currency NOT NULL,
    effective_from date CONSTRAINT nn_customer_price__effective_from NOT NULL,
    effective_to date,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_customer_price__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_customer_price__updated_at NOT NULL,
    grade_id bigint CONSTRAINT nn_customer_price__grade_id NOT NULL,
    CONSTRAINT ck_customer_price__effective_to_effective_from CHECK (((effective_to IS NULL) OR (effective_to > effective_from))),
    CONSTRAINT ck_customer_price__price_per_kg CHECK ((price_per_kg >= (0)::numeric))
);

ALTER TABLE ONLY erp.customer_price FORCE ROW LEVEL SECURITY;

--
-- device
--
CREATE TABLE erp.device (
    id bigint CONSTRAINT nn_device__id NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_device__public_id NOT NULL,
    tenant_id bigint CONSTRAINT nn_device__tenant_id NOT NULL,
    location_id bigint,
    name character varying(100) CONSTRAINT nn_device__name NOT NULL,
    device_type character varying(20) CONSTRAINT nn_device__device_type NOT NULL,
    serial_number character varying(50) CONSTRAINT nn_device__serial_number NOT NULL,
    mac_address macaddr,
    ip_address inet,
    status character varying(15) DEFAULT 'offline'::character varying CONSTRAINT nn_device__status NOT NULL,
    last_seen_at timestamp with time zone,
    firmware_version character varying(30),
    notes text,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_device__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_device__updated_at NOT NULL,
    deleted_at timestamp with time zone,
    CONSTRAINT ck_device__device_type CHECK (((device_type)::text = ANY ((ARRAY['sensor_hub'::character varying, 'actuator'::character varying, 'gateway'::character varying, 'controller'::character varying, 'other'::character varying])::text[]))),
    CONSTRAINT ck_device__status CHECK (((status)::text = ANY ((ARRAY['online'::character varying, 'offline'::character varying, 'maintenance'::character varying, 'error'::character varying])::text[])))
);

ALTER TABLE ONLY erp.device FORCE ROW LEVEL SECURITY;

--
-- doc_sequence
--
CREATE TABLE erp.doc_sequence (
    tenant_id bigint CONSTRAINT nn_doc_sequence__tenant_id NOT NULL,
    doc_type character varying(20) CONSTRAINT nn_doc_sequence__doc_type NOT NULL,
    prefix character varying(10) CONSTRAINT nn_doc_sequence__prefix NOT NULL,
    next_seq bigint DEFAULT 1 CONSTRAINT nn_doc_sequence__next_seq NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_doc_sequence__updated_at NOT NULL,
    CONSTRAINT ck_doc_sequence__next_seq CHECK ((next_seq > 0))
);

ALTER TABLE ONLY erp.doc_sequence FORCE ROW LEVEL SECURITY;

--
-- employee
--
CREATE TABLE erp.employee (
    id bigint CONSTRAINT nn_employee__id NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_employee__public_id NOT NULL,
    tenant_id bigint CONSTRAINT nn_employee__tenant_id NOT NULL,
    nik character varying(20) CONSTRAINT nn_employee__nik NOT NULL,
    device_uid character varying(20),
    name character varying(100) CONSTRAINT nn_employee__name NOT NULL,
    gender character varying(10),
    birth_date date,
    join_date date CONSTRAINT nn_employee__join_date NOT NULL,
    resign_date date,
    phone character varying(30),
    email character varying(254),
    address text,
    department character varying(50),
    "position" character varying(50),
    base_salary numeric(19,4) DEFAULT 0 CONSTRAINT nn_employee__base_salary NOT NULL,
    currency character(3) DEFAULT 'IDR'::bpchar CONSTRAINT nn_employee__currency NOT NULL,
    status character varying(12) DEFAULT 'active'::character varying CONSTRAINT nn_employee__status NOT NULL,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_employee__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_employee__updated_at NOT NULL,
    deleted_at timestamp with time zone,
    CONSTRAINT ck_employee__base_salary CHECK ((base_salary >= (0)::numeric)),
    CONSTRAINT ck_employee__gender CHECK (((gender)::text = ANY ((ARRAY['male'::character varying, 'female'::character varying, 'other'::character varying])::text[]))),
    CONSTRAINT ck_employee__resign_date_join_date CHECK (((resign_date IS NULL) OR (resign_date >= join_date))),
    CONSTRAINT ck_employee__status CHECK (((status)::text = ANY ((ARRAY['active'::character varying, 'inactive'::character varying, 'resigned'::character varying, 'terminated'::character varying])::text[])))
);

ALTER TABLE ONLY erp.employee FORCE ROW LEVEL SECURITY;

--
-- fingerprint_device
--
CREATE TABLE erp.fingerprint_device (
    id bigint CONSTRAINT nn_fingerprint_device__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_fingerprint_device__tenant_id NOT NULL,
    name character varying(100) CONSTRAINT nn_fingerprint_device__name NOT NULL,
    ip_address inet CONSTRAINT nn_fingerprint_device__ip_address NOT NULL,
    port integer CONSTRAINT nn_fingerprint_device__port NOT NULL,
    serial_number character varying(50) CONSTRAINT nn_fingerprint_device__serial_number NOT NULL,
    location_id bigint,
    status character varying(15) DEFAULT 'offline'::character varying CONSTRAINT nn_fingerprint_device__status NOT NULL,
    last_sync timestamp with time zone,
    notes text,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_fingerprint_device__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_fingerprint_device__updated_at NOT NULL,
    CONSTRAINT ck_fingerprint_device__port CHECK (((port > 0) AND (port <= 65535))),
    CONSTRAINT ck_fingerprint_device__status CHECK (((status)::text = ANY ((ARRAY['online'::character varying, 'offline'::character varying, 'maintenance'::character varying, 'error'::character varying])::text[])))
);

ALTER TABLE ONLY erp.fingerprint_device FORCE ROW LEVEL SECURITY;

--
-- fingerprint_log
--
CREATE TABLE erp.fingerprint_log (
    id bigint CONSTRAINT nn_fingerprint_log__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_fingerprint_log__tenant_id NOT NULL,
    device_id bigint CONSTRAINT nn_fingerprint_log__device_id NOT NULL,
    uid character varying(20) CONSTRAINT nn_fingerprint_log__uid NOT NULL,
    event_time timestamp with time zone CONSTRAINT nn_fingerprint_log__event_time NOT NULL,
    verify_type character varying(10) CONSTRAINT nn_fingerprint_log__verify_type NOT NULL,
    status character varying(12) CONSTRAINT nn_fingerprint_log__status NOT NULL,
    processed boolean DEFAULT false CONSTRAINT nn_fingerprint_log__processed NOT NULL,
    attendance_id bigint,
    notes character varying(240),
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_fingerprint_log__created_at NOT NULL,
    CONSTRAINT ck_fingerprint_log__status CHECK (((status)::text = ANY ((ARRAY['check_in'::character varying, 'check_out'::character varying, 'break_out'::character varying, 'break_in'::character varying, 'ot_in'::character varying, 'ot_out'::character varying, 'unknown'::character varying])::text[]))),
    CONSTRAINT ck_fingerprint_log__verify_type CHECK (((verify_type)::text = ANY ((ARRAY['fingerprint'::character varying, 'password'::character varying, 'card'::character varying, 'face'::character varying, 'other'::character varying])::text[])))
);

ALTER TABLE ONLY erp.fingerprint_log FORCE ROW LEVEL SECURITY;

--
-- general_overhead_line
--
CREATE TABLE erp.general_overhead_line (
    id bigint CONSTRAINT nn_general_overhead_line__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_general_overhead_line__tenant_id NOT NULL,
    month_id bigint CONSTRAINT nn_general_overhead_line__month_id NOT NULL,
    category character varying(60) CONSTRAINT nn_general_overhead_line__category NOT NULL,
    description character varying(160) CONSTRAINT nn_general_overhead_line__description NOT NULL,
    amount numeric(19,4) CONSTRAINT nn_general_overhead_line__amount NOT NULL,
    source_type character varying(20) DEFAULT 'manual'::character varying CONSTRAINT nn_general_overhead_line__source_type NOT NULL,
    source_id bigint,
    CONSTRAINT ck_general_overhead_line__amount CHECK ((amount >= (0)::numeric)),
    CONSTRAINT ck_general_overhead_line__source_type CHECK (((source_type)::text = ANY ((ARRAY['manual'::character varying, 'depreciation'::character varying, 'energy_reconciliation'::character varying])::text[])))
);

ALTER TABLE ONLY erp.general_overhead_line FORCE ROW LEVEL SECURITY;

--
-- general_overhead_month
--
CREATE TABLE erp.general_overhead_month (
    id bigint CONSTRAINT nn_general_overhead_month__id NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_general_overhead_month__public_id NOT NULL,
    tenant_id bigint CONSTRAINT nn_general_overhead_month__tenant_id NOT NULL,
    scope character varying(12) DEFAULT 'production'::character varying CONSTRAINT nn_general_overhead_month__scope NOT NULL,
    year smallint CONSTRAINT nn_general_overhead_month__year NOT NULL,
    month smallint CONSTRAINT nn_general_overhead_month__month NOT NULL,
    status character varying(12) DEFAULT 'provisional'::character varying CONSTRAINT nn_general_overhead_month__status NOT NULL,
    total_cost numeric(19,4) DEFAULT 0 CONSTRAINT nn_general_overhead_month__total_cost NOT NULL,
    baglogs_produced integer DEFAULT 0 CONSTRAINT nn_general_overhead_month__baglogs_produced NOT NULL,
    harvest_kg numeric(19,4) DEFAULT 0 CONSTRAINT nn_general_overhead_month__harvest_kg NOT NULL,
    rate_per_baglog numeric(19,4) GENERATED ALWAYS AS (
CASE
    WHEN (baglogs_produced > 0) THEN round((total_cost / (baglogs_produced)::numeric), 4)
    ELSE NULL::numeric
END) STORED,
    rate_per_kg numeric(19,4) GENERATED ALWAYS AS (
CASE
    WHEN (harvest_kg > (0)::numeric) THEN round((total_cost / harvest_kg), 4)
    ELSE NULL::numeric
END) STORED,
    rate_source character varying(20) DEFAULT 'computed'::character varying CONSTRAINT nn_general_overhead_month__rate_source NOT NULL,
    currency character(3) DEFAULT 'IDR'::bpchar CONSTRAINT nn_general_overhead_month__currency NOT NULL,
    closed_at timestamp with time zone,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_general_overhead_month__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_general_overhead_month__updated_at NOT NULL,
    CONSTRAINT ck_general_overhead_month__baglogs_produced CHECK ((baglogs_produced >= 0)),
    CONSTRAINT ck_general_overhead_month__harvest_kg CHECK ((harvest_kg >= (0)::numeric)),
    CONSTRAINT ck_general_overhead_month__month CHECK (((month >= 1) AND (month <= 12))),
    CONSTRAINT ck_general_overhead_month__rate_source CHECK (((rate_source)::text = ANY ((ARRAY['computed'::character varying, 'manual'::character varying])::text[]))),
    CONSTRAINT ck_general_overhead_month__scope CHECK (((scope)::text = ANY ((ARRAY['production'::character varying, 'fruiting'::character varying, 'general'::character varying])::text[]))),
    CONSTRAINT ck_general_overhead_month__status CHECK (((status)::text = ANY ((ARRAY['provisional'::character varying, 'closed'::character varying, 'reopened'::character varying])::text[]))),
    CONSTRAINT ck_general_overhead_month__total_cost CHECK ((total_cost >= (0)::numeric)),
    CONSTRAINT ck_general_overhead_month__year CHECK (((year >= 2000) AND (year <= 2100)))
);

ALTER TABLE ONLY erp.general_overhead_month FORCE ROW LEVEL SECURITY;

--
-- grade
--
CREATE TABLE erp.grade (
    id bigint CONSTRAINT nn_grade__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_grade__tenant_id NOT NULL,
    code character varying(20) CONSTRAINT nn_grade__code NOT NULL,
    name character varying(60) CONSTRAINT nn_grade__name NOT NULL,
    sort_order smallint DEFAULT 0 CONSTRAINT nn_grade__sort_order NOT NULL,
    is_active boolean DEFAULT true CONSTRAINT nn_grade__is_active NOT NULL,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_grade__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_grade__updated_at NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_grade__public_id NOT NULL,
    version integer DEFAULT 1 CONSTRAINT nn_grade__version NOT NULL
);

ALTER TABLE ONLY erp.grade FORCE ROW LEVEL SECURITY;

--
-- harvest
--
CREATE TABLE erp.harvest (
    id bigint CONSTRAINT nn_harvest__id NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_harvest__public_id NOT NULL,
    tenant_id bigint CONSTRAINT nn_harvest__tenant_id NOT NULL,
    harvest_date date CONSTRAINT nn_harvest__harvest_date NOT NULL,
    lot_id bigint CONSTRAINT nn_harvest__lot_id NOT NULL,
    location_id bigint CONSTRAINT nn_harvest__location_id NOT NULL,
    quantity_kg numeric(15,4) CONSTRAINT nn_harvest__quantity_kg NOT NULL,
    baglog_count integer CONSTRAINT nn_harvest__baglog_count NOT NULL,
    note character varying(240),
    selling_price_per_kg numeric(19,4) DEFAULT 0 CONSTRAINT nn_harvest__selling_price_per_kg NOT NULL,
    overhead_fruiting_per_kg numeric(19,4) DEFAULT 0 CONSTRAINT nn_harvest__overhead_fruiting_per_kg NOT NULL,
    cost_per_baglog numeric(19,4),
    currency character(3) DEFAULT 'IDR'::bpchar CONSTRAINT nn_harvest__currency NOT NULL,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_harvest__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_harvest__updated_at NOT NULL,
    grade_id bigint CONSTRAINT nn_harvest__grade_id NOT NULL,
    flush_no smallint DEFAULT 1 CONSTRAINT nn_harvest__flush_no NOT NULL,
    allocated_quantity numeric(15,4) DEFAULT 0 CONSTRAINT nn_harvest__allocated_quantity NOT NULL,
    sold_quantity numeric(15,4) DEFAULT 0 CONSTRAINT nn_harvest__sold_quantity NOT NULL,
    available_quantity numeric(15,4) GENERATED ALWAYS AS (((quantity_kg - allocated_quantity) - sold_quantity)) STORED,
    version integer DEFAULT 1 CONSTRAINT nn_harvest__version NOT NULL,
    CONSTRAINT ck_harvest__baglogs_harvested CHECK ((baglog_count > 0)),
    CONSTRAINT ck_harvest__cost_per_baglog CHECK (((cost_per_baglog IS NULL) OR (cost_per_baglog >= (0)::numeric))),
    CONSTRAINT ck_harvest__flush_no CHECK (((flush_no >= 1) AND (flush_no <= 12))),
    CONSTRAINT ck_harvest__overhead_fruiting_per_kg CHECK ((overhead_fruiting_per_kg >= (0)::numeric)),
    CONSTRAINT ck_harvest__quantities CHECK (((allocated_quantity >= (0)::numeric) AND (sold_quantity >= (0)::numeric) AND ((allocated_quantity + sold_quantity) <= quantity_kg))),
    CONSTRAINT ck_harvest__quantity_kg CHECK ((quantity_kg > (0)::numeric)),
    CONSTRAINT ck_harvest__selling_price_per_kg CHECK ((selling_price_per_kg >= (0)::numeric))
);

ALTER TABLE ONLY erp.harvest FORCE ROW LEVEL SECURITY;

--
-- harvest_overhead_allocation
--
CREATE TABLE erp.harvest_overhead_allocation (
    id bigint CONSTRAINT nn_harvest_overhead_allocation__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_harvest_overhead_allocation__tenant_id NOT NULL,
    month_id bigint CONSTRAINT nn_harvest_overhead_allocation__month_id NOT NULL,
    harvest_id bigint CONSTRAINT nn_harvest_overhead_allocation__harvest_id NOT NULL,
    rate_per_kg numeric(19,4) CONSTRAINT nn_harvest_overhead_allocation__rate_per_kg NOT NULL,
    quantity_kg numeric(15,4) CONSTRAINT nn_harvest_overhead_allocation__quantity_kg NOT NULL,
    amount numeric(19,4) GENERATED ALWAYS AS ((rate_per_kg * quantity_kg)) STORED,
    is_final boolean DEFAULT false CONSTRAINT nn_harvest_overhead_allocation__is_final NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_harvest_overhead_allocation__updated_at NOT NULL,
    CONSTRAINT ck_harvest_overhead_allocation__quantity_kg CHECK ((quantity_kg > (0)::numeric)),
    CONSTRAINT ck_harvest_overhead_allocation__rate_per_kg CHECK ((rate_per_kg >= (0)::numeric))
);

ALTER TABLE ONLY erp.harvest_overhead_allocation FORCE ROW LEVEL SECURITY;

--
-- idempotency_key
--
CREATE TABLE erp.idempotency_key (
    tenant_id bigint CONSTRAINT nn_idempotency_key__tenant_id NOT NULL,
    key text CONSTRAINT nn_idempotency_key__key NOT NULL,
    request_hash text,
    response jsonb,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_idempotency_key__created_at NOT NULL,
    expires_at timestamp with time zone
);

ALTER TABLE ONLY erp.idempotency_key FORCE ROW LEVEL SECURITY;

--
-- incubation_record
--
CREATE TABLE erp.incubation_record (
    id bigint CONSTRAINT nn_incubation_record__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_incubation_record__tenant_id NOT NULL,
    lot_id bigint CONSTRAINT nn_incubation_record__lot_id NOT NULL,
    recorded_at timestamp with time zone DEFAULT now() CONSTRAINT nn_incubation_record__recorded_at NOT NULL,
    day_number integer CONSTRAINT nn_incubation_record__day_number NOT NULL,
    temperature numeric(7,2),
    humidity numeric(7,2),
    co2_level numeric(10,2),
    contamination_pct numeric(5,2),
    notes character varying(500),
    recorded_by_id bigint,
    CONSTRAINT ck_incubation_record__contamination_pct CHECK (((contamination_pct IS NULL) OR ((contamination_pct >= (0)::numeric) AND (contamination_pct <= (100)::numeric)))),
    CONSTRAINT ck_incubation_record__day_number CHECK ((day_number >= 0))
);

ALTER TABLE ONLY erp.incubation_record FORCE ROW LEVEL SECURITY;

--
-- inoculation_batch
--
CREATE TABLE erp.inoculation_batch (
    id bigint CONSTRAINT nn_inoculation_batch__id NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_inoculation_batch__public_id NOT NULL,
    tenant_id bigint CONSTRAINT nn_inoculation_batch__tenant_id NOT NULL,
    run_id bigint CONSTRAINT nn_inoculation_batch__run_id NOT NULL,
    variety_id bigint,
    input_quantity integer CONSTRAINT nn_inoculation_batch__input_quantity NOT NULL,
    reject_quantity integer DEFAULT 0 CONSTRAINT nn_inoculation_batch__reject_quantity NOT NULL,
    output_quantity integer GENERATED ALWAYS AS ((input_quantity - reject_quantity)) STORED,
    seed_lot_id bigint,
    seed_bottles numeric(15,4) DEFAULT 0 CONSTRAINT nn_inoculation_batch__seed_bottles NOT NULL,
    seed_unit_cost numeric(19,4) DEFAULT 0 CONSTRAINT nn_inoculation_batch__seed_unit_cost NOT NULL,
    support_materials_total numeric(19,4) DEFAULT 0 CONSTRAINT nn_inoculation_batch__support_materials_total NOT NULL,
    machine_overhead numeric(19,4) DEFAULT 0 CONSTRAINT nn_inoculation_batch__machine_overhead NOT NULL,
    total_cost numeric(19,4) DEFAULT 0 CONSTRAINT nn_inoculation_batch__total_cost NOT NULL,
    unit_cost numeric(19,4) GENERATED ALWAYS AS (
CASE
    WHEN ((input_quantity - reject_quantity) > 0) THEN (total_cost / ((input_quantity - reject_quantity))::numeric)
    ELSE (0)::numeric
END) STORED,
    loss_memo numeric(19,4) DEFAULT 0 CONSTRAINT nn_inoculation_batch__loss_memo NOT NULL,
    output_lot_id bigint CONSTRAINT nn_inoculation_batch__output_lot_id NOT NULL,
    currency character(3) DEFAULT 'IDR'::bpchar CONSTRAINT nn_inoculation_batch__currency NOT NULL,
    CONSTRAINT ck_inoculation_batch__loss_memo CHECK ((loss_memo >= (0)::numeric)),
    CONSTRAINT ck_inoculation_batch__machine_overhead CHECK ((machine_overhead >= (0)::numeric)),
    CONSTRAINT ck_inoculation_batch__qty_in CHECK ((input_quantity > 0)),
    CONSTRAINT ck_inoculation_batch__reject_quantity_input_quantity CHECK (((reject_quantity >= 0) AND (reject_quantity < input_quantity))),
    CONSTRAINT ck_inoculation_batch__seed_bottles CHECK ((seed_bottles >= (0)::numeric)),
    CONSTRAINT ck_inoculation_batch__seed_unit_cost CHECK ((seed_unit_cost >= (0)::numeric)),
    CONSTRAINT ck_inoculation_batch__support_materials_total CHECK ((support_materials_total >= (0)::numeric)),
    CONSTRAINT ck_inoculation_batch__total_cost CHECK ((total_cost >= (0)::numeric))
);

ALTER TABLE ONLY erp.inoculation_batch FORCE ROW LEVEL SECURITY;

--
-- inoculation_run
--
CREATE TABLE erp.inoculation_run (
    id bigint CONSTRAINT nn_inoculation_run__id NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_inoculation_run__public_id NOT NULL,
    tenant_id bigint CONSTRAINT nn_inoculation_run__tenant_id NOT NULL,
    code character varying(30) CONSTRAINT nn_inoculation_run__code NOT NULL,
    run_date date CONSTRAINT nn_inoculation_run__run_date NOT NULL,
    source_lot_id bigint CONSTRAINT nn_inoculation_run__source_lot_id NOT NULL,
    support_materials_total numeric(19,4) DEFAULT 0 CONSTRAINT nn_inoculation_run__support_materials_total NOT NULL,
    status character varying(12) DEFAULT 'draft'::character varying CONSTRAINT nn_inoculation_run__status NOT NULL,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_inoculation_run__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_inoculation_run__updated_at NOT NULL,
    CONSTRAINT ck_inoculation_run__status CHECK (((status)::text = ANY ((ARRAY['draft'::character varying, 'running'::character varying, 'completed'::character varying, 'cancelled'::character varying])::text[]))),
    CONSTRAINT ck_inoculation_run__support_materials_total CHECK ((support_materials_total >= (0)::numeric))
);

ALTER TABLE ONLY erp.inoculation_run FORCE ROW LEVEL SECURITY;

--
-- invoice
--
CREATE TABLE erp.invoice (
    id bigint CONSTRAINT nn_invoice__id NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_invoice__public_id NOT NULL,
    tenant_id bigint CONSTRAINT nn_invoice__tenant_id NOT NULL,
    buyer_id bigint CONSTRAINT nn_invoice__buyer_id NOT NULL,
    sales_order_id bigint,
    invoice_date date CONSTRAINT nn_invoice__invoice_date NOT NULL,
    due_date date CONSTRAINT nn_invoice__due_date NOT NULL,
    reference character varying(80) CONSTRAINT nn_invoice__reference NOT NULL,
    status character varying(20) DEFAULT 'draft'::character varying CONSTRAINT nn_invoice__status NOT NULL,
    notes character varying(500),
    subtotal_amount numeric(19,4) DEFAULT 0 CONSTRAINT nn_invoice__subtotal_amount NOT NULL,
    discount_amount numeric(19,4) DEFAULT 0 CONSTRAINT nn_invoice__discount_amount NOT NULL,
    tax_amount numeric(19,4) DEFAULT 0 CONSTRAINT nn_invoice__tax_amount NOT NULL,
    total_amount numeric(19,4) DEFAULT 0 CONSTRAINT nn_invoice__total_amount NOT NULL,
    paid_amount numeric(19,4) DEFAULT 0 CONSTRAINT nn_invoice__paid_amount NOT NULL,
    due_amount numeric(19,4) GENERATED ALWAYS AS ((total_amount - paid_amount)) STORED,
    currency character(3) DEFAULT 'IDR'::bpchar CONSTRAINT nn_invoice__currency NOT NULL,
    issued_at timestamp with time zone,
    paid_at timestamp with time zone,
    cancelled_at timestamp with time zone,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_invoice__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_invoice__updated_at NOT NULL,
    deleted_at timestamp with time zone,
    created_by_id bigint,
    pos_sale_id bigint,
    version integer DEFAULT 1 CONSTRAINT nn_invoice__version NOT NULL,
    CONSTRAINT ck_invoice__amount_paid CHECK ((paid_amount >= (0)::numeric)),
    CONSTRAINT ck_invoice__check1 CHECK ((paid_amount <= total_amount)),
    CONSTRAINT ck_invoice__discount CHECK ((discount_amount >= (0)::numeric)),
    CONSTRAINT ck_invoice__due_date_invoice_date CHECK ((due_date >= invoice_date)),
    CONSTRAINT ck_invoice__single_source CHECK ((num_nonnulls(sales_order_id, pos_sale_id) <= 1)),
    CONSTRAINT ck_invoice__status CHECK (((status)::text = ANY ((ARRAY['draft'::character varying, 'issued'::character varying, 'partially_paid'::character varying, 'paid'::character varying, 'overdue'::character varying, 'void'::character varying])::text[]))),
    CONSTRAINT ck_invoice__subtotal CHECK ((subtotal_amount >= (0)::numeric)),
    CONSTRAINT ck_invoice__tax CHECK ((tax_amount >= (0)::numeric)),
    CONSTRAINT ck_invoice__total CHECK ((total_amount >= (0)::numeric))
);

ALTER TABLE ONLY erp.invoice FORCE ROW LEVEL SECURITY;

--
-- invoice_line
--
CREATE TABLE erp.invoice_line (
    id bigint CONSTRAINT nn_invoice_line__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_invoice_line__tenant_id NOT NULL,
    invoice_id bigint CONSTRAINT nn_invoice_line__invoice_id NOT NULL,
    sales_order_line_id bigint,
    description character varying(240),
    quantity_kg numeric(15,4) CONSTRAINT nn_invoice_line__quantity_kg NOT NULL,
    price_per_kg numeric(19,4) CONSTRAINT nn_invoice_line__price_per_kg NOT NULL,
    discount_amount numeric(19,4) DEFAULT 0 CONSTRAINT nn_invoice_line__discount_amount NOT NULL,
    line_total numeric(19,4) GENERATED ALWAYS AS (((quantity_kg * price_per_kg) - discount_amount)) STORED,
    pos_sale_line_id bigint,
    harvest_id bigint,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_invoice_line__public_id NOT NULL,
    version integer DEFAULT 1 CONSTRAINT nn_invoice_line__version NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_invoice_line__updated_at NOT NULL,
    CONSTRAINT ck_invoice_line__discount_amount CHECK ((discount_amount >= (0)::numeric)),
    CONSTRAINT ck_invoice_line__discount_amount_quantity_kg_price_per_kg CHECK ((discount_amount <= (quantity_kg * price_per_kg))),
    CONSTRAINT ck_invoice_line__price_per_kg CHECK ((price_per_kg >= (0)::numeric)),
    CONSTRAINT ck_invoice_line__quantity_kg CHECK ((quantity_kg > (0)::numeric)),
    CONSTRAINT ck_invoice_line__source CHECK (((num_nonnulls(sales_order_line_id, pos_sale_line_id, harvest_id) <= 1) AND (num_nonnulls(sales_order_line_id, pos_sale_line_id, harvest_id, description) >= 1)))
);

ALTER TABLE ONLY erp.invoice_line FORCE ROW LEVEL SECURITY;

--
-- leave_request
--
CREATE TABLE erp.leave_request (
    id bigint CONSTRAINT nn_leave_request__id NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_leave_request__public_id NOT NULL,
    tenant_id bigint CONSTRAINT nn_leave_request__tenant_id NOT NULL,
    employee_id bigint CONSTRAINT nn_leave_request__employee_id NOT NULL,
    leave_type character varying(20) CONSTRAINT nn_leave_request__leave_type NOT NULL,
    start_date date CONSTRAINT nn_leave_request__start_date NOT NULL,
    end_date date CONSTRAINT nn_leave_request__end_date NOT NULL,
    reason character varying(500),
    status character varying(12) DEFAULT 'pending'::character varying CONSTRAINT nn_leave_request__status NOT NULL,
    approved_by_id bigint,
    approved_at timestamp with time zone,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_leave_request__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_leave_request__updated_at NOT NULL,
    CONSTRAINT ck_leave_request__end_date_start_date CHECK ((end_date >= start_date)),
    CONSTRAINT ck_leave_request__leave_type CHECK (((leave_type)::text = ANY ((ARRAY['annual'::character varying, 'sick'::character varying, 'maternity'::character varying, 'paternity'::character varying, 'unpaid'::character varying, 'other'::character varying])::text[]))),
    CONSTRAINT ck_leave_request__status CHECK (((status)::text = ANY ((ARRAY['pending'::character varying, 'approved'::character varying, 'rejected'::character varying, 'cancelled'::character varying])::text[])))
);

ALTER TABLE ONLY erp.leave_request FORCE ROW LEVEL SECURITY;

--
-- location
--
CREATE TABLE erp.location (
    id bigint CONSTRAINT nn_location__id NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_location__public_id NOT NULL,
    tenant_id bigint CONSTRAINT nn_location__tenant_id NOT NULL,
    name character varying(100) CONSTRAINT nn_location__name NOT NULL,
    location_type character varying(20) DEFAULT 'kumbung'::character varying CONSTRAINT nn_location__location_type NOT NULL,
    capacity integer,
    notes text,
    is_active boolean DEFAULT true CONSTRAINT nn_location__is_active NOT NULL,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_location__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_location__updated_at NOT NULL,
    deleted_at timestamp with time zone,
    version integer DEFAULT 1 CONSTRAINT nn_location__version NOT NULL,
    CONSTRAINT ck_location__capacity CHECK (((capacity IS NULL) OR (capacity > 0))),
    CONSTRAINT ck_location__location_type CHECK (((location_type)::text = ANY ((ARRAY['kumbung'::character varying, 'gudang'::character varying, 'laboratorium'::character varying, 'area_mixing'::character varying, 'area_sterilisasi'::character varying, 'lainnya'::character varying])::text[])))
);

ALTER TABLE ONLY erp.location FORCE ROW LEVEL SECURITY;

--
-- lot
--
CREATE TABLE erp.lot (
    id bigint CONSTRAINT nn_lot__id NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_lot__public_id NOT NULL,
    tenant_id bigint CONSTRAINT nn_lot__tenant_id NOT NULL,
    code character varying(30) CONSTRAINT nn_lot__code NOT NULL,
    phase character varying(15) CONSTRAINT nn_lot__phase NOT NULL,
    mixed_date date CONSTRAINT nn_lot__mixed_date NOT NULL,
    variety_id bigint,
    recipe_version_id bigint,
    input_quantity integer CONSTRAINT nn_lot__input_quantity NOT NULL,
    reject_quantity integer DEFAULT 0 CONSTRAINT nn_lot__reject_quantity NOT NULL,
    output_quantity integer GENERATED ALWAYS AS ((input_quantity - reject_quantity)) STORED,
    estimated_baglog_count integer,
    material_cost numeric(19,4) DEFAULT 0 CONSTRAINT nn_lot__material_cost NOT NULL,
    material_overhead numeric(19,4) DEFAULT 0 CONSTRAINT nn_lot__material_overhead NOT NULL,
    machine_overhead numeric(19,4) DEFAULT 0 CONSTRAINT nn_lot__machine_overhead NOT NULL,
    total_cost numeric(19,4) DEFAULT 0 CONSTRAINT nn_lot__total_cost NOT NULL,
    unit_cost numeric(19,4) DEFAULT 0 CONSTRAINT nn_lot__unit_cost NOT NULL,
    loss_memo numeric(19,4) DEFAULT 0 CONSTRAINT nn_lot__loss_memo NOT NULL,
    cost_status character varying(12) DEFAULT 'provisional'::character varying CONSTRAINT nn_lot__cost_status NOT NULL,
    currency character(3) DEFAULT 'IDR'::bpchar CONSTRAINT nn_lot__currency NOT NULL,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_lot__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_lot__updated_at NOT NULL,
    version integer DEFAULT 1 CONSTRAINT nn_lot__version NOT NULL,
    CONSTRAINT ck_lot__cost_status CHECK (((cost_status)::text = ANY ((ARRAY['provisional'::character varying, 'final'::character varying])::text[]))),
    CONSTRAINT ck_lot__estimated_baglog_qty CHECK (((estimated_baglog_count IS NULL) OR (estimated_baglog_count > 0))),
    CONSTRAINT ck_lot__loss_memo CHECK ((loss_memo >= (0)::numeric)),
    CONSTRAINT ck_lot__machine_overhead CHECK ((machine_overhead >= (0)::numeric)),
    CONSTRAINT ck_lot__material_cost CHECK ((material_cost >= (0)::numeric)),
    CONSTRAINT ck_lot__material_overhead CHECK ((material_overhead >= (0)::numeric)),
    CONSTRAINT ck_lot__phase CHECK (((phase)::text = ANY ((ARRAY['mixing'::character varying, 'logged'::character varying, 'sterilized'::character varying, 'inoculated'::character varying, 'incubated'::character varying, 'fruiting'::character varying, 'harvested'::character varying, 'contaminated'::character varying, 'disposed'::character varying])::text[]))),
    CONSTRAINT ck_lot__qty_in CHECK ((input_quantity > 0)),
    CONSTRAINT ck_lot__reject_quantity_input_quantity CHECK (((reject_quantity >= 0) AND (reject_quantity < input_quantity))),
    CONSTRAINT ck_lot__total_cost CHECK ((total_cost >= (0)::numeric)),
    CONSTRAINT ck_lot__unit_cost CHECK ((unit_cost >= (0)::numeric))
);

ALTER TABLE ONLY erp.lot FORCE ROW LEVEL SECURITY;

--
-- lot_material
--
CREATE TABLE erp.lot_material (
    id bigint CONSTRAINT nn_lot_material__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_lot_material__tenant_id NOT NULL,
    lot_id bigint CONSTRAINT nn_lot_material__lot_id NOT NULL,
    material_id bigint CONSTRAINT nn_lot_material__material_id NOT NULL,
    quantity numeric(15,4) CONSTRAINT nn_lot_material__quantity NOT NULL,
    unit_price numeric(19,4) CONSTRAINT nn_lot_material__unit_price NOT NULL,
    line_total numeric(19,4) GENERATED ALWAYS AS ((quantity * unit_price)) STORED,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_lot_material__public_id NOT NULL,
    version integer DEFAULT 1 CONSTRAINT nn_lot_material__version NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_lot_material__updated_at NOT NULL,
    CONSTRAINT ck_lot_material__qty CHECK ((quantity > (0)::numeric)),
    CONSTRAINT ck_lot_material__unit_price CHECK ((unit_price >= (0)::numeric))
);

ALTER TABLE ONLY erp.lot_material FORCE ROW LEVEL SECURITY;

--
-- lot_movement
--
CREATE TABLE erp.lot_movement (
    id bigint CONSTRAINT nn_lot_movement__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_lot_movement__tenant_id NOT NULL,
    lot_id bigint CONSTRAINT nn_lot_movement__lot_id NOT NULL,
    location_id bigint CONSTRAINT nn_lot_movement__location_id NOT NULL,
    kind character varying(15) CONSTRAINT nn_lot_movement__kind NOT NULL,
    delta integer CONSTRAINT nn_lot_movement__delta NOT NULL,
    transfer_id uuid,
    note character varying(240),
    recorded_at timestamp with time zone DEFAULT now() CONSTRAINT nn_lot_movement__recorded_at NOT NULL,
    created_by_id bigint,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_lot_movement__public_id NOT NULL,
    version integer DEFAULT 1 CONSTRAINT nn_lot_movement__version NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_lot_movement__updated_at NOT NULL,
    CONSTRAINT ck_lot_movement__check1 CHECK (((((kind)::text = ANY ((ARRAY['transfer_in'::character varying, 'transfer_out'::character varying])::text[])) AND (transfer_id IS NOT NULL)) OR (((kind)::text <> ALL ((ARRAY['transfer_in'::character varying, 'transfer_out'::character varying])::text[])) AND (transfer_id IS NULL)))),
    CONSTRAINT ck_lot_movement__delta CHECK ((delta <> 0)),
    CONSTRAINT ck_lot_movement__kind CHECK (((kind)::text = ANY ((ARRAY['in'::character varying, 'transfer_in'::character varying, 'transfer_out'::character varying, 'contaminated'::character varying, 'reject'::character varying, 'adjustment'::character varying])::text[]))),
    CONSTRAINT ck_lot_movement__kind_delta CHECK (((((kind)::text = ANY ((ARRAY['in'::character varying, 'transfer_in'::character varying, 'adjustment'::character varying])::text[])) AND (delta > 0)) OR (((kind)::text = ANY ((ARRAY['transfer_out'::character varying, 'contaminated'::character varying, 'reject'::character varying])::text[])) AND (delta < 0))))
);

ALTER TABLE ONLY erp.lot_movement FORCE ROW LEVEL SECURITY;

--
-- machine
--
CREATE TABLE erp.machine (
    id bigint CONSTRAINT nn_machine__id NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_machine__public_id NOT NULL,
    tenant_id bigint CONSTRAINT nn_machine__tenant_id NOT NULL,
    location_id bigint,
    name character varying(120) CONSTRAINT nn_machine__name NOT NULL,
    serial_number character varying(80),
    manufacturer character varying(80),
    model character varying(80),
    category character varying(20) DEFAULT 'other'::character varying CONSTRAINT nn_machine__category NOT NULL,
    energy_type character varying(20) DEFAULT 'electricity'::character varying CONSTRAINT nn_machine__energy_type NOT NULL,
    consumption_unit character varying(20) DEFAULT 'kwh'::character varying CONSTRAINT nn_machine__consumption_unit NOT NULL,
    consumption_per_hour numeric(15,4) DEFAULT 0 CONSTRAINT nn_machine__consumption_per_hour NOT NULL,
    capacity numeric(15,4),
    capacity_unit character varying(30),
    purchase_cost numeric(19,4) DEFAULT 0 CONSTRAINT nn_machine__purchase_cost NOT NULL,
    residual_value numeric(19,4) DEFAULT 0 CONSTRAINT nn_machine__residual_value NOT NULL,
    useful_life_months integer,
    in_service_date date,
    disposed_at date,
    currency character(3) DEFAULT 'IDR'::bpchar CONSTRAINT nn_machine__currency NOT NULL,
    is_active boolean DEFAULT true CONSTRAINT nn_machine__is_active NOT NULL,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_machine__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_machine__updated_at NOT NULL,
    deleted_at timestamp with time zone,
    CONSTRAINT ck_machine__category CHECK (((category)::text = ANY ((ARRAY['mixing'::character varying, 'steamer'::character varying, 'press'::character varying, 'filling'::character varying, 'inoculation'::character varying, 'incubation'::character varying, 'other'::character varying])::text[]))),
    CONSTRAINT ck_machine__check1 CHECK (((disposed_at IS NULL) OR ((in_service_date IS NOT NULL) AND (disposed_at >= in_service_date)))),
    CONSTRAINT ck_machine__consumption_per_hour CHECK ((consumption_per_hour >= (0)::numeric)),
    CONSTRAINT ck_machine__energy_type CHECK (((energy_type)::text = ANY ((ARRAY['electricity'::character varying, 'fuel'::character varying, 'lpg'::character varying, 'biomass'::character varying, 'water'::character varying, 'none'::character varying])::text[]))),
    CONSTRAINT ck_machine__purchase_cost CHECK ((purchase_cost >= (0)::numeric)),
    CONSTRAINT ck_machine__residual_value CHECK ((residual_value >= (0)::numeric)),
    CONSTRAINT ck_machine__residual_value_purchase_cost CHECK ((residual_value <= purchase_cost)),
    CONSTRAINT ck_machine__useful_life_months CHECK (((useful_life_months IS NULL) OR (useful_life_months > 0)))
);

ALTER TABLE ONLY erp.machine FORCE ROW LEVEL SECURITY;

--
-- machine_depreciation
--
CREATE TABLE erp.machine_depreciation (
    id bigint CONSTRAINT nn_machine_depreciation__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_machine_depreciation__tenant_id NOT NULL,
    machine_id bigint CONSTRAINT nn_machine_depreciation__machine_id NOT NULL,
    month_id bigint CONSTRAINT nn_machine_depreciation__month_id NOT NULL,
    acquisition_cost numeric(19,4) CONSTRAINT nn_machine_depreciation__acquisition_cost NOT NULL,
    residual_value numeric(19,4) CONSTRAINT nn_machine_depreciation__residual_value NOT NULL,
    useful_life_months integer CONSTRAINT nn_machine_depreciation__useful_life_months NOT NULL,
    in_service_days smallint CONSTRAINT nn_machine_depreciation__in_service_days NOT NULL,
    period_days smallint CONSTRAINT nn_machine_depreciation__period_days NOT NULL,
    amount numeric(19,4) GENERATED ALWAYS AS (round((((acquisition_cost - residual_value) / (useful_life_months)::numeric) * ((in_service_days)::numeric / (period_days)::numeric)), 4)) STORED,
    currency character(3) DEFAULT 'IDR'::bpchar CONSTRAINT nn_machine_depreciation__currency NOT NULL,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_machine_depreciation__created_at NOT NULL,
    CONSTRAINT ck_machine_depreciation__acquisition_cost CHECK ((acquisition_cost >= (0)::numeric)),
    CONSTRAINT ck_machine_depreciation__acquisition_cost_residual_value CHECK ((acquisition_cost >= residual_value)),
    CONSTRAINT ck_machine_depreciation__check1 CHECK ((in_service_days <= period_days)),
    CONSTRAINT ck_machine_depreciation__in_service_days CHECK ((in_service_days > 0)),
    CONSTRAINT ck_machine_depreciation__period_days CHECK ((period_days > 0)),
    CONSTRAINT ck_machine_depreciation__residual_value CHECK ((residual_value >= (0)::numeric)),
    CONSTRAINT ck_machine_depreciation__useful_life_months CHECK ((useful_life_months > 0))
);

ALTER TABLE ONLY erp.machine_depreciation FORCE ROW LEVEL SECURITY;

--
-- machine_energy_bill
--
CREATE TABLE erp.machine_energy_bill (
    id bigint CONSTRAINT nn_machine_energy_bill__id NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_machine_energy_bill__public_id NOT NULL,
    tenant_id bigint CONSTRAINT nn_machine_energy_bill__tenant_id NOT NULL,
    energy_type character varying(20) CONSTRAINT nn_machine_energy_bill__energy_type NOT NULL,
    unit_label character varying(20) CONSTRAINT nn_machine_energy_bill__unit_label NOT NULL,
    period_start date CONSTRAINT nn_machine_energy_bill__period_start NOT NULL,
    period_end date CONSTRAINT nn_machine_energy_bill__period_end NOT NULL,
    billed_quantity numeric(19,4) CONSTRAINT nn_machine_energy_bill__billed_quantity NOT NULL,
    billed_amount numeric(19,4) CONSTRAINT nn_machine_energy_bill__billed_amount NOT NULL,
    currency character(3) DEFAULT 'IDR'::bpchar CONSTRAINT nn_machine_energy_bill__currency NOT NULL,
    reference character varying(100),
    note character varying(240),
    status character varying(12) DEFAULT 'draft'::character varying CONSTRAINT nn_machine_energy_bill__status NOT NULL,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_machine_energy_bill__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_machine_energy_bill__updated_at NOT NULL,
    CONSTRAINT ck_machine_energy_bill__billed_amount CHECK ((billed_amount >= (0)::numeric)),
    CONSTRAINT ck_machine_energy_bill__billed_quantity CHECK ((billed_quantity > (0)::numeric)),
    CONSTRAINT ck_machine_energy_bill__energy_type CHECK (((energy_type)::text = ANY ((ARRAY['electricity'::character varying, 'fuel'::character varying, 'lpg'::character varying, 'biomass'::character varying, 'water'::character varying])::text[]))),
    CONSTRAINT ck_machine_energy_bill__period_end_period_start CHECK ((period_end >= period_start)),
    CONSTRAINT ck_machine_energy_bill__reference CHECK (((reference IS NULL) OR (length(TRIM(BOTH FROM reference)) > 0))),
    CONSTRAINT ck_machine_energy_bill__status CHECK (((status)::text = ANY ((ARRAY['draft'::character varying, 'posted'::character varying, 'paid'::character varying, 'cancelled'::character varying])::text[])))
);

ALTER TABLE ONLY erp.machine_energy_bill FORCE ROW LEVEL SECURITY;

--
-- machine_energy_reconciliation
--
CREATE TABLE erp.machine_energy_reconciliation (
    id bigint CONSTRAINT nn_machine_energy_reconciliation__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_machine_energy_reconciliation__tenant_id NOT NULL,
    energy_bill_id bigint CONSTRAINT nn_machine_energy_reconciliation__energy_bill_id NOT NULL,
    computed_usage_amount numeric(19,4) DEFAULT 0 CONSTRAINT nn_machine_energy_reconciliation__computed_usage_amount NOT NULL,
    billed_amount numeric(19,4) DEFAULT 0 CONSTRAINT nn_machine_energy_reconciliation__billed_amount NOT NULL,
    difference_amount numeric(19,4) GENERATED ALWAYS AS ((billed_amount - computed_usage_amount)) STORED,
    allocated_to_overhead numeric(19,4) DEFAULT 0 CONSTRAINT nn_machine_energy_reconciliation__allocated_to_overhead NOT NULL,
    month_id bigint,
    status character varying(12) DEFAULT 'pending'::character varying CONSTRAINT nn_machine_energy_reconciliation__status NOT NULL,
    notes character varying(500),
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_machine_energy_reconciliation__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_machine_energy_reconciliation__updated_at NOT NULL,
    CONSTRAINT ck_machine_energy_reconciliation__status CHECK (((status)::text = ANY ((ARRAY['pending'::character varying, 'allocated'::character varying, 'ignored'::character varying])::text[])))
);

ALTER TABLE ONLY erp.machine_energy_reconciliation FORCE ROW LEVEL SECURITY;

--
-- machine_rate
--
CREATE TABLE erp.machine_rate (
    id bigint CONSTRAINT nn_machine_rate__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_machine_rate__tenant_id NOT NULL,
    energy_type character varying(20) CONSTRAINT nn_machine_rate__energy_type NOT NULL,
    unit_label character varying(20) CONSTRAINT nn_machine_rate__unit_label NOT NULL,
    rate_per_unit numeric(19,4) CONSTRAINT nn_machine_rate__rate_per_unit NOT NULL,
    currency character(3) DEFAULT 'IDR'::bpchar CONSTRAINT nn_machine_rate__currency NOT NULL,
    effective_from date CONSTRAINT nn_machine_rate__effective_from NOT NULL,
    effective_to date,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_machine_rate__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_machine_rate__updated_at NOT NULL,
    CONSTRAINT ck_machine_rate__effective_to_effective_from CHECK (((effective_to IS NULL) OR (effective_to > effective_from))),
    CONSTRAINT ck_machine_rate__energy_type CHECK (((energy_type)::text = ANY ((ARRAY['electricity'::character varying, 'fuel'::character varying, 'lpg'::character varying, 'biomass'::character varying, 'water'::character varying])::text[]))),
    CONSTRAINT ck_machine_rate__rate_per_unit CHECK ((rate_per_unit >= (0)::numeric))
);

ALTER TABLE ONLY erp.machine_rate FORCE ROW LEVEL SECURITY;

--
-- machine_usage
--
CREATE TABLE erp.machine_usage (
    id bigint CONSTRAINT nn_machine_usage__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_machine_usage__tenant_id NOT NULL,
    machine_id bigint CONSTRAINT nn_machine_usage__machine_id NOT NULL,
    lot_id bigint,
    process_name character varying(60) CONSTRAINT nn_machine_usage__process_name NOT NULL,
    usage_date date CONSTRAINT nn_machine_usage__usage_date NOT NULL,
    duration_hours numeric(15,4) CONSTRAINT nn_machine_usage__duration_hours NOT NULL,
    consumption_quantity numeric(15,4) CONSTRAINT nn_machine_usage__consumption_quantity NOT NULL,
    consumption_unit character varying(20) CONSTRAINT nn_machine_usage__consumption_unit NOT NULL,
    rate_per_unit numeric(19,4) CONSTRAINT nn_machine_usage__rate_per_unit NOT NULL,
    total_cost numeric(19,4) GENERATED ALWAYS AS ((consumption_quantity * rate_per_unit)) STORED,
    baglog_quantity integer CONSTRAINT nn_machine_usage__baglog_quantity NOT NULL,
    cost_per_baglog numeric(19,4) GENERATED ALWAYS AS (round(((consumption_quantity * rate_per_unit) / (NULLIF(baglog_quantity, 0))::numeric), 4)) STORED,
    is_actual_consumption boolean DEFAULT false CONSTRAINT nn_machine_usage__is_actual_consumption NOT NULL,
    currency character(3) DEFAULT 'IDR'::bpchar CONSTRAINT nn_machine_usage__currency NOT NULL,
    recorded_at timestamp with time zone DEFAULT now() CONSTRAINT nn_machine_usage__recorded_at NOT NULL,
    created_by_id bigint,
    CONSTRAINT ck_machine_usage__baglog_quantity CHECK ((baglog_quantity > 0)),
    CONSTRAINT ck_machine_usage__consumption_quantity CHECK ((consumption_quantity > (0)::numeric)),
    CONSTRAINT ck_machine_usage__duration_hours CHECK ((duration_hours > (0)::numeric)),
    CONSTRAINT ck_machine_usage__rate_per_unit CHECK ((rate_per_unit >= (0)::numeric))
);

ALTER TABLE ONLY erp.machine_usage FORCE ROW LEVEL SECURITY;

--
-- machine_usage_adjustment
--
CREATE TABLE erp.machine_usage_adjustment (
    id bigint CONSTRAINT nn_machine_usage_adjustment__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_machine_usage_adjustment__tenant_id NOT NULL,
    usage_id bigint CONSTRAINT nn_machine_usage_adjustment__usage_id NOT NULL,
    reason character varying(240) CONSTRAINT nn_machine_usage_adjustment__reason NOT NULL,
    delta_hours numeric(15,4),
    delta_quantity numeric(15,4),
    delta_rate numeric(19,4),
    recorded_at timestamp with time zone DEFAULT now() CONSTRAINT nn_machine_usage_adjustment__recorded_at NOT NULL,
    recorded_by_id bigint,
    CONSTRAINT ck_machine_usage_adjustment__delta_hours_delta_quantit_3ff4fba3 CHECK (((delta_hours IS NOT NULL) OR (delta_quantity IS NOT NULL) OR (delta_rate IS NOT NULL)))
);

ALTER TABLE ONLY erp.machine_usage_adjustment FORCE ROW LEVEL SECURITY;

--
-- material
--
CREATE TABLE erp.material (
    id bigint CONSTRAINT nn_material__id NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_material__public_id NOT NULL,
    tenant_id bigint CONSTRAINT nn_material__tenant_id NOT NULL,
    name character varying(120) CONSTRAINT nn_material__name NOT NULL,
    material_type character varying(30) CONSTRAINT nn_material__material_type NOT NULL,
    current_unit_price numeric(19,4) DEFAULT 0 CONSTRAINT nn_material__current_unit_price NOT NULL,
    currency character(3) DEFAULT 'IDR'::bpchar CONSTRAINT nn_material__currency NOT NULL,
    min_stock numeric(15,4) DEFAULT 0 CONSTRAINT nn_material__min_stock NOT NULL,
    usage_classification character varying(20) DEFAULT 'both'::character varying CONSTRAINT nn_material__usage_classification NOT NULL,
    cost_role character varying(12) DEFAULT 'direct'::character varying CONSTRAINT nn_material__cost_role NOT NULL,
    production_phase_id bigint,
    is_active boolean DEFAULT true CONSTRAINT nn_material__is_active NOT NULL,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_material__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_material__updated_at NOT NULL,
    deleted_at timestamp with time zone,
    uom_id bigint CONSTRAINT nn_material__uom_id NOT NULL,
    supplier_id bigint,
    version integer DEFAULT 1 CONSTRAINT nn_material__version NOT NULL,
    CONSTRAINT ck_material__cost_role CHECK (((cost_role)::text = ANY ((ARRAY['direct'::character varying, 'indirect'::character varying])::text[]))),
    CONSTRAINT ck_material__current_unit_price CHECK ((current_unit_price >= (0)::numeric)),
    CONSTRAINT ck_material__material_type CHECK (((material_type)::text = ANY ((ARRAY['raw'::character varying, 'packaging'::character varying, 'support'::character varying, 'fuel'::character varying, 'other'::character varying])::text[]))),
    CONSTRAINT ck_material__min_stock CHECK ((min_stock >= (0)::numeric)),
    CONSTRAINT ck_material__usage_classification CHECK (((usage_classification)::text = ANY ((ARRAY['baglog'::character varying, 'seed'::character varying, 'both'::character varying])::text[])))
);

ALTER TABLE ONLY erp.material FORCE ROW LEVEL SECURITY;

--
-- material_balance
--
CREATE TABLE erp.material_balance (
    tenant_id bigint CONSTRAINT nn_material_balance__tenant_id NOT NULL,
    material_id bigint CONSTRAINT nn_material_balance__material_id NOT NULL,
    on_hand_quantity numeric(19,4) DEFAULT 0 CONSTRAINT nn_material_balance__on_hand_quantity NOT NULL,
    average_unit_cost numeric(19,4) DEFAULT 0 CONSTRAINT nn_material_balance__average_unit_cost NOT NULL,
    inventory_value numeric(19,4) DEFAULT 0 CONSTRAINT nn_material_balance__inventory_value NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_material_balance__updated_at NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_material_balance__public_id NOT NULL,
    version integer DEFAULT 1 CONSTRAINT nn_material_balance__version NOT NULL,
    CONSTRAINT ck_material_balance__avg_unit_cost CHECK ((average_unit_cost >= (0)::numeric)),
    CONSTRAINT ck_material_balance__on_hand_qty CHECK ((on_hand_quantity >= (0)::numeric)),
    CONSTRAINT ck_material_balance__total_value CHECK ((inventory_value >= (0)::numeric))
);

ALTER TABLE ONLY erp.material_balance FORCE ROW LEVEL SECURITY;

--
-- material_movement
--
CREATE TABLE erp.material_movement (
    id bigint CONSTRAINT nn_material_movement__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_material_movement__tenant_id NOT NULL,
    material_id bigint CONSTRAINT nn_material_movement__material_id NOT NULL,
    kind character varying(15) CONSTRAINT nn_material_movement__kind NOT NULL,
    quantity_delta numeric(15,4) CONSTRAINT nn_material_movement__quantity_delta NOT NULL,
    unit_cost numeric(19,4) CONSTRAINT nn_material_movement__unit_cost NOT NULL,
    value_delta numeric(19,4) CONSTRAINT nn_material_movement__value_delta NOT NULL,
    lot_id bigint,
    reversal_of_id bigint,
    source_type character varying(30),
    source_id bigint,
    note character varying(240),
    recorded_at timestamp with time zone DEFAULT now() CONSTRAINT nn_material_movement__recorded_at NOT NULL,
    created_by_id bigint,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_material_movement__public_id NOT NULL,
    version integer DEFAULT 1 CONSTRAINT nn_material_movement__version NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_material_movement__updated_at NOT NULL,
    CONSTRAINT ck_material_movement__check1 CHECK (((((kind)::text = 'reversal'::text) AND (reversal_of_id IS NOT NULL)) OR (((kind)::text <> 'reversal'::text) AND (reversal_of_id IS NULL)))),
    CONSTRAINT ck_material_movement__kind CHECK (((kind)::text = ANY ((ARRAY['opening'::character varying, 'purchase'::character varying, 'adjustment_in'::character varying, 'consumption'::character varying, 'adjustment_out'::character varying, 'reversal'::character varying])::text[]))),
    CONSTRAINT ck_material_movement__kind_quantity_delta_value_delta CHECK (((((kind)::text = ANY ((ARRAY['opening'::character varying, 'purchase'::character varying, 'adjustment_in'::character varying])::text[])) AND (quantity_delta > (0)::numeric) AND (value_delta >= (0)::numeric)) OR (((kind)::text = ANY ((ARRAY['consumption'::character varying, 'adjustment_out'::character varying])::text[])) AND (quantity_delta < (0)::numeric) AND (value_delta <= (0)::numeric)) OR (((kind)::text = 'reversal'::text) AND (quantity_delta <> (0)::numeric)))),
    CONSTRAINT ck_material_movement__quantity_delta CHECK ((quantity_delta <> (0)::numeric)),
    CONSTRAINT ck_material_movement__unit_cost CHECK ((unit_cost >= (0)::numeric))
);

ALTER TABLE ONLY erp.material_movement FORCE ROW LEVEL SECURITY;

--
-- membership
--
CREATE TABLE erp.membership (
    user_id bigint CONSTRAINT nn_membership__user_id NOT NULL,
    tenant_id bigint CONSTRAINT nn_membership__tenant_id NOT NULL,
    is_admin boolean DEFAULT false CONSTRAINT nn_membership__is_admin NOT NULL,
    joined_at timestamp with time zone DEFAULT now() CONSTRAINT nn_membership__joined_at NOT NULL,
    invited_by_id bigint,
    status character varying(12) DEFAULT 'active'::character varying CONSTRAINT nn_membership__status NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_membership__public_id NOT NULL,
    version integer DEFAULT 1 CONSTRAINT nn_membership__version NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_membership__updated_at NOT NULL,
    CONSTRAINT ck_membership__status CHECK (((status)::text = ANY ((ARRAY['invited'::character varying, 'active'::character varying, 'suspended'::character varying, 'left'::character varying])::text[])))
);

ALTER TABLE ONLY erp.membership FORCE ROW LEVEL SECURITY;

--
-- module
--
CREATE TABLE erp.module (
    id bigint CONSTRAINT nn_module__id NOT NULL,
    code character varying(30) CONSTRAINT nn_module__code NOT NULL,
    name character varying(100) CONSTRAINT nn_module__name NOT NULL,
    description text,
    is_core boolean DEFAULT false CONSTRAINT nn_module__is_core NOT NULL,
    sort_order smallint DEFAULT 0 CONSTRAINT nn_module__sort_order NOT NULL,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_module__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_module__updated_at NOT NULL
);

--
-- payment
--
CREATE TABLE erp.payment (
    id bigint CONSTRAINT nn_payment__id NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_payment__public_id NOT NULL,
    tenant_id bigint CONSTRAINT nn_payment__tenant_id NOT NULL,
    invoice_id bigint CONSTRAINT nn_payment__invoice_id NOT NULL,
    payment_date date CONSTRAINT nn_payment__payment_date NOT NULL,
    method character varying(20) CONSTRAINT nn_payment__method NOT NULL,
    reference character varying(80),
    amount numeric(19,4) CONSTRAINT nn_payment__amount NOT NULL,
    currency character(3) DEFAULT 'IDR'::bpchar CONSTRAINT nn_payment__currency NOT NULL,
    notes character varying(500),
    status character varying(12) DEFAULT 'posted'::character varying CONSTRAINT nn_payment__status NOT NULL,
    reversed_at timestamp with time zone,
    reversal_of_id bigint,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_payment__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_payment__updated_at NOT NULL,
    created_by_id bigint,
    version integer DEFAULT 1 CONSTRAINT nn_payment__version NOT NULL,
    CONSTRAINT ck_payment__amount CHECK ((amount > (0)::numeric)),
    CONSTRAINT ck_payment__method CHECK (((method)::text = ANY ((ARRAY['cash'::character varying, 'transfer'::character varying, 'ewallet'::character varying, 'qris'::character varying, 'cheque'::character varying, 'other'::character varying])::text[]))),
    CONSTRAINT ck_payment__status CHECK (((status)::text = ANY ((ARRAY['pending'::character varying, 'posted'::character varying, 'voided'::character varying])::text[])))
);

ALTER TABLE ONLY erp.payment FORCE ROW LEVEL SECURITY;

--
-- payroll
--
CREATE TABLE erp.payroll (
    id bigint CONSTRAINT nn_payroll__id NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_payroll__public_id NOT NULL,
    tenant_id bigint CONSTRAINT nn_payroll__tenant_id NOT NULL,
    employee_id bigint CONSTRAINT nn_payroll__employee_id NOT NULL,
    period_year smallint CONSTRAINT nn_payroll__period_year NOT NULL,
    period_month smallint CONSTRAINT nn_payroll__period_month NOT NULL,
    base_salary numeric(19,4) DEFAULT 0 CONSTRAINT nn_payroll__base_salary NOT NULL,
    allowances numeric(19,4) DEFAULT 0 CONSTRAINT nn_payroll__allowances NOT NULL,
    deductions numeric(19,4) DEFAULT 0 CONSTRAINT nn_payroll__deductions NOT NULL,
    overtime_amount numeric(19,4) DEFAULT 0 CONSTRAINT nn_payroll__overtime_amount NOT NULL,
    total_salary numeric(19,4) GENERATED ALWAYS AS ((((base_salary + allowances) + overtime_amount) - deductions)) STORED,
    currency character(3) DEFAULT 'IDR'::bpchar CONSTRAINT nn_payroll__currency NOT NULL,
    status character varying(12) DEFAULT 'draft'::character varying CONSTRAINT nn_payroll__status NOT NULL,
    paid_at timestamp with time zone,
    notes character varying(500),
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_payroll__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_payroll__updated_at NOT NULL,
    CONSTRAINT ck_payroll__allowances CHECK ((allowances >= (0)::numeric)),
    CONSTRAINT ck_payroll__base_salary CHECK ((base_salary >= (0)::numeric)),
    CONSTRAINT ck_payroll__base_salary_allowances_overtime_amount_deductions CHECK ((((base_salary + allowances) + overtime_amount) >= deductions)),
    CONSTRAINT ck_payroll__deductions CHECK ((deductions >= (0)::numeric)),
    CONSTRAINT ck_payroll__overtime_amount CHECK ((overtime_amount >= (0)::numeric)),
    CONSTRAINT ck_payroll__period_month CHECK (((period_month >= 1) AND (period_month <= 12))),
    CONSTRAINT ck_payroll__period_year CHECK (((period_year >= 2000) AND (period_year <= 2100))),
    CONSTRAINT ck_payroll__status CHECK (((status)::text = ANY ((ARRAY['draft'::character varying, 'approved'::character varying, 'paid'::character varying, 'cancelled'::character varying])::text[])))
);

ALTER TABLE ONLY erp.payroll FORCE ROW LEVEL SECURITY;

--
-- permission
--
CREATE TABLE erp.permission (
    id bigint CONSTRAINT nn_permission__id NOT NULL,
    code character varying(80) CONSTRAINT nn_permission__code NOT NULL,
    name character varying(150) CONSTRAINT nn_permission__name NOT NULL,
    module_id bigint,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_permission__created_at NOT NULL
);

--
-- phase_material_usage
--
CREATE TABLE erp.phase_material_usage (
    id bigint CONSTRAINT nn_phase_material_usage__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_phase_material_usage__tenant_id NOT NULL,
    production_phase_id bigint CONSTRAINT nn_phase_material_usage__production_phase_id NOT NULL,
    material_id bigint CONSTRAINT nn_phase_material_usage__material_id NOT NULL,
    quantity numeric(15,4) CONSTRAINT nn_phase_material_usage__quantity NOT NULL,
    unit_cost numeric(19,4) CONSTRAINT nn_phase_material_usage__unit_cost NOT NULL,
    line_total numeric(19,4) GENERATED ALWAYS AS ((quantity * unit_cost)) STORED,
    source_lot_id bigint,
    recorded_at timestamp with time zone DEFAULT now() CONSTRAINT nn_phase_material_usage__recorded_at NOT NULL,
    recorded_by_id bigint,
    CONSTRAINT ck_phase_material_usage__quantity CHECK ((quantity > (0)::numeric)),
    CONSTRAINT ck_phase_material_usage__unit_cost CHECK ((unit_cost >= (0)::numeric))
);

ALTER TABLE ONLY erp.phase_material_usage FORCE ROW LEVEL SECURITY;

--
-- plan
--
CREATE TABLE erp.plan (
    id bigint CONSTRAINT nn_plan__id NOT NULL,
    code character varying(30) CONSTRAINT nn_plan__code NOT NULL,
    name character varying(100) CONSTRAINT nn_plan__name NOT NULL,
    description text,
    price_monthly numeric(15,2) DEFAULT 0 CONSTRAINT nn_plan__price_monthly NOT NULL,
    price_yearly numeric(15,2) DEFAULT 0 CONSTRAINT nn_plan__price_yearly NOT NULL,
    currency character(3) DEFAULT 'IDR'::bpchar CONSTRAINT nn_plan__currency NOT NULL,
    max_users integer DEFAULT 1 CONSTRAINT nn_plan__max_users NOT NULL,
    max_locations integer DEFAULT 1 CONSTRAINT nn_plan__max_locations NOT NULL,
    max_machines integer DEFAULT 0 CONSTRAINT nn_plan__max_machines NOT NULL,
    max_devices integer DEFAULT 0 CONSTRAINT nn_plan__max_devices NOT NULL,
    is_active boolean DEFAULT true CONSTRAINT nn_plan__is_active NOT NULL,
    sort_order smallint DEFAULT 0 CONSTRAINT nn_plan__sort_order NOT NULL,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_plan__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_plan__updated_at NOT NULL,
    CONSTRAINT ck_plan__max_devices CHECK ((max_devices >= 0)),
    CONSTRAINT ck_plan__max_locations CHECK ((max_locations >= 0)),
    CONSTRAINT ck_plan__max_machines CHECK ((max_machines >= 0)),
    CONSTRAINT ck_plan__max_users CHECK ((max_users >= 0))
);

--
-- plan_module
--
CREATE TABLE erp.plan_module (
    plan_id bigint CONSTRAINT nn_plan_module__plan_id NOT NULL,
    module_id bigint CONSTRAINT nn_plan_module__module_id NOT NULL
);

--
-- plastic_preset
--
CREATE TABLE erp.plastic_preset (
    id bigint CONSTRAINT nn_plastic_preset__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_plastic_preset__tenant_id NOT NULL,
    name character varying(80) CONSTRAINT nn_plastic_preset__name NOT NULL,
    unit_price numeric(19,4) DEFAULT 0 CONSTRAINT nn_plastic_preset__unit_price NOT NULL,
    currency character(3) DEFAULT 'IDR'::bpchar CONSTRAINT nn_plastic_preset__currency NOT NULL,
    is_active boolean DEFAULT true CONSTRAINT nn_plastic_preset__is_active NOT NULL,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_plastic_preset__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_plastic_preset__updated_at NOT NULL,
    CONSTRAINT ck_plastic_preset__unit_price CHECK ((unit_price >= (0)::numeric))
);

ALTER TABLE ONLY erp.plastic_preset FORCE ROW LEVEL SECURITY;

--
-- pos_sale
--
CREATE TABLE erp.pos_sale (
    id bigint CONSTRAINT nn_pos_sale__id NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_pos_sale__public_id NOT NULL,
    tenant_id bigint CONSTRAINT nn_pos_sale__tenant_id NOT NULL,
    buyer_id bigint CONSTRAINT nn_pos_sale__buyer_id NOT NULL,
    sales_order_id bigint,
    sale_date date CONSTRAINT nn_pos_sale__sale_date NOT NULL,
    reference character varying(80) CONSTRAINT nn_pos_sale__reference NOT NULL,
    status character varying(12) DEFAULT 'draft'::character varying CONSTRAINT nn_pos_sale__status NOT NULL,
    notes character varying(500),
    subtotal_amount numeric(19,4) DEFAULT 0 CONSTRAINT nn_pos_sale__subtotal_amount NOT NULL,
    discount_amount numeric(19,4) DEFAULT 0 CONSTRAINT nn_pos_sale__discount_amount NOT NULL,
    tax_amount numeric(19,4) DEFAULT 0 CONSTRAINT nn_pos_sale__tax_amount NOT NULL,
    total_amount numeric(19,4) DEFAULT 0 CONSTRAINT nn_pos_sale__total_amount NOT NULL,
    currency character(3) DEFAULT 'IDR'::bpchar CONSTRAINT nn_pos_sale__currency NOT NULL,
    posted_at timestamp with time zone,
    cancelled_at timestamp with time zone,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_pos_sale__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_pos_sale__updated_at NOT NULL,
    deleted_at timestamp with time zone,
    created_by_id bigint,
    version integer DEFAULT 1 CONSTRAINT nn_pos_sale__version NOT NULL,
    CONSTRAINT ck_pos_sale__discount CHECK ((discount_amount >= (0)::numeric)),
    CONSTRAINT ck_pos_sale__status CHECK (((status)::text = ANY ((ARRAY['draft'::character varying, 'posted'::character varying, 'cancelled'::character varying, 'void'::character varying])::text[]))),
    CONSTRAINT ck_pos_sale__subtotal CHECK ((subtotal_amount >= (0)::numeric)),
    CONSTRAINT ck_pos_sale__tax CHECK ((tax_amount >= (0)::numeric)),
    CONSTRAINT ck_pos_sale__total CHECK ((total_amount >= (0)::numeric))
);

ALTER TABLE ONLY erp.pos_sale FORCE ROW LEVEL SECURITY;

--
-- pos_sale_line
--
CREATE TABLE erp.pos_sale_line (
    id bigint CONSTRAINT nn_pos_sale_line__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_pos_sale_line__tenant_id NOT NULL,
    pos_sale_id bigint CONSTRAINT nn_pos_sale_line__pos_sale_id NOT NULL,
    harvest_id bigint CONSTRAINT nn_pos_sale_line__harvest_id NOT NULL,
    quantity_kg numeric(15,4) CONSTRAINT nn_pos_sale_line__quantity_kg NOT NULL,
    price_per_kg numeric(19,4) CONSTRAINT nn_pos_sale_line__price_per_kg NOT NULL,
    discount_amount numeric(19,4) DEFAULT 0 CONSTRAINT nn_pos_sale_line__discount_amount NOT NULL,
    line_total numeric(19,4) GENERATED ALWAYS AS (((quantity_kg * price_per_kg) - discount_amount)) STORED,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_pos_sale_line__public_id NOT NULL,
    version integer DEFAULT 1 CONSTRAINT nn_pos_sale_line__version NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_pos_sale_line__updated_at NOT NULL,
    CONSTRAINT ck_pos_sale_line__discount_amount CHECK ((discount_amount >= (0)::numeric)),
    CONSTRAINT ck_pos_sale_line__discount_amount_quantity_kg_price_per_kg CHECK ((discount_amount <= (quantity_kg * price_per_kg))),
    CONSTRAINT ck_pos_sale_line__price_per_kg CHECK ((price_per_kg >= (0)::numeric)),
    CONSTRAINT ck_pos_sale_line__quantity_kg CHECK ((quantity_kg > (0)::numeric))
);

ALTER TABLE ONLY erp.pos_sale_line FORCE ROW LEVEL SECURITY;

--
-- production_phase
--
CREATE TABLE erp.production_phase (
    id bigint CONSTRAINT nn_production_phase__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_production_phase__tenant_id NOT NULL,
    code character varying(30) CONSTRAINT nn_production_phase__code NOT NULL,
    name character varying(100) CONSTRAINT nn_production_phase__name NOT NULL,
    sequence smallint DEFAULT 0 CONSTRAINT nn_production_phase__sequence NOT NULL,
    is_active boolean DEFAULT true CONSTRAINT nn_production_phase__is_active NOT NULL,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_production_phase__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_production_phase__updated_at NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_production_phase__public_id NOT NULL,
    version integer DEFAULT 1 CONSTRAINT nn_production_phase__version NOT NULL
);

ALTER TABLE ONLY erp.production_phase FORCE ROW LEVEL SECURITY;

--
-- recipe
--
CREATE TABLE erp.recipe (
    id bigint CONSTRAINT nn_recipe__id NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_recipe__public_id NOT NULL,
    tenant_id bigint CONSTRAINT nn_recipe__tenant_id NOT NULL,
    variety_id bigint,
    name character varying(120) CONSTRAINT nn_recipe__name NOT NULL,
    standard_baglog_count integer CONSTRAINT nn_recipe__standard_baglog_count NOT NULL,
    is_active boolean DEFAULT true CONSTRAINT nn_recipe__is_active NOT NULL,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_recipe__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_recipe__updated_at NOT NULL,
    deleted_at timestamp with time zone,
    version integer DEFAULT 1 CONSTRAINT nn_recipe__version NOT NULL,
    CONSTRAINT ck_recipe__standard_baglog_count CHECK ((standard_baglog_count > 0))
);

ALTER TABLE ONLY erp.recipe FORCE ROW LEVEL SECURITY;

--
-- recipe_line
--
CREATE TABLE erp.recipe_line (
    id bigint CONSTRAINT nn_recipe_line__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_recipe_line__tenant_id NOT NULL,
    version_id bigint CONSTRAINT nn_recipe_line__version_id NOT NULL,
    material_id bigint CONSTRAINT nn_recipe_line__material_id NOT NULL,
    quantity_per_baglog numeric(15,4) CONSTRAINT nn_recipe_line__quantity_per_baglog NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_recipe_line__public_id NOT NULL,
    version integer DEFAULT 1 CONSTRAINT nn_recipe_line__version NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_recipe_line__updated_at NOT NULL,
    CONSTRAINT ck_recipe_line__quantity_per_baglog CHECK ((quantity_per_baglog > (0)::numeric))
);

ALTER TABLE ONLY erp.recipe_line FORCE ROW LEVEL SECURITY;

--
-- recipe_version
--
CREATE TABLE erp.recipe_version (
    id bigint CONSTRAINT nn_recipe_version__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_recipe_version__tenant_id NOT NULL,
    recipe_id bigint CONSTRAINT nn_recipe_version__recipe_id NOT NULL,
    version_number integer CONSTRAINT nn_recipe_version__version_number NOT NULL,
    effective_from date CONSTRAINT nn_recipe_version__effective_from NOT NULL,
    effective_to date,
    standard_material_id bigint,
    note character varying(240),
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_recipe_version__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_recipe_version__updated_at NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_recipe_version__public_id NOT NULL,
    version integer DEFAULT 1 CONSTRAINT nn_recipe_version__version NOT NULL,
    CONSTRAINT ck_recipe_version__effective_to_effective_from CHECK (((effective_to IS NULL) OR (effective_to > effective_from))),
    CONSTRAINT ck_recipe_version__version_number CHECK ((version_number > 0))
);

ALTER TABLE ONLY erp.recipe_version FORCE ROW LEVEL SECURITY;

--
-- role
--
CREATE TABLE erp.role (
    id bigint CONSTRAINT nn_role__id NOT NULL,
    tenant_id bigint,
    code character varying(30) CONSTRAINT nn_role__code NOT NULL,
    name character varying(100) CONSTRAINT nn_role__name NOT NULL,
    description text,
    is_system boolean DEFAULT false CONSTRAINT nn_role__is_system NOT NULL,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_role__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_role__updated_at NOT NULL
);

ALTER TABLE ONLY erp.role FORCE ROW LEVEL SECURITY;

--
-- role_permission
--
CREATE TABLE erp.role_permission (
    role_id bigint CONSTRAINT nn_role_permission__role_id NOT NULL,
    permission_id bigint CONSTRAINT nn_role_permission__permission_id NOT NULL
);

--
-- sales_order
--
CREATE TABLE erp.sales_order (
    id bigint CONSTRAINT nn_sales_order__id NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_sales_order__public_id NOT NULL,
    tenant_id bigint CONSTRAINT nn_sales_order__tenant_id NOT NULL,
    buyer_id bigint CONSTRAINT nn_sales_order__buyer_id NOT NULL,
    order_date date CONSTRAINT nn_sales_order__order_date NOT NULL,
    reference character varying(80) CONSTRAINT nn_sales_order__reference NOT NULL,
    status character varying(20) DEFAULT 'draft'::character varying CONSTRAINT nn_sales_order__status NOT NULL,
    notes character varying(500),
    subtotal_amount numeric(19,4) DEFAULT 0 CONSTRAINT nn_sales_order__subtotal_amount NOT NULL,
    discount_amount numeric(19,4) DEFAULT 0 CONSTRAINT nn_sales_order__discount_amount NOT NULL,
    tax_amount numeric(19,4) DEFAULT 0 CONSTRAINT nn_sales_order__tax_amount NOT NULL,
    total_amount numeric(19,4) DEFAULT 0 CONSTRAINT nn_sales_order__total_amount NOT NULL,
    currency character(3) DEFAULT 'IDR'::bpchar CONSTRAINT nn_sales_order__currency NOT NULL,
    confirmed_at timestamp with time zone,
    delivered_at timestamp with time zone,
    cancelled_at timestamp with time zone,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_sales_order__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_sales_order__updated_at NOT NULL,
    deleted_at timestamp with time zone,
    created_by_id bigint,
    version integer DEFAULT 1 CONSTRAINT nn_sales_order__version NOT NULL,
    CONSTRAINT ck_sales_order__discount CHECK ((discount_amount >= (0)::numeric)),
    CONSTRAINT ck_sales_order__status CHECK (((status)::text = ANY ((ARRAY['draft'::character varying, 'confirmed'::character varying, 'partially_invoiced'::character varying, 'invoiced'::character varying, 'closed'::character varying, 'cancelled'::character varying])::text[]))),
    CONSTRAINT ck_sales_order__subtotal CHECK ((subtotal_amount >= (0)::numeric)),
    CONSTRAINT ck_sales_order__tax CHECK ((tax_amount >= (0)::numeric)),
    CONSTRAINT ck_sales_order__total CHECK ((total_amount >= (0)::numeric))
);

ALTER TABLE ONLY erp.sales_order FORCE ROW LEVEL SECURITY;

--
-- sales_order_line
--
CREATE TABLE erp.sales_order_line (
    id bigint CONSTRAINT nn_sales_order_line__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_sales_order_line__tenant_id NOT NULL,
    sales_order_id bigint CONSTRAINT nn_sales_order_line__sales_order_id NOT NULL,
    harvest_id bigint CONSTRAINT nn_sales_order_line__harvest_id NOT NULL,
    quantity_kg numeric(15,4) CONSTRAINT nn_sales_order_line__quantity_kg NOT NULL,
    price_per_kg numeric(19,4) CONSTRAINT nn_sales_order_line__price_per_kg NOT NULL,
    discount_amount numeric(19,4) DEFAULT 0 CONSTRAINT nn_sales_order_line__discount_amount NOT NULL,
    line_total numeric(19,4) GENERATED ALWAYS AS (((quantity_kg * price_per_kg) - discount_amount)) STORED,
    reserved_quantity numeric(15,4) DEFAULT 0 CONSTRAINT nn_sales_order_line__reserved_quantity NOT NULL,
    invoiced_quantity numeric(15,4) DEFAULT 0 CONSTRAINT nn_sales_order_line__invoiced_quantity NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_sales_order_line__public_id NOT NULL,
    version integer DEFAULT 1 CONSTRAINT nn_sales_order_line__version NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_sales_order_line__updated_at NOT NULL,
    CONSTRAINT ck_sales_order_line__discount_amount CHECK ((discount_amount >= (0)::numeric)),
    CONSTRAINT ck_sales_order_line__discount_amount_quantity_kg_price_per_kg CHECK ((discount_amount <= (quantity_kg * price_per_kg))),
    CONSTRAINT ck_sales_order_line__price_per_kg CHECK ((price_per_kg >= (0)::numeric)),
    CONSTRAINT ck_sales_order_line__progress CHECK (((reserved_quantity >= (0)::numeric) AND (invoiced_quantity >= (0)::numeric) AND (reserved_quantity <= quantity_kg) AND (invoiced_quantity <= quantity_kg))),
    CONSTRAINT ck_sales_order_line__quantity_kg CHECK ((quantity_kg > (0)::numeric))
);

ALTER TABLE ONLY erp.sales_order_line FORCE ROW LEVEL SECURITY;

--
-- seed_balance
--
CREATE TABLE erp.seed_balance (
    tenant_id bigint CONSTRAINT nn_seed_balance__tenant_id NOT NULL,
    seed_lot_id bigint CONSTRAINT nn_seed_balance__seed_lot_id NOT NULL,
    on_hand_quantity numeric(19,4) DEFAULT 0 CONSTRAINT nn_seed_balance__on_hand_quantity NOT NULL,
    average_unit_cost numeric(19,4) DEFAULT 0 CONSTRAINT nn_seed_balance__average_unit_cost NOT NULL,
    inventory_value numeric(19,4) DEFAULT 0 CONSTRAINT nn_seed_balance__inventory_value NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_seed_balance__updated_at NOT NULL,
    CONSTRAINT ck_seed_balance__avg_unit_cost CHECK ((average_unit_cost >= (0)::numeric)),
    CONSTRAINT ck_seed_balance__on_hand_qty CHECK ((on_hand_quantity >= (0)::numeric)),
    CONSTRAINT ck_seed_balance__total_value CHECK ((inventory_value >= (0)::numeric))
);

ALTER TABLE ONLY erp.seed_balance FORCE ROW LEVEL SECURITY;

--
-- seed_lot
--
CREATE TABLE erp.seed_lot (
    id bigint CONSTRAINT nn_seed_lot__id NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_seed_lot__public_id NOT NULL,
    tenant_id bigint CONSTRAINT nn_seed_lot__tenant_id NOT NULL,
    code character varying(40) CONSTRAINT nn_seed_lot__code NOT NULL,
    generation character varying(2) CONSTRAINT nn_seed_lot__generation NOT NULL,
    source character varying(12) CONSTRAINT nn_seed_lot__source NOT NULL,
    parent_lot_id bigint,
    recorded_on date CONSTRAINT nn_seed_lot__recorded_on NOT NULL,
    quantity integer CONSTRAINT nn_seed_lot__quantity NOT NULL,
    reject_quantity integer DEFAULT 0 CONSTRAINT nn_seed_lot__reject_quantity NOT NULL,
    output_quantity integer GENERATED ALWAYS AS ((quantity - reject_quantity)) STORED,
    total_cost numeric(19,4) DEFAULT 0 CONSTRAINT nn_seed_lot__total_cost NOT NULL,
    unit_cost numeric(19,4) DEFAULT 0 CONSTRAINT nn_seed_lot__unit_cost NOT NULL,
    supplier_name character varying(120),
    purchase_reference character varying(100),
    currency character(3) DEFAULT 'IDR'::bpchar CONSTRAINT nn_seed_lot__currency NOT NULL,
    note character varying(240),
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_seed_lot__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_seed_lot__updated_at NOT NULL,
    CONSTRAINT ck_seed_lot__check1 CHECK (((((generation)::text = 'F0'::text) AND (parent_lot_id IS NULL) AND ((source)::text = 'recorded'::text)) OR (((generation)::text = 'F1'::text) AND (parent_lot_id IS NULL) AND ((source)::text = 'purchased'::text)) OR (((generation)::text = 'F1'::text) AND (parent_lot_id IS NOT NULL) AND ((source)::text = 'produced'::text)) OR (((generation)::text = ANY ((ARRAY['F2'::character varying, 'F3'::character varying])::text[])) AND (parent_lot_id IS NULL) AND ((source)::text = 'purchased'::text)) OR (((generation)::text = ANY ((ARRAY['F2'::character varying, 'F3'::character varying])::text[])) AND (parent_lot_id IS NOT NULL) AND ((source)::text = 'produced'::text)))),
    CONSTRAINT ck_seed_lot__generation CHECK (((generation)::text = ANY ((ARRAY['F0'::character varying, 'F1'::character varying, 'F2'::character varying, 'F3'::character varying])::text[]))),
    CONSTRAINT ck_seed_lot__quantity CHECK ((quantity > 0)),
    CONSTRAINT ck_seed_lot__reject_quantity_quantity CHECK (((reject_quantity >= 0) AND (reject_quantity < quantity))),
    CONSTRAINT ck_seed_lot__source CHECK (((source)::text = ANY ((ARRAY['recorded'::character varying, 'purchased'::character varying, 'produced'::character varying])::text[]))),
    CONSTRAINT ck_seed_lot__total_cost CHECK ((total_cost >= (0)::numeric)),
    CONSTRAINT ck_seed_lot__unit_cost CHECK ((unit_cost >= (0)::numeric))
);

ALTER TABLE ONLY erp.seed_lot FORCE ROW LEVEL SECURITY;

--
-- seed_movement
--
CREATE TABLE erp.seed_movement (
    id bigint CONSTRAINT nn_seed_movement__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_seed_movement__tenant_id NOT NULL,
    seed_lot_id bigint CONSTRAINT nn_seed_movement__seed_lot_id NOT NULL,
    kind character varying(15) CONSTRAINT nn_seed_movement__kind NOT NULL,
    quantity_delta numeric(15,4) CONSTRAINT nn_seed_movement__quantity_delta NOT NULL,
    unit_cost numeric(19,4) CONSTRAINT nn_seed_movement__unit_cost NOT NULL,
    value_delta numeric(19,4) CONSTRAINT nn_seed_movement__value_delta NOT NULL,
    inoculation_batch_id bigint,
    reversal_of_id bigint,
    note character varying(240),
    recorded_at timestamp with time zone DEFAULT now() CONSTRAINT nn_seed_movement__recorded_at NOT NULL,
    created_by_id bigint,
    CONSTRAINT ck_seed_movement__kind CHECK (((kind)::text = ANY ((ARRAY['opening'::character varying, 'purchase'::character varying, 'production'::character varying, 'adjustment_in'::character varying, 'consumption'::character varying, 'adjustment_out'::character varying, 'reversal'::character varying])::text[]))),
    CONSTRAINT ck_seed_movement__kind_quantity_delta CHECK (((((kind)::text = ANY ((ARRAY['opening'::character varying, 'purchase'::character varying, 'production'::character varying, 'adjustment_in'::character varying])::text[])) AND (quantity_delta > (0)::numeric)) OR (((kind)::text = ANY ((ARRAY['consumption'::character varying, 'adjustment_out'::character varying])::text[])) AND (quantity_delta < (0)::numeric)) OR ((kind)::text = 'reversal'::text))),
    CONSTRAINT ck_seed_movement__quantity_delta CHECK ((quantity_delta <> (0)::numeric)),
    CONSTRAINT ck_seed_movement__unit_cost CHECK ((unit_cost >= (0)::numeric))
);

ALTER TABLE ONLY erp.seed_movement FORCE ROW LEVEL SECURITY;

--
-- seed_production_material
--
CREATE TABLE erp.seed_production_material (
    id bigint CONSTRAINT nn_seed_production_material__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_seed_production_material__tenant_id NOT NULL,
    run_id bigint CONSTRAINT nn_seed_production_material__run_id NOT NULL,
    material_id bigint CONSTRAINT nn_seed_production_material__material_id NOT NULL,
    quantity numeric(15,4) CONSTRAINT nn_seed_production_material__quantity NOT NULL,
    unit_cost numeric(19,4) CONSTRAINT nn_seed_production_material__unit_cost NOT NULL,
    line_total numeric(19,4) GENERATED ALWAYS AS ((quantity * unit_cost)) STORED,
    CONSTRAINT ck_seed_production_material__qty CHECK ((quantity > (0)::numeric)),
    CONSTRAINT ck_seed_production_material__unit_cost CHECK ((unit_cost >= (0)::numeric))
);

ALTER TABLE ONLY erp.seed_production_material FORCE ROW LEVEL SECURITY;

--
-- seed_production_run
--
CREATE TABLE erp.seed_production_run (
    id bigint CONSTRAINT nn_seed_production_run__id NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_seed_production_run__public_id NOT NULL,
    tenant_id bigint CONSTRAINT nn_seed_production_run__tenant_id NOT NULL,
    code character varying(40) CONSTRAINT nn_seed_production_run__code NOT NULL,
    production_date date CONSTRAINT nn_seed_production_run__production_date NOT NULL,
    input_bottles numeric(15,4) CONSTRAINT nn_seed_production_run__input_bottles NOT NULL,
    material_cost numeric(19,4) DEFAULT 0 CONSTRAINT nn_seed_production_run__material_cost NOT NULL,
    sterilization_cost numeric(19,4) DEFAULT 0 CONSTRAINT nn_seed_production_run__sterilization_cost NOT NULL,
    total_cost numeric(19,4) GENERATED ALWAYS AS ((material_cost + sterilization_cost)) STORED,
    source_lot_id bigint CONSTRAINT nn_seed_production_run__source_lot_id NOT NULL,
    output_lot_id bigint CONSTRAINT nn_seed_production_run__output_lot_id NOT NULL,
    currency character(3) DEFAULT 'IDR'::bpchar CONSTRAINT nn_seed_production_run__currency NOT NULL,
    status character varying(12) DEFAULT 'draft'::character varying CONSTRAINT nn_seed_production_run__status NOT NULL,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_seed_production_run__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_seed_production_run__updated_at NOT NULL,
    CONSTRAINT ck_seed_production_run__input_bottles CHECK ((input_bottles > (0)::numeric)),
    CONSTRAINT ck_seed_production_run__material_cost CHECK ((material_cost >= (0)::numeric)),
    CONSTRAINT ck_seed_production_run__status CHECK (((status)::text = ANY ((ARRAY['draft'::character varying, 'running'::character varying, 'completed'::character varying, 'cancelled'::character varying])::text[]))),
    CONSTRAINT ck_seed_production_run__sterilization_cost CHECK ((sterilization_cost >= (0)::numeric))
);

ALTER TABLE ONLY erp.seed_production_run FORCE ROW LEVEL SECURITY;

--
-- sensor
--
CREATE TABLE erp.sensor (
    id bigint CONSTRAINT nn_sensor__id NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_sensor__public_id NOT NULL,
    tenant_id bigint CONSTRAINT nn_sensor__tenant_id NOT NULL,
    device_id bigint CONSTRAINT nn_sensor__device_id NOT NULL,
    name character varying(100) CONSTRAINT nn_sensor__name NOT NULL,
    sensor_type character varying(20) CONSTRAINT nn_sensor__sensor_type NOT NULL,
    unit_label character varying(20) CONSTRAINT nn_sensor__unit_label NOT NULL,
    min_threshold numeric(15,4),
    max_threshold numeric(15,4),
    is_active boolean DEFAULT true CONSTRAINT nn_sensor__is_active NOT NULL,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_sensor__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_sensor__updated_at NOT NULL,
    deleted_at timestamp with time zone,
    CONSTRAINT ck_sensor__min_threshold_max_threshold CHECK (((min_threshold IS NULL) OR (max_threshold IS NULL) OR (min_threshold < max_threshold))),
    CONSTRAINT ck_sensor__sensor_type CHECK (((sensor_type)::text = ANY ((ARRAY['temperature'::character varying, 'humidity'::character varying, 'co2'::character varying, 'light'::character varying, 'soil_moisture'::character varying, 'water_level'::character varying, 'ph'::character varying, 'other'::character varying])::text[])))
);

ALTER TABLE ONLY erp.sensor FORCE ROW LEVEL SECURITY;

--
-- sensor_reading
--
CREATE TABLE erp.sensor_reading (
    id bigint CONSTRAINT nn_sensor_reading__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_sensor_reading__tenant_id NOT NULL,
    sensor_id bigint CONSTRAINT nn_sensor_reading__sensor_id NOT NULL,
    value numeric(12,4) CONSTRAINT nn_sensor_reading__value NOT NULL,
    recorded_at timestamp with time zone CONSTRAINT nn_sensor_reading__recorded_at NOT NULL,
    quality smallint DEFAULT 0 CONSTRAINT nn_sensor_reading__quality NOT NULL
)
PARTITION BY RANGE (recorded_at);

ALTER TABLE ONLY erp.sensor_reading FORCE ROW LEVEL SECURITY;

--
-- sensor_reading_2026_11
--
CREATE TABLE erp.sensor_reading_2026_11 (
    id bigint CONSTRAINT nn_sensor_reading__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_sensor_reading__tenant_id NOT NULL,
    sensor_id bigint CONSTRAINT nn_sensor_reading__sensor_id NOT NULL,
    value numeric(12,4) CONSTRAINT nn_sensor_reading__value NOT NULL,
    recorded_at timestamp with time zone CONSTRAINT nn_sensor_reading__recorded_at NOT NULL,
    quality smallint DEFAULT 0 CONSTRAINT nn_sensor_reading__quality NOT NULL
);

ALTER TABLE ONLY erp.sensor_reading_2026_11 FORCE ROW LEVEL SECURITY;

--
-- sensor_reading_2026_12
--
CREATE TABLE erp.sensor_reading_2026_12 (
    id bigint CONSTRAINT nn_sensor_reading__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_sensor_reading__tenant_id NOT NULL,
    sensor_id bigint CONSTRAINT nn_sensor_reading__sensor_id NOT NULL,
    value numeric(12,4) CONSTRAINT nn_sensor_reading__value NOT NULL,
    recorded_at timestamp with time zone CONSTRAINT nn_sensor_reading__recorded_at NOT NULL,
    quality smallint DEFAULT 0 CONSTRAINT nn_sensor_reading__quality NOT NULL
);

ALTER TABLE ONLY erp.sensor_reading_2026_12 FORCE ROW LEVEL SECURITY;

--
-- sensor_reading_2027_01
--
CREATE TABLE erp.sensor_reading_2027_01 (
    id bigint CONSTRAINT nn_sensor_reading__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_sensor_reading__tenant_id NOT NULL,
    sensor_id bigint CONSTRAINT nn_sensor_reading__sensor_id NOT NULL,
    value numeric(12,4) CONSTRAINT nn_sensor_reading__value NOT NULL,
    recorded_at timestamp with time zone CONSTRAINT nn_sensor_reading__recorded_at NOT NULL,
    quality smallint DEFAULT 0 CONSTRAINT nn_sensor_reading__quality NOT NULL
);

ALTER TABLE ONLY erp.sensor_reading_2027_01 FORCE ROW LEVEL SECURITY;

--
-- sensor_reading_2027_02
--
CREATE TABLE erp.sensor_reading_2027_02 (
    id bigint CONSTRAINT nn_sensor_reading__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_sensor_reading__tenant_id NOT NULL,
    sensor_id bigint CONSTRAINT nn_sensor_reading__sensor_id NOT NULL,
    value numeric(12,4) CONSTRAINT nn_sensor_reading__value NOT NULL,
    recorded_at timestamp with time zone CONSTRAINT nn_sensor_reading__recorded_at NOT NULL,
    quality smallint DEFAULT 0 CONSTRAINT nn_sensor_reading__quality NOT NULL
);

ALTER TABLE ONLY erp.sensor_reading_2027_02 FORCE ROW LEVEL SECURITY;

--
-- sensor_reading_2027_03
--
CREATE TABLE erp.sensor_reading_2027_03 (
    id bigint CONSTRAINT nn_sensor_reading__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_sensor_reading__tenant_id NOT NULL,
    sensor_id bigint CONSTRAINT nn_sensor_reading__sensor_id NOT NULL,
    value numeric(12,4) CONSTRAINT nn_sensor_reading__value NOT NULL,
    recorded_at timestamp with time zone CONSTRAINT nn_sensor_reading__recorded_at NOT NULL,
    quality smallint DEFAULT 0 CONSTRAINT nn_sensor_reading__quality NOT NULL
);

ALTER TABLE ONLY erp.sensor_reading_2027_03 FORCE ROW LEVEL SECURITY;

--
-- sensor_reading_2027_04
--
CREATE TABLE erp.sensor_reading_2027_04 (
    id bigint CONSTRAINT nn_sensor_reading__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_sensor_reading__tenant_id NOT NULL,
    sensor_id bigint CONSTRAINT nn_sensor_reading__sensor_id NOT NULL,
    value numeric(12,4) CONSTRAINT nn_sensor_reading__value NOT NULL,
    recorded_at timestamp with time zone CONSTRAINT nn_sensor_reading__recorded_at NOT NULL,
    quality smallint DEFAULT 0 CONSTRAINT nn_sensor_reading__quality NOT NULL
);

ALTER TABLE ONLY erp.sensor_reading_2027_04 FORCE ROW LEVEL SECURITY;

--
-- sensor_reading_2027_05
--
CREATE TABLE erp.sensor_reading_2027_05 (
    id bigint CONSTRAINT nn_sensor_reading__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_sensor_reading__tenant_id NOT NULL,
    sensor_id bigint CONSTRAINT nn_sensor_reading__sensor_id NOT NULL,
    value numeric(12,4) CONSTRAINT nn_sensor_reading__value NOT NULL,
    recorded_at timestamp with time zone CONSTRAINT nn_sensor_reading__recorded_at NOT NULL,
    quality smallint DEFAULT 0 CONSTRAINT nn_sensor_reading__quality NOT NULL
);

ALTER TABLE ONLY erp.sensor_reading_2027_05 FORCE ROW LEVEL SECURITY;

--
-- sensor_reading_2027_06
--
CREATE TABLE erp.sensor_reading_2027_06 (
    id bigint CONSTRAINT nn_sensor_reading__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_sensor_reading__tenant_id NOT NULL,
    sensor_id bigint CONSTRAINT nn_sensor_reading__sensor_id NOT NULL,
    value numeric(12,4) CONSTRAINT nn_sensor_reading__value NOT NULL,
    recorded_at timestamp with time zone CONSTRAINT nn_sensor_reading__recorded_at NOT NULL,
    quality smallint DEFAULT 0 CONSTRAINT nn_sensor_reading__quality NOT NULL
);

ALTER TABLE ONLY erp.sensor_reading_2027_06 FORCE ROW LEVEL SECURITY;

--
-- sensor_reading_2027_07
--
CREATE TABLE erp.sensor_reading_2027_07 (
    id bigint CONSTRAINT nn_sensor_reading__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_sensor_reading__tenant_id NOT NULL,
    sensor_id bigint CONSTRAINT nn_sensor_reading__sensor_id NOT NULL,
    value numeric(12,4) CONSTRAINT nn_sensor_reading__value NOT NULL,
    recorded_at timestamp with time zone CONSTRAINT nn_sensor_reading__recorded_at NOT NULL,
    quality smallint DEFAULT 0 CONSTRAINT nn_sensor_reading__quality NOT NULL
);

ALTER TABLE ONLY erp.sensor_reading_2027_07 FORCE ROW LEVEL SECURITY;

--
-- sensor_reading_2027_08
--
CREATE TABLE erp.sensor_reading_2027_08 (
    id bigint CONSTRAINT nn_sensor_reading__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_sensor_reading__tenant_id NOT NULL,
    sensor_id bigint CONSTRAINT nn_sensor_reading__sensor_id NOT NULL,
    value numeric(12,4) CONSTRAINT nn_sensor_reading__value NOT NULL,
    recorded_at timestamp with time zone CONSTRAINT nn_sensor_reading__recorded_at NOT NULL,
    quality smallint DEFAULT 0 CONSTRAINT nn_sensor_reading__quality NOT NULL
);

ALTER TABLE ONLY erp.sensor_reading_2027_08 FORCE ROW LEVEL SECURITY;

--
-- sensor_reading_2027_09
--
CREATE TABLE erp.sensor_reading_2027_09 (
    id bigint CONSTRAINT nn_sensor_reading__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_sensor_reading__tenant_id NOT NULL,
    sensor_id bigint CONSTRAINT nn_sensor_reading__sensor_id NOT NULL,
    value numeric(12,4) CONSTRAINT nn_sensor_reading__value NOT NULL,
    recorded_at timestamp with time zone CONSTRAINT nn_sensor_reading__recorded_at NOT NULL,
    quality smallint DEFAULT 0 CONSTRAINT nn_sensor_reading__quality NOT NULL
);

ALTER TABLE ONLY erp.sensor_reading_2027_09 FORCE ROW LEVEL SECURITY;

--
-- sensor_reading_2027_10
--
CREATE TABLE erp.sensor_reading_2027_10 (
    id bigint CONSTRAINT nn_sensor_reading__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_sensor_reading__tenant_id NOT NULL,
    sensor_id bigint CONSTRAINT nn_sensor_reading__sensor_id NOT NULL,
    value numeric(12,4) CONSTRAINT nn_sensor_reading__value NOT NULL,
    recorded_at timestamp with time zone CONSTRAINT nn_sensor_reading__recorded_at NOT NULL,
    quality smallint DEFAULT 0 CONSTRAINT nn_sensor_reading__quality NOT NULL
);

ALTER TABLE ONLY erp.sensor_reading_2027_10 FORCE ROW LEVEL SECURITY;

--
-- sensor_reading_2027_11
--
CREATE TABLE erp.sensor_reading_2027_11 (
    id bigint CONSTRAINT nn_sensor_reading__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_sensor_reading__tenant_id NOT NULL,
    sensor_id bigint CONSTRAINT nn_sensor_reading__sensor_id NOT NULL,
    value numeric(12,4) CONSTRAINT nn_sensor_reading__value NOT NULL,
    recorded_at timestamp with time zone CONSTRAINT nn_sensor_reading__recorded_at NOT NULL,
    quality smallint DEFAULT 0 CONSTRAINT nn_sensor_reading__quality NOT NULL
);

ALTER TABLE ONLY erp.sensor_reading_2027_11 FORCE ROW LEVEL SECURITY;

--
-- sensor_reading_hourly
--
CREATE TABLE erp.sensor_reading_hourly (
    tenant_id bigint CONSTRAINT nn_sensor_reading_hourly__tenant_id NOT NULL,
    sensor_id bigint CONSTRAINT nn_sensor_reading_hourly__sensor_id NOT NULL,
    bucket_hour timestamp with time zone CONSTRAINT nn_sensor_reading_hourly__bucket_hour NOT NULL,
    avg_value numeric(12,4) CONSTRAINT nn_sensor_reading_hourly__avg_value NOT NULL,
    min_value numeric(12,4) CONSTRAINT nn_sensor_reading_hourly__min_value NOT NULL,
    max_value numeric(12,4) CONSTRAINT nn_sensor_reading_hourly__max_value NOT NULL,
    sample_count integer CONSTRAINT nn_sensor_reading_hourly__sample_count NOT NULL
);

ALTER TABLE ONLY erp.sensor_reading_hourly FORCE ROW LEVEL SECURITY;

--
-- sterilization_input
--
CREATE TABLE erp.sterilization_input (
    id bigint CONSTRAINT nn_sterilization_input__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_sterilization_input__tenant_id NOT NULL,
    run_id bigint CONSTRAINT nn_sterilization_input__run_id NOT NULL,
    source_lot_id bigint CONSTRAINT nn_sterilization_input__source_lot_id NOT NULL,
    quantity integer CONSTRAINT nn_sterilization_input__quantity NOT NULL,
    unit_cost numeric(19,4) CONSTRAINT nn_sterilization_input__unit_cost NOT NULL,
    total_cost numeric(19,4) GENERATED ALWAYS AS (((quantity)::numeric * unit_cost)) STORED,
    CONSTRAINT ck_sterilization_input__qty CHECK ((quantity > 0)),
    CONSTRAINT ck_sterilization_input__unit_cost CHECK ((unit_cost >= (0)::numeric))
);

ALTER TABLE ONLY erp.sterilization_input FORCE ROW LEVEL SECURITY;

--
-- sterilization_run
--
CREATE TABLE erp.sterilization_run (
    id bigint CONSTRAINT nn_sterilization_run__id NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_sterilization_run__public_id NOT NULL,
    tenant_id bigint CONSTRAINT nn_sterilization_run__tenant_id NOT NULL,
    code character varying(30) CONSTRAINT nn_sterilization_run__code NOT NULL,
    run_date date CONSTRAINT nn_sterilization_run__run_date NOT NULL,
    capacity integer CONSTRAINT nn_sterilization_run__capacity NOT NULL,
    input_quantity integer CONSTRAINT nn_sterilization_run__input_quantity NOT NULL,
    reject_quantity integer DEFAULT 0 CONSTRAINT nn_sterilization_run__reject_quantity NOT NULL,
    output_quantity integer GENERATED ALWAYS AS ((input_quantity - reject_quantity)) STORED,
    material_overhead numeric(19,4) DEFAULT 0 CONSTRAINT nn_sterilization_run__material_overhead NOT NULL,
    machine_overhead numeric(19,4) DEFAULT 0 CONSTRAINT nn_sterilization_run__machine_overhead NOT NULL,
    total_cost numeric(19,4) DEFAULT 0 CONSTRAINT nn_sterilization_run__total_cost NOT NULL,
    unit_cost numeric(19,4) GENERATED ALWAYS AS (
CASE
    WHEN ((input_quantity - reject_quantity) > 0) THEN (total_cost / ((input_quantity - reject_quantity))::numeric)
    ELSE (0)::numeric
END) STORED,
    loss_memo numeric(19,4) DEFAULT 0 CONSTRAINT nn_sterilization_run__loss_memo NOT NULL,
    output_lot_id bigint CONSTRAINT nn_sterilization_run__output_lot_id NOT NULL,
    currency character(3) DEFAULT 'IDR'::bpchar CONSTRAINT nn_sterilization_run__currency NOT NULL,
    status character varying(12) DEFAULT 'draft'::character varying CONSTRAINT nn_sterilization_run__status NOT NULL,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_sterilization_run__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_sterilization_run__updated_at NOT NULL,
    CONSTRAINT ck_sterilization_run__capacity CHECK ((capacity > 0)),
    CONSTRAINT ck_sterilization_run__check1 CHECK (((reject_quantity >= 0) AND (reject_quantity < input_quantity))),
    CONSTRAINT ck_sterilization_run__input_quantity_capacity CHECK (((input_quantity > 0) AND (input_quantity <= capacity))),
    CONSTRAINT ck_sterilization_run__loss_memo CHECK ((loss_memo >= (0)::numeric)),
    CONSTRAINT ck_sterilization_run__machine_overhead CHECK ((machine_overhead >= (0)::numeric)),
    CONSTRAINT ck_sterilization_run__material_overhead CHECK ((material_overhead >= (0)::numeric)),
    CONSTRAINT ck_sterilization_run__status CHECK (((status)::text = ANY ((ARRAY['draft'::character varying, 'running'::character varying, 'completed'::character varying, 'cancelled'::character varying])::text[]))),
    CONSTRAINT ck_sterilization_run__total_cost CHECK ((total_cost >= (0)::numeric))
);

ALTER TABLE ONLY erp.sterilization_run FORCE ROW LEVEL SECURITY;

--
-- stock_allocation
--
CREATE TABLE erp.stock_allocation (
    id bigint CONSTRAINT nn_stock_allocation__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_stock_allocation__tenant_id NOT NULL,
    harvest_id bigint CONSTRAINT nn_stock_allocation__harvest_id NOT NULL,
    ref_type character varying(24) CONSTRAINT nn_stock_allocation__ref_type NOT NULL,
    ref_id bigint CONSTRAINT nn_stock_allocation__ref_id NOT NULL,
    ref_line_id bigint CONSTRAINT nn_stock_allocation__ref_line_id NOT NULL,
    quantity_kg numeric(15,4) CONSTRAINT nn_stock_allocation__quantity_kg NOT NULL,
    consumed_quantity numeric(15,4) DEFAULT 0 CONSTRAINT nn_stock_allocation__consumed_quantity NOT NULL,
    state character varying(10) DEFAULT 'active'::character varying CONSTRAINT nn_stock_allocation__state NOT NULL,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_stock_allocation__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_stock_allocation__updated_at NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_stock_allocation__public_id NOT NULL,
    version integer DEFAULT 1 CONSTRAINT nn_stock_allocation__version NOT NULL,
    CONSTRAINT ck_stock_allocation__consumed CHECK ((consumed_quantity <= quantity_kg)),
    CONSTRAINT ck_stock_allocation__consumed_quantity CHECK ((consumed_quantity >= (0)::numeric)),
    CONSTRAINT ck_stock_allocation__quantity_kg CHECK ((quantity_kg > (0)::numeric)),
    CONSTRAINT ck_stock_allocation__ref_type CHECK (((ref_type)::text = ANY ((ARRAY['sales_order_line'::character varying, 'delivery_line'::character varying])::text[]))),
    CONSTRAINT ck_stock_allocation__state CHECK (((state)::text = ANY ((ARRAY['active'::character varying, 'consumed'::character varying, 'released'::character varying])::text[])))
);

ALTER TABLE ONLY erp.stock_allocation FORCE ROW LEVEL SECURITY;

--
-- subscription
--
CREATE TABLE erp.subscription (
    id bigint CONSTRAINT nn_subscription__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_subscription__tenant_id NOT NULL,
    plan_id bigint CONSTRAINT nn_subscription__plan_id NOT NULL,
    status character varying(20) CONSTRAINT nn_subscription__status NOT NULL,
    started_at timestamp with time zone DEFAULT now() CONSTRAINT nn_subscription__started_at NOT NULL,
    expires_at timestamp with time zone,
    trial_ends_at timestamp with time zone,
    cancelled_at timestamp with time zone,
    auto_renew boolean DEFAULT false CONSTRAINT nn_subscription__auto_renew NOT NULL,
    currency character(3) DEFAULT 'IDR'::bpchar CONSTRAINT nn_subscription__currency NOT NULL,
    billing_provider character varying(20),
    external_id character varying(100),
    external_customer_id character varying(100),
    override_max_users integer,
    override_max_locations integer,
    override_max_machines integer,
    override_max_devices integer,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_subscription__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_subscription__updated_at NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_subscription__public_id NOT NULL,
    version integer DEFAULT 1 CONSTRAINT nn_subscription__version NOT NULL,
    CONSTRAINT ck_subscription__billing_provider CHECK (((billing_provider IS NULL) OR ((billing_provider)::text = ANY ((ARRAY['stripe'::character varying, 'midtrans'::character varying, 'xendit'::character varying, 'manual'::character varying])::text[])))),
    CONSTRAINT ck_subscription__expires_at_started_at CHECK (((expires_at IS NULL) OR (expires_at > started_at))),
    CONSTRAINT ck_subscription__status CHECK (((status)::text = ANY ((ARRAY['trialing'::character varying, 'active'::character varying, 'past_due'::character varying, 'cancelled'::character varying, 'expired'::character varying])::text[])))
);

ALTER TABLE ONLY erp.subscription FORCE ROW LEVEL SECURITY;

--
-- supplier
--
CREATE TABLE erp.supplier (
    id bigint CONSTRAINT nn_supplier__id NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_supplier__public_id NOT NULL,
    tenant_id bigint CONSTRAINT nn_supplier__tenant_id NOT NULL,
    name character varying(120) CONSTRAINT nn_supplier__name NOT NULL,
    contact character varying(160),
    phone character varying(30),
    email character varying(254),
    address text,
    notes text,
    is_active boolean DEFAULT true CONSTRAINT nn_supplier__is_active NOT NULL,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_supplier__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_supplier__updated_at NOT NULL,
    deleted_at timestamp with time zone,
    version integer DEFAULT 1 CONSTRAINT nn_supplier__version NOT NULL
);

ALTER TABLE ONLY erp.supplier FORCE ROW LEVEL SECURITY;

--
-- sync_change_log
--
CREATE TABLE erp.sync_change_log (
    server_seq bigint CONSTRAINT nn_sync_change_log__server_seq NOT NULL,
    tenant_id bigint CONSTRAINT nn_sync_change_log__tenant_id NOT NULL,
    entity_type character varying(60) CONSTRAINT nn_sync_change_log__entity_type NOT NULL,
    entity_id bigint CONSTRAINT nn_sync_change_log__entity_id NOT NULL,
    operation character varying(8) CONSTRAINT nn_sync_change_log__operation NOT NULL,
    payload jsonb CONSTRAINT nn_sync_change_log__payload NOT NULL,
    changed_at timestamp with time zone DEFAULT now() CONSTRAINT nn_sync_change_log__changed_at NOT NULL,
    changed_by_id bigint,
    CONSTRAINT ck_sync_change_log__operation CHECK (((operation)::text = ANY ((ARRAY['insert'::character varying, 'update'::character varying, 'delete'::character varying])::text[])))
);

ALTER TABLE ONLY erp.sync_change_log FORCE ROW LEVEL SECURITY;

--
-- tenant
--
CREATE TABLE erp.tenant (
    id bigint CONSTRAINT nn_tenant__id NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_tenant__public_id NOT NULL,
    slug character varying(50) CONSTRAINT nn_tenant__slug NOT NULL,
    name character varying(120) CONSTRAINT nn_tenant__name NOT NULL,
    status character varying(12) DEFAULT 'pending'::character varying CONSTRAINT nn_tenant__status NOT NULL,
    accent_color character varying(9) DEFAULT '#2563eb'::character varying CONSTRAINT nn_tenant__accent_color NOT NULL,
    logo_url character varying(500),
    address text,
    phone character varying(30),
    email character varying(254),
    timezone character varying(50) DEFAULT 'Asia/Jakarta'::character varying CONSTRAINT nn_tenant__timezone NOT NULL,
    currency character(3) DEFAULT 'IDR'::bpchar CONSTRAINT nn_tenant__currency NOT NULL,
    locale character varying(10) DEFAULT 'id-ID'::character varying CONSTRAINT nn_tenant__locale NOT NULL,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_tenant__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_tenant__updated_at NOT NULL,
    deleted_at timestamp with time zone,
    version integer DEFAULT 1 CONSTRAINT nn_tenant__version NOT NULL,
    CONSTRAINT ck_tenant__accent_color CHECK (((accent_color)::text ~ '^#[0-9A-Fa-f]{6}([0-9A-Fa-f]{2})?$'::text)),
    CONSTRAINT ck_tenant__email CHECK (((email IS NULL) OR ((email)::text ~* '^[^@\s]+@[^@\s]+\.[^@\s]+$'::text))),
    CONSTRAINT ck_tenant__phone CHECK (((phone IS NULL) OR ((phone)::text ~ '^\+?[0-9 \-]{8,20}$'::text))),
    CONSTRAINT ck_tenant__status CHECK (((status)::text = ANY ((ARRAY['pending'::character varying, 'approved'::character varying, 'rejected'::character varying, 'suspended'::character varying, 'archived'::character varying])::text[])))
);

--
-- uom
--
CREATE TABLE erp.uom (
    id bigint CONSTRAINT nn_uom__id NOT NULL,
    tenant_id bigint CONSTRAINT nn_uom__tenant_id NOT NULL,
    code character varying(20) CONSTRAINT nn_uom__code NOT NULL,
    name character varying(60) CONSTRAINT nn_uom__name NOT NULL,
    base_uom_id bigint,
    factor numeric(19,6) DEFAULT 1 CONSTRAINT nn_uom__factor NOT NULL,
    is_active boolean DEFAULT true CONSTRAINT nn_uom__is_active NOT NULL,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_uom__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_uom__updated_at NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_uom__public_id NOT NULL,
    version integer DEFAULT 1 CONSTRAINT nn_uom__version NOT NULL,
    CONSTRAINT ck_uom__factor CHECK ((factor > (0)::numeric)),
    CONSTRAINT ck_uom__not_self CHECK (((base_uom_id IS NULL) OR (base_uom_id <> id)))
);

ALTER TABLE ONLY erp.uom FORCE ROW LEVEL SECURITY;

--
-- user_profile
--
CREATE TABLE erp.user_profile (
    user_id bigint CONSTRAINT nn_user_profile__user_id NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_user_profile__public_id NOT NULL,
    phone character varying(30),
    is_email_verified boolean DEFAULT false CONSTRAINT nn_user_profile__is_email_verified NOT NULL,
    email_verified_at timestamp with time zone,
    last_password_change timestamp with time zone,
    failed_login_count smallint DEFAULT 0 CONSTRAINT nn_user_profile__failed_login_count NOT NULL,
    locked_until timestamp with time zone,
    theme character varying(20) DEFAULT 'system'::character varying CONSTRAINT nn_user_profile__theme NOT NULL,
    locale character varying(10) DEFAULT 'id-ID'::character varying CONSTRAINT nn_user_profile__locale NOT NULL,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_user_profile__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_user_profile__updated_at NOT NULL,
    version integer DEFAULT 1 CONSTRAINT nn_user_profile__version NOT NULL,
    CONSTRAINT ck_user_profile__phone CHECK (((phone IS NULL) OR ((phone)::text ~ '^\+?[0-9 \-]{8,20}$'::text))),
    CONSTRAINT ck_user_profile__theme CHECK (((theme)::text = ANY ((ARRAY['light'::character varying, 'dark'::character varying, 'system'::character varying, 'high-contrast'::character varying])::text[])))
);

--
-- user_role
--
CREATE TABLE erp.user_role (
    user_id bigint CONSTRAINT nn_user_role__user_id NOT NULL,
    role_id bigint CONSTRAINT nn_user_role__role_id NOT NULL,
    tenant_id bigint CONSTRAINT nn_user_role__tenant_id NOT NULL,
    granted_at timestamp with time zone DEFAULT now() CONSTRAINT nn_user_role__granted_at NOT NULL,
    granted_by_id bigint
);

ALTER TABLE ONLY erp.user_role FORCE ROW LEVEL SECURITY;

--
-- variety
--
CREATE TABLE erp.variety (
    id bigint CONSTRAINT nn_variety__id NOT NULL,
    public_id uuid DEFAULT gen_random_uuid() CONSTRAINT nn_variety__public_id NOT NULL,
    tenant_id bigint CONSTRAINT nn_variety__tenant_id NOT NULL,
    name character varying(80) CONSTRAINT nn_variety__name NOT NULL,
    description text,
    is_active boolean DEFAULT true CONSTRAINT nn_variety__is_active NOT NULL,
    created_at timestamp with time zone DEFAULT now() CONSTRAINT nn_variety__created_at NOT NULL,
    updated_at timestamp with time zone DEFAULT now() CONSTRAINT nn_variety__updated_at NOT NULL,
    deleted_at timestamp with time zone,
    version integer DEFAULT 1 CONSTRAINT nn_variety__version NOT NULL
);

ALTER TABLE ONLY erp.variety FORCE ROW LEVEL SECURITY;

--
-- audit_log_2026_11
--
ALTER TABLE ONLY erp.audit_log ATTACH PARTITION erp.audit_log_2026_11 FOR VALUES FROM ('2026-11-01 00:00:00+07') TO ('2026-12-01 00:00:00+07');

--
-- audit_log_2026_12
--
ALTER TABLE ONLY erp.audit_log ATTACH PARTITION erp.audit_log_2026_12 FOR VALUES FROM ('2026-12-01 00:00:00+07') TO ('2027-01-01 00:00:00+07');

--
-- audit_log_2027_01
--
ALTER TABLE ONLY erp.audit_log ATTACH PARTITION erp.audit_log_2027_01 FOR VALUES FROM ('2027-01-01 00:00:00+07') TO ('2027-02-01 00:00:00+07');

--
-- audit_log_2027_02
--
ALTER TABLE ONLY erp.audit_log ATTACH PARTITION erp.audit_log_2027_02 FOR VALUES FROM ('2027-02-01 00:00:00+07') TO ('2027-03-01 00:00:00+07');

--
-- audit_log_2027_03
--
ALTER TABLE ONLY erp.audit_log ATTACH PARTITION erp.audit_log_2027_03 FOR VALUES FROM ('2027-03-01 00:00:00+07') TO ('2027-04-01 00:00:00+07');

--
-- audit_log_2027_04
--
ALTER TABLE ONLY erp.audit_log ATTACH PARTITION erp.audit_log_2027_04 FOR VALUES FROM ('2027-04-01 00:00:00+07') TO ('2027-05-01 00:00:00+07');

--
-- audit_log_2027_05
--
ALTER TABLE ONLY erp.audit_log ATTACH PARTITION erp.audit_log_2027_05 FOR VALUES FROM ('2027-05-01 00:00:00+07') TO ('2027-06-01 00:00:00+07');

--
-- audit_log_2027_06
--
ALTER TABLE ONLY erp.audit_log ATTACH PARTITION erp.audit_log_2027_06 FOR VALUES FROM ('2027-06-01 00:00:00+07') TO ('2027-07-01 00:00:00+07');

--
-- audit_log_2027_07
--
ALTER TABLE ONLY erp.audit_log ATTACH PARTITION erp.audit_log_2027_07 FOR VALUES FROM ('2027-07-01 00:00:00+07') TO ('2027-08-01 00:00:00+07');

--
-- audit_log_2027_08
--
ALTER TABLE ONLY erp.audit_log ATTACH PARTITION erp.audit_log_2027_08 FOR VALUES FROM ('2027-08-01 00:00:00+07') TO ('2027-09-01 00:00:00+07');

--
-- audit_log_2027_09
--
ALTER TABLE ONLY erp.audit_log ATTACH PARTITION erp.audit_log_2027_09 FOR VALUES FROM ('2027-09-01 00:00:00+07') TO ('2027-10-01 00:00:00+07');

--
-- audit_log_2027_10
--
ALTER TABLE ONLY erp.audit_log ATTACH PARTITION erp.audit_log_2027_10 FOR VALUES FROM ('2027-10-01 00:00:00+07') TO ('2027-11-01 00:00:00+07');

--
-- audit_log_2027_11
--
ALTER TABLE ONLY erp.audit_log ATTACH PARTITION erp.audit_log_2027_11 FOR VALUES FROM ('2027-11-01 00:00:00+07') TO ('2027-12-01 00:00:00+07');

--
-- sensor_reading_2026_11
--
ALTER TABLE ONLY erp.sensor_reading ATTACH PARTITION erp.sensor_reading_2026_11 FOR VALUES FROM ('2026-11-01 00:00:00+07') TO ('2026-12-01 00:00:00+07');

--
-- sensor_reading_2026_12
--
ALTER TABLE ONLY erp.sensor_reading ATTACH PARTITION erp.sensor_reading_2026_12 FOR VALUES FROM ('2026-12-01 00:00:00+07') TO ('2027-01-01 00:00:00+07');

--
-- sensor_reading_2027_01
--
ALTER TABLE ONLY erp.sensor_reading ATTACH PARTITION erp.sensor_reading_2027_01 FOR VALUES FROM ('2027-01-01 00:00:00+07') TO ('2027-02-01 00:00:00+07');

--
-- sensor_reading_2027_02
--
ALTER TABLE ONLY erp.sensor_reading ATTACH PARTITION erp.sensor_reading_2027_02 FOR VALUES FROM ('2027-02-01 00:00:00+07') TO ('2027-03-01 00:00:00+07');

--
-- sensor_reading_2027_03
--
ALTER TABLE ONLY erp.sensor_reading ATTACH PARTITION erp.sensor_reading_2027_03 FOR VALUES FROM ('2027-03-01 00:00:00+07') TO ('2027-04-01 00:00:00+07');

--
-- sensor_reading_2027_04
--
ALTER TABLE ONLY erp.sensor_reading ATTACH PARTITION erp.sensor_reading_2027_04 FOR VALUES FROM ('2027-04-01 00:00:00+07') TO ('2027-05-01 00:00:00+07');

--
-- sensor_reading_2027_05
--
ALTER TABLE ONLY erp.sensor_reading ATTACH PARTITION erp.sensor_reading_2027_05 FOR VALUES FROM ('2027-05-01 00:00:00+07') TO ('2027-06-01 00:00:00+07');

--
-- sensor_reading_2027_06
--
ALTER TABLE ONLY erp.sensor_reading ATTACH PARTITION erp.sensor_reading_2027_06 FOR VALUES FROM ('2027-06-01 00:00:00+07') TO ('2027-07-01 00:00:00+07');

--
-- sensor_reading_2027_07
--
ALTER TABLE ONLY erp.sensor_reading ATTACH PARTITION erp.sensor_reading_2027_07 FOR VALUES FROM ('2027-07-01 00:00:00+07') TO ('2027-08-01 00:00:00+07');

--
-- sensor_reading_2027_08
--
ALTER TABLE ONLY erp.sensor_reading ATTACH PARTITION erp.sensor_reading_2027_08 FOR VALUES FROM ('2027-08-01 00:00:00+07') TO ('2027-09-01 00:00:00+07');

--
-- sensor_reading_2027_09
--
ALTER TABLE ONLY erp.sensor_reading ATTACH PARTITION erp.sensor_reading_2027_09 FOR VALUES FROM ('2027-09-01 00:00:00+07') TO ('2027-10-01 00:00:00+07');

--
-- sensor_reading_2027_10
--
ALTER TABLE ONLY erp.sensor_reading ATTACH PARTITION erp.sensor_reading_2027_10 FOR VALUES FROM ('2027-10-01 00:00:00+07') TO ('2027-11-01 00:00:00+07');

--
-- sensor_reading_2027_11
--
ALTER TABLE ONLY erp.sensor_reading ATTACH PARTITION erp.sensor_reading_2027_11 FOR VALUES FROM ('2027-11-01 00:00:00+07') TO ('2027-12-01 00:00:00+07');

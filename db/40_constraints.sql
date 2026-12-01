-- ============================================================================
-- 40. Primary key, unique, check, exclusion
-- Dihasilkan dari skema kanonik. Jangan diedit manual tanpa memperbarui tes.
-- ============================================================================
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SET check_function_bodies = false;
SET client_min_messages = warning;
SET row_security = off;
SELECT pg_catalog.set_config('search_path', '', false);

--
-- audit_log pk_audit_log
--
ALTER TABLE ONLY erp.audit_log
    ADD CONSTRAINT pk_audit_log PRIMARY KEY (id, created_at);

--
-- audit_log_2026_11 audit_log_2026_11_pkey
--
ALTER TABLE ONLY erp.audit_log_2026_11
    ADD CONSTRAINT audit_log_2026_11_pkey PRIMARY KEY (id, created_at);

--
-- audit_log_2026_12 audit_log_2026_12_pkey
--
ALTER TABLE ONLY erp.audit_log_2026_12
    ADD CONSTRAINT audit_log_2026_12_pkey PRIMARY KEY (id, created_at);

--
-- audit_log_2027_01 audit_log_2027_01_pkey
--
ALTER TABLE ONLY erp.audit_log_2027_01
    ADD CONSTRAINT audit_log_2027_01_pkey PRIMARY KEY (id, created_at);

--
-- audit_log_2027_02 audit_log_2027_02_pkey
--
ALTER TABLE ONLY erp.audit_log_2027_02
    ADD CONSTRAINT audit_log_2027_02_pkey PRIMARY KEY (id, created_at);

--
-- audit_log_2027_03 audit_log_2027_03_pkey
--
ALTER TABLE ONLY erp.audit_log_2027_03
    ADD CONSTRAINT audit_log_2027_03_pkey PRIMARY KEY (id, created_at);

--
-- audit_log_2027_04 audit_log_2027_04_pkey
--
ALTER TABLE ONLY erp.audit_log_2027_04
    ADD CONSTRAINT audit_log_2027_04_pkey PRIMARY KEY (id, created_at);

--
-- audit_log_2027_05 audit_log_2027_05_pkey
--
ALTER TABLE ONLY erp.audit_log_2027_05
    ADD CONSTRAINT audit_log_2027_05_pkey PRIMARY KEY (id, created_at);

--
-- audit_log_2027_06 audit_log_2027_06_pkey
--
ALTER TABLE ONLY erp.audit_log_2027_06
    ADD CONSTRAINT audit_log_2027_06_pkey PRIMARY KEY (id, created_at);

--
-- audit_log_2027_07 audit_log_2027_07_pkey
--
ALTER TABLE ONLY erp.audit_log_2027_07
    ADD CONSTRAINT audit_log_2027_07_pkey PRIMARY KEY (id, created_at);

--
-- audit_log_2027_08 audit_log_2027_08_pkey
--
ALTER TABLE ONLY erp.audit_log_2027_08
    ADD CONSTRAINT audit_log_2027_08_pkey PRIMARY KEY (id, created_at);

--
-- audit_log_2027_09 audit_log_2027_09_pkey
--
ALTER TABLE ONLY erp.audit_log_2027_09
    ADD CONSTRAINT audit_log_2027_09_pkey PRIMARY KEY (id, created_at);

--
-- audit_log_2027_10 audit_log_2027_10_pkey
--
ALTER TABLE ONLY erp.audit_log_2027_10
    ADD CONSTRAINT audit_log_2027_10_pkey PRIMARY KEY (id, created_at);

--
-- audit_log_2027_11 audit_log_2027_11_pkey
--
ALTER TABLE ONLY erp.audit_log_2027_11
    ADD CONSTRAINT audit_log_2027_11_pkey PRIMARY KEY (id, created_at);

--
-- customer_price ex_customer_price__period
--
ALTER TABLE ONLY erp.customer_price
    ADD CONSTRAINT ex_customer_price__period EXCLUDE USING gist (tenant_id WITH =, buyer_id WITH =, grade_id WITH =, daterange(effective_from, effective_to, '[)'::text) WITH &&);

--
-- app_user pk_app_user
--
ALTER TABLE ONLY erp.app_user
    ADD CONSTRAINT pk_app_user PRIMARY KEY (id);

--
-- attendance pk_attendance
--
ALTER TABLE ONLY erp.attendance
    ADD CONSTRAINT pk_attendance PRIMARY KEY (id);

--
-- baglog_log pk_baglog_log
--
ALTER TABLE ONLY erp.baglog_log
    ADD CONSTRAINT pk_baglog_log PRIMARY KEY (id);

--
-- buyer pk_buyer
--
ALTER TABLE ONLY erp.buyer
    ADD CONSTRAINT pk_buyer PRIMARY KEY (id);

--
-- cost_adjustment pk_cost_adjustment
--
ALTER TABLE ONLY erp.cost_adjustment
    ADD CONSTRAINT pk_cost_adjustment PRIMARY KEY (id);

--
-- customer_access pk_customer_access
--
ALTER TABLE ONLY erp.customer_access
    ADD CONSTRAINT pk_customer_access PRIMARY KEY (id);

--
-- customer_price pk_customer_price
--
ALTER TABLE ONLY erp.customer_price
    ADD CONSTRAINT pk_customer_price PRIMARY KEY (id);

--
-- device pk_device
--
ALTER TABLE ONLY erp.device
    ADD CONSTRAINT pk_device PRIMARY KEY (id);

--
-- doc_sequence pk_doc_sequence
--
ALTER TABLE ONLY erp.doc_sequence
    ADD CONSTRAINT pk_doc_sequence PRIMARY KEY (tenant_id, doc_type);

--
-- employee pk_employee
--
ALTER TABLE ONLY erp.employee
    ADD CONSTRAINT pk_employee PRIMARY KEY (id);

--
-- fingerprint_device pk_fingerprint_device
--
ALTER TABLE ONLY erp.fingerprint_device
    ADD CONSTRAINT pk_fingerprint_device PRIMARY KEY (id);

--
-- fingerprint_log pk_fingerprint_log
--
ALTER TABLE ONLY erp.fingerprint_log
    ADD CONSTRAINT pk_fingerprint_log PRIMARY KEY (id);

--
-- general_overhead_line pk_general_overhead_line
--
ALTER TABLE ONLY erp.general_overhead_line
    ADD CONSTRAINT pk_general_overhead_line PRIMARY KEY (id);

--
-- general_overhead_month pk_general_overhead_month
--
ALTER TABLE ONLY erp.general_overhead_month
    ADD CONSTRAINT pk_general_overhead_month PRIMARY KEY (id);

--
-- grade pk_grade
--
ALTER TABLE ONLY erp.grade
    ADD CONSTRAINT pk_grade PRIMARY KEY (id);

--
-- harvest pk_harvest
--
ALTER TABLE ONLY erp.harvest
    ADD CONSTRAINT pk_harvest PRIMARY KEY (id);

--
-- harvest_overhead_allocation pk_harvest_overhead_allocation
--
ALTER TABLE ONLY erp.harvest_overhead_allocation
    ADD CONSTRAINT pk_harvest_overhead_allocation PRIMARY KEY (id);

--
-- idempotency_key pk_idempotency_key
--
ALTER TABLE ONLY erp.idempotency_key
    ADD CONSTRAINT pk_idempotency_key PRIMARY KEY (tenant_id, key);

--
-- incubation_record pk_incubation_record
--
ALTER TABLE ONLY erp.incubation_record
    ADD CONSTRAINT pk_incubation_record PRIMARY KEY (id);

--
-- inoculation_batch pk_inoculation_batch
--
ALTER TABLE ONLY erp.inoculation_batch
    ADD CONSTRAINT pk_inoculation_batch PRIMARY KEY (id);

--
-- inoculation_run pk_inoculation_run
--
ALTER TABLE ONLY erp.inoculation_run
    ADD CONSTRAINT pk_inoculation_run PRIMARY KEY (id);

--
-- invoice pk_invoice
--
ALTER TABLE ONLY erp.invoice
    ADD CONSTRAINT pk_invoice PRIMARY KEY (id);

--
-- invoice_line pk_invoice_line
--
ALTER TABLE ONLY erp.invoice_line
    ADD CONSTRAINT pk_invoice_line PRIMARY KEY (id);

--
-- leave_request pk_leave_request
--
ALTER TABLE ONLY erp.leave_request
    ADD CONSTRAINT pk_leave_request PRIMARY KEY (id);

--
-- location pk_location
--
ALTER TABLE ONLY erp.location
    ADD CONSTRAINT pk_location PRIMARY KEY (id);

--
-- lot pk_lot
--
ALTER TABLE ONLY erp.lot
    ADD CONSTRAINT pk_lot PRIMARY KEY (id);

--
-- lot_material pk_lot_material
--
ALTER TABLE ONLY erp.lot_material
    ADD CONSTRAINT pk_lot_material PRIMARY KEY (id);

--
-- lot_movement pk_lot_movement
--
ALTER TABLE ONLY erp.lot_movement
    ADD CONSTRAINT pk_lot_movement PRIMARY KEY (id);

--
-- machine pk_machine
--
ALTER TABLE ONLY erp.machine
    ADD CONSTRAINT pk_machine PRIMARY KEY (id);

--
-- machine_depreciation pk_machine_depreciation
--
ALTER TABLE ONLY erp.machine_depreciation
    ADD CONSTRAINT pk_machine_depreciation PRIMARY KEY (id);

--
-- machine_energy_bill pk_machine_energy_bill
--
ALTER TABLE ONLY erp.machine_energy_bill
    ADD CONSTRAINT pk_machine_energy_bill PRIMARY KEY (id);

--
-- machine_energy_reconciliation pk_machine_energy_reconciliation
--
ALTER TABLE ONLY erp.machine_energy_reconciliation
    ADD CONSTRAINT pk_machine_energy_reconciliation PRIMARY KEY (id);

--
-- machine_rate pk_machine_rate
--
ALTER TABLE ONLY erp.machine_rate
    ADD CONSTRAINT pk_machine_rate PRIMARY KEY (id);

--
-- machine_usage pk_machine_usage
--
ALTER TABLE ONLY erp.machine_usage
    ADD CONSTRAINT pk_machine_usage PRIMARY KEY (id);

--
-- machine_usage_adjustment pk_machine_usage_adjustment
--
ALTER TABLE ONLY erp.machine_usage_adjustment
    ADD CONSTRAINT pk_machine_usage_adjustment PRIMARY KEY (id);

--
-- material pk_material
--
ALTER TABLE ONLY erp.material
    ADD CONSTRAINT pk_material PRIMARY KEY (id);

--
-- material_balance pk_material_balance
--
ALTER TABLE ONLY erp.material_balance
    ADD CONSTRAINT pk_material_balance PRIMARY KEY (tenant_id, material_id);

--
-- material_movement pk_material_movement
--
ALTER TABLE ONLY erp.material_movement
    ADD CONSTRAINT pk_material_movement PRIMARY KEY (id);

--
-- membership pk_membership
--
ALTER TABLE ONLY erp.membership
    ADD CONSTRAINT pk_membership PRIMARY KEY (user_id, tenant_id);

--
-- module pk_module
--
ALTER TABLE ONLY erp.module
    ADD CONSTRAINT pk_module PRIMARY KEY (id);

--
-- payment pk_payment
--
ALTER TABLE ONLY erp.payment
    ADD CONSTRAINT pk_payment PRIMARY KEY (id);

--
-- payroll pk_payroll
--
ALTER TABLE ONLY erp.payroll
    ADD CONSTRAINT pk_payroll PRIMARY KEY (id);

--
-- permission pk_permission
--
ALTER TABLE ONLY erp.permission
    ADD CONSTRAINT pk_permission PRIMARY KEY (id);

--
-- phase_material_usage pk_phase_material_usage
--
ALTER TABLE ONLY erp.phase_material_usage
    ADD CONSTRAINT pk_phase_material_usage PRIMARY KEY (id);

--
-- plan pk_plan
--
ALTER TABLE ONLY erp.plan
    ADD CONSTRAINT pk_plan PRIMARY KEY (id);

--
-- plan_module pk_plan_module
--
ALTER TABLE ONLY erp.plan_module
    ADD CONSTRAINT pk_plan_module PRIMARY KEY (plan_id, module_id);

--
-- plastic_preset pk_plastic_preset
--
ALTER TABLE ONLY erp.plastic_preset
    ADD CONSTRAINT pk_plastic_preset PRIMARY KEY (id);

--
-- pos_sale pk_pos_sale
--
ALTER TABLE ONLY erp.pos_sale
    ADD CONSTRAINT pk_pos_sale PRIMARY KEY (id);

--
-- pos_sale_line pk_pos_sale_line
--
ALTER TABLE ONLY erp.pos_sale_line
    ADD CONSTRAINT pk_pos_sale_line PRIMARY KEY (id);

--
-- production_phase pk_production_phase
--
ALTER TABLE ONLY erp.production_phase
    ADD CONSTRAINT pk_production_phase PRIMARY KEY (id);

--
-- recipe pk_recipe
--
ALTER TABLE ONLY erp.recipe
    ADD CONSTRAINT pk_recipe PRIMARY KEY (id);

--
-- recipe_line pk_recipe_line
--
ALTER TABLE ONLY erp.recipe_line
    ADD CONSTRAINT pk_recipe_line PRIMARY KEY (id);

--
-- recipe_version pk_recipe_version
--
ALTER TABLE ONLY erp.recipe_version
    ADD CONSTRAINT pk_recipe_version PRIMARY KEY (id);

--
-- role pk_role
--
ALTER TABLE ONLY erp.role
    ADD CONSTRAINT pk_role PRIMARY KEY (id);

--
-- role_permission pk_role_permission
--
ALTER TABLE ONLY erp.role_permission
    ADD CONSTRAINT pk_role_permission PRIMARY KEY (role_id, permission_id);

--
-- sales_order pk_sales_order
--
ALTER TABLE ONLY erp.sales_order
    ADD CONSTRAINT pk_sales_order PRIMARY KEY (id);

--
-- sales_order_line pk_sales_order_line
--
ALTER TABLE ONLY erp.sales_order_line
    ADD CONSTRAINT pk_sales_order_line PRIMARY KEY (id);

--
-- seed_balance pk_seed_balance
--
ALTER TABLE ONLY erp.seed_balance
    ADD CONSTRAINT pk_seed_balance PRIMARY KEY (tenant_id, seed_lot_id);

--
-- seed_lot pk_seed_lot
--
ALTER TABLE ONLY erp.seed_lot
    ADD CONSTRAINT pk_seed_lot PRIMARY KEY (id);

--
-- seed_movement pk_seed_movement
--
ALTER TABLE ONLY erp.seed_movement
    ADD CONSTRAINT pk_seed_movement PRIMARY KEY (id);

--
-- seed_production_material pk_seed_production_material
--
ALTER TABLE ONLY erp.seed_production_material
    ADD CONSTRAINT pk_seed_production_material PRIMARY KEY (id);

--
-- seed_production_run pk_seed_production_run
--
ALTER TABLE ONLY erp.seed_production_run
    ADD CONSTRAINT pk_seed_production_run PRIMARY KEY (id);

--
-- sensor pk_sensor
--
ALTER TABLE ONLY erp.sensor
    ADD CONSTRAINT pk_sensor PRIMARY KEY (id);

--
-- sensor_reading pk_sensor_reading
--
ALTER TABLE ONLY erp.sensor_reading
    ADD CONSTRAINT pk_sensor_reading PRIMARY KEY (id, recorded_at);

--
-- sensor_reading_hourly pk_sensor_reading_hourly
--
ALTER TABLE ONLY erp.sensor_reading_hourly
    ADD CONSTRAINT pk_sensor_reading_hourly PRIMARY KEY (tenant_id, sensor_id, bucket_hour);

--
-- sterilization_input pk_sterilization_input
--
ALTER TABLE ONLY erp.sterilization_input
    ADD CONSTRAINT pk_sterilization_input PRIMARY KEY (id);

--
-- sterilization_run pk_sterilization_run
--
ALTER TABLE ONLY erp.sterilization_run
    ADD CONSTRAINT pk_sterilization_run PRIMARY KEY (id);

--
-- stock_allocation pk_stock_allocation
--
ALTER TABLE ONLY erp.stock_allocation
    ADD CONSTRAINT pk_stock_allocation PRIMARY KEY (id);

--
-- subscription pk_subscription
--
ALTER TABLE ONLY erp.subscription
    ADD CONSTRAINT pk_subscription PRIMARY KEY (id);

--
-- supplier pk_supplier
--
ALTER TABLE ONLY erp.supplier
    ADD CONSTRAINT pk_supplier PRIMARY KEY (id);

--
-- sync_change_log pk_sync_change_log
--
ALTER TABLE ONLY erp.sync_change_log
    ADD CONSTRAINT pk_sync_change_log PRIMARY KEY (server_seq);

--
-- tenant pk_tenant
--
ALTER TABLE ONLY erp.tenant
    ADD CONSTRAINT pk_tenant PRIMARY KEY (id);

--
-- uom pk_uom
--
ALTER TABLE ONLY erp.uom
    ADD CONSTRAINT pk_uom PRIMARY KEY (id);

--
-- user_profile pk_user_profile
--
ALTER TABLE ONLY erp.user_profile
    ADD CONSTRAINT pk_user_profile PRIMARY KEY (user_id);

--
-- user_role pk_user_role
--
ALTER TABLE ONLY erp.user_role
    ADD CONSTRAINT pk_user_role PRIMARY KEY (user_id, role_id, tenant_id);

--
-- variety pk_variety
--
ALTER TABLE ONLY erp.variety
    ADD CONSTRAINT pk_variety PRIMARY KEY (id);

--
-- sensor_reading_2026_11 sensor_reading_2026_11_pkey
--
ALTER TABLE ONLY erp.sensor_reading_2026_11
    ADD CONSTRAINT sensor_reading_2026_11_pkey PRIMARY KEY (id, recorded_at);

--
-- sensor_reading_2026_12 sensor_reading_2026_12_pkey
--
ALTER TABLE ONLY erp.sensor_reading_2026_12
    ADD CONSTRAINT sensor_reading_2026_12_pkey PRIMARY KEY (id, recorded_at);

--
-- sensor_reading_2027_01 sensor_reading_2027_01_pkey
--
ALTER TABLE ONLY erp.sensor_reading_2027_01
    ADD CONSTRAINT sensor_reading_2027_01_pkey PRIMARY KEY (id, recorded_at);

--
-- sensor_reading_2027_02 sensor_reading_2027_02_pkey
--
ALTER TABLE ONLY erp.sensor_reading_2027_02
    ADD CONSTRAINT sensor_reading_2027_02_pkey PRIMARY KEY (id, recorded_at);

--
-- sensor_reading_2027_03 sensor_reading_2027_03_pkey
--
ALTER TABLE ONLY erp.sensor_reading_2027_03
    ADD CONSTRAINT sensor_reading_2027_03_pkey PRIMARY KEY (id, recorded_at);

--
-- sensor_reading_2027_04 sensor_reading_2027_04_pkey
--
ALTER TABLE ONLY erp.sensor_reading_2027_04
    ADD CONSTRAINT sensor_reading_2027_04_pkey PRIMARY KEY (id, recorded_at);

--
-- sensor_reading_2027_05 sensor_reading_2027_05_pkey
--
ALTER TABLE ONLY erp.sensor_reading_2027_05
    ADD CONSTRAINT sensor_reading_2027_05_pkey PRIMARY KEY (id, recorded_at);

--
-- sensor_reading_2027_06 sensor_reading_2027_06_pkey
--
ALTER TABLE ONLY erp.sensor_reading_2027_06
    ADD CONSTRAINT sensor_reading_2027_06_pkey PRIMARY KEY (id, recorded_at);

--
-- sensor_reading_2027_07 sensor_reading_2027_07_pkey
--
ALTER TABLE ONLY erp.sensor_reading_2027_07
    ADD CONSTRAINT sensor_reading_2027_07_pkey PRIMARY KEY (id, recorded_at);

--
-- sensor_reading_2027_08 sensor_reading_2027_08_pkey
--
ALTER TABLE ONLY erp.sensor_reading_2027_08
    ADD CONSTRAINT sensor_reading_2027_08_pkey PRIMARY KEY (id, recorded_at);

--
-- sensor_reading_2027_09 sensor_reading_2027_09_pkey
--
ALTER TABLE ONLY erp.sensor_reading_2027_09
    ADD CONSTRAINT sensor_reading_2027_09_pkey PRIMARY KEY (id, recorded_at);

--
-- sensor_reading_2027_10 sensor_reading_2027_10_pkey
--
ALTER TABLE ONLY erp.sensor_reading_2027_10
    ADD CONSTRAINT sensor_reading_2027_10_pkey PRIMARY KEY (id, recorded_at);

--
-- sensor_reading_2027_11 sensor_reading_2027_11_pkey
--
ALTER TABLE ONLY erp.sensor_reading_2027_11
    ADD CONSTRAINT sensor_reading_2027_11_pkey PRIMARY KEY (id, recorded_at);

--
-- app_user uq_app_user__username
--
ALTER TABLE ONLY erp.app_user
    ADD CONSTRAINT uq_app_user__username UNIQUE (username);

--
-- attendance uq_attendance__tenant_id_employee_id_date
--
ALTER TABLE ONLY erp.attendance
    ADD CONSTRAINT uq_attendance__tenant_id_employee_id_date UNIQUE (tenant_id, employee_id, date);

--
-- attendance uq_attendance__tenant_id_id
--
ALTER TABLE ONLY erp.attendance
    ADD CONSTRAINT uq_attendance__tenant_id_id UNIQUE (tenant_id, id);

--
-- baglog_log uq_baglog_log__public_id
--
ALTER TABLE ONLY erp.baglog_log
    ADD CONSTRAINT uq_baglog_log__public_id UNIQUE (public_id);

--
-- baglog_log uq_baglog_log__tenant_id_code
--
ALTER TABLE ONLY erp.baglog_log
    ADD CONSTRAINT uq_baglog_log__tenant_id_code UNIQUE (tenant_id, code);

--
-- baglog_log uq_baglog_log__tenant_id_id
--
ALTER TABLE ONLY erp.baglog_log
    ADD CONSTRAINT uq_baglog_log__tenant_id_id UNIQUE (tenant_id, id);

--
-- buyer uq_buyer__public_id
--
ALTER TABLE ONLY erp.buyer
    ADD CONSTRAINT uq_buyer__public_id UNIQUE (public_id);

--
-- buyer uq_buyer__tenant_id_id
--
ALTER TABLE ONLY erp.buyer
    ADD CONSTRAINT uq_buyer__tenant_id_id UNIQUE (tenant_id, id);

--
-- cost_adjustment uq_cost_adjustment__public_id
--
ALTER TABLE ONLY erp.cost_adjustment
    ADD CONSTRAINT uq_cost_adjustment__public_id UNIQUE (public_id);

--
-- customer_access uq_customer_access__public_id
--
ALTER TABLE ONLY erp.customer_access
    ADD CONSTRAINT uq_customer_access__public_id UNIQUE (public_id);

--
-- customer_access uq_customer_access__tenant_id_buyer_id
--
ALTER TABLE ONLY erp.customer_access
    ADD CONSTRAINT uq_customer_access__tenant_id_buyer_id UNIQUE (tenant_id, buyer_id);

--
-- customer_price uq_customer_price__tenant_id_buyer_id_variety_id_effective_from
--
ALTER TABLE ONLY erp.customer_price
    ADD CONSTRAINT uq_customer_price__tenant_id_buyer_id_variety_id_effective_from UNIQUE (tenant_id, buyer_id, variety_id, effective_from);

--
-- device uq_device__public_id
--
ALTER TABLE ONLY erp.device
    ADD CONSTRAINT uq_device__public_id UNIQUE (public_id);

--
-- device uq_device__tenant_id_id
--
ALTER TABLE ONLY erp.device
    ADD CONSTRAINT uq_device__tenant_id_id UNIQUE (tenant_id, id);

--
-- device uq_device__tenant_id_serial_number
--
ALTER TABLE ONLY erp.device
    ADD CONSTRAINT uq_device__tenant_id_serial_number UNIQUE (tenant_id, serial_number);

--
-- employee uq_employee__public_id
--
ALTER TABLE ONLY erp.employee
    ADD CONSTRAINT uq_employee__public_id UNIQUE (public_id);

--
-- employee uq_employee__tenant_id_id
--
ALTER TABLE ONLY erp.employee
    ADD CONSTRAINT uq_employee__tenant_id_id UNIQUE (tenant_id, id);

--
-- employee uq_employee__tenant_id_nik
--
ALTER TABLE ONLY erp.employee
    ADD CONSTRAINT uq_employee__tenant_id_nik UNIQUE (tenant_id, nik);

--
-- fingerprint_device uq_fingerprint_device__tenant_id_id
--
ALTER TABLE ONLY erp.fingerprint_device
    ADD CONSTRAINT uq_fingerprint_device__tenant_id_id UNIQUE (tenant_id, id);

--
-- fingerprint_device uq_fingerprint_device__tenant_id_ip_address_port
--
ALTER TABLE ONLY erp.fingerprint_device
    ADD CONSTRAINT uq_fingerprint_device__tenant_id_ip_address_port UNIQUE (tenant_id, ip_address, port);

--
-- fingerprint_device uq_fingerprint_device__tenant_id_name
--
ALTER TABLE ONLY erp.fingerprint_device
    ADD CONSTRAINT uq_fingerprint_device__tenant_id_name UNIQUE (tenant_id, name);

--
-- fingerprint_log uq_fingerprint_log__tenant_id_device_id_uid_event_time
--
ALTER TABLE ONLY erp.fingerprint_log
    ADD CONSTRAINT uq_fingerprint_log__tenant_id_device_id_uid_event_time UNIQUE (tenant_id, device_id, uid, event_time);

--
-- general_overhead_line uq_general_overhead_line__month_id_category_description
--
ALTER TABLE ONLY erp.general_overhead_line
    ADD CONSTRAINT uq_general_overhead_line__month_id_category_description UNIQUE (month_id, category, description);

--
-- general_overhead_month uq_general_overhead_month__public_id
--
ALTER TABLE ONLY erp.general_overhead_month
    ADD CONSTRAINT uq_general_overhead_month__public_id UNIQUE (public_id);

--
-- general_overhead_month uq_general_overhead_month__tenant_id_id
--
ALTER TABLE ONLY erp.general_overhead_month
    ADD CONSTRAINT uq_general_overhead_month__tenant_id_id UNIQUE (tenant_id, id);

--
-- general_overhead_month uq_general_overhead_month__tenant_id_scope_year_month
--
ALTER TABLE ONLY erp.general_overhead_month
    ADD CONSTRAINT uq_general_overhead_month__tenant_id_scope_year_month UNIQUE (tenant_id, scope, year, month);

--
-- grade uq_grade__tenant_code
--
ALTER TABLE ONLY erp.grade
    ADD CONSTRAINT uq_grade__tenant_code UNIQUE (tenant_id, code);

--
-- grade uq_grade__tenant_id
--
ALTER TABLE ONLY erp.grade
    ADD CONSTRAINT uq_grade__tenant_id UNIQUE (tenant_id, id);

--
-- harvest uq_harvest__event
--
ALTER TABLE ONLY erp.harvest
    ADD CONSTRAINT uq_harvest__event UNIQUE (tenant_id, lot_id, flush_no, grade_id, harvest_date);

--
-- harvest uq_harvest__public_id
--
ALTER TABLE ONLY erp.harvest
    ADD CONSTRAINT uq_harvest__public_id UNIQUE (public_id);

--
-- harvest uq_harvest__tenant_id_id
--
ALTER TABLE ONLY erp.harvest
    ADD CONSTRAINT uq_harvest__tenant_id_id UNIQUE (tenant_id, id);

--
-- harvest_overhead_allocation uq_harvest_overhead_allocation__month_id_harvest_id
--
ALTER TABLE ONLY erp.harvest_overhead_allocation
    ADD CONSTRAINT uq_harvest_overhead_allocation__month_id_harvest_id UNIQUE (month_id, harvest_id);

--
-- inoculation_batch uq_inoculation_batch__output_lot_id
--
ALTER TABLE ONLY erp.inoculation_batch
    ADD CONSTRAINT uq_inoculation_batch__output_lot_id UNIQUE (output_lot_id);

--
-- inoculation_batch uq_inoculation_batch__public_id
--
ALTER TABLE ONLY erp.inoculation_batch
    ADD CONSTRAINT uq_inoculation_batch__public_id UNIQUE (public_id);

--
-- inoculation_batch uq_inoculation_batch__run_id_output_lot_id
--
ALTER TABLE ONLY erp.inoculation_batch
    ADD CONSTRAINT uq_inoculation_batch__run_id_output_lot_id UNIQUE (run_id, output_lot_id);

--
-- inoculation_batch uq_inoculation_batch__run_id_variety_id
--
ALTER TABLE ONLY erp.inoculation_batch
    ADD CONSTRAINT uq_inoculation_batch__run_id_variety_id UNIQUE (run_id, variety_id);

--
-- inoculation_run uq_inoculation_run__public_id
--
ALTER TABLE ONLY erp.inoculation_run
    ADD CONSTRAINT uq_inoculation_run__public_id UNIQUE (public_id);

--
-- inoculation_run uq_inoculation_run__tenant_id_code
--
ALTER TABLE ONLY erp.inoculation_run
    ADD CONSTRAINT uq_inoculation_run__tenant_id_code UNIQUE (tenant_id, code);

--
-- inoculation_run uq_inoculation_run__tenant_id_id
--
ALTER TABLE ONLY erp.inoculation_run
    ADD CONSTRAINT uq_inoculation_run__tenant_id_id UNIQUE (tenant_id, id);

--
-- invoice uq_invoice__public_id
--
ALTER TABLE ONLY erp.invoice
    ADD CONSTRAINT uq_invoice__public_id UNIQUE (public_id);

--
-- invoice uq_invoice__tenant_id_id
--
ALTER TABLE ONLY erp.invoice
    ADD CONSTRAINT uq_invoice__tenant_id_id UNIQUE (tenant_id, id);

--
-- invoice uq_invoice__tenant_id_reference
--
ALTER TABLE ONLY erp.invoice
    ADD CONSTRAINT uq_invoice__tenant_id_reference UNIQUE (tenant_id, reference);

--
-- invoice_line uq_invoice_line__invoice_id_sales_order_line_id
--
ALTER TABLE ONLY erp.invoice_line
    ADD CONSTRAINT uq_invoice_line__invoice_id_sales_order_line_id UNIQUE (invoice_id, sales_order_line_id);

--
-- invoice_line uq_invoice_line__tenant_id
--
ALTER TABLE ONLY erp.invoice_line
    ADD CONSTRAINT uq_invoice_line__tenant_id UNIQUE (tenant_id, id);

--
-- leave_request uq_leave_request__public_id
--
ALTER TABLE ONLY erp.leave_request
    ADD CONSTRAINT uq_leave_request__public_id UNIQUE (public_id);

--
-- location uq_location__public_id
--
ALTER TABLE ONLY erp.location
    ADD CONSTRAINT uq_location__public_id UNIQUE (public_id);

--
-- location uq_location__tenant_id_id
--
ALTER TABLE ONLY erp.location
    ADD CONSTRAINT uq_location__tenant_id_id UNIQUE (tenant_id, id);

--
-- lot uq_lot__public_id
--
ALTER TABLE ONLY erp.lot
    ADD CONSTRAINT uq_lot__public_id UNIQUE (public_id);

--
-- lot uq_lot__tenant_id_code
--
ALTER TABLE ONLY erp.lot
    ADD CONSTRAINT uq_lot__tenant_id_code UNIQUE (tenant_id, code);

--
-- lot uq_lot__tenant_id_id
--
ALTER TABLE ONLY erp.lot
    ADD CONSTRAINT uq_lot__tenant_id_id UNIQUE (tenant_id, id);

--
-- lot_material uq_lot_material__lot_id_material_id
--
ALTER TABLE ONLY erp.lot_material
    ADD CONSTRAINT uq_lot_material__lot_id_material_id UNIQUE (lot_id, material_id);

--
-- machine uq_machine__public_id
--
ALTER TABLE ONLY erp.machine
    ADD CONSTRAINT uq_machine__public_id UNIQUE (public_id);

--
-- machine uq_machine__tenant_id_id
--
ALTER TABLE ONLY erp.machine
    ADD CONSTRAINT uq_machine__tenant_id_id UNIQUE (tenant_id, id);

--
-- machine_depreciation uq_machine_depreciation__month_id_machine_id
--
ALTER TABLE ONLY erp.machine_depreciation
    ADD CONSTRAINT uq_machine_depreciation__month_id_machine_id UNIQUE (month_id, machine_id);

--
-- machine_energy_bill uq_machine_energy_bill__public_id
--
ALTER TABLE ONLY erp.machine_energy_bill
    ADD CONSTRAINT uq_machine_energy_bill__public_id UNIQUE (public_id);

--
-- machine_energy_bill uq_machine_energy_bill__tenant_id_energy_type_unit_lab_c9bdf972
--
ALTER TABLE ONLY erp.machine_energy_bill
    ADD CONSTRAINT uq_machine_energy_bill__tenant_id_energy_type_unit_lab_c9bdf972 UNIQUE (tenant_id, energy_type, unit_label, period_start, period_end);

--
-- machine_energy_bill uq_machine_energy_bill__tenant_id_id
--
ALTER TABLE ONLY erp.machine_energy_bill
    ADD CONSTRAINT uq_machine_energy_bill__tenant_id_id UNIQUE (tenant_id, id);

--
-- machine_energy_reconciliation uq_machine_energy_reconciliation__energy_bill_id
--
ALTER TABLE ONLY erp.machine_energy_reconciliation
    ADD CONSTRAINT uq_machine_energy_reconciliation__energy_bill_id UNIQUE (energy_bill_id);

--
-- machine_rate uq_machine_rate__tenant_id_id
--
ALTER TABLE ONLY erp.machine_rate
    ADD CONSTRAINT uq_machine_rate__tenant_id_id UNIQUE (tenant_id, id);

--
-- machine_usage uq_machine_usage__tenant_id_id
--
ALTER TABLE ONLY erp.machine_usage
    ADD CONSTRAINT uq_machine_usage__tenant_id_id UNIQUE (tenant_id, id);

--
-- material uq_material__public_id
--
ALTER TABLE ONLY erp.material
    ADD CONSTRAINT uq_material__public_id UNIQUE (public_id);

--
-- material uq_material__tenant_id_id
--
ALTER TABLE ONLY erp.material
    ADD CONSTRAINT uq_material__tenant_id_id UNIQUE (tenant_id, id);

--
-- module uq_module__code
--
ALTER TABLE ONLY erp.module
    ADD CONSTRAINT uq_module__code UNIQUE (code);

--
-- payment uq_payment__public_id
--
ALTER TABLE ONLY erp.payment
    ADD CONSTRAINT uq_payment__public_id UNIQUE (public_id);

--
-- payment uq_payment__tenant_id_id
--
ALTER TABLE ONLY erp.payment
    ADD CONSTRAINT uq_payment__tenant_id_id UNIQUE (tenant_id, id);

--
-- payroll uq_payroll__public_id
--
ALTER TABLE ONLY erp.payroll
    ADD CONSTRAINT uq_payroll__public_id UNIQUE (public_id);

--
-- payroll uq_payroll__tenant_id_employee_id_period_year_period_month
--
ALTER TABLE ONLY erp.payroll
    ADD CONSTRAINT uq_payroll__tenant_id_employee_id_period_year_period_month UNIQUE (tenant_id, employee_id, period_year, period_month);

--
-- permission uq_permission__code
--
ALTER TABLE ONLY erp.permission
    ADD CONSTRAINT uq_permission__code UNIQUE (code);

--
-- plan uq_plan__code
--
ALTER TABLE ONLY erp.plan
    ADD CONSTRAINT uq_plan__code UNIQUE (code);

--
-- plastic_preset uq_plastic_preset__tenant_id_id
--
ALTER TABLE ONLY erp.plastic_preset
    ADD CONSTRAINT uq_plastic_preset__tenant_id_id UNIQUE (tenant_id, id);

--
-- plastic_preset uq_plastic_preset__tenant_id_name
--
ALTER TABLE ONLY erp.plastic_preset
    ADD CONSTRAINT uq_plastic_preset__tenant_id_name UNIQUE (tenant_id, name);

--
-- pos_sale uq_pos_sale__public_id
--
ALTER TABLE ONLY erp.pos_sale
    ADD CONSTRAINT uq_pos_sale__public_id UNIQUE (public_id);

--
-- pos_sale uq_pos_sale__tenant_id_id
--
ALTER TABLE ONLY erp.pos_sale
    ADD CONSTRAINT uq_pos_sale__tenant_id_id UNIQUE (tenant_id, id);

--
-- pos_sale uq_pos_sale__tenant_id_reference
--
ALTER TABLE ONLY erp.pos_sale
    ADD CONSTRAINT uq_pos_sale__tenant_id_reference UNIQUE (tenant_id, reference);

--
-- pos_sale_line uq_pos_sale_line__tenant_id
--
ALTER TABLE ONLY erp.pos_sale_line
    ADD CONSTRAINT uq_pos_sale_line__tenant_id UNIQUE (tenant_id, id);

--
-- production_phase uq_production_phase__tenant_id_code
--
ALTER TABLE ONLY erp.production_phase
    ADD CONSTRAINT uq_production_phase__tenant_id_code UNIQUE (tenant_id, code);

--
-- production_phase uq_production_phase__tenant_id_id
--
ALTER TABLE ONLY erp.production_phase
    ADD CONSTRAINT uq_production_phase__tenant_id_id UNIQUE (tenant_id, id);

--
-- recipe uq_recipe__public_id
--
ALTER TABLE ONLY erp.recipe
    ADD CONSTRAINT uq_recipe__public_id UNIQUE (public_id);

--
-- recipe uq_recipe__tenant_id_id
--
ALTER TABLE ONLY erp.recipe
    ADD CONSTRAINT uq_recipe__tenant_id_id UNIQUE (tenant_id, id);

--
-- recipe_line uq_recipe_line__version_id_material_id
--
ALTER TABLE ONLY erp.recipe_line
    ADD CONSTRAINT uq_recipe_line__version_id_material_id UNIQUE (version_id, material_id);

--
-- recipe_version uq_recipe_version__recipe_id_version_number
--
ALTER TABLE ONLY erp.recipe_version
    ADD CONSTRAINT uq_recipe_version__recipe_id_version_number UNIQUE (recipe_id, version_number);

--
-- recipe_version uq_recipe_version__tenant_id_id
--
ALTER TABLE ONLY erp.recipe_version
    ADD CONSTRAINT uq_recipe_version__tenant_id_id UNIQUE (tenant_id, id);

--
-- sales_order uq_sales_order__public_id
--
ALTER TABLE ONLY erp.sales_order
    ADD CONSTRAINT uq_sales_order__public_id UNIQUE (public_id);

--
-- sales_order uq_sales_order__tenant_id_id
--
ALTER TABLE ONLY erp.sales_order
    ADD CONSTRAINT uq_sales_order__tenant_id_id UNIQUE (tenant_id, id);

--
-- sales_order uq_sales_order__tenant_id_reference
--
ALTER TABLE ONLY erp.sales_order
    ADD CONSTRAINT uq_sales_order__tenant_id_reference UNIQUE (tenant_id, reference);

--
-- sales_order_line uq_sales_order_line__tenant_id_id
--
ALTER TABLE ONLY erp.sales_order_line
    ADD CONSTRAINT uq_sales_order_line__tenant_id_id UNIQUE (tenant_id, id);

--
-- seed_lot uq_seed_lot__public_id
--
ALTER TABLE ONLY erp.seed_lot
    ADD CONSTRAINT uq_seed_lot__public_id UNIQUE (public_id);

--
-- seed_lot uq_seed_lot__tenant_id_code
--
ALTER TABLE ONLY erp.seed_lot
    ADD CONSTRAINT uq_seed_lot__tenant_id_code UNIQUE (tenant_id, code);

--
-- seed_lot uq_seed_lot__tenant_id_id
--
ALTER TABLE ONLY erp.seed_lot
    ADD CONSTRAINT uq_seed_lot__tenant_id_id UNIQUE (tenant_id, id);

--
-- seed_production_material uq_seed_production_material__run_id_material_id
--
ALTER TABLE ONLY erp.seed_production_material
    ADD CONSTRAINT uq_seed_production_material__run_id_material_id UNIQUE (run_id, material_id);

--
-- seed_production_run uq_seed_production_run__output_lot_id
--
ALTER TABLE ONLY erp.seed_production_run
    ADD CONSTRAINT uq_seed_production_run__output_lot_id UNIQUE (output_lot_id);

--
-- seed_production_run uq_seed_production_run__public_id
--
ALTER TABLE ONLY erp.seed_production_run
    ADD CONSTRAINT uq_seed_production_run__public_id UNIQUE (public_id);

--
-- seed_production_run uq_seed_production_run__tenant_id_code
--
ALTER TABLE ONLY erp.seed_production_run
    ADD CONSTRAINT uq_seed_production_run__tenant_id_code UNIQUE (tenant_id, code);

--
-- seed_production_run uq_seed_production_run__tenant_id_id
--
ALTER TABLE ONLY erp.seed_production_run
    ADD CONSTRAINT uq_seed_production_run__tenant_id_id UNIQUE (tenant_id, id);

--
-- sensor uq_sensor__public_id
--
ALTER TABLE ONLY erp.sensor
    ADD CONSTRAINT uq_sensor__public_id UNIQUE (public_id);

--
-- sensor uq_sensor__tenant_id_device_id_name
--
ALTER TABLE ONLY erp.sensor
    ADD CONSTRAINT uq_sensor__tenant_id_device_id_name UNIQUE (tenant_id, device_id, name);

--
-- sensor uq_sensor__tenant_id_id
--
ALTER TABLE ONLY erp.sensor
    ADD CONSTRAINT uq_sensor__tenant_id_id UNIQUE (tenant_id, id);

--
-- sterilization_input uq_sterilization_input__run_id_source_lot_id
--
ALTER TABLE ONLY erp.sterilization_input
    ADD CONSTRAINT uq_sterilization_input__run_id_source_lot_id UNIQUE (run_id, source_lot_id);

--
-- sterilization_run uq_sterilization_run__output_lot_id
--
ALTER TABLE ONLY erp.sterilization_run
    ADD CONSTRAINT uq_sterilization_run__output_lot_id UNIQUE (output_lot_id);

--
-- sterilization_run uq_sterilization_run__public_id
--
ALTER TABLE ONLY erp.sterilization_run
    ADD CONSTRAINT uq_sterilization_run__public_id UNIQUE (public_id);

--
-- sterilization_run uq_sterilization_run__tenant_id_code
--
ALTER TABLE ONLY erp.sterilization_run
    ADD CONSTRAINT uq_sterilization_run__tenant_id_code UNIQUE (tenant_id, code);

--
-- sterilization_run uq_sterilization_run__tenant_id_id
--
ALTER TABLE ONLY erp.sterilization_run
    ADD CONSTRAINT uq_sterilization_run__tenant_id_id UNIQUE (tenant_id, id);

--
-- supplier uq_supplier__public_id
--
ALTER TABLE ONLY erp.supplier
    ADD CONSTRAINT uq_supplier__public_id UNIQUE (public_id);

--
-- supplier uq_supplier__tenant_id_id
--
ALTER TABLE ONLY erp.supplier
    ADD CONSTRAINT uq_supplier__tenant_id_id UNIQUE (tenant_id, id);

--
-- tenant uq_tenant__public_id
--
ALTER TABLE ONLY erp.tenant
    ADD CONSTRAINT uq_tenant__public_id UNIQUE (public_id);

--
-- tenant uq_tenant__slug
--
ALTER TABLE ONLY erp.tenant
    ADD CONSTRAINT uq_tenant__slug UNIQUE (slug);

--
-- uom uq_uom__tenant_code
--
ALTER TABLE ONLY erp.uom
    ADD CONSTRAINT uq_uom__tenant_code UNIQUE (tenant_id, code);

--
-- uom uq_uom__tenant_id
--
ALTER TABLE ONLY erp.uom
    ADD CONSTRAINT uq_uom__tenant_id UNIQUE (tenant_id, id);

--
-- user_profile uq_user_profile__public_id
--
ALTER TABLE ONLY erp.user_profile
    ADD CONSTRAINT uq_user_profile__public_id UNIQUE (public_id);

--
-- variety uq_variety__public_id
--
ALTER TABLE ONLY erp.variety
    ADD CONSTRAINT uq_variety__public_id UNIQUE (public_id);

--
-- variety uq_variety__tenant_id_id
--
ALTER TABLE ONLY erp.variety
    ADD CONSTRAINT uq_variety__tenant_id_id UNIQUE (tenant_id, id);

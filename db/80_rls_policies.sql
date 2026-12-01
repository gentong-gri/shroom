-- ============================================================================
-- 80. Row level security & policy
-- Dihasilkan dari skema kanonik. Jangan diedit manual tanpa memperbarui tes.
-- ============================================================================
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SET check_function_bodies = false;
SET client_min_messages = warning;
SET row_security = off;
SELECT pg_catalog.set_config('search_path', '', false);

--
-- attendance
--
ALTER TABLE erp.attendance ENABLE ROW LEVEL SECURITY;

--
-- audit_log
--
ALTER TABLE erp.audit_log ENABLE ROW LEVEL SECURITY;

--
-- audit_log_2026_11
--
ALTER TABLE erp.audit_log_2026_11 ENABLE ROW LEVEL SECURITY;

--
-- audit_log_2026_12
--
ALTER TABLE erp.audit_log_2026_12 ENABLE ROW LEVEL SECURITY;

--
-- audit_log_2027_01
--
ALTER TABLE erp.audit_log_2027_01 ENABLE ROW LEVEL SECURITY;

--
-- audit_log_2027_02
--
ALTER TABLE erp.audit_log_2027_02 ENABLE ROW LEVEL SECURITY;

--
-- audit_log_2027_03
--
ALTER TABLE erp.audit_log_2027_03 ENABLE ROW LEVEL SECURITY;

--
-- audit_log_2027_04
--
ALTER TABLE erp.audit_log_2027_04 ENABLE ROW LEVEL SECURITY;

--
-- audit_log_2027_05
--
ALTER TABLE erp.audit_log_2027_05 ENABLE ROW LEVEL SECURITY;

--
-- audit_log_2027_06
--
ALTER TABLE erp.audit_log_2027_06 ENABLE ROW LEVEL SECURITY;

--
-- audit_log_2027_07
--
ALTER TABLE erp.audit_log_2027_07 ENABLE ROW LEVEL SECURITY;

--
-- audit_log_2027_08
--
ALTER TABLE erp.audit_log_2027_08 ENABLE ROW LEVEL SECURITY;

--
-- audit_log_2027_09
--
ALTER TABLE erp.audit_log_2027_09 ENABLE ROW LEVEL SECURITY;

--
-- audit_log_2027_10
--
ALTER TABLE erp.audit_log_2027_10 ENABLE ROW LEVEL SECURITY;

--
-- audit_log_2027_11
--
ALTER TABLE erp.audit_log_2027_11 ENABLE ROW LEVEL SECURITY;

--
-- baglog_log
--
ALTER TABLE erp.baglog_log ENABLE ROW LEVEL SECURITY;

--
-- buyer
--
ALTER TABLE erp.buyer ENABLE ROW LEVEL SECURITY;

--
-- cost_adjustment
--
ALTER TABLE erp.cost_adjustment ENABLE ROW LEVEL SECURITY;

--
-- customer_access
--
ALTER TABLE erp.customer_access ENABLE ROW LEVEL SECURITY;

--
-- customer_price
--
ALTER TABLE erp.customer_price ENABLE ROW LEVEL SECURITY;

--
-- device
--
ALTER TABLE erp.device ENABLE ROW LEVEL SECURITY;

--
-- doc_sequence
--
ALTER TABLE erp.doc_sequence ENABLE ROW LEVEL SECURITY;

--
-- employee
--
ALTER TABLE erp.employee ENABLE ROW LEVEL SECURITY;

--
-- fingerprint_device
--
ALTER TABLE erp.fingerprint_device ENABLE ROW LEVEL SECURITY;

--
-- fingerprint_log
--
ALTER TABLE erp.fingerprint_log ENABLE ROW LEVEL SECURITY;

--
-- general_overhead_line
--
ALTER TABLE erp.general_overhead_line ENABLE ROW LEVEL SECURITY;

--
-- general_overhead_month
--
ALTER TABLE erp.general_overhead_month ENABLE ROW LEVEL SECURITY;

--
-- grade
--
ALTER TABLE erp.grade ENABLE ROW LEVEL SECURITY;

--
-- harvest
--
ALTER TABLE erp.harvest ENABLE ROW LEVEL SECURITY;

--
-- harvest_overhead_allocation
--
ALTER TABLE erp.harvest_overhead_allocation ENABLE ROW LEVEL SECURITY;

--
-- idempotency_key
--
ALTER TABLE erp.idempotency_key ENABLE ROW LEVEL SECURITY;

--
-- incubation_record
--
ALTER TABLE erp.incubation_record ENABLE ROW LEVEL SECURITY;

--
-- inoculation_batch
--
ALTER TABLE erp.inoculation_batch ENABLE ROW LEVEL SECURITY;

--
-- inoculation_run
--
ALTER TABLE erp.inoculation_run ENABLE ROW LEVEL SECURITY;

--
-- invoice
--
ALTER TABLE erp.invoice ENABLE ROW LEVEL SECURITY;

--
-- invoice_line
--
ALTER TABLE erp.invoice_line ENABLE ROW LEVEL SECURITY;

--
-- leave_request
--
ALTER TABLE erp.leave_request ENABLE ROW LEVEL SECURITY;

--
-- location
--
ALTER TABLE erp.location ENABLE ROW LEVEL SECURITY;

--
-- lot
--
ALTER TABLE erp.lot ENABLE ROW LEVEL SECURITY;

--
-- lot_material
--
ALTER TABLE erp.lot_material ENABLE ROW LEVEL SECURITY;

--
-- lot_movement
--
ALTER TABLE erp.lot_movement ENABLE ROW LEVEL SECURITY;

--
-- machine
--
ALTER TABLE erp.machine ENABLE ROW LEVEL SECURITY;

--
-- machine_depreciation
--
ALTER TABLE erp.machine_depreciation ENABLE ROW LEVEL SECURITY;

--
-- machine_energy_bill
--
ALTER TABLE erp.machine_energy_bill ENABLE ROW LEVEL SECURITY;

--
-- machine_energy_reconciliation
--
ALTER TABLE erp.machine_energy_reconciliation ENABLE ROW LEVEL SECURITY;

--
-- machine_rate
--
ALTER TABLE erp.machine_rate ENABLE ROW LEVEL SECURITY;

--
-- machine_usage
--
ALTER TABLE erp.machine_usage ENABLE ROW LEVEL SECURITY;

--
-- machine_usage_adjustment
--
ALTER TABLE erp.machine_usage_adjustment ENABLE ROW LEVEL SECURITY;

--
-- material
--
ALTER TABLE erp.material ENABLE ROW LEVEL SECURITY;

--
-- material_balance
--
ALTER TABLE erp.material_balance ENABLE ROW LEVEL SECURITY;

--
-- material_movement
--
ALTER TABLE erp.material_movement ENABLE ROW LEVEL SECURITY;

--
-- membership
--
ALTER TABLE erp.membership ENABLE ROW LEVEL SECURITY;

--
-- payment
--
ALTER TABLE erp.payment ENABLE ROW LEVEL SECURITY;

--
-- payroll
--
ALTER TABLE erp.payroll ENABLE ROW LEVEL SECURITY;

--
-- phase_material_usage
--
ALTER TABLE erp.phase_material_usage ENABLE ROW LEVEL SECURITY;

--
-- plastic_preset
--
ALTER TABLE erp.plastic_preset ENABLE ROW LEVEL SECURITY;

--
-- pos_sale
--
ALTER TABLE erp.pos_sale ENABLE ROW LEVEL SECURITY;

--
-- pos_sale_line
--
ALTER TABLE erp.pos_sale_line ENABLE ROW LEVEL SECURITY;

--
-- production_phase
--
ALTER TABLE erp.production_phase ENABLE ROW LEVEL SECURITY;

--
-- recipe
--
ALTER TABLE erp.recipe ENABLE ROW LEVEL SECURITY;

--
-- recipe_line
--
ALTER TABLE erp.recipe_line ENABLE ROW LEVEL SECURITY;

--
-- recipe_version
--
ALTER TABLE erp.recipe_version ENABLE ROW LEVEL SECURITY;

--
-- role
--
ALTER TABLE erp.role ENABLE ROW LEVEL SECURITY;

--
-- sales_order
--
ALTER TABLE erp.sales_order ENABLE ROW LEVEL SECURITY;

--
-- sales_order_line
--
ALTER TABLE erp.sales_order_line ENABLE ROW LEVEL SECURITY;

--
-- seed_balance
--
ALTER TABLE erp.seed_balance ENABLE ROW LEVEL SECURITY;

--
-- seed_lot
--
ALTER TABLE erp.seed_lot ENABLE ROW LEVEL SECURITY;

--
-- seed_movement
--
ALTER TABLE erp.seed_movement ENABLE ROW LEVEL SECURITY;

--
-- seed_production_material
--
ALTER TABLE erp.seed_production_material ENABLE ROW LEVEL SECURITY;

--
-- seed_production_run
--
ALTER TABLE erp.seed_production_run ENABLE ROW LEVEL SECURITY;

--
-- sensor
--
ALTER TABLE erp.sensor ENABLE ROW LEVEL SECURITY;

--
-- sensor_reading
--
ALTER TABLE erp.sensor_reading ENABLE ROW LEVEL SECURITY;

--
-- sensor_reading_2026_11
--
ALTER TABLE erp.sensor_reading_2026_11 ENABLE ROW LEVEL SECURITY;

--
-- sensor_reading_2026_12
--
ALTER TABLE erp.sensor_reading_2026_12 ENABLE ROW LEVEL SECURITY;

--
-- sensor_reading_2027_01
--
ALTER TABLE erp.sensor_reading_2027_01 ENABLE ROW LEVEL SECURITY;

--
-- sensor_reading_2027_02
--
ALTER TABLE erp.sensor_reading_2027_02 ENABLE ROW LEVEL SECURITY;

--
-- sensor_reading_2027_03
--
ALTER TABLE erp.sensor_reading_2027_03 ENABLE ROW LEVEL SECURITY;

--
-- sensor_reading_2027_04
--
ALTER TABLE erp.sensor_reading_2027_04 ENABLE ROW LEVEL SECURITY;

--
-- sensor_reading_2027_05
--
ALTER TABLE erp.sensor_reading_2027_05 ENABLE ROW LEVEL SECURITY;

--
-- sensor_reading_2027_06
--
ALTER TABLE erp.sensor_reading_2027_06 ENABLE ROW LEVEL SECURITY;

--
-- sensor_reading_2027_07
--
ALTER TABLE erp.sensor_reading_2027_07 ENABLE ROW LEVEL SECURITY;

--
-- sensor_reading_2027_08
--
ALTER TABLE erp.sensor_reading_2027_08 ENABLE ROW LEVEL SECURITY;

--
-- sensor_reading_2027_09
--
ALTER TABLE erp.sensor_reading_2027_09 ENABLE ROW LEVEL SECURITY;

--
-- sensor_reading_2027_10
--
ALTER TABLE erp.sensor_reading_2027_10 ENABLE ROW LEVEL SECURITY;

--
-- sensor_reading_2027_11
--
ALTER TABLE erp.sensor_reading_2027_11 ENABLE ROW LEVEL SECURITY;

--
-- sensor_reading_hourly
--
ALTER TABLE erp.sensor_reading_hourly ENABLE ROW LEVEL SECURITY;

--
-- sterilization_input
--
ALTER TABLE erp.sterilization_input ENABLE ROW LEVEL SECURITY;

--
-- sterilization_run
--
ALTER TABLE erp.sterilization_run ENABLE ROW LEVEL SECURITY;

--
-- stock_allocation
--
ALTER TABLE erp.stock_allocation ENABLE ROW LEVEL SECURITY;

--
-- subscription
--
ALTER TABLE erp.subscription ENABLE ROW LEVEL SECURITY;

--
-- supplier
--
ALTER TABLE erp.supplier ENABLE ROW LEVEL SECURITY;

--
-- sync_change_log
--
ALTER TABLE erp.sync_change_log ENABLE ROW LEVEL SECURITY;

--
-- uom
--
ALTER TABLE erp.uom ENABLE ROW LEVEL SECURITY;

--
-- user_role
--
ALTER TABLE erp.user_role ENABLE ROW LEVEL SECURITY;

--
-- variety
--
ALTER TABLE erp.variety ENABLE ROW LEVEL SECURITY;

--
-- PostgreSQL database dump complete
--

--
-- membership membership_self
--
CREATE POLICY membership_self ON erp.membership USING ((user_id = erp.current_user_id())) WITH CHECK (((user_id = erp.current_user_id()) AND (tenant_id = erp.current_tenant_id())));

--
-- role role_system
--
CREATE POLICY role_system ON erp.role USING (((tenant_id IS NULL) OR (tenant_id = erp.current_tenant_id()))) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- attendance tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.attendance USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- audit_log tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.audit_log USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- audit_log_2026_11 tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.audit_log_2026_11 USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- audit_log_2026_12 tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.audit_log_2026_12 USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- audit_log_2027_01 tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.audit_log_2027_01 USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- audit_log_2027_02 tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.audit_log_2027_02 USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- audit_log_2027_03 tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.audit_log_2027_03 USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- audit_log_2027_04 tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.audit_log_2027_04 USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- audit_log_2027_05 tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.audit_log_2027_05 USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- audit_log_2027_06 tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.audit_log_2027_06 USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- audit_log_2027_07 tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.audit_log_2027_07 USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- audit_log_2027_08 tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.audit_log_2027_08 USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- audit_log_2027_09 tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.audit_log_2027_09 USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- audit_log_2027_10 tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.audit_log_2027_10 USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- audit_log_2027_11 tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.audit_log_2027_11 USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- baglog_log tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.baglog_log USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- buyer tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.buyer USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- cost_adjustment tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.cost_adjustment USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- customer_access tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.customer_access USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- customer_price tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.customer_price USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- device tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.device USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- doc_sequence tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.doc_sequence USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- employee tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.employee USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- fingerprint_device tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.fingerprint_device USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- fingerprint_log tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.fingerprint_log USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- general_overhead_line tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.general_overhead_line USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- general_overhead_month tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.general_overhead_month USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- grade tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.grade USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- harvest tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.harvest USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- harvest_overhead_allocation tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.harvest_overhead_allocation USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- idempotency_key tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.idempotency_key USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- incubation_record tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.incubation_record USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- inoculation_batch tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.inoculation_batch USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- inoculation_run tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.inoculation_run USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- invoice tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.invoice USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- invoice_line tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.invoice_line USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- leave_request tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.leave_request USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- location tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.location USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- lot tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.lot USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- lot_material tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.lot_material USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- lot_movement tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.lot_movement USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- machine tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.machine USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- machine_depreciation tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.machine_depreciation USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- machine_energy_bill tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.machine_energy_bill USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- machine_energy_reconciliation tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.machine_energy_reconciliation USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- machine_rate tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.machine_rate USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- machine_usage tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.machine_usage USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- machine_usage_adjustment tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.machine_usage_adjustment USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- material tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.material USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- material_balance tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.material_balance USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- material_movement tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.material_movement USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- membership tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.membership USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- payment tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.payment USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- payroll tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.payroll USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- phase_material_usage tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.phase_material_usage USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- plastic_preset tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.plastic_preset USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- pos_sale tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.pos_sale USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- pos_sale_line tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.pos_sale_line USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- production_phase tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.production_phase USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- recipe tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.recipe USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- recipe_line tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.recipe_line USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- recipe_version tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.recipe_version USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- role tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.role USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- sales_order tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.sales_order USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- sales_order_line tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.sales_order_line USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- seed_balance tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.seed_balance USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- seed_lot tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.seed_lot USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- seed_movement tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.seed_movement USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- seed_production_material tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.seed_production_material USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- seed_production_run tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.seed_production_run USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- sensor tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.sensor USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- sensor_reading tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.sensor_reading USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- sensor_reading_2026_11 tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.sensor_reading_2026_11 USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- sensor_reading_2026_12 tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.sensor_reading_2026_12 USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- sensor_reading_2027_01 tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.sensor_reading_2027_01 USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- sensor_reading_2027_02 tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.sensor_reading_2027_02 USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- sensor_reading_2027_03 tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.sensor_reading_2027_03 USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- sensor_reading_2027_04 tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.sensor_reading_2027_04 USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- sensor_reading_2027_05 tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.sensor_reading_2027_05 USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- sensor_reading_2027_06 tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.sensor_reading_2027_06 USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- sensor_reading_2027_07 tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.sensor_reading_2027_07 USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- sensor_reading_2027_08 tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.sensor_reading_2027_08 USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- sensor_reading_2027_09 tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.sensor_reading_2027_09 USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- sensor_reading_2027_10 tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.sensor_reading_2027_10 USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- sensor_reading_2027_11 tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.sensor_reading_2027_11 USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- sensor_reading_hourly tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.sensor_reading_hourly USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- sterilization_input tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.sterilization_input USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- sterilization_run tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.sterilization_run USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- stock_allocation tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.stock_allocation USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- subscription tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.subscription USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- supplier tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.supplier USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- sync_change_log tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.sync_change_log USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- uom tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.uom USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- user_role tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.user_role USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- variety tenant_isolation
--
CREATE POLICY tenant_isolation ON erp.variety USING ((tenant_id = erp.current_tenant_id())) WITH CHECK ((tenant_id = erp.current_tenant_id()));

--
-- user_role user_role_self
--
CREATE POLICY user_role_self ON erp.user_role USING ((user_id = erp.current_user_id())) WITH CHECK (((user_id = erp.current_user_id()) AND (tenant_id = erp.current_tenant_id())));

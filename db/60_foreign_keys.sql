-- ============================================================================
-- 60. Foreign key
-- Dihasilkan dari skema kanonik. Jangan diedit manual tanpa memperbarui tes.
-- ============================================================================
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SET check_function_bodies = false;
SET client_min_messages = warning;
SET row_security = off;
SELECT pg_catalog.set_config('search_path', '', false);

--
-- attendance fk_attendance__tenant_id
--
ALTER TABLE ONLY erp.attendance
    ADD CONSTRAINT fk_attendance__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- attendance fk_attendance__tenant_id_employee_id
--
ALTER TABLE ONLY erp.attendance
    ADD CONSTRAINT fk_attendance__tenant_id_employee_id FOREIGN KEY (tenant_id, employee_id) REFERENCES erp.employee(tenant_id, id);

--
-- audit_log fk_audit_log__tenant_id
--
ALTER TABLE erp.audit_log
    ADD CONSTRAINT fk_audit_log__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- audit_log fk_audit_log__user_id
--
ALTER TABLE erp.audit_log
    ADD CONSTRAINT fk_audit_log__user_id FOREIGN KEY (user_id) REFERENCES erp.app_user(id);

--
-- baglog_log fk_baglog_log__tenant_id
--
ALTER TABLE ONLY erp.baglog_log
    ADD CONSTRAINT fk_baglog_log__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- baglog_log fk_baglog_log__tenant_id_mixing_lot_id
--
ALTER TABLE ONLY erp.baglog_log
    ADD CONSTRAINT fk_baglog_log__tenant_id_mixing_lot_id FOREIGN KEY (tenant_id, mixing_lot_id) REFERENCES erp.lot(tenant_id, id);

--
-- baglog_log fk_baglog_log__tenant_id_plastic_preset_id
--
ALTER TABLE ONLY erp.baglog_log
    ADD CONSTRAINT fk_baglog_log__tenant_id_plastic_preset_id FOREIGN KEY (tenant_id, plastic_preset_id) REFERENCES erp.plastic_preset(tenant_id, id);

--
-- buyer fk_buyer__tenant_id
--
ALTER TABLE ONLY erp.buyer
    ADD CONSTRAINT fk_buyer__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- cost_adjustment fk_cost_adjustment__recorded_by_id
--
ALTER TABLE ONLY erp.cost_adjustment
    ADD CONSTRAINT fk_cost_adjustment__recorded_by_id FOREIGN KEY (recorded_by_id) REFERENCES erp.app_user(id);

--
-- cost_adjustment fk_cost_adjustment__tenant_id
--
ALTER TABLE ONLY erp.cost_adjustment
    ADD CONSTRAINT fk_cost_adjustment__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- customer_access fk_customer_access__granted_by_id
--
ALTER TABLE ONLY erp.customer_access
    ADD CONSTRAINT fk_customer_access__granted_by_id FOREIGN KEY (granted_by_id) REFERENCES erp.app_user(id);

--
-- customer_access fk_customer_access__tenant_id
--
ALTER TABLE ONLY erp.customer_access
    ADD CONSTRAINT fk_customer_access__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- customer_access fk_customer_access__tenant_id_buyer_id
--
ALTER TABLE ONLY erp.customer_access
    ADD CONSTRAINT fk_customer_access__tenant_id_buyer_id FOREIGN KEY (tenant_id, buyer_id) REFERENCES erp.buyer(tenant_id, id);

--
-- customer_access fk_customer_access__user_id
--
ALTER TABLE ONLY erp.customer_access
    ADD CONSTRAINT fk_customer_access__user_id FOREIGN KEY (user_id) REFERENCES erp.app_user(id);

--
-- customer_price fk_customer_price__grade
--
ALTER TABLE ONLY erp.customer_price
    ADD CONSTRAINT fk_customer_price__grade FOREIGN KEY (tenant_id, grade_id) REFERENCES erp.grade(tenant_id, id);

--
-- customer_price fk_customer_price__tenant_id
--
ALTER TABLE ONLY erp.customer_price
    ADD CONSTRAINT fk_customer_price__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- customer_price fk_customer_price__tenant_id_buyer_id
--
ALTER TABLE ONLY erp.customer_price
    ADD CONSTRAINT fk_customer_price__tenant_id_buyer_id FOREIGN KEY (tenant_id, buyer_id) REFERENCES erp.buyer(tenant_id, id);

--
-- customer_price fk_customer_price__tenant_id_variety_id
--
ALTER TABLE ONLY erp.customer_price
    ADD CONSTRAINT fk_customer_price__tenant_id_variety_id FOREIGN KEY (tenant_id, variety_id) REFERENCES erp.variety(tenant_id, id);

--
-- device fk_device__tenant_id
--
ALTER TABLE ONLY erp.device
    ADD CONSTRAINT fk_device__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- device fk_device__tenant_id_location_id
--
ALTER TABLE ONLY erp.device
    ADD CONSTRAINT fk_device__tenant_id_location_id FOREIGN KEY (tenant_id, location_id) REFERENCES erp.location(tenant_id, id);

--
-- doc_sequence fk_doc_sequence__tenant_id
--
ALTER TABLE ONLY erp.doc_sequence
    ADD CONSTRAINT fk_doc_sequence__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- employee fk_employee__tenant_id
--
ALTER TABLE ONLY erp.employee
    ADD CONSTRAINT fk_employee__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- fingerprint_device fk_fingerprint_device__tenant_id
--
ALTER TABLE ONLY erp.fingerprint_device
    ADD CONSTRAINT fk_fingerprint_device__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- fingerprint_device fk_fingerprint_device__tenant_id_location_id
--
ALTER TABLE ONLY erp.fingerprint_device
    ADD CONSTRAINT fk_fingerprint_device__tenant_id_location_id FOREIGN KEY (tenant_id, location_id) REFERENCES erp.location(tenant_id, id);

--
-- fingerprint_log fk_fingerprint_log__tenant_id
--
ALTER TABLE ONLY erp.fingerprint_log
    ADD CONSTRAINT fk_fingerprint_log__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- fingerprint_log fk_fingerprint_log__tenant_id_attendance_id
--
ALTER TABLE ONLY erp.fingerprint_log
    ADD CONSTRAINT fk_fingerprint_log__tenant_id_attendance_id FOREIGN KEY (tenant_id, attendance_id) REFERENCES erp.attendance(tenant_id, id);

--
-- fingerprint_log fk_fingerprint_log__tenant_id_device_id
--
ALTER TABLE ONLY erp.fingerprint_log
    ADD CONSTRAINT fk_fingerprint_log__tenant_id_device_id FOREIGN KEY (tenant_id, device_id) REFERENCES erp.fingerprint_device(tenant_id, id);

--
-- general_overhead_line fk_general_overhead_line__tenant_id
--
ALTER TABLE ONLY erp.general_overhead_line
    ADD CONSTRAINT fk_general_overhead_line__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- general_overhead_line fk_general_overhead_line__tenant_id_month_id
--
ALTER TABLE ONLY erp.general_overhead_line
    ADD CONSTRAINT fk_general_overhead_line__tenant_id_month_id FOREIGN KEY (tenant_id, month_id) REFERENCES erp.general_overhead_month(tenant_id, id) ON DELETE CASCADE;

--
-- general_overhead_month fk_general_overhead_month__tenant_id
--
ALTER TABLE ONLY erp.general_overhead_month
    ADD CONSTRAINT fk_general_overhead_month__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- grade fk_grade__tenant_id
--
ALTER TABLE ONLY erp.grade
    ADD CONSTRAINT fk_grade__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- harvest fk_harvest__grade
--
ALTER TABLE ONLY erp.harvest
    ADD CONSTRAINT fk_harvest__grade FOREIGN KEY (tenant_id, grade_id) REFERENCES erp.grade(tenant_id, id);

--
-- harvest fk_harvest__tenant_id
--
ALTER TABLE ONLY erp.harvest
    ADD CONSTRAINT fk_harvest__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- harvest fk_harvest__tenant_id_location_id
--
ALTER TABLE ONLY erp.harvest
    ADD CONSTRAINT fk_harvest__tenant_id_location_id FOREIGN KEY (tenant_id, location_id) REFERENCES erp.location(tenant_id, id);

--
-- harvest fk_harvest__tenant_id_lot_id
--
ALTER TABLE ONLY erp.harvest
    ADD CONSTRAINT fk_harvest__tenant_id_lot_id FOREIGN KEY (tenant_id, lot_id) REFERENCES erp.lot(tenant_id, id);

--
-- harvest_overhead_allocation fk_harvest_overhead_allocation__tenant_id
--
ALTER TABLE ONLY erp.harvest_overhead_allocation
    ADD CONSTRAINT fk_harvest_overhead_allocation__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- harvest_overhead_allocation fk_harvest_overhead_allocation__tenant_id_harvest_id
--
ALTER TABLE ONLY erp.harvest_overhead_allocation
    ADD CONSTRAINT fk_harvest_overhead_allocation__tenant_id_harvest_id FOREIGN KEY (tenant_id, harvest_id) REFERENCES erp.harvest(tenant_id, id);

--
-- harvest_overhead_allocation fk_harvest_overhead_allocation__tenant_id_month_id
--
ALTER TABLE ONLY erp.harvest_overhead_allocation
    ADD CONSTRAINT fk_harvest_overhead_allocation__tenant_id_month_id FOREIGN KEY (tenant_id, month_id) REFERENCES erp.general_overhead_month(tenant_id, id);

--
-- idempotency_key fk_idempotency_key__tenant_id
--
ALTER TABLE ONLY erp.idempotency_key
    ADD CONSTRAINT fk_idempotency_key__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- incubation_record fk_incubation_record__recorded_by_id
--
ALTER TABLE ONLY erp.incubation_record
    ADD CONSTRAINT fk_incubation_record__recorded_by_id FOREIGN KEY (recorded_by_id) REFERENCES erp.app_user(id);

--
-- incubation_record fk_incubation_record__tenant_id
--
ALTER TABLE ONLY erp.incubation_record
    ADD CONSTRAINT fk_incubation_record__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- incubation_record fk_incubation_record__tenant_id_lot_id
--
ALTER TABLE ONLY erp.incubation_record
    ADD CONSTRAINT fk_incubation_record__tenant_id_lot_id FOREIGN KEY (tenant_id, lot_id) REFERENCES erp.lot(tenant_id, id) ON DELETE CASCADE;

--
-- inoculation_batch fk_inoculation_batch__tenant_id
--
ALTER TABLE ONLY erp.inoculation_batch
    ADD CONSTRAINT fk_inoculation_batch__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- inoculation_batch fk_inoculation_batch__tenant_id_output_lot_id
--
ALTER TABLE ONLY erp.inoculation_batch
    ADD CONSTRAINT fk_inoculation_batch__tenant_id_output_lot_id FOREIGN KEY (tenant_id, output_lot_id) REFERENCES erp.lot(tenant_id, id);

--
-- inoculation_batch fk_inoculation_batch__tenant_id_run_id
--
ALTER TABLE ONLY erp.inoculation_batch
    ADD CONSTRAINT fk_inoculation_batch__tenant_id_run_id FOREIGN KEY (tenant_id, run_id) REFERENCES erp.inoculation_run(tenant_id, id) ON DELETE CASCADE;

--
-- inoculation_batch fk_inoculation_batch__tenant_id_seed_lot_id
--
ALTER TABLE ONLY erp.inoculation_batch
    ADD CONSTRAINT fk_inoculation_batch__tenant_id_seed_lot_id FOREIGN KEY (tenant_id, seed_lot_id) REFERENCES erp.seed_lot(tenant_id, id);

--
-- inoculation_batch fk_inoculation_batch__tenant_id_variety_id
--
ALTER TABLE ONLY erp.inoculation_batch
    ADD CONSTRAINT fk_inoculation_batch__tenant_id_variety_id FOREIGN KEY (tenant_id, variety_id) REFERENCES erp.variety(tenant_id, id);

--
-- inoculation_run fk_inoculation_run__tenant_id
--
ALTER TABLE ONLY erp.inoculation_run
    ADD CONSTRAINT fk_inoculation_run__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- inoculation_run fk_inoculation_run__tenant_id_source_lot_id
--
ALTER TABLE ONLY erp.inoculation_run
    ADD CONSTRAINT fk_inoculation_run__tenant_id_source_lot_id FOREIGN KEY (tenant_id, source_lot_id) REFERENCES erp.lot(tenant_id, id);

--
-- invoice fk_invoice__created_by_id
--
ALTER TABLE ONLY erp.invoice
    ADD CONSTRAINT fk_invoice__created_by_id FOREIGN KEY (created_by_id) REFERENCES erp.app_user(id);

--
-- invoice fk_invoice__pos_sale
--
ALTER TABLE ONLY erp.invoice
    ADD CONSTRAINT fk_invoice__pos_sale FOREIGN KEY (tenant_id, pos_sale_id) REFERENCES erp.pos_sale(tenant_id, id);

--
-- invoice fk_invoice__tenant_id
--
ALTER TABLE ONLY erp.invoice
    ADD CONSTRAINT fk_invoice__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- invoice fk_invoice__tenant_id_buyer_id
--
ALTER TABLE ONLY erp.invoice
    ADD CONSTRAINT fk_invoice__tenant_id_buyer_id FOREIGN KEY (tenant_id, buyer_id) REFERENCES erp.buyer(tenant_id, id);

--
-- invoice fk_invoice__tenant_id_sales_order_id
--
ALTER TABLE ONLY erp.invoice
    ADD CONSTRAINT fk_invoice__tenant_id_sales_order_id FOREIGN KEY (tenant_id, sales_order_id) REFERENCES erp.sales_order(tenant_id, id);

--
-- invoice_line fk_invoice_line__harvest
--
ALTER TABLE ONLY erp.invoice_line
    ADD CONSTRAINT fk_invoice_line__harvest FOREIGN KEY (tenant_id, harvest_id) REFERENCES erp.harvest(tenant_id, id);

--
-- invoice_line fk_invoice_line__pos_sale_line
--
ALTER TABLE ONLY erp.invoice_line
    ADD CONSTRAINT fk_invoice_line__pos_sale_line FOREIGN KEY (tenant_id, pos_sale_line_id) REFERENCES erp.pos_sale_line(tenant_id, id);

--
-- invoice_line fk_invoice_line__tenant_id
--
ALTER TABLE ONLY erp.invoice_line
    ADD CONSTRAINT fk_invoice_line__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- invoice_line fk_invoice_line__tenant_id_invoice_id
--
ALTER TABLE ONLY erp.invoice_line
    ADD CONSTRAINT fk_invoice_line__tenant_id_invoice_id FOREIGN KEY (tenant_id, invoice_id) REFERENCES erp.invoice(tenant_id, id) ON DELETE CASCADE;

--
-- invoice_line fk_invoice_line__tenant_id_sales_order_line_id
--
ALTER TABLE ONLY erp.invoice_line
    ADD CONSTRAINT fk_invoice_line__tenant_id_sales_order_line_id FOREIGN KEY (tenant_id, sales_order_line_id) REFERENCES erp.sales_order_line(tenant_id, id);

--
-- leave_request fk_leave_request__approved_by_id
--
ALTER TABLE ONLY erp.leave_request
    ADD CONSTRAINT fk_leave_request__approved_by_id FOREIGN KEY (approved_by_id) REFERENCES erp.app_user(id);

--
-- leave_request fk_leave_request__tenant_id
--
ALTER TABLE ONLY erp.leave_request
    ADD CONSTRAINT fk_leave_request__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- leave_request fk_leave_request__tenant_id_employee_id
--
ALTER TABLE ONLY erp.leave_request
    ADD CONSTRAINT fk_leave_request__tenant_id_employee_id FOREIGN KEY (tenant_id, employee_id) REFERENCES erp.employee(tenant_id, id);

--
-- location fk_location__tenant_id
--
ALTER TABLE ONLY erp.location
    ADD CONSTRAINT fk_location__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- lot fk_lot__tenant_id
--
ALTER TABLE ONLY erp.lot
    ADD CONSTRAINT fk_lot__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- lot fk_lot__tenant_id_recipe_version_id
--
ALTER TABLE ONLY erp.lot
    ADD CONSTRAINT fk_lot__tenant_id_recipe_version_id FOREIGN KEY (tenant_id, recipe_version_id) REFERENCES erp.recipe_version(tenant_id, id);

--
-- lot fk_lot__tenant_id_variety_id
--
ALTER TABLE ONLY erp.lot
    ADD CONSTRAINT fk_lot__tenant_id_variety_id FOREIGN KEY (tenant_id, variety_id) REFERENCES erp.variety(tenant_id, id);

--
-- lot_material fk_lot_material__tenant_id
--
ALTER TABLE ONLY erp.lot_material
    ADD CONSTRAINT fk_lot_material__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- lot_material fk_lot_material__tenant_id_lot_id
--
ALTER TABLE ONLY erp.lot_material
    ADD CONSTRAINT fk_lot_material__tenant_id_lot_id FOREIGN KEY (tenant_id, lot_id) REFERENCES erp.lot(tenant_id, id) ON DELETE CASCADE;

--
-- lot_material fk_lot_material__tenant_id_material_id
--
ALTER TABLE ONLY erp.lot_material
    ADD CONSTRAINT fk_lot_material__tenant_id_material_id FOREIGN KEY (tenant_id, material_id) REFERENCES erp.material(tenant_id, id);

--
-- lot_movement fk_lot_movement__created_by_id
--
ALTER TABLE ONLY erp.lot_movement
    ADD CONSTRAINT fk_lot_movement__created_by_id FOREIGN KEY (created_by_id) REFERENCES erp.app_user(id);

--
-- lot_movement fk_lot_movement__tenant_id
--
ALTER TABLE ONLY erp.lot_movement
    ADD CONSTRAINT fk_lot_movement__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- lot_movement fk_lot_movement__tenant_id_location_id
--
ALTER TABLE ONLY erp.lot_movement
    ADD CONSTRAINT fk_lot_movement__tenant_id_location_id FOREIGN KEY (tenant_id, location_id) REFERENCES erp.location(tenant_id, id);

--
-- lot_movement fk_lot_movement__tenant_id_lot_id
--
ALTER TABLE ONLY erp.lot_movement
    ADD CONSTRAINT fk_lot_movement__tenant_id_lot_id FOREIGN KEY (tenant_id, lot_id) REFERENCES erp.lot(tenant_id, id);

--
-- machine fk_machine__tenant_id
--
ALTER TABLE ONLY erp.machine
    ADD CONSTRAINT fk_machine__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- machine fk_machine__tenant_id_location_id
--
ALTER TABLE ONLY erp.machine
    ADD CONSTRAINT fk_machine__tenant_id_location_id FOREIGN KEY (tenant_id, location_id) REFERENCES erp.location(tenant_id, id);

--
-- machine_depreciation fk_machine_depreciation__tenant_id
--
ALTER TABLE ONLY erp.machine_depreciation
    ADD CONSTRAINT fk_machine_depreciation__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- machine_depreciation fk_machine_depreciation__tenant_id_machine_id
--
ALTER TABLE ONLY erp.machine_depreciation
    ADD CONSTRAINT fk_machine_depreciation__tenant_id_machine_id FOREIGN KEY (tenant_id, machine_id) REFERENCES erp.machine(tenant_id, id);

--
-- machine_energy_bill fk_machine_energy_bill__tenant_id
--
ALTER TABLE ONLY erp.machine_energy_bill
    ADD CONSTRAINT fk_machine_energy_bill__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- machine_energy_reconciliation fk_machine_energy_reconciliation__tenant_id
--
ALTER TABLE ONLY erp.machine_energy_reconciliation
    ADD CONSTRAINT fk_machine_energy_reconciliation__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- machine_energy_reconciliation fk_machine_energy_reconciliation__tenant_id_energy_bill_id
--
ALTER TABLE ONLY erp.machine_energy_reconciliation
    ADD CONSTRAINT fk_machine_energy_reconciliation__tenant_id_energy_bill_id FOREIGN KEY (tenant_id, energy_bill_id) REFERENCES erp.machine_energy_bill(tenant_id, id);

--
-- machine_rate fk_machine_rate__tenant_id
--
ALTER TABLE ONLY erp.machine_rate
    ADD CONSTRAINT fk_machine_rate__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- machine_usage fk_machine_usage__created_by_id
--
ALTER TABLE ONLY erp.machine_usage
    ADD CONSTRAINT fk_machine_usage__created_by_id FOREIGN KEY (created_by_id) REFERENCES erp.app_user(id);

--
-- machine_usage fk_machine_usage__tenant_id
--
ALTER TABLE ONLY erp.machine_usage
    ADD CONSTRAINT fk_machine_usage__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- machine_usage fk_machine_usage__tenant_id_lot_id
--
ALTER TABLE ONLY erp.machine_usage
    ADD CONSTRAINT fk_machine_usage__tenant_id_lot_id FOREIGN KEY (tenant_id, lot_id) REFERENCES erp.lot(tenant_id, id);

--
-- machine_usage fk_machine_usage__tenant_id_machine_id
--
ALTER TABLE ONLY erp.machine_usage
    ADD CONSTRAINT fk_machine_usage__tenant_id_machine_id FOREIGN KEY (tenant_id, machine_id) REFERENCES erp.machine(tenant_id, id);

--
-- machine_usage_adjustment fk_machine_usage_adjustment__recorded_by_id
--
ALTER TABLE ONLY erp.machine_usage_adjustment
    ADD CONSTRAINT fk_machine_usage_adjustment__recorded_by_id FOREIGN KEY (recorded_by_id) REFERENCES erp.app_user(id);

--
-- machine_usage_adjustment fk_machine_usage_adjustment__tenant_id
--
ALTER TABLE ONLY erp.machine_usage_adjustment
    ADD CONSTRAINT fk_machine_usage_adjustment__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- machine_usage_adjustment fk_machine_usage_adjustment__tenant_id_usage_id
--
ALTER TABLE ONLY erp.machine_usage_adjustment
    ADD CONSTRAINT fk_machine_usage_adjustment__tenant_id_usage_id FOREIGN KEY (tenant_id, usage_id) REFERENCES erp.machine_usage(tenant_id, id);

--
-- material fk_material__supplier
--
ALTER TABLE ONLY erp.material
    ADD CONSTRAINT fk_material__supplier FOREIGN KEY (tenant_id, supplier_id) REFERENCES erp.supplier(tenant_id, id);

--
-- material fk_material__tenant_id
--
ALTER TABLE ONLY erp.material
    ADD CONSTRAINT fk_material__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- material fk_material__tenant_id_production_phase_id
--
ALTER TABLE ONLY erp.material
    ADD CONSTRAINT fk_material__tenant_id_production_phase_id FOREIGN KEY (tenant_id, production_phase_id) REFERENCES erp.production_phase(tenant_id, id);

--
-- material fk_material__uom
--
ALTER TABLE ONLY erp.material
    ADD CONSTRAINT fk_material__uom FOREIGN KEY (tenant_id, uom_id) REFERENCES erp.uom(tenant_id, id);

--
-- material_balance fk_material_balance__tenant_id
--
ALTER TABLE ONLY erp.material_balance
    ADD CONSTRAINT fk_material_balance__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- material_balance fk_material_balance__tenant_id_material_id
--
ALTER TABLE ONLY erp.material_balance
    ADD CONSTRAINT fk_material_balance__tenant_id_material_id FOREIGN KEY (tenant_id, material_id) REFERENCES erp.material(tenant_id, id);

--
-- material_movement fk_material_movement__created_by_id
--
ALTER TABLE ONLY erp.material_movement
    ADD CONSTRAINT fk_material_movement__created_by_id FOREIGN KEY (created_by_id) REFERENCES erp.app_user(id);

--
-- material_movement fk_material_movement__reversal_of_id
--
ALTER TABLE ONLY erp.material_movement
    ADD CONSTRAINT fk_material_movement__reversal_of_id FOREIGN KEY (reversal_of_id) REFERENCES erp.material_movement(id);

--
-- material_movement fk_material_movement__tenant_id
--
ALTER TABLE ONLY erp.material_movement
    ADD CONSTRAINT fk_material_movement__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- material_movement fk_material_movement__tenant_id_lot_id
--
ALTER TABLE ONLY erp.material_movement
    ADD CONSTRAINT fk_material_movement__tenant_id_lot_id FOREIGN KEY (tenant_id, lot_id) REFERENCES erp.lot(tenant_id, id);

--
-- material_movement fk_material_movement__tenant_id_material_id
--
ALTER TABLE ONLY erp.material_movement
    ADD CONSTRAINT fk_material_movement__tenant_id_material_id FOREIGN KEY (tenant_id, material_id) REFERENCES erp.material(tenant_id, id);

--
-- membership fk_membership__invited_by_id
--
ALTER TABLE ONLY erp.membership
    ADD CONSTRAINT fk_membership__invited_by_id FOREIGN KEY (invited_by_id) REFERENCES erp.app_user(id);

--
-- membership fk_membership__tenant_id
--
ALTER TABLE ONLY erp.membership
    ADD CONSTRAINT fk_membership__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id) ON DELETE CASCADE;

--
-- membership fk_membership__user_id
--
ALTER TABLE ONLY erp.membership
    ADD CONSTRAINT fk_membership__user_id FOREIGN KEY (user_id) REFERENCES erp.app_user(id) ON DELETE CASCADE;

--
-- payment fk_payment__created_by_id
--
ALTER TABLE ONLY erp.payment
    ADD CONSTRAINT fk_payment__created_by_id FOREIGN KEY (created_by_id) REFERENCES erp.app_user(id);

--
-- payment fk_payment__reversal_of_id
--
ALTER TABLE ONLY erp.payment
    ADD CONSTRAINT fk_payment__reversal_of_id FOREIGN KEY (reversal_of_id) REFERENCES erp.payment(id);

--
-- payment fk_payment__tenant_id
--
ALTER TABLE ONLY erp.payment
    ADD CONSTRAINT fk_payment__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- payment fk_payment__tenant_id_invoice_id
--
ALTER TABLE ONLY erp.payment
    ADD CONSTRAINT fk_payment__tenant_id_invoice_id FOREIGN KEY (tenant_id, invoice_id) REFERENCES erp.invoice(tenant_id, id);

--
-- payroll fk_payroll__tenant_id
--
ALTER TABLE ONLY erp.payroll
    ADD CONSTRAINT fk_payroll__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- payroll fk_payroll__tenant_id_employee_id
--
ALTER TABLE ONLY erp.payroll
    ADD CONSTRAINT fk_payroll__tenant_id_employee_id FOREIGN KEY (tenant_id, employee_id) REFERENCES erp.employee(tenant_id, id);

--
-- permission fk_permission__module_id
--
ALTER TABLE ONLY erp.permission
    ADD CONSTRAINT fk_permission__module_id FOREIGN KEY (module_id) REFERENCES erp.module(id);

--
-- phase_material_usage fk_phase_material_usage__recorded_by_id
--
ALTER TABLE ONLY erp.phase_material_usage
    ADD CONSTRAINT fk_phase_material_usage__recorded_by_id FOREIGN KEY (recorded_by_id) REFERENCES erp.app_user(id);

--
-- phase_material_usage fk_phase_material_usage__tenant_id
--
ALTER TABLE ONLY erp.phase_material_usage
    ADD CONSTRAINT fk_phase_material_usage__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- phase_material_usage fk_phase_material_usage__tenant_id_material_id
--
ALTER TABLE ONLY erp.phase_material_usage
    ADD CONSTRAINT fk_phase_material_usage__tenant_id_material_id FOREIGN KEY (tenant_id, material_id) REFERENCES erp.material(tenant_id, id);

--
-- phase_material_usage fk_phase_material_usage__tenant_id_production_phase_id
--
ALTER TABLE ONLY erp.phase_material_usage
    ADD CONSTRAINT fk_phase_material_usage__tenant_id_production_phase_id FOREIGN KEY (tenant_id, production_phase_id) REFERENCES erp.production_phase(tenant_id, id);

--
-- phase_material_usage fk_phase_material_usage__tenant_id_source_lot_id
--
ALTER TABLE ONLY erp.phase_material_usage
    ADD CONSTRAINT fk_phase_material_usage__tenant_id_source_lot_id FOREIGN KEY (tenant_id, source_lot_id) REFERENCES erp.lot(tenant_id, id);

--
-- plan_module fk_plan_module__module_id
--
ALTER TABLE ONLY erp.plan_module
    ADD CONSTRAINT fk_plan_module__module_id FOREIGN KEY (module_id) REFERENCES erp.module(id) ON DELETE CASCADE;

--
-- plan_module fk_plan_module__plan_id
--
ALTER TABLE ONLY erp.plan_module
    ADD CONSTRAINT fk_plan_module__plan_id FOREIGN KEY (plan_id) REFERENCES erp.plan(id) ON DELETE CASCADE;

--
-- plastic_preset fk_plastic_preset__tenant_id
--
ALTER TABLE ONLY erp.plastic_preset
    ADD CONSTRAINT fk_plastic_preset__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- pos_sale fk_pos_sale__created_by_id
--
ALTER TABLE ONLY erp.pos_sale
    ADD CONSTRAINT fk_pos_sale__created_by_id FOREIGN KEY (created_by_id) REFERENCES erp.app_user(id);

--
-- pos_sale fk_pos_sale__tenant_id
--
ALTER TABLE ONLY erp.pos_sale
    ADD CONSTRAINT fk_pos_sale__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- pos_sale fk_pos_sale__tenant_id_buyer_id
--
ALTER TABLE ONLY erp.pos_sale
    ADD CONSTRAINT fk_pos_sale__tenant_id_buyer_id FOREIGN KEY (tenant_id, buyer_id) REFERENCES erp.buyer(tenant_id, id);

--
-- pos_sale fk_pos_sale__tenant_id_sales_order_id
--
ALTER TABLE ONLY erp.pos_sale
    ADD CONSTRAINT fk_pos_sale__tenant_id_sales_order_id FOREIGN KEY (tenant_id, sales_order_id) REFERENCES erp.sales_order(tenant_id, id);

--
-- pos_sale_line fk_pos_sale_line__tenant_id
--
ALTER TABLE ONLY erp.pos_sale_line
    ADD CONSTRAINT fk_pos_sale_line__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- pos_sale_line fk_pos_sale_line__tenant_id_harvest_id
--
ALTER TABLE ONLY erp.pos_sale_line
    ADD CONSTRAINT fk_pos_sale_line__tenant_id_harvest_id FOREIGN KEY (tenant_id, harvest_id) REFERENCES erp.harvest(tenant_id, id);

--
-- pos_sale_line fk_pos_sale_line__tenant_id_pos_sale_id
--
ALTER TABLE ONLY erp.pos_sale_line
    ADD CONSTRAINT fk_pos_sale_line__tenant_id_pos_sale_id FOREIGN KEY (tenant_id, pos_sale_id) REFERENCES erp.pos_sale(tenant_id, id) ON DELETE CASCADE;

--
-- production_phase fk_production_phase__tenant_id
--
ALTER TABLE ONLY erp.production_phase
    ADD CONSTRAINT fk_production_phase__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- recipe fk_recipe__tenant_id
--
ALTER TABLE ONLY erp.recipe
    ADD CONSTRAINT fk_recipe__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- recipe fk_recipe__tenant_id_variety_id
--
ALTER TABLE ONLY erp.recipe
    ADD CONSTRAINT fk_recipe__tenant_id_variety_id FOREIGN KEY (tenant_id, variety_id) REFERENCES erp.variety(tenant_id, id);

--
-- recipe_line fk_recipe_line__tenant_id
--
ALTER TABLE ONLY erp.recipe_line
    ADD CONSTRAINT fk_recipe_line__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- recipe_line fk_recipe_line__tenant_id_material_id
--
ALTER TABLE ONLY erp.recipe_line
    ADD CONSTRAINT fk_recipe_line__tenant_id_material_id FOREIGN KEY (tenant_id, material_id) REFERENCES erp.material(tenant_id, id);

--
-- recipe_line fk_recipe_line__tenant_id_version_id
--
ALTER TABLE ONLY erp.recipe_line
    ADD CONSTRAINT fk_recipe_line__tenant_id_version_id FOREIGN KEY (tenant_id, version_id) REFERENCES erp.recipe_version(tenant_id, id) ON DELETE CASCADE;

--
-- recipe_version fk_recipe_version__tenant_id
--
ALTER TABLE ONLY erp.recipe_version
    ADD CONSTRAINT fk_recipe_version__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- recipe_version fk_recipe_version__tenant_id_recipe_id
--
ALTER TABLE ONLY erp.recipe_version
    ADD CONSTRAINT fk_recipe_version__tenant_id_recipe_id FOREIGN KEY (tenant_id, recipe_id) REFERENCES erp.recipe(tenant_id, id);

--
-- recipe_version fk_recipe_version__tenant_id_standard_material_id
--
ALTER TABLE ONLY erp.recipe_version
    ADD CONSTRAINT fk_recipe_version__tenant_id_standard_material_id FOREIGN KEY (tenant_id, standard_material_id) REFERENCES erp.material(tenant_id, id);

--
-- role fk_role__tenant_id
--
ALTER TABLE ONLY erp.role
    ADD CONSTRAINT fk_role__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- role_permission fk_role_permission__permission_id
--
ALTER TABLE ONLY erp.role_permission
    ADD CONSTRAINT fk_role_permission__permission_id FOREIGN KEY (permission_id) REFERENCES erp.permission(id) ON DELETE CASCADE;

--
-- role_permission fk_role_permission__role_id
--
ALTER TABLE ONLY erp.role_permission
    ADD CONSTRAINT fk_role_permission__role_id FOREIGN KEY (role_id) REFERENCES erp.role(id) ON DELETE CASCADE;

--
-- sales_order fk_sales_order__created_by_id
--
ALTER TABLE ONLY erp.sales_order
    ADD CONSTRAINT fk_sales_order__created_by_id FOREIGN KEY (created_by_id) REFERENCES erp.app_user(id);

--
-- sales_order fk_sales_order__tenant_id
--
ALTER TABLE ONLY erp.sales_order
    ADD CONSTRAINT fk_sales_order__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- sales_order fk_sales_order__tenant_id_buyer_id
--
ALTER TABLE ONLY erp.sales_order
    ADD CONSTRAINT fk_sales_order__tenant_id_buyer_id FOREIGN KEY (tenant_id, buyer_id) REFERENCES erp.buyer(tenant_id, id);

--
-- sales_order_line fk_sales_order_line__tenant_id
--
ALTER TABLE ONLY erp.sales_order_line
    ADD CONSTRAINT fk_sales_order_line__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- sales_order_line fk_sales_order_line__tenant_id_harvest_id
--
ALTER TABLE ONLY erp.sales_order_line
    ADD CONSTRAINT fk_sales_order_line__tenant_id_harvest_id FOREIGN KEY (tenant_id, harvest_id) REFERENCES erp.harvest(tenant_id, id);

--
-- sales_order_line fk_sales_order_line__tenant_id_sales_order_id
--
ALTER TABLE ONLY erp.sales_order_line
    ADD CONSTRAINT fk_sales_order_line__tenant_id_sales_order_id FOREIGN KEY (tenant_id, sales_order_id) REFERENCES erp.sales_order(tenant_id, id) ON DELETE CASCADE;

--
-- seed_balance fk_seed_balance__tenant_id
--
ALTER TABLE ONLY erp.seed_balance
    ADD CONSTRAINT fk_seed_balance__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- seed_balance fk_seed_balance__tenant_id_seed_lot_id
--
ALTER TABLE ONLY erp.seed_balance
    ADD CONSTRAINT fk_seed_balance__tenant_id_seed_lot_id FOREIGN KEY (tenant_id, seed_lot_id) REFERENCES erp.seed_lot(tenant_id, id);

--
-- seed_lot fk_seed_lot__tenant_id
--
ALTER TABLE ONLY erp.seed_lot
    ADD CONSTRAINT fk_seed_lot__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- seed_lot fk_seed_lot__tenant_id_parent_lot_id
--
ALTER TABLE ONLY erp.seed_lot
    ADD CONSTRAINT fk_seed_lot__tenant_id_parent_lot_id FOREIGN KEY (tenant_id, parent_lot_id) REFERENCES erp.seed_lot(tenant_id, id);

--
-- seed_movement fk_seed_movement__created_by_id
--
ALTER TABLE ONLY erp.seed_movement
    ADD CONSTRAINT fk_seed_movement__created_by_id FOREIGN KEY (created_by_id) REFERENCES erp.app_user(id);

--
-- seed_movement fk_seed_movement__reversal_of_id
--
ALTER TABLE ONLY erp.seed_movement
    ADD CONSTRAINT fk_seed_movement__reversal_of_id FOREIGN KEY (reversal_of_id) REFERENCES erp.seed_movement(id);

--
-- seed_movement fk_seed_movement__tenant_id
--
ALTER TABLE ONLY erp.seed_movement
    ADD CONSTRAINT fk_seed_movement__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- seed_movement fk_seed_movement__tenant_id_seed_lot_id
--
ALTER TABLE ONLY erp.seed_movement
    ADD CONSTRAINT fk_seed_movement__tenant_id_seed_lot_id FOREIGN KEY (tenant_id, seed_lot_id) REFERENCES erp.seed_lot(tenant_id, id);

--
-- seed_production_material fk_seed_production_material__tenant_id
--
ALTER TABLE ONLY erp.seed_production_material
    ADD CONSTRAINT fk_seed_production_material__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- seed_production_material fk_seed_production_material__tenant_id_material_id
--
ALTER TABLE ONLY erp.seed_production_material
    ADD CONSTRAINT fk_seed_production_material__tenant_id_material_id FOREIGN KEY (tenant_id, material_id) REFERENCES erp.material(tenant_id, id);

--
-- seed_production_material fk_seed_production_material__tenant_id_run_id
--
ALTER TABLE ONLY erp.seed_production_material
    ADD CONSTRAINT fk_seed_production_material__tenant_id_run_id FOREIGN KEY (tenant_id, run_id) REFERENCES erp.seed_production_run(tenant_id, id) ON DELETE CASCADE;

--
-- seed_production_run fk_seed_production_run__tenant_id
--
ALTER TABLE ONLY erp.seed_production_run
    ADD CONSTRAINT fk_seed_production_run__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- seed_production_run fk_seed_production_run__tenant_id_output_lot_id
--
ALTER TABLE ONLY erp.seed_production_run
    ADD CONSTRAINT fk_seed_production_run__tenant_id_output_lot_id FOREIGN KEY (tenant_id, output_lot_id) REFERENCES erp.seed_lot(tenant_id, id);

--
-- seed_production_run fk_seed_production_run__tenant_id_source_lot_id
--
ALTER TABLE ONLY erp.seed_production_run
    ADD CONSTRAINT fk_seed_production_run__tenant_id_source_lot_id FOREIGN KEY (tenant_id, source_lot_id) REFERENCES erp.seed_lot(tenant_id, id);

--
-- sensor fk_sensor__tenant_id
--
ALTER TABLE ONLY erp.sensor
    ADD CONSTRAINT fk_sensor__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- sensor fk_sensor__tenant_id_device_id
--
ALTER TABLE ONLY erp.sensor
    ADD CONSTRAINT fk_sensor__tenant_id_device_id FOREIGN KEY (tenant_id, device_id) REFERENCES erp.device(tenant_id, id);

--
-- sterilization_input fk_sterilization_input__tenant_id
--
ALTER TABLE ONLY erp.sterilization_input
    ADD CONSTRAINT fk_sterilization_input__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- sterilization_input fk_sterilization_input__tenant_id_run_id
--
ALTER TABLE ONLY erp.sterilization_input
    ADD CONSTRAINT fk_sterilization_input__tenant_id_run_id FOREIGN KEY (tenant_id, run_id) REFERENCES erp.sterilization_run(tenant_id, id) ON DELETE CASCADE;

--
-- sterilization_input fk_sterilization_input__tenant_id_source_lot_id
--
ALTER TABLE ONLY erp.sterilization_input
    ADD CONSTRAINT fk_sterilization_input__tenant_id_source_lot_id FOREIGN KEY (tenant_id, source_lot_id) REFERENCES erp.lot(tenant_id, id);

--
-- sterilization_run fk_sterilization_run__tenant_id
--
ALTER TABLE ONLY erp.sterilization_run
    ADD CONSTRAINT fk_sterilization_run__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- sterilization_run fk_sterilization_run__tenant_id_output_lot_id
--
ALTER TABLE ONLY erp.sterilization_run
    ADD CONSTRAINT fk_sterilization_run__tenant_id_output_lot_id FOREIGN KEY (tenant_id, output_lot_id) REFERENCES erp.lot(tenant_id, id);

--
-- stock_allocation fk_stock_allocation__harvest
--
ALTER TABLE ONLY erp.stock_allocation
    ADD CONSTRAINT fk_stock_allocation__harvest FOREIGN KEY (tenant_id, harvest_id) REFERENCES erp.harvest(tenant_id, id);

--
-- stock_allocation fk_stock_allocation__tenant_id
--
ALTER TABLE ONLY erp.stock_allocation
    ADD CONSTRAINT fk_stock_allocation__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- subscription fk_subscription__plan_id
--
ALTER TABLE ONLY erp.subscription
    ADD CONSTRAINT fk_subscription__plan_id FOREIGN KEY (plan_id) REFERENCES erp.plan(id);

--
-- subscription fk_subscription__tenant_id
--
ALTER TABLE ONLY erp.subscription
    ADD CONSTRAINT fk_subscription__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- supplier fk_supplier__tenant_id
--
ALTER TABLE ONLY erp.supplier
    ADD CONSTRAINT fk_supplier__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- sync_change_log fk_sync_change_log__changed_by_id
--
ALTER TABLE ONLY erp.sync_change_log
    ADD CONSTRAINT fk_sync_change_log__changed_by_id FOREIGN KEY (changed_by_id) REFERENCES erp.app_user(id);

--
-- sync_change_log fk_sync_change_log__tenant_id
--
ALTER TABLE ONLY erp.sync_change_log
    ADD CONSTRAINT fk_sync_change_log__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- uom fk_uom__base
--
ALTER TABLE ONLY erp.uom
    ADD CONSTRAINT fk_uom__base FOREIGN KEY (tenant_id, base_uom_id) REFERENCES erp.uom(tenant_id, id);

--
-- uom fk_uom__tenant_id
--
ALTER TABLE ONLY erp.uom
    ADD CONSTRAINT fk_uom__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

--
-- user_profile fk_user_profile__user_id
--
ALTER TABLE ONLY erp.user_profile
    ADD CONSTRAINT fk_user_profile__user_id FOREIGN KEY (user_id) REFERENCES erp.app_user(id) ON DELETE CASCADE;

--
-- user_role fk_user_role__granted_by_id
--
ALTER TABLE ONLY erp.user_role
    ADD CONSTRAINT fk_user_role__granted_by_id FOREIGN KEY (granted_by_id) REFERENCES erp.app_user(id);

--
-- user_role fk_user_role__role_id
--
ALTER TABLE ONLY erp.user_role
    ADD CONSTRAINT fk_user_role__role_id FOREIGN KEY (role_id) REFERENCES erp.role(id) ON DELETE CASCADE;

--
-- user_role fk_user_role__tenant_id
--
ALTER TABLE ONLY erp.user_role
    ADD CONSTRAINT fk_user_role__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id) ON DELETE CASCADE;

--
-- user_role fk_user_role__user_id
--
ALTER TABLE ONLY erp.user_role
    ADD CONSTRAINT fk_user_role__user_id FOREIGN KEY (user_id) REFERENCES erp.app_user(id) ON DELETE CASCADE;

--
-- variety fk_variety__tenant_id
--
ALTER TABLE ONLY erp.variety
    ADD CONSTRAINT fk_variety__tenant_id FOREIGN KEY (tenant_id) REFERENCES erp.tenant(id);

-- ============================================================================
-- 70. Trigger
-- Dihasilkan dari skema kanonik. Jangan diedit manual tanpa memperbarui tes.
-- ============================================================================
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SET check_function_bodies = false;
SET client_min_messages = warning;
SET row_security = off;
SELECT pg_catalog.set_config('search_path', '', false);

--
-- app_user trg_app_user__updated_at
--
CREATE TRIGGER trg_app_user__updated_at BEFORE UPDATE ON erp.app_user FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- audit_log trg_audit_log__append_only
--
CREATE TRIGGER trg_audit_log__append_only BEFORE UPDATE OR DELETE ON erp.audit_log FOR EACH ROW EXECUTE FUNCTION erp.trg_append_only();

--
-- attendance trg_att_updated
--
CREATE TRIGGER trg_att_updated BEFORE UPDATE ON erp.attendance FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- baglog_log trg_baglog_log__bump_version
--
CREATE TRIGGER trg_baglog_log__bump_version BEFORE UPDATE ON erp.baglog_log FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__bump_version();

--
-- baglog_log trg_baglog_log__sync
--
CREATE TRIGGER trg_baglog_log__sync AFTER INSERT OR DELETE OR UPDATE ON erp.baglog_log FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__capture();

--
-- baglog_log trg_baglog_updated
--
CREATE TRIGGER trg_baglog_updated BEFORE UPDATE ON erp.baglog_log FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- buyer trg_buyer__bump_version
--
CREATE TRIGGER trg_buyer__bump_version BEFORE UPDATE ON erp.buyer FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__bump_version();

--
-- buyer trg_buyer__sync
--
CREATE TRIGGER trg_buyer__sync AFTER INSERT OR DELETE OR UPDATE ON erp.buyer FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__capture();

--
-- buyer trg_buyer_updated
--
CREATE TRIGGER trg_buyer_updated BEFORE UPDATE ON erp.buyer FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- customer_price trg_custprice_updated
--
CREATE TRIGGER trg_custprice_updated BEFORE UPDATE ON erp.customer_price FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- device trg_device_updated
--
CREATE TRIGGER trg_device_updated BEFORE UPDATE ON erp.device FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- employee trg_employee_updated
--
CREATE TRIGGER trg_employee_updated BEFORE UPDATE ON erp.employee FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- machine_energy_bill trg_energybill_updated
--
CREATE TRIGGER trg_energybill_updated BEFORE UPDATE ON erp.machine_energy_bill FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- machine_energy_reconciliation trg_energyrecon_updated
--
CREATE TRIGGER trg_energyrecon_updated BEFORE UPDATE ON erp.machine_energy_reconciliation FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- fingerprint_device trg_fpdevice_updated
--
CREATE TRIGGER trg_fpdevice_updated BEFORE UPDATE ON erp.fingerprint_device FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- grade trg_grade__bump_version
--
CREATE TRIGGER trg_grade__bump_version BEFORE UPDATE ON erp.grade FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__bump_version();

--
-- grade trg_grade__sync
--
CREATE TRIGGER trg_grade__sync AFTER INSERT OR DELETE OR UPDATE ON erp.grade FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__capture();

--
-- grade trg_grade__updated_at
--
CREATE TRIGGER trg_grade__updated_at BEFORE UPDATE ON erp.grade FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- harvest trg_harvest__audit
--
CREATE TRIGGER trg_harvest__audit AFTER INSERT OR DELETE OR UPDATE ON erp.harvest FOR EACH ROW EXECUTE FUNCTION erp.trg_audit__capture();

--
-- harvest trg_harvest__bump_version
--
CREATE TRIGGER trg_harvest__bump_version BEFORE UPDATE ON erp.harvest FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__bump_version();

--
-- harvest trg_harvest__sync
--
CREATE TRIGGER trg_harvest__sync AFTER INSERT OR DELETE OR UPDATE ON erp.harvest FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__capture();

--
-- harvest trg_harvest__validate
--
CREATE TRIGGER trg_harvest__validate BEFORE INSERT OR UPDATE ON erp.harvest FOR EACH ROW EXECUTE FUNCTION erp.trg_harvest__validate();

--
-- harvest trg_harvest_updated
--
CREATE TRIGGER trg_harvest_updated BEFORE UPDATE ON erp.harvest FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- inoculation_batch trg_inocbatch_source_check
--
CREATE TRIGGER trg_inocbatch_source_check BEFORE INSERT OR UPDATE ON erp.inoculation_batch FOR EACH ROW EXECUTE FUNCTION erp.trg_inocbatch_check_source();

--
-- inoculation_run trg_inocrun_updated
--
CREATE TRIGGER trg_inocrun_updated BEFORE UPDATE ON erp.inoculation_run FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- invoice trg_invoice__audit
--
CREATE TRIGGER trg_invoice__audit AFTER INSERT OR DELETE OR UPDATE ON erp.invoice FOR EACH ROW EXECUTE FUNCTION erp.trg_audit__capture();

--
-- invoice trg_invoice__bump_version
--
CREATE TRIGGER trg_invoice__bump_version BEFORE UPDATE ON erp.invoice FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__bump_version();

--
-- invoice trg_invoice__status_guard
--
CREATE TRIGGER trg_invoice__status_guard BEFORE UPDATE OF status ON erp.invoice FOR EACH ROW EXECUTE FUNCTION erp.trg_document__status_guard();

--
-- invoice trg_invoice__sync
--
CREATE TRIGGER trg_invoice__sync AFTER INSERT OR DELETE OR UPDATE ON erp.invoice FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__capture();

--
-- invoice trg_invoice__sync_total
--
CREATE TRIGGER trg_invoice__sync_total BEFORE INSERT OR UPDATE ON erp.invoice FOR EACH ROW EXECUTE FUNCTION erp.trg_document__sync_total();

--
-- invoice_line trg_invoice_line__bump_version
--
CREATE TRIGGER trg_invoice_line__bump_version BEFORE UPDATE ON erp.invoice_line FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__bump_version();

--
-- invoice_line trg_invoice_line__sync
--
CREATE TRIGGER trg_invoice_line__sync AFTER INSERT OR DELETE OR UPDATE ON erp.invoice_line FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__capture();

--
-- invoice_line trg_invoice_line__totals_del
--
CREATE TRIGGER trg_invoice_line__totals_del AFTER DELETE ON erp.invoice_line REFERENCING OLD TABLE AS old_rows FOR EACH STATEMENT EXECUTE FUNCTION erp.recompute_invoice_totals();

--
-- invoice_line trg_invoice_line__totals_ins
--
CREATE TRIGGER trg_invoice_line__totals_ins AFTER INSERT ON erp.invoice_line REFERENCING NEW TABLE AS new_rows FOR EACH STATEMENT EXECUTE FUNCTION erp.recompute_invoice_totals();

--
-- invoice_line trg_invoice_line__totals_upd
--
CREATE TRIGGER trg_invoice_line__totals_upd AFTER UPDATE ON erp.invoice_line REFERENCING OLD TABLE AS old_rows NEW TABLE AS new_rows FOR EACH STATEMENT EXECUTE FUNCTION erp.recompute_invoice_totals();

--
-- invoice_line trg_invoice_line__validate
--
CREATE TRIGGER trg_invoice_line__validate BEFORE INSERT OR UPDATE OR DELETE ON erp.invoice_line FOR EACH ROW EXECUTE FUNCTION erp.trg_invoice_line__validate();

--
-- invoice trg_invoice_updated
--
CREATE TRIGGER trg_invoice_updated BEFORE UPDATE ON erp.invoice FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- leave_request trg_leave_updated
--
CREATE TRIGGER trg_leave_updated BEFORE UPDATE ON erp.leave_request FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- location trg_location__bump_version
--
CREATE TRIGGER trg_location__bump_version BEFORE UPDATE ON erp.location FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__bump_version();

--
-- location trg_location__sync
--
CREATE TRIGGER trg_location__sync AFTER INSERT OR DELETE OR UPDATE ON erp.location FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__capture();

--
-- location trg_location_updated
--
CREATE TRIGGER trg_location_updated BEFORE UPDATE ON erp.location FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- lot trg_lot__audit
--
CREATE TRIGGER trg_lot__audit AFTER INSERT OR DELETE OR UPDATE ON erp.lot FOR EACH ROW EXECUTE FUNCTION erp.trg_audit__capture();

--
-- lot trg_lot__bump_version
--
CREATE TRIGGER trg_lot__bump_version BEFORE UPDATE ON erp.lot FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__bump_version();

--
-- lot trg_lot__phase_guard
--
CREATE TRIGGER trg_lot__phase_guard BEFORE UPDATE OF phase ON erp.lot FOR EACH ROW EXECUTE FUNCTION erp.trg_lot__phase_guard();

--
-- lot trg_lot__recompute
--
CREATE TRIGGER trg_lot__recompute BEFORE UPDATE OF input_quantity, reject_quantity, loss_memo ON erp.lot FOR EACH ROW EXECUTE FUNCTION erp.trg_lot__recompute_self();

--
-- lot trg_lot__sync
--
CREATE TRIGGER trg_lot__sync AFTER INSERT OR DELETE OR UPDATE ON erp.lot FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__capture();

--
-- lot_material trg_lot_material__bump_version
--
CREATE TRIGGER trg_lot_material__bump_version BEFORE UPDATE ON erp.lot_material FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__bump_version();

--
-- lot_material trg_lot_material__recompute
--
CREATE TRIGGER trg_lot_material__recompute AFTER INSERT OR DELETE OR UPDATE ON erp.lot_material FOR EACH ROW EXECUTE FUNCTION erp.trg_lot_row__recompute();

--
-- lot_material trg_lot_material__sync
--
CREATE TRIGGER trg_lot_material__sync AFTER INSERT OR DELETE OR UPDATE ON erp.lot_material FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__capture();

--
-- lot trg_lot_updated
--
CREATE TRIGGER trg_lot_updated BEFORE UPDATE ON erp.lot FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- machine trg_machine_updated
--
CREATE TRIGGER trg_machine_updated BEFORE UPDATE ON erp.machine FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- machine_usage trg_machine_usage__recompute
--
CREATE TRIGGER trg_machine_usage__recompute AFTER INSERT OR DELETE OR UPDATE ON erp.machine_usage FOR EACH ROW EXECUTE FUNCTION erp.trg_lot_row__recompute();

--
-- phase_material_usage trg_phase_material_usage__recompute
--
CREATE TRIGGER trg_phase_material_usage__recompute AFTER INSERT OR DELETE OR UPDATE ON erp.phase_material_usage FOR EACH ROW EXECUTE FUNCTION erp.trg_phase_material_usage__recompute();

--
-- machine_rate trg_machinerate_updated
--
CREATE TRIGGER trg_machinerate_updated BEFORE UPDATE ON erp.machine_rate FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- material trg_material__audit
--
CREATE TRIGGER trg_material__audit AFTER INSERT OR DELETE OR UPDATE ON erp.material FOR EACH ROW EXECUTE FUNCTION erp.trg_audit__capture();

--
-- material trg_material__bump_version
--
CREATE TRIGGER trg_material__bump_version BEFORE UPDATE ON erp.material FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__bump_version();

--
-- material trg_material__sync
--
CREATE TRIGGER trg_material__sync AFTER INSERT OR DELETE OR UPDATE ON erp.material FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__capture();

--
-- material_movement trg_material_movement__audit
--
CREATE TRIGGER trg_material_movement__audit AFTER INSERT OR DELETE OR UPDATE ON erp.material_movement FOR EACH ROW EXECUTE FUNCTION erp.trg_audit__capture();

--
-- material trg_material_updated
--
CREATE TRIGGER trg_material_updated BEFORE UPDATE ON erp.material FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- material_movement trg_matmov_before_insert
--
CREATE TRIGGER trg_matmov_before_insert BEFORE INSERT ON erp.material_movement FOR EACH ROW EXECUTE FUNCTION erp.trg_matmov_apply();

--
-- material_movement trg_matmov_no_delete
--
CREATE TRIGGER trg_matmov_no_delete BEFORE DELETE ON erp.material_movement FOR EACH ROW EXECUTE FUNCTION erp.trg_matmov_immutable();

--
-- material_movement trg_matmov_no_update
--
CREATE TRIGGER trg_matmov_no_update BEFORE UPDATE ON erp.material_movement FOR EACH ROW EXECUTE FUNCTION erp.trg_matmov_immutable();

--
-- membership trg_membership__audit
--
CREATE TRIGGER trg_membership__audit AFTER INSERT OR DELETE OR UPDATE ON erp.membership FOR EACH ROW EXECUTE FUNCTION erp.trg_audit__capture();

--
-- module trg_module_updated
--
CREATE TRIGGER trg_module_updated BEFORE UPDATE ON erp.module FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- general_overhead_month trg_ohmonth_updated
--
CREATE TRIGGER trg_ohmonth_updated BEFORE UPDATE ON erp.general_overhead_month FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- sales_order trg_order_updated
--
CREATE TRIGGER trg_order_updated BEFORE UPDATE ON erp.sales_order FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- payment trg_payment__audit
--
CREATE TRIGGER trg_payment__audit AFTER INSERT OR DELETE OR UPDATE ON erp.payment FOR EACH ROW EXECUTE FUNCTION erp.trg_audit__capture();

--
-- payment trg_payment__bump_version
--
CREATE TRIGGER trg_payment__bump_version BEFORE UPDATE ON erp.payment FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__bump_version();

--
-- payment trg_payment__guard
--
CREATE TRIGGER trg_payment__guard BEFORE INSERT OR UPDATE ON erp.payment FOR EACH ROW EXECUTE FUNCTION erp.trg_payment__guard();

--
-- payment trg_payment__recompute
--
CREATE TRIGGER trg_payment__recompute AFTER INSERT OR DELETE OR UPDATE ON erp.payment FOR EACH ROW EXECUTE FUNCTION erp.trg_payment__recompute();

--
-- payment trg_payment__sync
--
CREATE TRIGGER trg_payment__sync AFTER INSERT OR DELETE OR UPDATE ON erp.payment FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__capture();

--
-- payment trg_payment_updated
--
CREATE TRIGGER trg_payment_updated BEFORE UPDATE ON erp.payment FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- payroll trg_payroll_updated
--
CREATE TRIGGER trg_payroll_updated BEFORE UPDATE ON erp.payroll FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- production_phase trg_phase_updated
--
CREATE TRIGGER trg_phase_updated BEFORE UPDATE ON erp.production_phase FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- plan trg_plan_updated
--
CREATE TRIGGER trg_plan_updated BEFORE UPDATE ON erp.plan FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- plastic_preset trg_plasticpreset_updated
--
CREATE TRIGGER trg_plasticpreset_updated BEFORE UPDATE ON erp.plastic_preset FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- pos_sale trg_pos_sale__audit
--
CREATE TRIGGER trg_pos_sale__audit AFTER INSERT OR DELETE OR UPDATE ON erp.pos_sale FOR EACH ROW EXECUTE FUNCTION erp.trg_audit__capture();

--
-- pos_sale trg_pos_sale__bump_version
--
CREATE TRIGGER trg_pos_sale__bump_version BEFORE UPDATE ON erp.pos_sale FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__bump_version();

--
-- pos_sale trg_pos_sale__status_guard
--
CREATE TRIGGER trg_pos_sale__status_guard BEFORE UPDATE OF status ON erp.pos_sale FOR EACH ROW EXECUTE FUNCTION erp.trg_document__status_guard();

--
-- pos_sale trg_pos_sale__sync
--
CREATE TRIGGER trg_pos_sale__sync AFTER INSERT OR DELETE OR UPDATE ON erp.pos_sale FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__capture();

--
-- pos_sale trg_pos_sale__sync_total
--
CREATE TRIGGER trg_pos_sale__sync_total BEFORE INSERT OR UPDATE ON erp.pos_sale FOR EACH ROW EXECUTE FUNCTION erp.trg_document__sync_total();

--
-- pos_sale_line trg_pos_sale_line__bump_version
--
CREATE TRIGGER trg_pos_sale_line__bump_version BEFORE UPDATE ON erp.pos_sale_line FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__bump_version();

--
-- pos_sale_line trg_pos_sale_line__immutable
--
CREATE TRIGGER trg_pos_sale_line__immutable BEFORE UPDATE OF quantity_kg, harvest_id, price_per_kg, discount_amount, pos_sale_id ON erp.pos_sale_line FOR EACH ROW EXECUTE FUNCTION erp.trg_document_line__immutable();

--
-- pos_sale_line trg_pos_sale_line__no_delete
--
CREATE TRIGGER trg_pos_sale_line__no_delete BEFORE DELETE ON erp.pos_sale_line FOR EACH ROW EXECUTE FUNCTION erp.trg_document_line__immutable();

--
-- pos_sale_line trg_pos_sale_line__sync
--
CREATE TRIGGER trg_pos_sale_line__sync AFTER INSERT OR DELETE OR UPDATE ON erp.pos_sale_line FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__capture();

--
-- pos_sale_line trg_pos_sale_line__totals_del
--
CREATE TRIGGER trg_pos_sale_line__totals_del AFTER DELETE ON erp.pos_sale_line REFERENCING OLD TABLE AS old_rows FOR EACH STATEMENT EXECUTE FUNCTION erp.recompute_pos_sale_totals();

--
-- pos_sale_line trg_pos_sale_line__totals_ins
--
CREATE TRIGGER trg_pos_sale_line__totals_ins AFTER INSERT ON erp.pos_sale_line REFERENCING NEW TABLE AS new_rows FOR EACH STATEMENT EXECUTE FUNCTION erp.recompute_pos_sale_totals();

--
-- pos_sale_line trg_pos_sale_line__totals_upd
--
CREATE TRIGGER trg_pos_sale_line__totals_upd AFTER UPDATE ON erp.pos_sale_line REFERENCING OLD TABLE AS old_rows NEW TABLE AS new_rows FOR EACH STATEMENT EXECUTE FUNCTION erp.recompute_pos_sale_totals();

--
-- production_phase trg_production_phase__bump_version
--
CREATE TRIGGER trg_production_phase__bump_version BEFORE UPDATE ON erp.production_phase FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__bump_version();

--
-- production_phase trg_production_phase__sync
--
CREATE TRIGGER trg_production_phase__sync AFTER INSERT OR DELETE OR UPDATE ON erp.production_phase FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__capture();

--
-- recipe trg_recipe_updated
--
CREATE TRIGGER trg_recipe_updated BEFORE UPDATE ON erp.recipe FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- recipe_version trg_recipeversion_updated
--
CREATE TRIGGER trg_recipeversion_updated BEFORE UPDATE ON erp.recipe_version FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- role trg_role_updated
--
CREATE TRIGGER trg_role_updated BEFORE UPDATE ON erp.role FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- pos_sale trg_sale_updated
--
CREATE TRIGGER trg_sale_updated BEFORE UPDATE ON erp.pos_sale FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- sales_order trg_sales_order__audit
--
CREATE TRIGGER trg_sales_order__audit AFTER INSERT OR DELETE OR UPDATE ON erp.sales_order FOR EACH ROW EXECUTE FUNCTION erp.trg_audit__capture();

--
-- sales_order trg_sales_order__bump_version
--
CREATE TRIGGER trg_sales_order__bump_version BEFORE UPDATE ON erp.sales_order FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__bump_version();

--
-- sales_order trg_sales_order__status_guard
--
CREATE TRIGGER trg_sales_order__status_guard BEFORE UPDATE OF status ON erp.sales_order FOR EACH ROW EXECUTE FUNCTION erp.trg_document__status_guard();

--
-- sales_order trg_sales_order__sync
--
CREATE TRIGGER trg_sales_order__sync AFTER INSERT OR DELETE OR UPDATE ON erp.sales_order FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__capture();

--
-- sales_order trg_sales_order__sync_total
--
CREATE TRIGGER trg_sales_order__sync_total BEFORE INSERT OR UPDATE ON erp.sales_order FOR EACH ROW EXECUTE FUNCTION erp.trg_document__sync_total();

--
-- sales_order_line trg_sales_order_line__bump_version
--
CREATE TRIGGER trg_sales_order_line__bump_version BEFORE UPDATE ON erp.sales_order_line FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__bump_version();

--
-- sales_order_line trg_sales_order_line__immutable
--
CREATE TRIGGER trg_sales_order_line__immutable BEFORE UPDATE OF quantity_kg, harvest_id, price_per_kg, discount_amount, sales_order_id ON erp.sales_order_line FOR EACH ROW EXECUTE FUNCTION erp.trg_document_line__immutable();

--
-- sales_order_line trg_sales_order_line__no_delete
--
CREATE TRIGGER trg_sales_order_line__no_delete BEFORE DELETE ON erp.sales_order_line FOR EACH ROW EXECUTE FUNCTION erp.trg_document_line__immutable();

--
-- sales_order_line trg_sales_order_line__sync
--
CREATE TRIGGER trg_sales_order_line__sync AFTER INSERT OR DELETE OR UPDATE ON erp.sales_order_line FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__capture();

--
-- sales_order_line trg_sales_order_line__totals_del
--
CREATE TRIGGER trg_sales_order_line__totals_del AFTER DELETE ON erp.sales_order_line REFERENCING OLD TABLE AS old_rows FOR EACH STATEMENT EXECUTE FUNCTION erp.recompute_sales_order_totals();

--
-- sales_order_line trg_sales_order_line__totals_ins
--
CREATE TRIGGER trg_sales_order_line__totals_ins AFTER INSERT ON erp.sales_order_line REFERENCING NEW TABLE AS new_rows FOR EACH STATEMENT EXECUTE FUNCTION erp.recompute_sales_order_totals();

--
-- sales_order_line trg_sales_order_line__totals_upd
--
CREATE TRIGGER trg_sales_order_line__totals_upd AFTER UPDATE ON erp.sales_order_line REFERENCING OLD TABLE AS old_rows NEW TABLE AS new_rows FOR EACH STATEMENT EXECUTE FUNCTION erp.recompute_sales_order_totals();

--
-- seed_lot trg_seedlot_updated
--
CREATE TRIGGER trg_seedlot_updated BEFORE UPDATE ON erp.seed_lot FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- seed_movement trg_seedmov_before_insert
--
CREATE TRIGGER trg_seedmov_before_insert BEFORE INSERT ON erp.seed_movement FOR EACH ROW EXECUTE FUNCTION erp.trg_seedmov_apply();

--
-- seed_movement trg_seedmov_no_delete
--
CREATE TRIGGER trg_seedmov_no_delete BEFORE DELETE ON erp.seed_movement FOR EACH ROW EXECUTE FUNCTION erp.trg_seedmov_immutable();

--
-- seed_movement trg_seedmov_no_update
--
CREATE TRIGGER trg_seedmov_no_update BEFORE UPDATE ON erp.seed_movement FOR EACH ROW EXECUTE FUNCTION erp.trg_seedmov_immutable();

--
-- seed_production_run trg_seedrun_updated
--
CREATE TRIGGER trg_seedrun_updated BEFORE UPDATE ON erp.seed_production_run FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- sensor trg_sensor_updated
--
CREATE TRIGGER trg_sensor_updated BEFORE UPDATE ON erp.sensor FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- sterilization_input trg_sterun_inputs_sum
--
CREATE CONSTRAINT TRIGGER trg_sterun_inputs_sum AFTER INSERT OR DELETE OR UPDATE ON erp.sterilization_input DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION erp.trg_sterun_check_inputs();

--
-- sterilization_run trg_sterun_updated
--
CREATE TRIGGER trg_sterun_updated BEFORE UPDATE ON erp.sterilization_run FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- stock_allocation trg_stock_allocation__updated_at
--
CREATE TRIGGER trg_stock_allocation__updated_at BEFORE UPDATE ON erp.stock_allocation FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- subscription trg_sub_updated
--
CREATE TRIGGER trg_sub_updated BEFORE UPDATE ON erp.subscription FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- subscription trg_subscription__audit
--
CREATE TRIGGER trg_subscription__audit AFTER INSERT OR DELETE OR UPDATE ON erp.subscription FOR EACH ROW EXECUTE FUNCTION erp.trg_audit__capture();

--
-- supplier trg_supplier__bump_version
--
CREATE TRIGGER trg_supplier__bump_version BEFORE UPDATE ON erp.supplier FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__bump_version();

--
-- supplier trg_supplier__sync
--
CREATE TRIGGER trg_supplier__sync AFTER INSERT OR DELETE OR UPDATE ON erp.supplier FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__capture();

--
-- supplier trg_supplier_updated
--
CREATE TRIGGER trg_supplier_updated BEFORE UPDATE ON erp.supplier FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- tenant trg_tenant_updated
--
CREATE TRIGGER trg_tenant_updated BEFORE UPDATE ON erp.tenant FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- uom trg_uom__bump_version
--
CREATE TRIGGER trg_uom__bump_version BEFORE UPDATE ON erp.uom FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__bump_version();

--
-- uom trg_uom__sync
--
CREATE TRIGGER trg_uom__sync AFTER INSERT OR DELETE OR UPDATE ON erp.uom FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__capture();

--
-- uom trg_uom__updated_at
--
CREATE TRIGGER trg_uom__updated_at BEFORE UPDATE ON erp.uom FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- user_profile trg_user_profile__updated_at
--
CREATE TRIGGER trg_user_profile__updated_at BEFORE UPDATE ON erp.user_profile FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- variety trg_variety__bump_version
--
CREATE TRIGGER trg_variety__bump_version BEFORE UPDATE ON erp.variety FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__bump_version();

--
-- variety trg_variety__sync
--
CREATE TRIGGER trg_variety__sync AFTER INSERT OR DELETE OR UPDATE ON erp.variety FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__capture();

--
-- variety trg_variety_updated
--
CREATE TRIGGER trg_variety_updated BEFORE UPDATE ON erp.variety FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

--
-- Missing updated_at / optimistic-lock triggers
--
CREATE TRIGGER trg_doc_sequence__updated_at BEFORE UPDATE ON erp.doc_sequence FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();
CREATE TRIGGER trg_harvest_overhead_allocation__updated_at BEFORE UPDATE ON erp.harvest_overhead_allocation FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();
CREATE TRIGGER trg_invoice_line__updated_at BEFORE UPDATE ON erp.invoice_line FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();
CREATE TRIGGER trg_lot_material__updated_at BEFORE UPDATE ON erp.lot_material FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();
CREATE TRIGGER trg_lot_movement__updated_at BEFORE UPDATE ON erp.lot_movement FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();
CREATE TRIGGER trg_material_balance__updated_at BEFORE UPDATE ON erp.material_balance FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();
CREATE TRIGGER trg_membership__updated_at BEFORE UPDATE ON erp.membership FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();
CREATE TRIGGER trg_pos_sale_line__updated_at BEFORE UPDATE ON erp.pos_sale_line FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();
CREATE TRIGGER trg_recipe_line__updated_at BEFORE UPDATE ON erp.recipe_line FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();
CREATE TRIGGER trg_sales_order_line__updated_at BEFORE UPDATE ON erp.sales_order_line FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();
CREATE TRIGGER trg_seed_balance__updated_at BEFORE UPDATE ON erp.seed_balance FOR EACH ROW EXECUTE FUNCTION erp.trg_set_updated_at();

CREATE TRIGGER trg_lot_movement__bump_version BEFORE UPDATE ON erp.lot_movement FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__bump_version();
CREATE TRIGGER trg_material_balance__bump_version BEFORE UPDATE ON erp.material_balance FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__bump_version();
CREATE TRIGGER trg_membership__bump_version BEFORE UPDATE ON erp.membership FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__bump_version();
CREATE TRIGGER trg_app_user__bump_version BEFORE UPDATE ON erp.app_user FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__bump_version();
CREATE TRIGGER trg_recipe__bump_version BEFORE UPDATE ON erp.recipe FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__bump_version();
CREATE TRIGGER trg_recipe_line__bump_version BEFORE UPDATE ON erp.recipe_line FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__bump_version();
CREATE TRIGGER trg_recipe_version__bump_version BEFORE UPDATE ON erp.recipe_version FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__bump_version();
CREATE TRIGGER trg_stock_allocation__bump_version BEFORE UPDATE ON erp.stock_allocation FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__bump_version();
CREATE TRIGGER trg_subscription__bump_version BEFORE UPDATE ON erp.subscription FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__bump_version();
CREATE TRIGGER trg_tenant__bump_version BEFORE UPDATE ON erp.tenant FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__bump_version();
CREATE TRIGGER trg_user_profile__bump_version BEFORE UPDATE ON erp.user_profile FOR EACH ROW EXECUTE FUNCTION erp.trg_sync__bump_version();

--
-- Sterilization run completeness
--
CREATE TRIGGER trg_sterilization_run__validate_complete BEFORE INSERT OR UPDATE OF status, input_quantity ON erp.sterilization_run FOR EACH ROW EXECUTE FUNCTION erp.trg_sterun_validate_complete();

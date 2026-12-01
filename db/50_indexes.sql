-- ============================================================================
-- 50. Index & index attach partisi
-- Dihasilkan dari skema kanonik. Jangan diedit manual tanpa memperbarui tes.
-- ============================================================================
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SET check_function_bodies = false;
SET client_min_messages = warning;
SET row_security = off;
SELECT pg_catalog.set_config('search_path', '', false);

--
-- ix_audit_log__tenant_id_created_at
--
CREATE INDEX ix_audit_log__tenant_id_created_at ON ONLY erp.audit_log USING btree (tenant_id, created_at DESC);

--
-- audit_log_2026_11_tenant_id_created_at_idx
--
CREATE INDEX audit_log_2026_11_tenant_id_created_at_idx ON erp.audit_log_2026_11 USING btree (tenant_id, created_at DESC);

--
-- ix_audit_log__tenant_id_entity_type_entity_id_created_at
--
CREATE INDEX ix_audit_log__tenant_id_entity_type_entity_id_created_at ON ONLY erp.audit_log USING btree (tenant_id, entity_type, entity_id, created_at DESC);

--
-- audit_log_2026_11_tenant_id_entity_type_entity_id_created_a_idx
--
CREATE INDEX audit_log_2026_11_tenant_id_entity_type_entity_id_created_a_idx ON erp.audit_log_2026_11 USING btree (tenant_id, entity_type, entity_id, created_at DESC);

--
-- ix_audit_log__tenant_id_user_id_created_at
--
CREATE INDEX ix_audit_log__tenant_id_user_id_created_at ON ONLY erp.audit_log USING btree (tenant_id, user_id, created_at DESC);

--
-- audit_log_2026_11_tenant_id_user_id_created_at_idx
--
CREATE INDEX audit_log_2026_11_tenant_id_user_id_created_at_idx ON erp.audit_log_2026_11 USING btree (tenant_id, user_id, created_at DESC);

--
-- audit_log_2026_12_tenant_id_created_at_idx
--
CREATE INDEX audit_log_2026_12_tenant_id_created_at_idx ON erp.audit_log_2026_12 USING btree (tenant_id, created_at DESC);

--
-- audit_log_2026_12_tenant_id_entity_type_entity_id_created_a_idx
--
CREATE INDEX audit_log_2026_12_tenant_id_entity_type_entity_id_created_a_idx ON erp.audit_log_2026_12 USING btree (tenant_id, entity_type, entity_id, created_at DESC);

--
-- audit_log_2026_12_tenant_id_user_id_created_at_idx
--
CREATE INDEX audit_log_2026_12_tenant_id_user_id_created_at_idx ON erp.audit_log_2026_12 USING btree (tenant_id, user_id, created_at DESC);

--
-- audit_log_2027_01_tenant_id_created_at_idx
--
CREATE INDEX audit_log_2027_01_tenant_id_created_at_idx ON erp.audit_log_2027_01 USING btree (tenant_id, created_at DESC);

--
-- audit_log_2027_01_tenant_id_entity_type_entity_id_created_a_idx
--
CREATE INDEX audit_log_2027_01_tenant_id_entity_type_entity_id_created_a_idx ON erp.audit_log_2027_01 USING btree (tenant_id, entity_type, entity_id, created_at DESC);

--
-- audit_log_2027_01_tenant_id_user_id_created_at_idx
--
CREATE INDEX audit_log_2027_01_tenant_id_user_id_created_at_idx ON erp.audit_log_2027_01 USING btree (tenant_id, user_id, created_at DESC);

--
-- audit_log_2027_02_tenant_id_created_at_idx
--
CREATE INDEX audit_log_2027_02_tenant_id_created_at_idx ON erp.audit_log_2027_02 USING btree (tenant_id, created_at DESC);

--
-- audit_log_2027_02_tenant_id_entity_type_entity_id_created_a_idx
--
CREATE INDEX audit_log_2027_02_tenant_id_entity_type_entity_id_created_a_idx ON erp.audit_log_2027_02 USING btree (tenant_id, entity_type, entity_id, created_at DESC);

--
-- audit_log_2027_02_tenant_id_user_id_created_at_idx
--
CREATE INDEX audit_log_2027_02_tenant_id_user_id_created_at_idx ON erp.audit_log_2027_02 USING btree (tenant_id, user_id, created_at DESC);

--
-- audit_log_2027_03_tenant_id_created_at_idx
--
CREATE INDEX audit_log_2027_03_tenant_id_created_at_idx ON erp.audit_log_2027_03 USING btree (tenant_id, created_at DESC);

--
-- audit_log_2027_03_tenant_id_entity_type_entity_id_created_a_idx
--
CREATE INDEX audit_log_2027_03_tenant_id_entity_type_entity_id_created_a_idx ON erp.audit_log_2027_03 USING btree (tenant_id, entity_type, entity_id, created_at DESC);

--
-- audit_log_2027_03_tenant_id_user_id_created_at_idx
--
CREATE INDEX audit_log_2027_03_tenant_id_user_id_created_at_idx ON erp.audit_log_2027_03 USING btree (tenant_id, user_id, created_at DESC);

--
-- audit_log_2027_04_tenant_id_created_at_idx
--
CREATE INDEX audit_log_2027_04_tenant_id_created_at_idx ON erp.audit_log_2027_04 USING btree (tenant_id, created_at DESC);

--
-- audit_log_2027_04_tenant_id_entity_type_entity_id_created_a_idx
--
CREATE INDEX audit_log_2027_04_tenant_id_entity_type_entity_id_created_a_idx ON erp.audit_log_2027_04 USING btree (tenant_id, entity_type, entity_id, created_at DESC);

--
-- audit_log_2027_04_tenant_id_user_id_created_at_idx
--
CREATE INDEX audit_log_2027_04_tenant_id_user_id_created_at_idx ON erp.audit_log_2027_04 USING btree (tenant_id, user_id, created_at DESC);

--
-- audit_log_2027_05_tenant_id_created_at_idx
--
CREATE INDEX audit_log_2027_05_tenant_id_created_at_idx ON erp.audit_log_2027_05 USING btree (tenant_id, created_at DESC);

--
-- audit_log_2027_05_tenant_id_entity_type_entity_id_created_a_idx
--
CREATE INDEX audit_log_2027_05_tenant_id_entity_type_entity_id_created_a_idx ON erp.audit_log_2027_05 USING btree (tenant_id, entity_type, entity_id, created_at DESC);

--
-- audit_log_2027_05_tenant_id_user_id_created_at_idx
--
CREATE INDEX audit_log_2027_05_tenant_id_user_id_created_at_idx ON erp.audit_log_2027_05 USING btree (tenant_id, user_id, created_at DESC);

--
-- audit_log_2027_06_tenant_id_created_at_idx
--
CREATE INDEX audit_log_2027_06_tenant_id_created_at_idx ON erp.audit_log_2027_06 USING btree (tenant_id, created_at DESC);

--
-- audit_log_2027_06_tenant_id_entity_type_entity_id_created_a_idx
--
CREATE INDEX audit_log_2027_06_tenant_id_entity_type_entity_id_created_a_idx ON erp.audit_log_2027_06 USING btree (tenant_id, entity_type, entity_id, created_at DESC);

--
-- audit_log_2027_06_tenant_id_user_id_created_at_idx
--
CREATE INDEX audit_log_2027_06_tenant_id_user_id_created_at_idx ON erp.audit_log_2027_06 USING btree (tenant_id, user_id, created_at DESC);

--
-- audit_log_2027_07_tenant_id_created_at_idx
--
CREATE INDEX audit_log_2027_07_tenant_id_created_at_idx ON erp.audit_log_2027_07 USING btree (tenant_id, created_at DESC);

--
-- audit_log_2027_07_tenant_id_entity_type_entity_id_created_a_idx
--
CREATE INDEX audit_log_2027_07_tenant_id_entity_type_entity_id_created_a_idx ON erp.audit_log_2027_07 USING btree (tenant_id, entity_type, entity_id, created_at DESC);

--
-- audit_log_2027_07_tenant_id_user_id_created_at_idx
--
CREATE INDEX audit_log_2027_07_tenant_id_user_id_created_at_idx ON erp.audit_log_2027_07 USING btree (tenant_id, user_id, created_at DESC);

--
-- audit_log_2027_08_tenant_id_created_at_idx
--
CREATE INDEX audit_log_2027_08_tenant_id_created_at_idx ON erp.audit_log_2027_08 USING btree (tenant_id, created_at DESC);

--
-- audit_log_2027_08_tenant_id_entity_type_entity_id_created_a_idx
--
CREATE INDEX audit_log_2027_08_tenant_id_entity_type_entity_id_created_a_idx ON erp.audit_log_2027_08 USING btree (tenant_id, entity_type, entity_id, created_at DESC);

--
-- audit_log_2027_08_tenant_id_user_id_created_at_idx
--
CREATE INDEX audit_log_2027_08_tenant_id_user_id_created_at_idx ON erp.audit_log_2027_08 USING btree (tenant_id, user_id, created_at DESC);

--
-- audit_log_2027_09_tenant_id_created_at_idx
--
CREATE INDEX audit_log_2027_09_tenant_id_created_at_idx ON erp.audit_log_2027_09 USING btree (tenant_id, created_at DESC);

--
-- audit_log_2027_09_tenant_id_entity_type_entity_id_created_a_idx
--
CREATE INDEX audit_log_2027_09_tenant_id_entity_type_entity_id_created_a_idx ON erp.audit_log_2027_09 USING btree (tenant_id, entity_type, entity_id, created_at DESC);

--
-- audit_log_2027_09_tenant_id_user_id_created_at_idx
--
CREATE INDEX audit_log_2027_09_tenant_id_user_id_created_at_idx ON erp.audit_log_2027_09 USING btree (tenant_id, user_id, created_at DESC);

--
-- audit_log_2027_10_tenant_id_created_at_idx
--
CREATE INDEX audit_log_2027_10_tenant_id_created_at_idx ON erp.audit_log_2027_10 USING btree (tenant_id, created_at DESC);

--
-- audit_log_2027_10_tenant_id_entity_type_entity_id_created_a_idx
--
CREATE INDEX audit_log_2027_10_tenant_id_entity_type_entity_id_created_a_idx ON erp.audit_log_2027_10 USING btree (tenant_id, entity_type, entity_id, created_at DESC);

--
-- audit_log_2027_10_tenant_id_user_id_created_at_idx
--
CREATE INDEX audit_log_2027_10_tenant_id_user_id_created_at_idx ON erp.audit_log_2027_10 USING btree (tenant_id, user_id, created_at DESC);

--
-- audit_log_2027_11_tenant_id_created_at_idx
--
CREATE INDEX audit_log_2027_11_tenant_id_created_at_idx ON erp.audit_log_2027_11 USING btree (tenant_id, created_at DESC);

--
-- audit_log_2027_11_tenant_id_entity_type_entity_id_created_a_idx
--
CREATE INDEX audit_log_2027_11_tenant_id_entity_type_entity_id_created_a_idx ON erp.audit_log_2027_11 USING btree (tenant_id, entity_type, entity_id, created_at DESC);

--
-- audit_log_2027_11_tenant_id_user_id_created_at_idx
--
CREATE INDEX audit_log_2027_11_tenant_id_user_id_created_at_idx ON erp.audit_log_2027_11 USING btree (tenant_id, user_id, created_at DESC);

--
-- ix_attendance__tenant_id_date
--
CREATE INDEX ix_attendance__tenant_id_date ON erp.attendance USING btree (tenant_id, date);

--
-- ix_baglog_log__lot
--
CREATE INDEX ix_baglog_log__lot ON erp.baglog_log USING btree (tenant_id, mixing_lot_id);

--
-- ix_cost_adjustment__tenant_id_recognized_on
--
CREATE INDEX ix_cost_adjustment__tenant_id_recognized_on ON erp.cost_adjustment USING btree (tenant_id, recognized_on);

--
-- ix_cost_adjustment__tenant_id_target_type_target_id
--
CREATE INDEX ix_cost_adjustment__tenant_id_target_type_target_id ON erp.cost_adjustment USING btree (tenant_id, target_type, target_id);

--
-- ix_customer_access__tenant_id_status
--
CREATE INDEX ix_customer_access__tenant_id_status ON erp.customer_access USING btree (tenant_id, status);

--
-- ix_customer_access__user_id_partial
--
CREATE INDEX ix_customer_access__user_id_partial ON erp.customer_access USING btree (user_id) WHERE (user_id IS NOT NULL);

--
-- ix_customer_price__buyer
--
CREATE INDEX ix_customer_price__buyer ON erp.customer_price USING btree (tenant_id, buyer_id);

--
-- ix_employee__tenant_id_status_partial
--
CREATE INDEX ix_employee__tenant_id_status_partial ON erp.employee USING btree (tenant_id, status) WHERE (deleted_at IS NULL);

--
-- ix_fingerprint_log__tenant_id_device_id_event_time
--
CREATE INDEX ix_fingerprint_log__tenant_id_device_id_event_time ON erp.fingerprint_log USING btree (tenant_id, device_id, event_time DESC);

--
-- ix_fingerprint_log__tenant_id_processed_partial
--
CREATE INDEX ix_fingerprint_log__tenant_id_processed_partial ON erp.fingerprint_log USING btree (tenant_id, processed) WHERE (processed = false);

--
-- ix_harvest__location
--
CREATE INDEX ix_harvest__location ON erp.harvest USING btree (tenant_id, location_id);

--
-- ix_harvest__tenant_id_lot_id_harvest_date
--
CREATE INDEX ix_harvest__tenant_id_lot_id_harvest_date ON erp.harvest USING btree (tenant_id, lot_id, harvest_date);

--
-- ix_incubation_record__tenant_id_lot_id_day_number
--
CREATE INDEX ix_incubation_record__tenant_id_lot_id_day_number ON erp.incubation_record USING btree (tenant_id, lot_id, day_number);

--
-- ix_invoice__buyer
--
CREATE INDEX ix_invoice__buyer ON erp.invoice USING btree (tenant_id, buyer_id);

--
-- ix_invoice__pos_sale
--
CREATE INDEX ix_invoice__pos_sale ON erp.invoice USING btree (tenant_id, pos_sale_id);

--
-- ix_invoice__sales_order
--
CREATE INDEX ix_invoice__sales_order ON erp.invoice USING btree (tenant_id, sales_order_id);

--
-- ix_invoice__tenant_id_due_date_partial
--
CREATE INDEX ix_invoice__tenant_id_due_date_partial ON erp.invoice USING btree (tenant_id, due_date) WHERE (((status)::text <> ALL ((ARRAY['paid'::character varying, 'void'::character varying])::text[])) AND (deleted_at IS NULL));

--
-- ix_invoice__tenant_id_status_partial
--
CREATE INDEX ix_invoice__tenant_id_status_partial ON erp.invoice USING btree (tenant_id, status) WHERE (deleted_at IS NULL);

--
-- ix_invoice_line__tenant_id_invoice_id
--
CREATE INDEX ix_invoice_line__tenant_id_invoice_id ON erp.invoice_line USING btree (tenant_id, invoice_id);

--
-- ix_leave_request__tenant_id_employee_id_start_date
--
CREATE INDEX ix_leave_request__tenant_id_employee_id_start_date ON erp.leave_request USING btree (tenant_id, employee_id, start_date DESC);

--
-- ix_lot__tenant_id_mixed_date
--
CREATE INDEX ix_lot__tenant_id_mixed_date ON erp.lot USING btree (tenant_id, mixed_date);

--
-- ix_lot__tenant_id_phase
--
CREATE INDEX ix_lot__tenant_id_phase ON erp.lot USING btree (tenant_id, phase);

--
-- ix_lot_material__lot
--
CREATE INDEX ix_lot_material__lot ON erp.lot_material USING btree (tenant_id, lot_id);

--
-- ix_lot_movement__tenant_id_lot_id_location_id
--
CREATE INDEX ix_lot_movement__tenant_id_lot_id_location_id ON erp.lot_movement USING btree (tenant_id, lot_id, location_id);

--
-- ix_lot_movement__tenant_id_recorded_at
--
CREATE INDEX ix_lot_movement__tenant_id_recorded_at ON erp.lot_movement USING btree (tenant_id, recorded_at);

--
-- ix_machine_rate__tenant_id_energy_type_effective_from
--
CREATE INDEX ix_machine_rate__tenant_id_energy_type_effective_from ON erp.machine_rate USING btree (tenant_id, energy_type, effective_from DESC);

--
-- ix_machine_usage__tenant_id_lot_id_partial
--
CREATE INDEX ix_machine_usage__tenant_id_lot_id_partial ON erp.machine_usage USING btree (tenant_id, lot_id) WHERE (lot_id IS NOT NULL);

--
-- ix_material__tenant_id_material_type_partial
--
CREATE INDEX ix_material__tenant_id_material_type_partial ON erp.material USING btree (tenant_id, material_type) WHERE (deleted_at IS NULL);

--
-- ix_material_movement__material
--
CREATE INDEX ix_material_movement__material ON erp.material_movement USING btree (tenant_id, material_id);

--
-- ix_material_movement__tenant_id_lot_id_partial
--
CREATE INDEX ix_material_movement__tenant_id_lot_id_partial ON erp.material_movement USING btree (tenant_id, lot_id) WHERE (lot_id IS NOT NULL);

--
-- ix_material_movement__tenant_id_material_id_id
--
CREATE INDEX ix_material_movement__tenant_id_material_id_id ON erp.material_movement USING btree (tenant_id, material_id, id);

--
-- ix_material_movement__tenant_id_recorded_at
--
CREATE INDEX ix_material_movement__tenant_id_recorded_at ON erp.material_movement USING btree (tenant_id, recorded_at);

--
-- ix_membership__tenant_id_status
--
CREATE INDEX ix_membership__tenant_id_status ON erp.membership USING btree (tenant_id, status);

--
-- ix_membership__user_id_status
--
CREATE INDEX ix_membership__user_id_status ON erp.membership USING btree (user_id, status);

--
-- ix_payment__invoice
--
CREATE INDEX ix_payment__invoice ON erp.payment USING btree (tenant_id, invoice_id);

--
-- ix_payment__tenant_id_invoice_id_partial
--
CREATE INDEX ix_payment__tenant_id_invoice_id_partial ON erp.payment USING btree (tenant_id, invoice_id) WHERE ((status)::text = 'posted'::text);

--
-- ix_payment__tenant_id_payment_date
--
CREATE INDEX ix_payment__tenant_id_payment_date ON erp.payment USING btree (tenant_id, payment_date);

--
-- ix_pos_sale__buyer
--
CREATE INDEX ix_pos_sale__buyer ON erp.pos_sale USING btree (tenant_id, buyer_id);

--
-- ix_pos_sale__tenant_id_sale_date_partial
--
CREATE INDEX ix_pos_sale__tenant_id_sale_date_partial ON erp.pos_sale USING btree (tenant_id, sale_date) WHERE (deleted_at IS NULL);

--
-- ix_pos_sale__tenant_id_status_partial
--
CREATE INDEX ix_pos_sale__tenant_id_status_partial ON erp.pos_sale USING btree (tenant_id, status) WHERE (deleted_at IS NULL);

--
-- ix_pos_sale_line__pos_sale_id
--
CREATE INDEX ix_pos_sale_line__pos_sale_id ON erp.pos_sale_line USING btree (pos_sale_id);

--
-- ix_pos_sale_line__tenant_id_harvest_id
--
CREATE INDEX ix_pos_sale_line__tenant_id_harvest_id ON erp.pos_sale_line USING btree (tenant_id, harvest_id);

--
-- ix_recipe_version__recipe
--
CREATE INDEX ix_recipe_version__recipe ON erp.recipe_version USING btree (tenant_id, recipe_id);

--
-- ix_sales_order__buyer
--
CREATE INDEX ix_sales_order__buyer ON erp.sales_order USING btree (tenant_id, buyer_id);

--
-- ix_sales_order__tenant_id_order_date_partial
--
CREATE INDEX ix_sales_order__tenant_id_order_date_partial ON erp.sales_order USING btree (tenant_id, order_date) WHERE (deleted_at IS NULL);

--
-- ix_sales_order__tenant_id_status_partial
--
CREATE INDEX ix_sales_order__tenant_id_status_partial ON erp.sales_order USING btree (tenant_id, status) WHERE (deleted_at IS NULL);

--
-- ix_sales_order_line__sales_order_id
--
CREATE INDEX ix_sales_order_line__sales_order_id ON erp.sales_order_line USING btree (sales_order_id);

--
-- ix_sales_order_line__tenant_id_harvest_id
--
CREATE INDEX ix_sales_order_line__tenant_id_harvest_id ON erp.sales_order_line USING btree (tenant_id, harvest_id);

--
-- ix_seed_movement__tenant_id_seed_lot_id_id
--
CREATE INDEX ix_seed_movement__tenant_id_seed_lot_id_id ON erp.seed_movement USING btree (tenant_id, seed_lot_id, id);

--
-- ix_sensor_reading__recorded_at_partial
--
CREATE INDEX ix_sensor_reading__recorded_at_partial ON ONLY erp.sensor_reading USING btree (recorded_at) WHERE (quality >= 3);

--
-- ix_sensor_reading__tenant_id_sensor_id_recorded_at
--
CREATE INDEX ix_sensor_reading__tenant_id_sensor_id_recorded_at ON ONLY erp.sensor_reading USING btree (tenant_id, sensor_id, recorded_at DESC);

--
-- ix_stock_allocation__harvest
--
CREATE INDEX ix_stock_allocation__harvest ON erp.stock_allocation USING btree (tenant_id, harvest_id) WHERE ((state)::text = 'active'::text);

--
-- ix_subscription__expires_at_partial
--
CREATE INDEX ix_subscription__expires_at_partial ON erp.subscription USING btree (expires_at) WHERE ((status)::text = ANY ((ARRAY['active'::character varying, 'trialing'::character varying])::text[]));

--
-- ix_sync_change_log__entity
--
CREATE INDEX ix_sync_change_log__entity ON erp.sync_change_log USING btree (tenant_id, entity_type, entity_id);

--
-- ix_sync_change_log__tenant_seq
--
CREATE INDEX ix_sync_change_log__tenant_seq ON erp.sync_change_log USING btree (tenant_id, server_seq);

--
-- ix_tenant__status_partial
--
CREATE INDEX ix_tenant__status_partial ON erp.tenant USING btree (status) WHERE (deleted_at IS NULL);

--
-- ix_user_role__tenant_id_user_id
--
CREATE INDEX ix_user_role__tenant_id_user_id ON erp.user_role USING btree (tenant_id, user_id);

--
-- sensor_reading_2026_11_recorded_at_idx
--
CREATE INDEX sensor_reading_2026_11_recorded_at_idx ON erp.sensor_reading_2026_11 USING btree (recorded_at) WHERE (quality >= 3);

--
-- sensor_reading_2026_11_tenant_id_sensor_id_recorded_at_idx
--
CREATE INDEX sensor_reading_2026_11_tenant_id_sensor_id_recorded_at_idx ON erp.sensor_reading_2026_11 USING btree (tenant_id, sensor_id, recorded_at DESC);

--
-- sensor_reading_2026_12_recorded_at_idx
--
CREATE INDEX sensor_reading_2026_12_recorded_at_idx ON erp.sensor_reading_2026_12 USING btree (recorded_at) WHERE (quality >= 3);

--
-- sensor_reading_2026_12_tenant_id_sensor_id_recorded_at_idx
--
CREATE INDEX sensor_reading_2026_12_tenant_id_sensor_id_recorded_at_idx ON erp.sensor_reading_2026_12 USING btree (tenant_id, sensor_id, recorded_at DESC);

--
-- sensor_reading_2027_01_recorded_at_idx
--
CREATE INDEX sensor_reading_2027_01_recorded_at_idx ON erp.sensor_reading_2027_01 USING btree (recorded_at) WHERE (quality >= 3);

--
-- sensor_reading_2027_01_tenant_id_sensor_id_recorded_at_idx
--
CREATE INDEX sensor_reading_2027_01_tenant_id_sensor_id_recorded_at_idx ON erp.sensor_reading_2027_01 USING btree (tenant_id, sensor_id, recorded_at DESC);

--
-- sensor_reading_2027_02_recorded_at_idx
--
CREATE INDEX sensor_reading_2027_02_recorded_at_idx ON erp.sensor_reading_2027_02 USING btree (recorded_at) WHERE (quality >= 3);

--
-- sensor_reading_2027_02_tenant_id_sensor_id_recorded_at_idx
--
CREATE INDEX sensor_reading_2027_02_tenant_id_sensor_id_recorded_at_idx ON erp.sensor_reading_2027_02 USING btree (tenant_id, sensor_id, recorded_at DESC);

--
-- sensor_reading_2027_03_recorded_at_idx
--
CREATE INDEX sensor_reading_2027_03_recorded_at_idx ON erp.sensor_reading_2027_03 USING btree (recorded_at) WHERE (quality >= 3);

--
-- sensor_reading_2027_03_tenant_id_sensor_id_recorded_at_idx
--
CREATE INDEX sensor_reading_2027_03_tenant_id_sensor_id_recorded_at_idx ON erp.sensor_reading_2027_03 USING btree (tenant_id, sensor_id, recorded_at DESC);

--
-- sensor_reading_2027_04_recorded_at_idx
--
CREATE INDEX sensor_reading_2027_04_recorded_at_idx ON erp.sensor_reading_2027_04 USING btree (recorded_at) WHERE (quality >= 3);

--
-- sensor_reading_2027_04_tenant_id_sensor_id_recorded_at_idx
--
CREATE INDEX sensor_reading_2027_04_tenant_id_sensor_id_recorded_at_idx ON erp.sensor_reading_2027_04 USING btree (tenant_id, sensor_id, recorded_at DESC);

--
-- sensor_reading_2027_05_recorded_at_idx
--
CREATE INDEX sensor_reading_2027_05_recorded_at_idx ON erp.sensor_reading_2027_05 USING btree (recorded_at) WHERE (quality >= 3);

--
-- sensor_reading_2027_05_tenant_id_sensor_id_recorded_at_idx
--
CREATE INDEX sensor_reading_2027_05_tenant_id_sensor_id_recorded_at_idx ON erp.sensor_reading_2027_05 USING btree (tenant_id, sensor_id, recorded_at DESC);

--
-- sensor_reading_2027_06_recorded_at_idx
--
CREATE INDEX sensor_reading_2027_06_recorded_at_idx ON erp.sensor_reading_2027_06 USING btree (recorded_at) WHERE (quality >= 3);

--
-- sensor_reading_2027_06_tenant_id_sensor_id_recorded_at_idx
--
CREATE INDEX sensor_reading_2027_06_tenant_id_sensor_id_recorded_at_idx ON erp.sensor_reading_2027_06 USING btree (tenant_id, sensor_id, recorded_at DESC);

--
-- sensor_reading_2027_07_recorded_at_idx
--
CREATE INDEX sensor_reading_2027_07_recorded_at_idx ON erp.sensor_reading_2027_07 USING btree (recorded_at) WHERE (quality >= 3);

--
-- sensor_reading_2027_07_tenant_id_sensor_id_recorded_at_idx
--
CREATE INDEX sensor_reading_2027_07_tenant_id_sensor_id_recorded_at_idx ON erp.sensor_reading_2027_07 USING btree (tenant_id, sensor_id, recorded_at DESC);

--
-- sensor_reading_2027_08_recorded_at_idx
--
CREATE INDEX sensor_reading_2027_08_recorded_at_idx ON erp.sensor_reading_2027_08 USING btree (recorded_at) WHERE (quality >= 3);

--
-- sensor_reading_2027_08_tenant_id_sensor_id_recorded_at_idx
--
CREATE INDEX sensor_reading_2027_08_tenant_id_sensor_id_recorded_at_idx ON erp.sensor_reading_2027_08 USING btree (tenant_id, sensor_id, recorded_at DESC);

--
-- sensor_reading_2027_09_recorded_at_idx
--
CREATE INDEX sensor_reading_2027_09_recorded_at_idx ON erp.sensor_reading_2027_09 USING btree (recorded_at) WHERE (quality >= 3);

--
-- sensor_reading_2027_09_tenant_id_sensor_id_recorded_at_idx
--
CREATE INDEX sensor_reading_2027_09_tenant_id_sensor_id_recorded_at_idx ON erp.sensor_reading_2027_09 USING btree (tenant_id, sensor_id, recorded_at DESC);

--
-- sensor_reading_2027_10_recorded_at_idx
--
CREATE INDEX sensor_reading_2027_10_recorded_at_idx ON erp.sensor_reading_2027_10 USING btree (recorded_at) WHERE (quality >= 3);

--
-- sensor_reading_2027_10_tenant_id_sensor_id_recorded_at_idx
--
CREATE INDEX sensor_reading_2027_10_tenant_id_sensor_id_recorded_at_idx ON erp.sensor_reading_2027_10 USING btree (tenant_id, sensor_id, recorded_at DESC);

--
-- sensor_reading_2027_11_recorded_at_idx
--
CREATE INDEX sensor_reading_2027_11_recorded_at_idx ON erp.sensor_reading_2027_11 USING btree (recorded_at) WHERE (quality >= 3);

--
-- sensor_reading_2027_11_tenant_id_sensor_id_recorded_at_idx
--
CREATE INDEX sensor_reading_2027_11_tenant_id_sensor_id_recorded_at_idx ON erp.sensor_reading_2027_11 USING btree (tenant_id, sensor_id, recorded_at DESC);

--
-- Tenant-leading indexes for tables that previously only had non-tenant keys.
-- These keep RLS predicates and tenant-scoped lists efficient.
--
CREATE INDEX ix_general_overhead_line__tenant_id_month_id ON erp.general_overhead_line USING btree (tenant_id, month_id);

CREATE INDEX ix_harvest_overhead_allocation__tenant_id_month_id ON erp.harvest_overhead_allocation USING btree (tenant_id, month_id);

CREATE INDEX ix_inoculation_batch__tenant_id_run_id ON erp.inoculation_batch USING btree (tenant_id, run_id);

CREATE INDEX ix_machine_depreciation__tenant_id_month_id ON erp.machine_depreciation USING btree (tenant_id, month_id);

CREATE INDEX ix_machine_energy_reconciliation__tenant_id_energy_bill_id ON erp.machine_energy_reconciliation USING btree (tenant_id, energy_bill_id);

CREATE INDEX ix_machine_usage_adjustment__tenant_id_usage_id ON erp.machine_usage_adjustment USING btree (tenant_id, usage_id);

CREATE INDEX ix_phase_material_usage__tenant_id_source_lot_id ON erp.phase_material_usage USING btree (tenant_id, source_lot_id) WHERE (source_lot_id IS NOT NULL);

CREATE INDEX ix_recipe_line__tenant_id_version_id ON erp.recipe_line USING btree (tenant_id, version_id);

CREATE INDEX ix_role__tenant_id_code ON erp.role USING btree (tenant_id, code);

CREATE INDEX ix_seed_production_material__tenant_id_run_id ON erp.seed_production_material USING btree (tenant_id, run_id);

CREATE INDEX ix_sterilization_input__tenant_id_run_id ON erp.sterilization_input USING btree (tenant_id, run_id);

--
-- ux_app_user__email_active
--
CREATE UNIQUE INDEX ux_app_user__email_active ON erp.app_user USING btree (lower((email)::text)) WHERE (deleted_at IS NULL);

--
-- ux_app_user__public_id
--
CREATE UNIQUE INDEX ux_app_user__public_id ON erp.app_user USING btree (public_id);

--
-- ux_buyer__tenant_id_lower_name_partial
--
CREATE UNIQUE INDEX ux_buyer__tenant_id_lower_name_partial ON erp.buyer USING btree (tenant_id, lower((name)::text)) WHERE (deleted_at IS NULL);

--
-- ux_device__tenant_id_lower_name_partial
--
CREATE UNIQUE INDEX ux_device__tenant_id_lower_name_partial ON erp.device USING btree (tenant_id, lower((name)::text)) WHERE (deleted_at IS NULL);

--
-- ux_employee__tenant_id_device_uid_partial
--
CREATE UNIQUE INDEX ux_employee__tenant_id_device_uid_partial ON erp.employee USING btree (tenant_id, device_uid) WHERE ((device_uid IS NOT NULL) AND (deleted_at IS NULL));

--
-- ux_grade__tenant_public_id
--
CREATE UNIQUE INDEX ux_grade__tenant_public_id ON erp.grade USING btree (tenant_id, public_id);

--
-- ux_invoice_line__tenant_public_id
--
CREATE UNIQUE INDEX ux_invoice_line__tenant_public_id ON erp.invoice_line USING btree (tenant_id, public_id);

--
-- ux_location__tenant_id_lower_name_partial
--
CREATE UNIQUE INDEX ux_location__tenant_id_lower_name_partial ON erp.location USING btree (tenant_id, lower((name)::text)) WHERE (deleted_at IS NULL);

--
-- ux_lot_material__tenant_public_id
--
CREATE UNIQUE INDEX ux_lot_material__tenant_public_id ON erp.lot_material USING btree (tenant_id, public_id);

--
-- ux_lot_movement__tenant_public_id
--
CREATE UNIQUE INDEX ux_lot_movement__tenant_public_id ON erp.lot_movement USING btree (tenant_id, public_id);

--
-- ux_machine__tenant_id_lower_name_partial
--
CREATE UNIQUE INDEX ux_machine__tenant_id_lower_name_partial ON erp.machine USING btree (tenant_id, lower((name)::text)) WHERE (deleted_at IS NULL);

--
-- ux_material__tenant_id_lower_name_partial
--
CREATE UNIQUE INDEX ux_material__tenant_id_lower_name_partial ON erp.material USING btree (tenant_id, lower((name)::text)) WHERE (deleted_at IS NULL);

--
-- ux_material_balance__tenant_public_id
--
CREATE UNIQUE INDEX ux_material_balance__tenant_public_id ON erp.material_balance USING btree (tenant_id, public_id);

--
-- ux_material_movement__tenant_public_id
--
CREATE UNIQUE INDEX ux_material_movement__tenant_public_id ON erp.material_movement USING btree (tenant_id, public_id);

--
-- ux_membership__tenant_public_id
--
CREATE UNIQUE INDEX ux_membership__tenant_public_id ON erp.membership USING btree (tenant_id, public_id);

--
-- ux_pos_sale_line__tenant_public_id
--
CREATE UNIQUE INDEX ux_pos_sale_line__tenant_public_id ON erp.pos_sale_line USING btree (tenant_id, public_id);

--
-- ux_production_phase__tenant_public_id
--
CREATE UNIQUE INDEX ux_production_phase__tenant_public_id ON erp.production_phase USING btree (tenant_id, public_id);

--
-- ux_recipe__tenant_id_lower_name_coalesce_variety_id_0_partial
--
CREATE UNIQUE INDEX ux_recipe__tenant_id_lower_name_coalesce_variety_id_0_partial ON erp.recipe USING btree (tenant_id, lower((name)::text), COALESCE(variety_id, (0)::bigint)) WHERE (deleted_at IS NULL);

--
-- ux_recipe_line__tenant_public_id
--
CREATE UNIQUE INDEX ux_recipe_line__tenant_public_id ON erp.recipe_line USING btree (tenant_id, public_id);

--
-- ux_recipe_version__tenant_public_id
--
CREATE UNIQUE INDEX ux_recipe_version__tenant_public_id ON erp.recipe_version USING btree (tenant_id, public_id);

--
-- ux_role__coalesce_tenant_id_0_code
--
CREATE UNIQUE INDEX ux_role__coalesce_tenant_id_0_code ON erp.role USING btree (COALESCE(tenant_id, (0)::bigint), code);

--
-- ux_sales_order_line__tenant_public_id
--
CREATE UNIQUE INDEX ux_sales_order_line__tenant_public_id ON erp.sales_order_line USING btree (tenant_id, public_id);

--
-- ux_stock_allocation__active
--
CREATE UNIQUE INDEX ux_stock_allocation__active ON erp.stock_allocation USING btree (tenant_id, ref_type, ref_line_id) WHERE ((state)::text = 'active'::text);

--
-- ux_stock_allocation__tenant_public_id
--
CREATE UNIQUE INDEX ux_stock_allocation__tenant_public_id ON erp.stock_allocation USING btree (tenant_id, public_id);

--
-- ux_subscription__tenant_id_partial
--
CREATE UNIQUE INDEX ux_subscription__tenant_id_partial ON erp.subscription USING btree (tenant_id) WHERE ((status)::text = ANY ((ARRAY['trialing'::character varying, 'active'::character varying, 'past_due'::character varying])::text[]));

--
-- ux_subscription__tenant_public_id
--
CREATE UNIQUE INDEX ux_subscription__tenant_public_id ON erp.subscription USING btree (tenant_id, public_id);

--
-- ux_supplier__tenant_id_lower_name_partial
--
CREATE UNIQUE INDEX ux_supplier__tenant_id_lower_name_partial ON erp.supplier USING btree (tenant_id, lower((name)::text)) WHERE (deleted_at IS NULL);

--
-- ux_uom__tenant_public_id
--
CREATE UNIQUE INDEX ux_uom__tenant_public_id ON erp.uom USING btree (tenant_id, public_id);

--
-- ux_variety__tenant_id_lower_name_partial
--
CREATE UNIQUE INDEX ux_variety__tenant_id_lower_name_partial ON erp.variety USING btree (tenant_id, lower((name)::text)) WHERE (deleted_at IS NULL);

--
-- audit_log_2026_11_pkey
--
ALTER INDEX erp.pk_audit_log ATTACH PARTITION erp.audit_log_2026_11_pkey;

--
-- audit_log_2026_11_tenant_id_created_at_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_created_at ATTACH PARTITION erp.audit_log_2026_11_tenant_id_created_at_idx;

--
-- audit_log_2026_11_tenant_id_entity_type_entity_id_created_a_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_entity_type_entity_id_created_at ATTACH PARTITION erp.audit_log_2026_11_tenant_id_entity_type_entity_id_created_a_idx;

--
-- audit_log_2026_11_tenant_id_user_id_created_at_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_user_id_created_at ATTACH PARTITION erp.audit_log_2026_11_tenant_id_user_id_created_at_idx;

--
-- audit_log_2026_12_pkey
--
ALTER INDEX erp.pk_audit_log ATTACH PARTITION erp.audit_log_2026_12_pkey;

--
-- audit_log_2026_12_tenant_id_created_at_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_created_at ATTACH PARTITION erp.audit_log_2026_12_tenant_id_created_at_idx;

--
-- audit_log_2026_12_tenant_id_entity_type_entity_id_created_a_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_entity_type_entity_id_created_at ATTACH PARTITION erp.audit_log_2026_12_tenant_id_entity_type_entity_id_created_a_idx;

--
-- audit_log_2026_12_tenant_id_user_id_created_at_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_user_id_created_at ATTACH PARTITION erp.audit_log_2026_12_tenant_id_user_id_created_at_idx;

--
-- audit_log_2027_01_pkey
--
ALTER INDEX erp.pk_audit_log ATTACH PARTITION erp.audit_log_2027_01_pkey;

--
-- audit_log_2027_01_tenant_id_created_at_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_created_at ATTACH PARTITION erp.audit_log_2027_01_tenant_id_created_at_idx;

--
-- audit_log_2027_01_tenant_id_entity_type_entity_id_created_a_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_entity_type_entity_id_created_at ATTACH PARTITION erp.audit_log_2027_01_tenant_id_entity_type_entity_id_created_a_idx;

--
-- audit_log_2027_01_tenant_id_user_id_created_at_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_user_id_created_at ATTACH PARTITION erp.audit_log_2027_01_tenant_id_user_id_created_at_idx;

--
-- audit_log_2027_02_pkey
--
ALTER INDEX erp.pk_audit_log ATTACH PARTITION erp.audit_log_2027_02_pkey;

--
-- audit_log_2027_02_tenant_id_created_at_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_created_at ATTACH PARTITION erp.audit_log_2027_02_tenant_id_created_at_idx;

--
-- audit_log_2027_02_tenant_id_entity_type_entity_id_created_a_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_entity_type_entity_id_created_at ATTACH PARTITION erp.audit_log_2027_02_tenant_id_entity_type_entity_id_created_a_idx;

--
-- audit_log_2027_02_tenant_id_user_id_created_at_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_user_id_created_at ATTACH PARTITION erp.audit_log_2027_02_tenant_id_user_id_created_at_idx;

--
-- audit_log_2027_03_pkey
--
ALTER INDEX erp.pk_audit_log ATTACH PARTITION erp.audit_log_2027_03_pkey;

--
-- audit_log_2027_03_tenant_id_created_at_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_created_at ATTACH PARTITION erp.audit_log_2027_03_tenant_id_created_at_idx;

--
-- audit_log_2027_03_tenant_id_entity_type_entity_id_created_a_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_entity_type_entity_id_created_at ATTACH PARTITION erp.audit_log_2027_03_tenant_id_entity_type_entity_id_created_a_idx;

--
-- audit_log_2027_03_tenant_id_user_id_created_at_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_user_id_created_at ATTACH PARTITION erp.audit_log_2027_03_tenant_id_user_id_created_at_idx;

--
-- audit_log_2027_04_pkey
--
ALTER INDEX erp.pk_audit_log ATTACH PARTITION erp.audit_log_2027_04_pkey;

--
-- audit_log_2027_04_tenant_id_created_at_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_created_at ATTACH PARTITION erp.audit_log_2027_04_tenant_id_created_at_idx;

--
-- audit_log_2027_04_tenant_id_entity_type_entity_id_created_a_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_entity_type_entity_id_created_at ATTACH PARTITION erp.audit_log_2027_04_tenant_id_entity_type_entity_id_created_a_idx;

--
-- audit_log_2027_04_tenant_id_user_id_created_at_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_user_id_created_at ATTACH PARTITION erp.audit_log_2027_04_tenant_id_user_id_created_at_idx;

--
-- audit_log_2027_05_pkey
--
ALTER INDEX erp.pk_audit_log ATTACH PARTITION erp.audit_log_2027_05_pkey;

--
-- audit_log_2027_05_tenant_id_created_at_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_created_at ATTACH PARTITION erp.audit_log_2027_05_tenant_id_created_at_idx;

--
-- audit_log_2027_05_tenant_id_entity_type_entity_id_created_a_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_entity_type_entity_id_created_at ATTACH PARTITION erp.audit_log_2027_05_tenant_id_entity_type_entity_id_created_a_idx;

--
-- audit_log_2027_05_tenant_id_user_id_created_at_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_user_id_created_at ATTACH PARTITION erp.audit_log_2027_05_tenant_id_user_id_created_at_idx;

--
-- audit_log_2027_06_pkey
--
ALTER INDEX erp.pk_audit_log ATTACH PARTITION erp.audit_log_2027_06_pkey;

--
-- audit_log_2027_06_tenant_id_created_at_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_created_at ATTACH PARTITION erp.audit_log_2027_06_tenant_id_created_at_idx;

--
-- audit_log_2027_06_tenant_id_entity_type_entity_id_created_a_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_entity_type_entity_id_created_at ATTACH PARTITION erp.audit_log_2027_06_tenant_id_entity_type_entity_id_created_a_idx;

--
-- audit_log_2027_06_tenant_id_user_id_created_at_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_user_id_created_at ATTACH PARTITION erp.audit_log_2027_06_tenant_id_user_id_created_at_idx;

--
-- audit_log_2027_07_pkey
--
ALTER INDEX erp.pk_audit_log ATTACH PARTITION erp.audit_log_2027_07_pkey;

--
-- audit_log_2027_07_tenant_id_created_at_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_created_at ATTACH PARTITION erp.audit_log_2027_07_tenant_id_created_at_idx;

--
-- audit_log_2027_07_tenant_id_entity_type_entity_id_created_a_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_entity_type_entity_id_created_at ATTACH PARTITION erp.audit_log_2027_07_tenant_id_entity_type_entity_id_created_a_idx;

--
-- audit_log_2027_07_tenant_id_user_id_created_at_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_user_id_created_at ATTACH PARTITION erp.audit_log_2027_07_tenant_id_user_id_created_at_idx;

--
-- audit_log_2027_08_pkey
--
ALTER INDEX erp.pk_audit_log ATTACH PARTITION erp.audit_log_2027_08_pkey;

--
-- audit_log_2027_08_tenant_id_created_at_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_created_at ATTACH PARTITION erp.audit_log_2027_08_tenant_id_created_at_idx;

--
-- audit_log_2027_08_tenant_id_entity_type_entity_id_created_a_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_entity_type_entity_id_created_at ATTACH PARTITION erp.audit_log_2027_08_tenant_id_entity_type_entity_id_created_a_idx;

--
-- audit_log_2027_08_tenant_id_user_id_created_at_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_user_id_created_at ATTACH PARTITION erp.audit_log_2027_08_tenant_id_user_id_created_at_idx;

--
-- audit_log_2027_09_pkey
--
ALTER INDEX erp.pk_audit_log ATTACH PARTITION erp.audit_log_2027_09_pkey;

--
-- audit_log_2027_09_tenant_id_created_at_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_created_at ATTACH PARTITION erp.audit_log_2027_09_tenant_id_created_at_idx;

--
-- audit_log_2027_09_tenant_id_entity_type_entity_id_created_a_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_entity_type_entity_id_created_at ATTACH PARTITION erp.audit_log_2027_09_tenant_id_entity_type_entity_id_created_a_idx;

--
-- audit_log_2027_09_tenant_id_user_id_created_at_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_user_id_created_at ATTACH PARTITION erp.audit_log_2027_09_tenant_id_user_id_created_at_idx;

--
-- audit_log_2027_10_pkey
--
ALTER INDEX erp.pk_audit_log ATTACH PARTITION erp.audit_log_2027_10_pkey;

--
-- audit_log_2027_10_tenant_id_created_at_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_created_at ATTACH PARTITION erp.audit_log_2027_10_tenant_id_created_at_idx;

--
-- audit_log_2027_10_tenant_id_entity_type_entity_id_created_a_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_entity_type_entity_id_created_at ATTACH PARTITION erp.audit_log_2027_10_tenant_id_entity_type_entity_id_created_a_idx;

--
-- audit_log_2027_10_tenant_id_user_id_created_at_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_user_id_created_at ATTACH PARTITION erp.audit_log_2027_10_tenant_id_user_id_created_at_idx;

--
-- audit_log_2027_11_pkey
--
ALTER INDEX erp.pk_audit_log ATTACH PARTITION erp.audit_log_2027_11_pkey;

--
-- audit_log_2027_11_tenant_id_created_at_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_created_at ATTACH PARTITION erp.audit_log_2027_11_tenant_id_created_at_idx;

--
-- audit_log_2027_11_tenant_id_entity_type_entity_id_created_a_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_entity_type_entity_id_created_at ATTACH PARTITION erp.audit_log_2027_11_tenant_id_entity_type_entity_id_created_a_idx;

--
-- audit_log_2027_11_tenant_id_user_id_created_at_idx
--
ALTER INDEX erp.ix_audit_log__tenant_id_user_id_created_at ATTACH PARTITION erp.audit_log_2027_11_tenant_id_user_id_created_at_idx;

--
-- sensor_reading_2026_11_pkey
--
ALTER INDEX erp.pk_sensor_reading ATTACH PARTITION erp.sensor_reading_2026_11_pkey;

--
-- sensor_reading_2026_11_recorded_at_idx
--
ALTER INDEX erp.ix_sensor_reading__recorded_at_partial ATTACH PARTITION erp.sensor_reading_2026_11_recorded_at_idx;

--
-- sensor_reading_2026_11_tenant_id_sensor_id_recorded_at_idx
--
ALTER INDEX erp.ix_sensor_reading__tenant_id_sensor_id_recorded_at ATTACH PARTITION erp.sensor_reading_2026_11_tenant_id_sensor_id_recorded_at_idx;

--
-- sensor_reading_2026_12_pkey
--
ALTER INDEX erp.pk_sensor_reading ATTACH PARTITION erp.sensor_reading_2026_12_pkey;

--
-- sensor_reading_2026_12_recorded_at_idx
--
ALTER INDEX erp.ix_sensor_reading__recorded_at_partial ATTACH PARTITION erp.sensor_reading_2026_12_recorded_at_idx;

--
-- sensor_reading_2026_12_tenant_id_sensor_id_recorded_at_idx
--
ALTER INDEX erp.ix_sensor_reading__tenant_id_sensor_id_recorded_at ATTACH PARTITION erp.sensor_reading_2026_12_tenant_id_sensor_id_recorded_at_idx;

--
-- sensor_reading_2027_01_pkey
--
ALTER INDEX erp.pk_sensor_reading ATTACH PARTITION erp.sensor_reading_2027_01_pkey;

--
-- sensor_reading_2027_01_recorded_at_idx
--
ALTER INDEX erp.ix_sensor_reading__recorded_at_partial ATTACH PARTITION erp.sensor_reading_2027_01_recorded_at_idx;

--
-- sensor_reading_2027_01_tenant_id_sensor_id_recorded_at_idx
--
ALTER INDEX erp.ix_sensor_reading__tenant_id_sensor_id_recorded_at ATTACH PARTITION erp.sensor_reading_2027_01_tenant_id_sensor_id_recorded_at_idx;

--
-- sensor_reading_2027_02_pkey
--
ALTER INDEX erp.pk_sensor_reading ATTACH PARTITION erp.sensor_reading_2027_02_pkey;

--
-- sensor_reading_2027_02_recorded_at_idx
--
ALTER INDEX erp.ix_sensor_reading__recorded_at_partial ATTACH PARTITION erp.sensor_reading_2027_02_recorded_at_idx;

--
-- sensor_reading_2027_02_tenant_id_sensor_id_recorded_at_idx
--
ALTER INDEX erp.ix_sensor_reading__tenant_id_sensor_id_recorded_at ATTACH PARTITION erp.sensor_reading_2027_02_tenant_id_sensor_id_recorded_at_idx;

--
-- sensor_reading_2027_03_pkey
--
ALTER INDEX erp.pk_sensor_reading ATTACH PARTITION erp.sensor_reading_2027_03_pkey;

--
-- sensor_reading_2027_03_recorded_at_idx
--
ALTER INDEX erp.ix_sensor_reading__recorded_at_partial ATTACH PARTITION erp.sensor_reading_2027_03_recorded_at_idx;

--
-- sensor_reading_2027_03_tenant_id_sensor_id_recorded_at_idx
--
ALTER INDEX erp.ix_sensor_reading__tenant_id_sensor_id_recorded_at ATTACH PARTITION erp.sensor_reading_2027_03_tenant_id_sensor_id_recorded_at_idx;

--
-- sensor_reading_2027_04_pkey
--
ALTER INDEX erp.pk_sensor_reading ATTACH PARTITION erp.sensor_reading_2027_04_pkey;

--
-- sensor_reading_2027_04_recorded_at_idx
--
ALTER INDEX erp.ix_sensor_reading__recorded_at_partial ATTACH PARTITION erp.sensor_reading_2027_04_recorded_at_idx;

--
-- sensor_reading_2027_04_tenant_id_sensor_id_recorded_at_idx
--
ALTER INDEX erp.ix_sensor_reading__tenant_id_sensor_id_recorded_at ATTACH PARTITION erp.sensor_reading_2027_04_tenant_id_sensor_id_recorded_at_idx;

--
-- sensor_reading_2027_05_pkey
--
ALTER INDEX erp.pk_sensor_reading ATTACH PARTITION erp.sensor_reading_2027_05_pkey;

--
-- sensor_reading_2027_05_recorded_at_idx
--
ALTER INDEX erp.ix_sensor_reading__recorded_at_partial ATTACH PARTITION erp.sensor_reading_2027_05_recorded_at_idx;

--
-- sensor_reading_2027_05_tenant_id_sensor_id_recorded_at_idx
--
ALTER INDEX erp.ix_sensor_reading__tenant_id_sensor_id_recorded_at ATTACH PARTITION erp.sensor_reading_2027_05_tenant_id_sensor_id_recorded_at_idx;

--
-- sensor_reading_2027_06_pkey
--
ALTER INDEX erp.pk_sensor_reading ATTACH PARTITION erp.sensor_reading_2027_06_pkey;

--
-- sensor_reading_2027_06_recorded_at_idx
--
ALTER INDEX erp.ix_sensor_reading__recorded_at_partial ATTACH PARTITION erp.sensor_reading_2027_06_recorded_at_idx;

--
-- sensor_reading_2027_06_tenant_id_sensor_id_recorded_at_idx
--
ALTER INDEX erp.ix_sensor_reading__tenant_id_sensor_id_recorded_at ATTACH PARTITION erp.sensor_reading_2027_06_tenant_id_sensor_id_recorded_at_idx;

--
-- sensor_reading_2027_07_pkey
--
ALTER INDEX erp.pk_sensor_reading ATTACH PARTITION erp.sensor_reading_2027_07_pkey;

--
-- sensor_reading_2027_07_recorded_at_idx
--
ALTER INDEX erp.ix_sensor_reading__recorded_at_partial ATTACH PARTITION erp.sensor_reading_2027_07_recorded_at_idx;

--
-- sensor_reading_2027_07_tenant_id_sensor_id_recorded_at_idx
--
ALTER INDEX erp.ix_sensor_reading__tenant_id_sensor_id_recorded_at ATTACH PARTITION erp.sensor_reading_2027_07_tenant_id_sensor_id_recorded_at_idx;

--
-- sensor_reading_2027_08_pkey
--
ALTER INDEX erp.pk_sensor_reading ATTACH PARTITION erp.sensor_reading_2027_08_pkey;

--
-- sensor_reading_2027_08_recorded_at_idx
--
ALTER INDEX erp.ix_sensor_reading__recorded_at_partial ATTACH PARTITION erp.sensor_reading_2027_08_recorded_at_idx;

--
-- sensor_reading_2027_08_tenant_id_sensor_id_recorded_at_idx
--
ALTER INDEX erp.ix_sensor_reading__tenant_id_sensor_id_recorded_at ATTACH PARTITION erp.sensor_reading_2027_08_tenant_id_sensor_id_recorded_at_idx;

--
-- sensor_reading_2027_09_pkey
--
ALTER INDEX erp.pk_sensor_reading ATTACH PARTITION erp.sensor_reading_2027_09_pkey;

--
-- sensor_reading_2027_09_recorded_at_idx
--
ALTER INDEX erp.ix_sensor_reading__recorded_at_partial ATTACH PARTITION erp.sensor_reading_2027_09_recorded_at_idx;

--
-- sensor_reading_2027_09_tenant_id_sensor_id_recorded_at_idx
--
ALTER INDEX erp.ix_sensor_reading__tenant_id_sensor_id_recorded_at ATTACH PARTITION erp.sensor_reading_2027_09_tenant_id_sensor_id_recorded_at_idx;

--
-- sensor_reading_2027_10_pkey
--
ALTER INDEX erp.pk_sensor_reading ATTACH PARTITION erp.sensor_reading_2027_10_pkey;

--
-- sensor_reading_2027_10_recorded_at_idx
--
ALTER INDEX erp.ix_sensor_reading__recorded_at_partial ATTACH PARTITION erp.sensor_reading_2027_10_recorded_at_idx;

--
-- sensor_reading_2027_10_tenant_id_sensor_id_recorded_at_idx
--
ALTER INDEX erp.ix_sensor_reading__tenant_id_sensor_id_recorded_at ATTACH PARTITION erp.sensor_reading_2027_10_tenant_id_sensor_id_recorded_at_idx;

--
-- sensor_reading_2027_11_pkey
--
ALTER INDEX erp.pk_sensor_reading ATTACH PARTITION erp.sensor_reading_2027_11_pkey;

--
-- sensor_reading_2027_11_recorded_at_idx
--
ALTER INDEX erp.ix_sensor_reading__recorded_at_partial ATTACH PARTITION erp.sensor_reading_2027_11_recorded_at_idx;

--
-- sensor_reading_2027_11_tenant_id_sensor_id_recorded_at_idx
--
ALTER INDEX erp.ix_sensor_reading__tenant_id_sensor_id_recorded_at ATTACH PARTITION erp.sensor_reading_2027_11_tenant_id_sensor_id_recorded_at_idx;

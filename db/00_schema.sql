-- ============================================================================
-- 00. Schema & extension
-- Extensions must live in public so that gen_random_uuid()/btree_gist resolve
-- independently of the caller's search_path.
-- ============================================================================
CREATE SCHEMA IF NOT EXISTS erp;
CREATE EXTENSION IF NOT EXISTS pgcrypto WITH SCHEMA public;
CREATE EXTENSION IF NOT EXISTS btree_gist WITH SCHEMA public;
SET search_path TO erp, public;

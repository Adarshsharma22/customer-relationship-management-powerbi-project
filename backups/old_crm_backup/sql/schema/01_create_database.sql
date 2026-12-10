-- ============================================================================
-- Step 1: Create the PostgreSQL Database for the CRM Project
-- Run this script while connected to the default 'postgres' database.
-- ============================================================================

-- Drop database if recreating from scratch (uncomment only if needed)
-- DROP DATABASE IF EXISTS crm_database;

CREATE DATABASE crm_database
    WITH
    OWNER = postgres
    ENCODING = 'UTF8'
    LC_COLLATE = 'en_US.UTF-8'
    LC_CTYPE = 'en_US.UTF-8'
    TEMPLATE = template0;

COMMENT ON DATABASE crm_database IS 'Customer Relationship Management (CRM) database for Indian retail/e-commerce analytics.';

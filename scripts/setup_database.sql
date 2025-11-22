-- PostgreSQL Database Setup Script
-- HOW TO RUN: Copy and paste these commands one by one in psql terminal

-- Step 1: Drop database if exists and create fresh
DROP DATABASE IF EXISTS appointment_db;
CREATE DATABASE appointment_db;

-- Step 2: Create user (if doesn't exist, ignore error if exists)
CREATE USER appointment_user WITH PASSWORD 'Guru@220189';

-- Step 3: Connect to the new database
\c appointment_db

-- Step 4: Grant all privileges
GRANT ALL PRIVILEGES ON DATABASE appointment_db TO appointment_user;
GRANT ALL ON SCHEMA public TO appointment_user;
GRANT CREATE ON SCHEMA public TO appointment_user;

-- Step 5: Set default privileges for future objects
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO appointment_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO appointment_user;

-- Step 6: Make appointment_user the owner
ALTER DATABASE appointment_db OWNER TO appointment_user;
ALTER SCHEMA public OWNER TO appointment_user;

-- Done! You can now exit psql with \q

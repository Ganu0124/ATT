-- ======================================================================
-- ATT 2.0: ADDITIVE MIGRATION ROLLBACK FOR ROOMS TABLE
-- Amrita Vishwa Vidyapeetham, Mysuru Campus
-- REVERTS PROPOSAL IN ATT_ROOMS_MIGRATION_PROPOSAL.sql SAFELY
-- ======================================================================

BEGIN;

-- 1. Drop Indexes
DROP INDEX IF EXISTS public.idx_rooms_department_id;
DROP INDEX IF EXISTS public.idx_rooms_room_category;
DROP INDEX IF EXISTS public.idx_rooms_is_lab;
DROP INDEX IF EXISTS public.idx_rooms_building_floor;
DROP INDEX IF EXISTS public.idx_rooms_is_available;

-- 2. Drop Constraints
ALTER TABLE public.rooms DROP CONSTRAINT IF EXISTS check_room_category;
ALTER TABLE public.rooms DROP CONSTRAINT IF EXISTS check_room_verification_status;

-- 3. Drop Added Columns
ALTER TABLE public.rooms DROP COLUMN IF EXISTS department_id;
ALTER TABLE public.rooms DROP COLUMN IF EXISTS room_category;
ALTER TABLE public.rooms DROP COLUMN IF EXISTS is_lab;
ALTER TABLE public.rooms DROP COLUMN IF EXISTS is_available;
ALTER TABLE public.rooms DROP COLUMN IF EXISTS facilities;
ALTER TABLE public.rooms DROP COLUMN IF EXISTS equipment_spec;
ALTER TABLE public.rooms DROP COLUMN IF EXISTS floor_name;
ALTER TABLE public.rooms DROP COLUMN IF EXISTS verification_status;

COMMIT;

-- ======================================================================
-- ATT 2.0: ADDITIVE MIGRATION PROPOSAL FOR ROOMS TABLE
-- Amrita Vishwa Vidyapeetham, Mysuru Campus
-- PROPOSAL ONLY — DO NOT EXECUTE WITHOUT USER APPROVAL
-- ======================================================================

BEGIN;

-- 1. Add Department Ownership Reference (Nullable for shared facilities)
ALTER TABLE public.rooms 
ADD COLUMN IF NOT EXISTS department_id UUID REFERENCES public.departments(id) ON DELETE SET NULL;

-- 2. Add 9-Tier Campus Classification Category
ALTER TABLE public.rooms 
ADD COLUMN IF NOT EXISTS room_category TEXT DEFAULT 'General Classroom';

-- 3. Add Fast Boolean Flags for Lab & Operational Availability
ALTER TABLE public.rooms 
ADD COLUMN IF NOT EXISTS is_lab BOOLEAN NOT NULL DEFAULT FALSE;

ALTER TABLE public.rooms 
ADD COLUMN IF NOT EXISTS is_available BOOLEAN NOT NULL DEFAULT TRUE;

-- 4. Add Granular Facilities and Equipment Specifications
ALTER TABLE public.rooms 
ADD COLUMN IF NOT EXISTS facilities TEXT;

ALTER TABLE public.rooms 
ADD COLUMN IF NOT EXISTS equipment_spec JSONB DEFAULT '{}'::jsonb;

-- 5. Add Floor Directory Label & Blueprint Verification Status
ALTER TABLE public.rooms 
ADD COLUMN IF NOT EXISTS floor_name TEXT;

ALTER TABLE public.rooms 
ADD COLUMN IF NOT EXISTS verification_status TEXT NOT NULL DEFAULT 'Requires Manual Verification';

-- 6. Add Constraints for Data Integrity
ALTER TABLE public.rooms 
ADD CONSTRAINT check_room_category 
CHECK (room_category IN (
    'General Classroom', 
    'Computer Laboratory', 
    'Specialized Laboratory', 
    'Faculty Room', 
    'Department Office', 
    'Common Room', 
    'Store Room', 
    'Administrative Office', 
    'Other Facility'
));

ALTER TABLE public.rooms 
ADD CONSTRAINT check_room_verification_status 
CHECK (verification_status IN (
    'Verified', 
    'Requires Manual Verification', 
    'Unreadable', 
    'Possible Duplicate'
));

-- 7. Add Performant Indexes for Timetable Solver & Directory Queries
CREATE INDEX IF NOT EXISTS idx_rooms_department_id ON public.rooms(department_id);
CREATE INDEX IF NOT EXISTS idx_rooms_room_category ON public.rooms(room_category);
CREATE INDEX IF NOT EXISTS idx_rooms_is_lab ON public.rooms(is_lab);
CREATE INDEX IF NOT EXISTS idx_rooms_building_floor ON public.rooms(building, floor);
CREATE INDEX IF NOT EXISTS idx_rooms_is_available ON public.rooms(is_available);

-- 8. Backfill is_lab based on existing room_type or code
UPDATE public.rooms 
SET is_lab = TRUE 
WHERE room_type = 'laboratory' 
   OR name ILIKE '%lab%' 
   OR code ILIKE '%CL-%' 
   OR code ILIKE '%LAB%';

COMMIT;

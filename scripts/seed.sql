-- ============================================================
-- Seed Data for AI College Timetable Management System
-- Run AFTER supabase_migration.sql
-- All IDs are valid UUID v4 format
-- ============================================================

-- ─── TIME SLOTS ──────────────────────────────────────────────

INSERT INTO public.time_slots (slot_number, label, start_time, end_time, is_break) VALUES
(1,  'Period 1', '09:00', '09:50', FALSE),
(2,  'Period 2', '09:50', '10:40', FALSE),
(3,  'Break',    '10:40', '10:55', TRUE),
(4,  'Period 3', '10:55', '11:45', FALSE),
(5,  'Period 4', '11:45', '12:35', FALSE),
(6,  'Lunch',    '12:35', '13:20', TRUE),
(7,  'Period 5', '13:20', '14:10', FALSE),
(8,  'Period 6', '14:10', '15:00', FALSE),
(9,  'Period 7', '15:00', '15:50', FALSE),
(10, 'Period 8', '15:50', '16:40', FALSE)
ON CONFLICT (slot_number) DO NOTHING;

-- ─── DEPARTMENTS ─────────────────────────────────────────────

INSERT INTO public.departments (id, name, code, description) VALUES
('d1000000-0000-4000-8000-000000000001', 'Computer Science & Engineering',  'CSE',  'Department of Computer Science and Engineering'),
('d1000000-0000-4000-8000-000000000002', 'Information Technology',           'IT',   'Department of Information Technology'),
('d1000000-0000-4000-8000-000000000003', 'Master of Computer Applications',  'MCA',  'Department of Master of Computer Applications'),
('d1000000-0000-4000-8000-000000000004', 'Electronics & Communication',      'ECE',  'Department of Electronics and Communication'),
('d1000000-0000-4000-8000-000000000005', 'Mechanical Engineering',           'MECH', 'Department of Mechanical Engineering')
ON CONFLICT (code) DO NOTHING;

-- ─── PROGRAMS ────────────────────────────────────────────────

INSERT INTO public.programs (id, name, code, department_id, duration_years, total_semesters) VALUES
('a1000000-0000-4000-8000-000000000001', 'B.Tech Computer Science',       'BTECH-CSE',  'd1000000-0000-4000-8000-000000000001', 4, 8),
('a1000000-0000-4000-8000-000000000002', 'B.Tech Information Technology', 'BTECH-IT',   'd1000000-0000-4000-8000-000000000002', 4, 8),
('a1000000-0000-4000-8000-000000000003', 'MCA Artificial Intelligence',   'MCA-AI',     'd1000000-0000-4000-8000-000000000003', 2, 4),
('a1000000-0000-4000-8000-000000000004', 'MCA Data Science',              'MCA-DS',     'd1000000-0000-4000-8000-000000000003', 2, 4),
('a1000000-0000-4000-8000-000000000005', 'B.Tech ECE',                    'BTECH-ECE',  'd1000000-0000-4000-8000-000000000004', 4, 8)
ON CONFLICT (code) DO NOTHING;

-- ─── ROOMS ───────────────────────────────────────────────────

INSERT INTO public.rooms (id, name, code, capacity, room_type, building, floor, has_projector, has_ac, has_smart_board) VALUES
-- Classrooms
('b1000000-0000-4000-8000-000000000001', 'Room 101', 'R101', 60, 'classroom', 'Block A', 1, TRUE,  FALSE, FALSE),
('b1000000-0000-4000-8000-000000000002', 'Room 102', 'R102', 60, 'classroom', 'Block A', 1, TRUE,  FALSE, FALSE),
('b1000000-0000-4000-8000-000000000003', 'Room 201', 'R201', 60, 'classroom', 'Block A', 2, TRUE,  FALSE, TRUE),
('b1000000-0000-4000-8000-000000000004', 'Room 202', 'R202', 60, 'classroom', 'Block A', 2, TRUE,  FALSE, FALSE),
('b1000000-0000-4000-8000-000000000005', 'Room 301', 'R301', 75, 'classroom', 'Block B', 3, TRUE,  TRUE,  TRUE),
('b1000000-0000-4000-8000-000000000006', 'Room 302', 'R302', 75, 'classroom', 'Block B', 3, TRUE,  TRUE,  FALSE),
('b1000000-0000-4000-8000-000000000007', 'Room 401', 'R401', 40, 'classroom', 'Block C', 4, TRUE,  TRUE,  TRUE),
-- Laboratories
('b1000000-0000-4000-8000-000000000010', 'AI Lab',           'AI-LAB',  40, 'laboratory', 'Block B', 1, TRUE, TRUE, TRUE),
('b1000000-0000-4000-8000-000000000011', 'Data Science Lab', 'DS-LAB',  40, 'laboratory', 'Block B', 1, TRUE, TRUE, FALSE),
('b1000000-0000-4000-8000-000000000012', 'Computer Lab 1',   'CL-01',   50, 'laboratory', 'Block A', 3, TRUE, TRUE, FALSE),
('b1000000-0000-4000-8000-000000000013', 'Computer Lab 2',   'CL-02',   50, 'laboratory', 'Block A', 3, TRUE, TRUE, FALSE),
('b1000000-0000-4000-8000-000000000014', 'Networks Lab',     'NET-LAB', 40, 'laboratory', 'Block C', 2, TRUE, FALSE, FALSE),
-- Seminar Halls
('b1000000-0000-4000-8000-000000000020', 'Seminar Hall 1', 'SH-01', 120, 'seminar_hall', 'Block D', 1, TRUE, TRUE, TRUE),
('b1000000-0000-4000-8000-000000000021', 'Seminar Hall 2', 'SH-02', 80,  'seminar_hall', 'Block D', 2, TRUE, TRUE, FALSE)
ON CONFLICT (code) DO NOTHING;

-- ─── SUBJECTS ────────────────────────────────────────────────

INSERT INTO public.subjects (id, name, code, credits, hours_per_week, subject_type, department_id, semester) VALUES
-- MCA AI Semester 1
('c1000000-0000-4000-8000-000000000001', 'Machine Learning',            'MCA-ML-101',   4, 4, 'theory',     'd1000000-0000-4000-8000-000000000003', 1),
('c1000000-0000-4000-8000-000000000002', 'Deep Learning',               'MCA-DL-102',   4, 4, 'theory',     'd1000000-0000-4000-8000-000000000003', 1),
('c1000000-0000-4000-8000-000000000003', 'Data Structures & Algorithms', 'MCA-DSA-103', 3, 3, 'theory',     'd1000000-0000-4000-8000-000000000003', 1),
('c1000000-0000-4000-8000-000000000004', 'Python Programming',          'MCA-PY-104',   3, 3, 'theory',     'd1000000-0000-4000-8000-000000000003', 1),
('c1000000-0000-4000-8000-000000000005', 'AI Lab',                      'MCA-AIL-105',  2, 4, 'laboratory', 'd1000000-0000-4000-8000-000000000003', 1),
('c1000000-0000-4000-8000-000000000006', 'Python Lab',                  'MCA-PYL-106',  2, 4, 'laboratory', 'd1000000-0000-4000-8000-000000000003', 1),
-- MCA AI Semester 2
('c1000000-0000-4000-8000-000000000011', 'Natural Language Processing', 'MCA-NLP-201',  4, 4, 'theory',     'd1000000-0000-4000-8000-000000000003', 2),
('c1000000-0000-4000-8000-000000000012', 'Computer Vision',             'MCA-CV-202',   4, 4, 'theory',     'd1000000-0000-4000-8000-000000000003', 2),
('c1000000-0000-4000-8000-000000000013', 'Cloud Computing',             'MCA-CC-203',   3, 3, 'theory',     'd1000000-0000-4000-8000-000000000003', 2),
('c1000000-0000-4000-8000-000000000014', 'Data Science Lab',            'MCA-DSL-204',  2, 4, 'laboratory', 'd1000000-0000-4000-8000-000000000003', 2),
-- MCA DS Semester 1
('c1000000-0000-4000-8000-000000000021', 'Statistical Methods',         'MCA-STAT-101', 4, 4, 'theory',     'd1000000-0000-4000-8000-000000000003', 1),
('c1000000-0000-4000-8000-000000000022', 'Database Management',         'MCA-DBMS-102', 3, 3, 'theory',     'd1000000-0000-4000-8000-000000000003', 1),
('c1000000-0000-4000-8000-000000000023', 'Big Data Analytics',          'MCA-BDA-103',  4, 4, 'theory',     'd1000000-0000-4000-8000-000000000003', 1),
('c1000000-0000-4000-8000-000000000024', 'Data Science Lab',            'MCA-DSAL-104', 2, 4, 'laboratory', 'd1000000-0000-4000-8000-000000000003', 1),
-- CSE Subjects
('c1000000-0000-4000-8000-000000000031', 'Operating Systems',           'CSE-OS-301',   4, 4, 'theory',     'd1000000-0000-4000-8000-000000000001', 3),
('c1000000-0000-4000-8000-000000000032', 'Computer Networks',           'CSE-CN-302',   4, 4, 'theory',     'd1000000-0000-4000-8000-000000000001', 3),
('c1000000-0000-4000-8000-000000000033', 'Software Engineering',        'CSE-SE-303',   3, 3, 'theory',     'd1000000-0000-4000-8000-000000000001', 3),
('c1000000-0000-4000-8000-000000000034', 'Networks Lab',                'CSE-NL-304',   2, 4, 'laboratory', 'd1000000-0000-4000-8000-000000000001', 3)
ON CONFLICT (code) DO NOTHING;

-- ─── SECTIONS ────────────────────────────────────────────────

INSERT INTO public.sections (id, name, program_id, semester, academic_year, strength) VALUES
('e1000000-0000-4000-8000-000000000001', 'MCA-AI-A', 'a1000000-0000-4000-8000-000000000003', 1, '2026-27', 55),
('e1000000-0000-4000-8000-000000000002', 'MCA-AI-B', 'a1000000-0000-4000-8000-000000000003', 1, '2026-27', 50),
('e1000000-0000-4000-8000-000000000003', 'MCA-DS-A', 'a1000000-0000-4000-8000-000000000004', 1, '2026-27', 45),
('e1000000-0000-4000-8000-000000000004', 'CSE-A',    'a1000000-0000-4000-8000-000000000001', 3, '2026-27', 70),
('e1000000-0000-4000-8000-000000000005', 'CSE-B',    'a1000000-0000-4000-8000-000000000001', 3, '2026-27', 68)
ON CONFLICT DO NOTHING;

-- ─── ADMIN NOTE ──────────────────────────────────────────────
-- Faculty profiles are created automatically when users register via Supabase Auth.
-- To promote a user to admin:
--   UPDATE public.profiles SET role = 'admin' WHERE email = 'admin@yourdomain.com';

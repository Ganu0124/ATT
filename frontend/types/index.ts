// ─── All TypeScript Types ─────────────────────────────────────

export type UserRole = 'super_admin' | 'admin' | 'hod' | 'faculty' | 'student';
export type RoomType = 'classroom' | 'laboratory' | 'seminar_hall' | 'auditorium';
export type SubjectType = 'theory' | 'laboratory' | 'elective' | 'tutorial';
export type DayOfWeek = 'monday' | 'tuesday' | 'wednesday' | 'thursday' | 'friday' | 'saturday';
export type TimetableStatus = 'draft' | 'submitted' | 'under_review' | 'approved' | 'rejected' | 'published' | 'archived';
export type LeaveStatus = 'pending' | 'approved' | 'rejected';
export type ConflictType = 'faculty' | 'room' | 'section' | 'lab_continuity';
export type NotificationType = 'info' | 'warning' | 'error' | 'success';

export interface Profile {
  id: string;
  email: string;
  full_name?: string;
  name?: string;
  avatar_url?: string;
  role: UserRole;
  phone?: string;
  employee_id?: string;
  department_id?: string;
  designation?: string;
  qualification?: string;
  specialization?: string;
  max_hours_per_week?: number;
  is_active: boolean;
  created_at: string;
}

export type Faculty = Profile;

export interface Department {
  id: string;
  name: string;
  code: string;
  description?: string;
  hod_id?: string;
  is_active: boolean;
  created_at: string;
}

export interface Program {
  id: string;
  name: string;
  code: string;
  department_id: string;
  duration_years: number;
  total_semesters: number;
  is_active: boolean;
}

export interface Section {
  id: string;
  name: string;
  program_id: string;
  semester: number;
  academic_year: string;
  strength: number;
  class_teacher_id?: string;
  is_active: boolean;
}

export interface Room {
  id: string;
  name: string;
  code: string;
  capacity: number;
  room_type: RoomType;
  building?: string;
  floor?: number;
  has_projector: boolean;
  has_ac: boolean;
  has_smart_board: boolean;
  is_active: boolean;
  tier?: 'VERIFIED' | 'BENCHMARK' | 'SYNTHETIC' | 'UNVERIFIED';
  verification_status?: string;
  is_shared?: boolean;
  facilities?: string[];
}

export interface TimeSlot {
  id: string;
  slot_number: number;
  label: string;
  start_time: string;
  end_time: string;
  is_break: boolean;
  is_active: boolean;
}

export interface Subject {
  id: string;
  name: string;
  code: string;
  credits: number;
  hours_per_week: number;
  subject_type: SubjectType;
  department_id: string;
  semester?: number;
  description?: string;
  is_active: boolean;
}

export interface FacultyDetail {
  id: string;
  profile_id: string;
  designation?: string;
  qualification?: string;
  specialization?: string;
  max_hours_per_week: number;
  max_consecutive_classes: number;
}

export interface SubjectAssignment {
  id: string;
  subject_id: string;
  subject_name?: string;
  subject_code?: string;
  subject_type?: string;
  subject_department_id?: string;
  faculty_id: string;
  faculty_name?: string;
  faculty_email?: string;
  faculty_department_id?: string;
  section_id: string;
  section_name?: string;
  academic_year: string;
  semester: number;
  is_active: boolean;
  is_cross_department?: boolean;
}

export interface TimetableEntry {
  id: string;
  version_id: string;
  section_id: string;
  section_name?: string;
  subject_id?: string;
  subject_name?: string;
  subject_code?: string;
  faculty_id?: string;
  faculty_name?: string;
  room_id: string;
  room_name?: string;
  room_code?: string;
  day: DayOfWeek;
  time_slot_id: string;
  slot_label?: string;
  time_slot_label?: string;
  start_time?: string;
  end_time?: string;
  is_lab_session: boolean;
  lab_session_group?: number;
  slot_number?: number;
  semester?: number;
  is_locked?: boolean;
  lab_duration?: number;
  lab_slot_offset?: number;
}

export interface TimetableVersion {
  id: string;
  label: string;
  academic_year: string;
  semester: number;
  status: TimetableStatus;
  fitness_score?: number;
  generated_at?: string;
  published_at?: string;
  created_at: string;
  submitted_at?: string;
  approved_at?: string;
  approved_by?: string;
  rejection_reason?: string;
  pipeline?: string;
  metrics?: Record<string, unknown>;
}

export interface Conflict {
  id: string;
  version_id: string;
  conflict_type: ConflictType | string;
  description?: string;
  is_resolved: boolean;
  created_at: string;
  severity?: 'critical' | 'warning' | 'info';
  day?: string;
  time_slot_id?: string;
  entity_type?: string;
  entity_id?: string;
  recommended_action?: string;
}

export interface FacultyLeave {
  id: string;
  faculty_id: string;
  start_date: string;
  end_date: string;
  reason: string;
  status: LeaveStatus;
  approved_by?: string;
  approved_at?: string;
}

export interface Notification {
  id: string;
  user_id: string;
  title: string;
  message: string;
  type: NotificationType;
  is_read: boolean;
  action_url?: string;
  created_at: string;
}

export interface DashboardStats {
  faculty_count: number;
  student_count: number;
  section_count: number;
  timetable_status: TimetableStatus | 'none';
  timetable_version?: string;
  conflict_count: number;
  room_utilization_percent: number;
  total_rooms: number;
  utilized_rooms: number;
  assigned_subjects?: number;
  department_count?: number;
  program_count?: number;
  pending_approvals?: number;
}

export interface FacultyWorkload {
  faculty_id: string;
  faculty_name: string;
  weekly_hours: number;
  department_name?: string;
  max_weekly_hours?: number;
}

export interface RoomUtilization {
  room_id: string;
  room_name: string;
  capacity: number;
  room_type: RoomType;
  sessions_per_week: number;
  utilization_percent: number;
  building?: string;
  floor?: number | null;
}

export interface SearchResult {
  entity_type: 'faculty' | 'section' | 'room' | 'lab' | 'subject' | 'department';
  query: string;
  results: SearchEntityResult[];
  total: number;
  message?: string;
}

export interface SearchEntityResult {
  entity_id: string;
  entity_name: string;
  entity_type: string;
  entity_code?: string;
  room_type?: string;
  capacity?: number;
  timetable?: Record<DayOfWeek, TimetableEntry[]>;
  classes?: SubjectScheduleEntry[];
}

export interface SubjectScheduleEntry {
  faculty: string;
  section: string;
  room: string;
  day: DayOfWeek;
  time: string;
  start_time: string;
}

export type TimetableGrid = Record<DayOfWeek, Record<string, TimetableEntry | null>>;

export interface GenerateRequest {
  academic_year: string;
  semester: number;
  section_ids?: string[];
  population_size: number;
  generations: number;
  label: string;
}

export interface AttendanceStats {
  total_classes: number;
  present: number;
  absent: number;
  percentage: number;
}

export interface AuditLog {
  id: string;
  user_id?: string;
  action: string;
  entity_type: string;
  entity_id?: string;
  old_values?: Record<string, unknown>;
  new_values?: Record<string, unknown>;
  ip_address?: string;
  user_agent?: string;
  created_at: string;
}


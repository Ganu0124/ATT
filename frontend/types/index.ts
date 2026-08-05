// ─── All TypeScript Types ─────────────────────────────────────

export type UserRole = 'super_admin' | 'admin' | 'hod' | 'faculty' | 'student';
export type RoomType = 'classroom' | 'laboratory' | 'seminar_hall' | 'auditorium';
export type SubjectType = 'theory' | 'laboratory' | 'elective' | 'tutorial';
export type DayOfWeek = 'monday' | 'tuesday' | 'wednesday' | 'thursday' | 'friday' | 'saturday';
export type TimetableStatus = 'draft' | 'published' | 'archived';
export type LeaveStatus = 'pending' | 'approved' | 'rejected';
export type ConflictType = 'faculty' | 'room' | 'section' | 'lab_continuity';
export type NotificationType = 'info' | 'warning' | 'error' | 'success';

export interface Profile {
  id: string;
  email: string;
  full_name: string;
  avatar_url?: string;
  role: UserRole;
  phone?: string;
  employee_id?: string;
  department_id?: string;
  is_active: boolean;
  created_at: string;
}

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
  faculty_id: string;
  faculty_name?: string;
  section_id: string;
  section_name?: string;
  academic_year: string;
  semester: number;
  is_active: boolean;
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
  start_time?: string;
  end_time?: string;
  is_lab_session: boolean;
  lab_session_group?: number;
  slot_number?: number;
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
}

export interface Conflict {
  id: string;
  version_id: string;
  conflict_type: ConflictType;
  description?: string;
  is_resolved: boolean;
  created_at: string;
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
}

export interface FacultyWorkload {
  faculty_id: string;
  faculty_name: string;
  weekly_hours: number;
}

export interface RoomUtilization {
  room_id: string;
  room_name: string;
  capacity: number;
  room_type: RoomType;
  sessions_per_week: number;
  utilization_percent: number;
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

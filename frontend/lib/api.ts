/**
 * API client for the FastAPI backend
 */
const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1';

async function getAuthToken(): Promise<string | null> {
  if (typeof window === 'undefined') return null;
  // Get token from Supabase session
  const { createBrowserClient } = await import('@supabase/ssr');
  const supabase = createBrowserClient(
    process.env.NEXT_PUBLIC_SUPABASE_URL!,
    process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!
  );
  const { data } = await supabase.auth.getSession();
  return data.session?.access_token ?? null;
}

async function apiFetch<T = unknown>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const token = await getAuthToken();
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    ...(options.headers as Record<string, string>),
  };
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }

  const response = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: response.statusText }));
    throw new Error(error.detail || `API error: ${response.status}`);
  }

  const contentType = response.headers.get('content-type');
  if (contentType?.includes('application/json')) {
    return response.json() as Promise<T>;
  }
  return response as unknown as T;
}

// ─── API Methods ─────────────────────────────────────────────

export const api = {
  // Auth
  getMe: () => apiFetch('/auth/me'),
  updateProfile: (data: object) => apiFetch('/auth/me', { method: 'PATCH', body: JSON.stringify(data) }),

  // Departments
  getDepartments: () => apiFetch('/departments'),
  createDepartment: (data: object) => apiFetch('/departments', { method: 'POST', body: JSON.stringify(data) }),
  updateDepartment: (id: string, data: object) => apiFetch(`/departments/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteDepartment: (id: string) => apiFetch(`/departments/${id}`, { method: 'DELETE' }),

  // Programs
  getPrograms: (departmentId?: string) => apiFetch(`/programs${departmentId ? `?department_id=${departmentId}` : ''}`),
  createProgram: (data: object) => apiFetch('/programs', { method: 'POST', body: JSON.stringify(data) }),

  // Sections
  getSections: (params?: { program_id?: string; semester?: number; academic_year?: string }) =>
    apiFetch(`/sections?${new URLSearchParams(Object.entries(params || {}).filter(([, v]) => v !== undefined).map(([k, v]) => [k, String(v)])).toString()}`),
  createSection: (data: object) => apiFetch('/sections', { method: 'POST', body: JSON.stringify(data) }),

  // Rooms
  getRooms: (roomType?: string) => apiFetch(`/rooms${roomType ? `?room_type=${roomType}` : ''}`),
  createRoom: (data: object) => apiFetch('/rooms', { method: 'POST', body: JSON.stringify(data) }),
  updateRoom: (id: string, data: object) => apiFetch(`/rooms/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteRoom: (id: string) => apiFetch(`/rooms/${id}`, { method: 'DELETE' }),

  // Subjects
  getSubjects: (params?: { department_id?: string; semester?: number }) =>
    apiFetch(`/subjects?${new URLSearchParams(Object.entries(params || {}).filter(([, v]) => v !== undefined).map(([k, v]) => [k, String(v)])).toString()}`),
  createSubject: (data: object) => apiFetch('/subjects', { method: 'POST', body: JSON.stringify(data) }),

  // Faculty
  getFaculty: (departmentId?: string) => apiFetch(`/faculty${departmentId ? `?department_id=${departmentId}` : ''}`),
  getFacultyById: (id: string) => apiFetch(`/faculty/${id}`),
  getFacultyAvailability: (id: string) => apiFetch(`/faculty/availability/${id}`),
  setAvailability: (data: object) => apiFetch('/faculty/availability', { method: 'POST', body: JSON.stringify(data) }),
  createLeave: (data: object) => apiFetch('/faculty/leaves', { method: 'POST', body: JSON.stringify(data) }),
  getMyLeaves: () => apiFetch('/faculty/leaves/my'),
  updateLeaveStatus: (id: string, data: object) => apiFetch(`/faculty/leaves/${id}`, { method: 'PATCH', body: JSON.stringify(data) }),
  getAssignments: (params?: { academic_year?: string; semester?: number }) =>
    apiFetch(`/faculty/assignments/list?${new URLSearchParams(Object.entries(params || {}).filter(([, v]) => v !== undefined).map(([k, v]) => [k, String(v)])).toString()}`),
  createAssignment: (data: object) => apiFetch('/faculty/assignments', { method: 'POST', body: JSON.stringify(data) }),

  // Timetable
  generateTimetable: (data: object) => apiFetch('/timetable/generate', { method: 'POST', body: JSON.stringify(data) }),
  getTimetableVersions: (params?: { academic_year?: string; semester?: number }) =>
    apiFetch(`/timetable/versions?${new URLSearchParams(Object.entries(params || {}).filter(([, v]) => v !== undefined).map(([k, v]) => [k, String(v)])).toString()}`),
  getTimetableEntries: (versionId: string, params?: { section_id?: string; faculty_id?: string; room_id?: string; day?: string }) =>
    apiFetch(`/timetable/versions/${versionId}/entries?${new URLSearchParams(Object.entries(params || {}).filter(([, v]) => v).map(([k, v]) => [k, String(v)])).toString()}`),
  moveEntry: (entryId: string, data: object) => apiFetch(`/timetable/entries/${entryId}/move`, { method: 'PATCH', body: JSON.stringify(data) }),
  publishVersion: (versionId: string) => apiFetch(`/timetable/versions/${versionId}/publish`, { method: 'POST' }),
  getConflicts: (versionId: string) => apiFetch(`/timetable/versions/${versionId}/conflicts`),
  getFacultyWeeklyTimetable: (facultyId: string, params?: { academic_year?: string; semester?: number }) =>
    apiFetch(`/timetable/faculty/${facultyId}/weekly?${new URLSearchParams(Object.entries(params || {}).filter(([, v]) => v !== undefined).map(([k, v]) => [k, String(v)])).toString()}`),

  // Search
  search: (query: string, params?: { academic_year?: string; semester?: number }) =>
    apiFetch(`/search?q=${encodeURIComponent(query)}&${new URLSearchParams(Object.entries(params || {}).filter(([, v]) => v !== undefined).map(([k, v]) => [k, String(v)])).toString()}`),

  // Analytics
  getDashboardStats: (academicYear?: string) => apiFetch(`/analytics/dashboard${academicYear ? `?academic_year=${academicYear}` : ''}`),
  getFacultyWorkload: (params?: { academic_year?: string; semester?: number }) =>
    apiFetch(`/analytics/faculty-workload?${new URLSearchParams(Object.entries(params || {}).filter(([, v]) => v !== undefined).map(([k, v]) => [k, String(v)])).toString()}`),
  getRoomUtilization: (params?: { academic_year?: string; semester?: number }) =>
    apiFetch(`/analytics/room-utilization?${new URLSearchParams(Object.entries(params || {}).filter(([, v]) => v !== undefined).map(([k, v]) => [k, String(v)])).toString()}`),

  // Notifications
  getNotifications: () => apiFetch('/notifications'),
  markNotificationRead: (id: string) => apiFetch(`/notifications/${id}/read`, { method: 'PATCH' }),
  markAllNotificationsRead: () => apiFetch('/notifications/read-all', { method: 'PATCH' }),

  // Attendance
  markAttendance: (data: object) => apiFetch('/attendance/mark', { method: 'POST', body: JSON.stringify(data) }),
  getStudentAttendance: (studentId: string) => apiFetch(`/attendance/student/${studentId}`),

  // Audit
  getAuditLogs: (params?: { entity_type?: string; limit?: number }) =>
    apiFetch(`/audit?${new URLSearchParams(Object.entries(params || {}).filter(([, v]) => v !== undefined).map(([k, v]) => [k, String(v)])).toString()}`),

  // Export (return raw response)
  exportCSV: (params?: { version_id?: string; section_id?: string; academic_year?: string; semester?: number }) =>
    fetch(`${API_BASE}/export/timetable/csv?${new URLSearchParams(Object.entries(params || {}).filter(([, v]) => v).map(([k, v]) => [k, String(v)])).toString()}`, {
      headers: { Authorization: '' },
    }),
  exportExcel: (params?: { version_id?: string; section_id?: string; academic_year?: string; semester?: number }) =>
    fetch(`${API_BASE}/export/timetable/excel?${new URLSearchParams(Object.entries(params || {}).filter(([, v]) => v).map(([k, v]) => [k, String(v)])).toString()}`),
};

export default api;

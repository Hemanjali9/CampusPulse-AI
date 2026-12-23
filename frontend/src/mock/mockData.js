export const mockComplaints = [
  {
    id: 'CMP-84A21', title: 'Projector flickering in classroom',
    description: 'The ceiling projector repeatedly flickers during lectures.',
    category: 'CLASSROOM', priority: 'MEDIUM', status: 'IN_PROGRESS',
    campus_building: 'Academic Block A', floor: '3', room_number: '301',
    assigned_department: 'Facilities', assigned_staff: 'Sara Staff',
    created_at: '2026-12-16T09:20:00Z', updated_at: '2026-12-18T08:10:00Z',
  },
  {
    id: 'CMP-21B76', title: 'Wi-Fi unavailable near library',
    description: 'Students cannot connect to campus Wi-Fi near the east library entrance.',
    category: 'WIFI_NETWORK', priority: 'HIGH', status: 'ASSIGNED',
    campus_building: 'Central Library', floor: '1', room_number: 'East Wing',
    assigned_department: 'IT Services', assigned_staff: 'Neel IT',
    created_at: '2026-12-17T14:35:00Z', updated_at: '2026-12-18T07:30:00Z',
  },
  {
    id: 'CMP-77C04', title: 'Water leakage near washroom',
    description: 'Continuous water leakage is creating a slipping hazard.',
    category: 'WATER_SUPPLY', priority: 'HIGH', status: 'RESOLVED',
    campus_building: 'Hostel Block C', floor: '2', room_number: '204',
    assigned_department: 'Civil Maintenance', assigned_staff: 'Mira Civil',
    created_at: '2026-12-14T10:10:00Z', updated_at: '2026-12-17T16:45:00Z',
  },
  {
    id: 'CMP-31D98', title: 'Electrical burning smell',
    description: 'A burning smell was reported near the electrical panel.',
    category: 'ELECTRICITY', priority: 'CRITICAL', status: 'UNDER_REVIEW',
    campus_building: 'Engineering Block', floor: '1', room_number: 'Lab 104',
    assigned_department: 'Electrical Maintenance', assigned_staff: null,
    created_at: '2026-12-18T09:05:00Z', updated_at: '2026-12-18T09:05:00Z',
  },
]

export const mockDepartments = [
  { id: 'DEP-1', name: 'IT Services', active: true, staff: 8, complaints: 12 },
  { id: 'DEP-2', name: 'Facilities', active: true, staff: 14, complaints: 18 },
  { id: 'DEP-3', name: 'Civil Maintenance', active: true, staff: 7, complaints: 9 },
  { id: 'DEP-4', name: 'Campus Security', active: true, staff: 11, complaints: 5 },
]

export const mockUsers = [
  { id: 'USR-1', full_name: 'Jenna Student', email: 'jenna@student.edu', role: 'STUDENT', status: 'ACTIVE' },
  { id: 'USR-2', full_name: 'Sara Staff', email: 'sara.staff@college.edu', role: 'STAFF', status: 'ACTIVE' },
  { id: 'USR-3', full_name: 'Aarav Admin', email: 'aarav.admin@college.edu', role: 'ADMIN', status: 'ACTIVE' },
]

export const mockNotifications = [
  { id: 'NOT-1', title: 'Complaint assigned', message: 'CMP-84A21 was assigned to Facilities.', read: false, created_at: '2026-12-18T08:10:00Z' },
  { id: 'NOT-2', title: 'Status updated', message: 'CMP-77C04 was resolved.', read: true, created_at: '2026-12-17T16:45:00Z' },
]

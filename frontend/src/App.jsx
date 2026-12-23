import { lazy, Suspense } from 'react'
import { BrowserRouter, Route, Routes } from 'react-router-dom'
import { Toaster } from 'react-hot-toast'
import PublicLayout from './layouts/PublicLayout'
import DashboardLayout from './layouts/DashboardLayout'
import { ProtectedRoute } from './components/ProtectedRoute'
import { AuthProvider } from './contexts/AuthContext'
import { ThemeProvider } from './contexts/ThemeContext'

const Landing = lazy(() => import('./pages/public/Landing'))
const Login = lazy(() => import('./pages/public/Login'))
const Register = lazy(() => import('./pages/public/Register'))
const ForgotPassword = lazy(() => import('./pages/public/ForgotPassword'))
const StudentDashboard = lazy(() => import('./pages/student/StudentDashboard'))
const SubmitComplaint = lazy(() => import('./pages/student/SubmitComplaint'))
const MyComplaints = lazy(() => import('./pages/student/MyComplaints'))
const StudentComplaintDetail = lazy(() => import('./pages/student/ComplaintDetail'))
const StudentNotifications = lazy(() => import('./pages/student/StudentNotifications'))
const StudentProfile = lazy(() => import('./pages/student/StudentProfile'))
const StaffDashboard = lazy(() => import('./pages/staff/StaffDashboard'))
const AssignedComplaints = lazy(() => import('./pages/staff/AssignedComplaints'))
const StaffComplaintDetail = lazy(() => import('./pages/staff/StaffComplaintDetail'))
const StaffHistory = lazy(() => import('./pages/staff/StaffHistory'))
const StaffProfile = lazy(() => import('./pages/staff/StaffProfile'))
const AdminDashboard = lazy(() => import('./pages/admin/AdminDashboard'))
const AdminComplaints = lazy(() => import('./pages/admin/AdminComplaints'))
const AdminComplaintDetail = lazy(() => import('./pages/admin/AdminComplaintDetail'))
const UserManagement = lazy(() => import('./pages/admin/UserManagement'))
const StaffManagement = lazy(() => import('./pages/admin/StaffManagement'))
const DepartmentManagement = lazy(() => import('./pages/admin/DepartmentManagement'))
const Analytics = lazy(() => import('./pages/admin/Analytics'))
const Heatmap = lazy(() => import('./pages/admin/Heatmap'))
const Escalations = lazy(() => import('./pages/admin/Escalations'))
const AdminSettings = lazy(() => import('./pages/admin/AdminSettings'))
const NotFound = lazy(() => import('./pages/errors/NotFound'))

export default function App() {
  return (
    <ThemeProvider>
      <AuthProvider>
        <BrowserRouter>
          <Suspense fallback={<div className="route-loading">Loading CampusPulse...</div>}>
          <Routes>
            <Route element={<PublicLayout />}>
              <Route index element={<Landing />} />
              <Route path="/login" element={<Login />} />
              <Route path="/register" element={<Register />} />
              <Route path="/forgot-password" element={<ForgotPassword />} />
            </Route>
            <Route element={<ProtectedRoute allowedRoles={['STUDENT']} />}>
              <Route element={<DashboardLayout />}>
                <Route path="/student/dashboard" element={<StudentDashboard />} />
                <Route path="/student/submit-complaint" element={<SubmitComplaint />} />
                <Route path="/student/my-complaints" element={<MyComplaints />} />
                <Route path="/student/complaints/:id" element={<StudentComplaintDetail />} />
                <Route path="/student/notifications" element={<StudentNotifications />} />
                <Route path="/student/profile" element={<StudentProfile />} />
              </Route>
            </Route>
            <Route element={<ProtectedRoute allowedRoles={['STAFF']} />}>
              <Route element={<DashboardLayout />}>
                <Route path="/staff/dashboard" element={<StaffDashboard />} />
                <Route path="/staff/assigned-complaints" element={<AssignedComplaints />} />
                <Route path="/staff/complaints/:id" element={<StaffComplaintDetail />} />
                <Route path="/staff/history" element={<StaffHistory />} />
                <Route path="/staff/profile" element={<StaffProfile />} />
                <Route path="/staff/notifications" element={<StudentNotifications />} />
              </Route>
            </Route>
            <Route element={<ProtectedRoute allowedRoles={['ADMIN']} />}>
              <Route element={<DashboardLayout />}>
                <Route path="/admin/dashboard" element={<AdminDashboard />} />
                <Route path="/admin/complaints" element={<AdminComplaints />} />
                <Route path="/admin/complaints/:id" element={<AdminComplaintDetail />} />
                <Route path="/admin/users" element={<UserManagement />} />
                <Route path="/admin/staff" element={<StaffManagement />} />
                <Route path="/admin/departments" element={<DepartmentManagement />} />
                <Route path="/admin/analytics" element={<Analytics />} />
                <Route path="/admin/heatmap" element={<Heatmap />} />
                <Route path="/admin/escalations" element={<Escalations />} />
                <Route path="/admin/settings" element={<AdminSettings />} />
                <Route path="/admin/notifications" element={<StudentNotifications />} />
              </Route>
            </Route>
            <Route path="*" element={<NotFound />} />
          </Routes>
          </Suspense>
          <Toaster position="top-right" toastOptions={{ duration: 3500 }} />
        </BrowserRouter>
      </AuthProvider>
    </ThemeProvider>
  )
}

import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './hooks/useAuth';
import { DashboardLayout } from './layouts/DashboardLayout';

// Public Pages
import { LoginPage } from './pages/public/LoginPage';
import { AboutPage } from './pages/public/AboutPage';
import { HelpPage } from './pages/public/HelpPage';

// Farmer Pages
import { FarmerDashboard } from './pages/farmer/FarmerDashboard';
import { FarmerProfile } from './pages/farmer/FarmerProfile';
import { FarmerMembership } from './pages/farmer/FarmerMembership';
import { FarmerApplications } from './pages/farmer/FarmerApplications';
import { FarmerComplaints } from './pages/farmer/FarmerComplaints';
import { FarmerNotices } from './pages/farmer/FarmerNotices';
import { FarmerChatbot } from './pages/farmer/FarmerChatbot';
import { FarmerCropLoans } from './pages/farmer/FarmerCropLoans';
import { FarmerDemoBank } from './pages/farmer/FarmerDemoBank';

// Staff Pages
import { StaffDashboard } from './pages/staff/StaffDashboard';
import { StaffMembers } from './pages/staff/StaffMembers';
import { StaffApplications } from './pages/staff/StaffApplications';
import { StaffDocuments } from './pages/staff/StaffDocuments';
import { StaffCompliance } from './pages/staff/StaffCompliance';
import { StaffMeetings } from './pages/staff/StaffMeetings';
import { StaffAudit } from './pages/staff/StaffAudit';
import { StaffComplaints } from './pages/staff/StaffComplaints';
import { StaffChatbot } from './pages/staff/StaffChatbot';
import { StaffCropLoans } from './pages/staff/StaffCropLoans';

// Admin Pages
import { AdminDashboard } from './pages/admin/AdminDashboard';
import { AdminUsers } from './pages/admin/AdminUsers';
import { AdminSocieties } from './pages/admin/AdminSocieties';
import { StaffDocuments as AdminDocuments } from './pages/staff/StaffDocuments';
import { StaffCompliance as AdminCompliance } from './pages/staff/StaffCompliance';
import { StaffAudit as AdminAudit } from './pages/staff/StaffAudit'; // Shared audit
import { AdminKnowledgeBase } from './pages/admin/AdminKnowledgeBase';
import { AdminReports } from './pages/admin/AdminReports';
import { AdminActivity } from './pages/admin/AdminActivity';
import { AdminSettings } from './pages/admin/AdminSettings';
import { AdminCropLoans } from './pages/admin/AdminCropLoans';

const ProtectedRoute: React.FC<{ children: React.ReactNode; allowedRoles?: string[] }> = ({
  children,
  allowedRoles,
}) => {
  const { user, loading } = useAuth();
  if (loading) {
    return <div className="min-h-screen flex items-center justify-center text-sm font-semibold">Loading portal...</div>;
  }
  if (!user) {
    return <Navigate to="/login" replace />;
  }
  if (allowedRoles && !allowedRoles.includes(user.role)) {
    const target =
      user.role === 'admin' || user.role === 'compliance_officer'
        ? '/admin/dashboard'
        : user.role === 'staff'
          ? '/staff/dashboard'
          : '/farmer/dashboard';
    return <Navigate to={target} replace />;
  }
  return <DashboardLayout>{children}</DashboardLayout>;
};

export const AppRoutes: React.FC = () => {
  const { user } = useAuth();

  return (
    <Routes>
      {/* Public Routes */}
      <Route path="/login" element={<LoginPage />} />
      <Route path="/about" element={<AboutPage />} />
      <Route path="/help" element={<HelpPage />} />

      {/* Root Route Redirect */}
      <Route
        path="/"
        element={
          user ? (
            <Navigate
              to={
                user.role === 'admin' || user.role === 'compliance_officer'
                  ? '/admin/dashboard'
                  : user.role === 'staff'
                    ? '/staff/dashboard'
                    : '/farmer/dashboard'
              }
              replace
            />
          ) : (
            <Navigate to="/login" replace />
          )
        }
      />

      {/* Farmer Routes */}
      <Route path="/farmer/dashboard" element={<ProtectedRoute allowedRoles={['farmer', 'staff', 'admin']}><FarmerDashboard /></ProtectedRoute>} />
      <Route path="/farmer/profile" element={<ProtectedRoute allowedRoles={['farmer', 'staff', 'admin']}><FarmerProfile /></ProtectedRoute>} />
      <Route path="/farmer/membership" element={<ProtectedRoute allowedRoles={['farmer', 'staff', 'admin']}><FarmerMembership /></ProtectedRoute>} />
      <Route path="/farmer/applications" element={<ProtectedRoute allowedRoles={['farmer', 'staff', 'admin']}><FarmerApplications /></ProtectedRoute>} />
      <Route path="/farmer/crop-loans" element={<ProtectedRoute allowedRoles={['farmer', 'staff', 'admin']}><FarmerCropLoans /></ProtectedRoute>} />
      <Route path="/farmer/demo-bank" element={<ProtectedRoute allowedRoles={['farmer', 'staff', 'admin']}><FarmerDemoBank /></ProtectedRoute>} />
      <Route path="/farmer/complaints" element={<ProtectedRoute allowedRoles={['farmer', 'staff', 'admin']}><FarmerComplaints /></ProtectedRoute>} />
      <Route path="/farmer/notices" element={<ProtectedRoute allowedRoles={['farmer', 'staff', 'admin']}><FarmerNotices /></ProtectedRoute>} />
      <Route path="/farmer/chatbot" element={<ProtectedRoute allowedRoles={['farmer', 'staff', 'admin']}><FarmerChatbot /></ProtectedRoute>} />

      {/* Staff Routes */}
      <Route path="/staff/dashboard" element={<ProtectedRoute allowedRoles={['staff', 'admin', 'compliance_officer']}><StaffDashboard /></ProtectedRoute>} />
      <Route path="/staff/members" element={<ProtectedRoute allowedRoles={['staff', 'admin', 'compliance_officer']}><StaffMembers /></ProtectedRoute>} />
      <Route path="/staff/applications" element={<ProtectedRoute allowedRoles={['staff', 'admin', 'compliance_officer']}><StaffApplications /></ProtectedRoute>} />
      <Route path="/staff/crop-loans" element={<ProtectedRoute allowedRoles={['staff', 'admin', 'compliance_officer']}><StaffCropLoans /></ProtectedRoute>} />
      <Route path="/staff/documents" element={<ProtectedRoute allowedRoles={['staff', 'admin', 'compliance_officer']}><StaffDocuments /></ProtectedRoute>} />
      <Route path="/staff/compliance" element={<ProtectedRoute allowedRoles={['staff', 'admin', 'compliance_officer']}><StaffCompliance /></ProtectedRoute>} />
      <Route path="/staff/meetings" element={<ProtectedRoute allowedRoles={['staff', 'admin', 'compliance_officer']}><StaffMeetings /></ProtectedRoute>} />
      <Route path="/staff/audit" element={<ProtectedRoute allowedRoles={['staff', 'admin', 'compliance_officer']}><StaffAudit /></ProtectedRoute>} />
      <Route path="/staff/complaints" element={<ProtectedRoute allowedRoles={['staff', 'admin', 'compliance_officer']}><StaffComplaints /></ProtectedRoute>} />
      <Route path="/staff/chatbot" element={<ProtectedRoute allowedRoles={['staff', 'admin', 'compliance_officer']}><StaffChatbot /></ProtectedRoute>} />

      {/* Admin & Compliance Officer Routes */}
      <Route path="/admin/dashboard" element={<ProtectedRoute allowedRoles={['admin', 'compliance_officer']}><AdminDashboard /></ProtectedRoute>} />
      <Route path="/admin/crop-loans" element={<ProtectedRoute allowedRoles={['admin', 'compliance_officer']}><AdminCropLoans /></ProtectedRoute>} />
      <Route path="/admin/users" element={<ProtectedRoute allowedRoles={['admin']}><AdminUsers /></ProtectedRoute>} />
      <Route path="/admin/societies" element={<ProtectedRoute allowedRoles={['admin']}><AdminSocieties /></ProtectedRoute>} />
      <Route path="/admin/documents" element={<ProtectedRoute allowedRoles={['admin']}><AdminDocuments /></ProtectedRoute>} />
      <Route path="/admin/policies" element={<ProtectedRoute allowedRoles={['admin']}><AdminDocuments /></ProtectedRoute>} />
      <Route path="/admin/knowledge-base" element={<ProtectedRoute allowedRoles={['admin']}><AdminKnowledgeBase /></ProtectedRoute>} />
      <Route path="/admin/compliance" element={<ProtectedRoute allowedRoles={['admin']}><AdminCompliance /></ProtectedRoute>} />
      <Route path="/admin/audit" element={<ProtectedRoute allowedRoles={['admin']}><AdminAudit /></ProtectedRoute>} />
      <Route path="/admin/reports" element={<ProtectedRoute allowedRoles={['admin']}><AdminReports /></ProtectedRoute>} />
      <Route path="/admin/activity" element={<ProtectedRoute allowedRoles={['admin']}><AdminActivity /></ProtectedRoute>} />
      <Route path="/admin/settings" element={<ProtectedRoute allowedRoles={['admin']}><AdminSettings /></ProtectedRoute>} />

      {/* Fallback */}
      <Route path="*" element={<Navigate to="/login" replace />} />
    </Routes>
  );
};

export default function App() {
  return (
    <AuthProvider>
      <Router>
        <AppRoutes />
      </Router>
    </AuthProvider>
  );
}

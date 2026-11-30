import React, { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import {
  LayoutDashboard, Users, FileCheck, FileText, CheckSquare,
  Calendar, ShieldAlert, MessageSquare, Bot, Settings, LogOut,
  Building2, BookOpen, AlertCircle, BarChart3, Menu, X, Landmark, Sprout, Wallet
} from 'lucide-react';

interface DashboardLayoutProps {
  children: React.ReactNode;
}

export const DashboardLayout: React.FC<DashboardLayoutProps> = ({ children }) => {
  const { user, logout, switchRole } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const farmerNav = [
    { label: 'My Dashboard', path: '/farmer/dashboard', icon: LayoutDashboard },
    { label: 'Farmer Profile & Land', path: '/farmer/profile', icon: Users },
    { label: 'Membership Status', path: '/farmer/membership', icon: FileCheck },
    { label: 'My Applications', path: '/farmer/applications', icon: FileText },
    { label: 'Crop Loans', path: '/farmer/crop-loans', icon: Sprout },
    { label: 'Demo Bank (Simulation)', path: '/farmer/demo-bank', icon: Wallet },
    { label: 'Society Notices', path: '/farmer/notices', icon: Calendar },
    { label: 'Complaints / Grievances', path: '/farmer/complaints', icon: MessageSquare },
    { label: 'AI Policy & Loan Assistant', path: '/farmer/chatbot', icon: Bot },
  ];

  const staffNav = [
    { label: 'Staff Dashboard', path: '/staff/dashboard', icon: LayoutDashboard },
    { label: 'Members Directory', path: '/staff/members', icon: Users },
    { label: 'Application Review', path: '/staff/applications', icon: FileCheck },
    { label: 'Crop Loan Verification', path: '/staff/crop-loans', icon: Sprout },
    { label: 'Document Verification', path: '/staff/documents', icon: FileText },
    { label: 'Compliance Engine', path: '/staff/compliance', icon: CheckSquare },
    { label: 'Meetings & Minutes', path: '/staff/meetings', icon: Calendar },
    { label: 'Audit Preparation', path: '/staff/audit', icon: ShieldAlert },
    { label: 'Complaints Redressal', path: '/staff/complaints', icon: MessageSquare },
    { label: 'Staff Policy Assistant', path: '/staff/chatbot', icon: Bot },
  ];

  const adminNav = [
    { label: 'Governance Dashboard', path: '/admin/dashboard', icon: LayoutDashboard },
    { label: 'Crop Loans & Analytics', path: '/admin/crop-loans', icon: Sprout },
    { label: 'User & Role Management', path: '/admin/users', icon: Users },
    { label: 'Societies Directory', path: '/admin/societies', icon: Building2 },
    { label: 'Legal Documents', path: '/admin/documents', icon: BookOpen },
    { label: 'Policy Regulations', path: '/admin/policies', icon: FileText },
    { label: 'RAG Knowledge Base', path: '/admin/knowledge-base', icon: Bot },
    { label: 'Compliance Oversight', path: '/admin/compliance', icon: CheckSquare },
    { label: 'Statutory Audits', path: '/admin/audit', icon: ShieldAlert },
    { label: 'Reports & Exports', path: '/admin/reports', icon: BarChart3 },
    { label: 'Activity Audit Log', path: '/admin/activity', icon: AlertCircle },
    { label: 'System Settings', path: '/admin/settings', icon: Settings },
  ];

  const currentRole = user?.role || 'farmer';
  const navItems =
    currentRole === 'admin' || currentRole === 'compliance_officer'
      ? adminNav
      : currentRole === 'staff'
        ? staffNav
        : farmerNav;

  const handleRoleSwitch = async (role: 'farmer' | 'staff' | 'admin') => {
    await switchRole(role);
    navigate(`/${role}/dashboard`);
  };

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      {/* Top Government / System Navigation Bar */}
      <header className="bg-slate-900 text-white border-b border-slate-800 sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
              className="lg:hidden p-2 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800"
            >
              {mobileMenuOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
            </button>
            <div className="flex items-center gap-2.5">
              <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-emerald-500 to-teal-700 flex items-center justify-center shadow-md">
                <Landmark className="w-5 h-5 text-white" />
              </div>
              <div>
                <span className="font-bold text-base tracking-tight text-white flex items-center gap-1.5">
                  Karnataka Co-op Intelligence
                  <span className="text-[10px] font-bold px-1.5 py-0.5 rounded bg-emerald-500/20 text-emerald-400 border border-emerald-500/30">
                    KCS 1959
                  </span>
                </span>
                <p className="text-[11px] text-slate-400 hidden sm:block">
                  AI Policy Intelligence & Governance Compliance
                </p>
              </div>
            </div>
          </div>

          {/* Quick Role Switcher for seamless demonstration */}
          <div className="flex items-center gap-3">
            {/* <div className="hidden md:flex items-center bg-slate-800/80 p-1 rounded-xl border border-slate-700">
              <span className="text-xs text-slate-400 px-2 font-medium">Quick Role Demo:</span>
              {(['farmer', 'staff', 'admin'] as const).map((r) => (
                <button
                  key={r}
                  onClick={() => handleRoleSwitch(r)}
                  className={`text-xs capitalize font-semibold px-2.5 py-1 rounded-lg transition-all ${
                    currentRole === r
                      ? 'bg-emerald-600 text-white shadow'
                      : 'text-slate-300 hover:text-white hover:bg-slate-700'
                  }`}
                >
                  {r}
                </button>
              ))}
            </div> */}

            {/* User Profile Badge */}
            <div className="flex items-center gap-3 pl-3 border-l border-slate-700/80">
              <div className="text-right hidden sm:block">
                <div className="text-xs font-semibold text-white">{user?.full_name || 'Demo User'}</div>
                <div className="text-[10px] uppercase font-bold text-emerald-400 tracking-wider">
                  {user?.role} • {user?.society_id || 'SOC001'}
                </div>
              </div>
              <button
                onClick={logout}
                title="Logout"
                className="p-2 rounded-lg bg-slate-800 hover:bg-red-950/80 hover:text-red-400 text-slate-300 transition-colors border border-slate-700"
              >
                <LogOut className="w-4 h-4" />
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Workspace Layout */}
      <div className="max-w-7xl mx-auto w-full px-4 sm:px-6 lg:px-8 py-6 flex-1 flex gap-6">
        {/* Sidebar */}
        <aside
          className={`${
            mobileMenuOpen ? 'block' : 'hidden'
          } lg:block w-64 shrink-0 transition-all z-30`}
        >
          <div className="bg-white rounded-2xl border border-slate-200/80 p-4 shadow-sm sticky top-24">
            <div className="px-3 py-2 text-xs font-bold uppercase tracking-wider text-slate-400">
              {currentRole} Navigation
            </div>
            <nav className="mt-2 space-y-1">
              {navItems.map((item) => {
                const Icon = item.icon;
                const isActive = location.pathname === item.path;
                return (
                  <Link
                    key={item.path}
                    to={item.path}
                    onClick={() => setMobileMenuOpen(false)}
                    className={`flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-all ${
                      isActive
                        ? 'bg-emerald-50 text-emerald-800 font-semibold shadow-sm border border-emerald-200/60'
                        : 'text-slate-600 hover:bg-slate-50 hover:text-slate-900'
                    }`}
                  >
                    <Icon className={`w-4 h-4 ${isActive ? 'text-emerald-700' : 'text-slate-400'}`} />
                    <span>{item.label}</span>
                  </Link>
                );
              })}
            </nav>

            <div className="mt-6 pt-4 border-t border-slate-100">
              <div className="p-3 rounded-xl bg-slate-50 border border-slate-200/70 text-xs">
                <div className="font-semibold text-slate-800 flex items-center gap-1.5 mb-1">
                  <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
                  RAG Knowledge Base
                </div>
                <p className="text-slate-500 text-[11px] leading-tight">
                  KCS Act 1959, Rules 2013, & Souharda Act 1997 indexed.
                </p>
              </div>
            </div>
          </div>
        </aside>

        {/* Content Body */}
        <main className="flex-1 min-w-0">
          {children}
        </main>
      </div>

      {/* Footer */}
      <footer className="bg-white border-t border-slate-200/80 py-4 text-center text-xs text-slate-500">
        <div className="max-w-7xl mx-auto px-4">
          Government of Karnataka Cooperative Society Policy Intelligence System • Academic Demo Edition • Synthetic Data Only
        </div>
      </footer>
    </div>
  );
};
// changes
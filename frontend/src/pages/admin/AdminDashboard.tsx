import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { StatCard } from '../../components/StatCard';
import {
  Building2, Users, CheckSquare, ShieldAlert, Bot,
  Calendar, MessageSquare, ArrowRight, BarChart3, Database
} from 'lucide-react';
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, Legend
} from 'recharts';
import api from '../../services/api';

export const AdminDashboard: React.FC = () => {
  const navigate = useNavigate();
  const [data, setData] = useState<any>(null);

  useEffect(() => {
    const fetchAdminStats = async () => {
      try {
        const res = await api.get('/api/admin/dashboard');
        setData(res.data.metrics);
      } catch (err) {
        console.error('Error fetching admin dashboard:', err);
      }
    };
    fetchAdminStats();
  }, []);

  const complianceCategoryData = [
    { category: 'Registration', passed: 3, pending: 0 },
    { category: 'Membership', passed: 4, pending: 2 },
    { category: 'Meetings', passed: 5, pending: 1 },
    { category: 'Governance', passed: 4, pending: 2 },
    { category: 'Records', passed: 4, pending: 2 },
    { category: 'Audit', passed: 3, pending: 3 },
    { category: 'Returns', passed: 2, pending: 1 },
    { category: 'Loans', passed: 3, pending: 1 },
  ];

  const statusPieData = [
    { name: 'Passed', value: data?.passed_checks || 26, color: '#16a34a' },
    { name: 'Needs Review', value: data?.needs_review || 14, color: '#d97706' },
    { name: 'Missing Evidence', value: data?.missing_checks || 8, color: '#dc2626' },
  ];

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="rounded-3xl bg-gradient-to-r from-slate-950 via-slate-900 to-emerald-950 p-6 text-white shadow-sm flex flex-col md:flex-row md:items-center justify-between gap-4 border border-slate-800">
        <div>
          <span className="text-xs font-bold uppercase tracking-wider text-emerald-400 bg-emerald-950 px-3 py-1 rounded-full border border-emerald-800 inline-block mb-2">
            State Cooperative Department Oversight Portal
          </span>
          <h1 className="text-2xl font-bold tracking-tight text-white">
            Karnataka Cooperative Governance & Compliance Central
          </h1>
          <p className="text-xs text-slate-300 mt-1 max-w-xl leading-relaxed">
            Multi-society regulatory monitoring, automated statutory policy intelligence, and audit supervision
            under Karnataka Co-operative Societies Act, 1959.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <button
            onClick={() => navigate('/admin/crop-loans')}
            className="px-4 py-2.5 rounded-xl bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-bold text-xs flex items-center gap-1.5 shadow-sm transition-all cursor-pointer"
          >
            <CheckSquare className="w-4 h-4" />
            <span>Crop Loan Approvals & Analytics</span>
          </button>
          <button
            onClick={() => navigate('/admin/knowledge-base')}
            className="px-4 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-xs flex items-center gap-1.5 shadow-sm transition-all"
          >
            <Bot className="w-4 h-4" />
            <span>RAG Knowledge Base</span>
          </button>
          <button
            onClick={() => navigate('/admin/reports')}
            className="px-4 py-2.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-white font-bold text-xs flex items-center gap-1.5 border border-slate-700 transition-all"
          >
            <BarChart3 className="w-4 h-4 text-emerald-400" />
            <span>Generate Reports</span>
          </button>
        </div>
      </div>

      {/* Primary Metrics Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          title="Supervised Societies"
          value={data?.total_societies || 3}
          subtitle="Mandya, Shivamogga, Belagavi"
          icon={Building2}
          color="emerald"
          onClick={() => navigate('/admin/societies')}
        />
        <StatCard
          title="Total Registered Members"
          value={data?.total_members || 62}
          subtitle="Agricultural credit & producers"
          icon={Users}
          color="blue"
          onClick={() => navigate('/staff/members')}
        />
        <StatCard
          title="Statutory Compliance Index"
          value={`${data?.compliance_rate || 54.2}%`}
          subtitle={`${data?.passed_checks || 26} of ${data?.total_checks || 48} checks passed`}
          icon={CheckSquare}
          color="amber"
          onClick={() => navigate('/admin/compliance')}
        />
        <StatCard
          title="Indexed Legal Chunks"
          value={data?.indexed_chunks || 338}
          subtitle="KCS Act, Rules & Souharda Act"
          icon={Database}
          color="purple"
          onClick={() => navigate('/admin/knowledge-base')}
        />
      </div>

      {/* Analytics Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Compliance by Category Chart */}
        <div className="lg:col-span-2 bg-white rounded-2xl border border-slate-200/80 p-6 shadow-sm">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="text-sm font-bold text-slate-900">
                Statutory Compliance by Regulatory Domain
              </h3>
              <p className="text-xs text-slate-500">Evaluation across configured checklist categories</p>
            </div>
            <span className="text-xs font-semibold px-2.5 py-1 rounded-full bg-slate-100 text-slate-700">
              Active Evaluation
            </span>
          </div>

          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={complianceCategoryData}>
                <XAxis dataKey="category" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="passed" name="Passed Checks" fill="#15803d" radius={[4, 4, 0, 0]} />
                <Bar dataKey="pending" name="Action Required" fill="#d97706" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Status Pie Chart */}
        <div className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-sm flex flex-col justify-between">
          <div>
            <h3 className="text-sm font-bold text-slate-900 mb-1">
              Overall Evidence Distribution
            </h3>
            <p className="text-xs text-slate-500 mb-2">Check status across all societies</p>
            <div className="h-56 w-full flex items-center justify-center">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={statusPieData}
                    dataKey="value"
                    nameKey="name"
                    cx="50%"
                    cy="50%"
                    outerRadius={75}
                    label
                  >
                    {statusPieData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip />
                  <Legend />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </div>
          <div className="pt-3 border-t border-slate-100 text-[11px] text-slate-500 text-center">
            Metric based on internal application check rules.
          </div>
        </div>
      </div>
    </div>
  );
};

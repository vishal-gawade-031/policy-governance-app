import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { StatCard } from '../../components/StatCard';
import {
  Users, FileCheck, AlertTriangle, CheckSquare, Calendar,
  ShieldAlert, MessageSquare, Bot, Upload, ArrowRight, FileText
} from 'lucide-react';
import api from '../../services/api';

export const StaffDashboard: React.FC = () => {
  const navigate = useNavigate();
  const [stats, setStats] = useState<any>({
    total_members: 62,
    pending_apps: 4,
    missing_docs: 2,
    pending_compliance: 5,
    upcoming_meetings: 3,
    audit_tasks: 2,
    open_complaints: 4
  });

  useEffect(() => {
    const fetchStaffStats = async () => {
      try {
        const memRes = await api.get('/api/members');
        const appRes = await api.get('/api/applications');
        const compRes = await api.get('/api/compliance');
        const meetRes = await api.get('/api/meetings');
        const cmplRes = await api.get('/api/complaints');

        setStats({
          total_members: memRes.data.length,
          pending_apps: appRes.data.filter((a: any) => a.status === 'PENDING').length,
          missing_docs: appRes.data.filter((a: any) => a.status === 'NEEDS_DOCUMENTS').length,
          pending_compliance: compRes.data.summary?.needs_review + compRes.data.summary?.missing,
          upcoming_meetings: meetRes.data.filter((m: any) => m.status === 'Scheduled').length || 2,
          audit_tasks: 3,
          open_complaints: cmplRes.data.filter((c: any) => c.status !== 'RESOLVED' && c.status !== 'CLOSED').length
        });
      } catch (err) {
        console.error('Error fetching staff stats:', err);
      }
    };
    fetchStaffStats();
  }, []);

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="rounded-3xl bg-gradient-to-r from-slate-900 via-slate-800 to-emerald-950 p-6 text-white shadow-sm flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <span className="text-xs font-bold uppercase tracking-wider text-emerald-400 bg-emerald-950 px-3 py-1 rounded-full border border-emerald-800 inline-block mb-2">
            Secretary & Office Administration Console
          </span>
          <h1 className="text-2xl font-bold tracking-tight text-white">
            Kaveri Farmers Cooperative Society Office
          </h1>
          <p className="text-xs text-slate-300 mt-1 max-w-xl leading-relaxed">
            Verify member admission documentation, track statutory compliance checklists under KCS Act 1959,
            record board resolutions, and prepare statutory audit returns.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <button
            onClick={() => navigate('/staff/crop-loans')}
            className="px-4 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-xs flex items-center gap-1.5 shadow-sm transition-all cursor-pointer"
          >
            <FileCheck className="w-4 h-4" />
            <span>Verify Crop Loans</span>
          </button>
          <button
            onClick={() => navigate('/staff/documents')}
            className="px-4 py-2.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-white font-bold text-xs flex items-center gap-1.5 border border-slate-700 transition-all"
          >
            <Upload className="w-4 h-4" />
            <span>Upload Document</span>
          </button>
          <button
            onClick={() => navigate('/staff/chatbot')}
            className="px-4 py-2.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-white font-bold text-xs flex items-center gap-1.5 border border-slate-700 transition-all"
          >
            <Bot className="w-4 h-4 text-emerald-400" />
            <span>Ask Policy Assistant</span>
          </button>
        </div>
      </div>

      {/* 7 Required Staff Dashboard Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          title="Total Members"
          value={stats.total_members}
          subtitle="Registered voting & nominal"
          icon={Users}
          color="emerald"
          onClick={() => navigate('/staff/members')}
        />
        <StatCard
          title="Pending Applications"
          value={stats.pending_apps}
          subtitle="Awaiting committee scrutiny"
          icon={FileCheck}
          color="amber"
          onClick={() => navigate('/staff/applications')}
        />
        <StatCard
          title="Missing Documents"
          value={stats.missing_docs}
          subtitle="RTC / Land records required"
          icon={AlertTriangle}
          color="red"
          onClick={() => navigate('/staff/applications')}
        />
        <StatCard
          title="Pending Compliance Items"
          value={stats.pending_compliance}
          subtitle="Requires evidence or sign-off"
          icon={CheckSquare}
          color="purple"
          onClick={() => navigate('/staff/compliance')}
        />
        <StatCard
          title="Upcoming Meetings"
          value={stats.upcoming_meetings}
          subtitle="General Body & Board"
          icon={Calendar}
          color="blue"
          onClick={() => navigate('/staff/meetings')}
        />
        <StatCard
          title="Audit Tasks"
          value={stats.audit_tasks}
          subtitle="Statutory rectification actions"
          icon={ShieldAlert}
          color="amber"
          onClick={() => navigate('/staff/audit')}
        />
        <StatCard
          title="Open Complaints"
          value={stats.open_complaints}
          subtitle="Pending farmer grievances"
          icon={MessageSquare}
          color="red"
          onClick={() => navigate('/staff/complaints')}
        />
      </div>

      {/* Quick Action Matrix */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-sm">
          <h3 className="text-sm font-bold text-slate-900 mb-4 flex items-center justify-between">
            <span>Workflow Shortcuts</span>
            <span className="text-xs text-slate-400 font-normal">Operational Tasks</span>
          </h3>
          <div className="grid grid-cols-2 gap-3">
            <button
              onClick={() => navigate('/staff/compliance')}
              className="p-4 rounded-xl border border-slate-200/70 hover:border-emerald-500 bg-slate-50/50 hover:bg-emerald-50/30 text-left transition-all"
            >
              <CheckSquare className="w-5 h-5 text-emerald-700 mb-2" />
              <div className="font-bold text-xs text-slate-900">Run Compliance Check</div>
              <div className="text-[11px] text-slate-500 mt-0.5">Evaluate against Act & Rules</div>
            </button>
            <button
              onClick={() => navigate('/staff/documents')}
              className="p-4 rounded-xl border border-slate-200/70 hover:border-blue-500 bg-slate-50/50 hover:bg-blue-50/30 text-left transition-all"
            >
              <FileText className="w-5 h-5 text-blue-700 mb-2" />
              <div className="font-bold text-xs text-slate-900">Analyze Document PDF</div>
              <div className="text-[11px] text-slate-500 mt-0.5">Check missing notice items</div>
            </button>
            <button
              onClick={() => navigate('/staff/meetings')}
              className="p-4 rounded-xl border border-slate-200/70 hover:border-purple-500 bg-slate-50/50 hover:bg-purple-50/30 text-left transition-all"
            >
              <Calendar className="w-5 h-5 text-purple-700 mb-2" />
              <div className="font-bold text-xs text-slate-900">Record Resolutions</div>
              <div className="text-[11px] text-slate-500 mt-0.5">Enter passed AGM/Board votes</div>
            </button>
            <button
              onClick={() => navigate('/staff/audit')}
              className="p-4 rounded-xl border border-slate-200/70 hover:border-amber-500 bg-slate-50/50 hover:bg-amber-50/30 text-left transition-all"
            >
              <ShieldAlert className="w-5 h-5 text-amber-700 mb-2" />
              <div className="font-bold text-xs text-slate-900">Audit Preparation</div>
              <div className="text-[11px] text-slate-500 mt-0.5">Track defect rectifications</div>
            </button>
          </div>
        </div>

        <div className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-sm flex flex-col justify-between">
          <div>
            <h3 className="text-sm font-bold text-slate-900 mb-2 flex items-center gap-2">
              <Bot className="w-4 h-4 text-emerald-600" />
              <span>AI Secretary Policy Assistant</span>
            </h3>
            <p className="text-xs text-slate-500 leading-relaxed mb-4">
              Directly consult authoritative statutory text for procedural guidance:
            </p>
            <div className="space-y-2 text-xs">
              {[
                "What records should the society maintain at its registered office?",
                "Which rule applies to preparation of the panel of auditors?",
                "What is the statutory notice period for general body meetings?",
                "What are the grounds for disqualification under Section 29C?"
              ].map((q, idx) => (
                <button
                  key={idx}
                  onClick={() => navigate('/staff/chatbot')}
                  className="w-full text-left p-2.5 rounded-xl bg-slate-50 hover:bg-emerald-50 text-slate-700 border border-slate-200/60 transition-colors"
                >
                  • {q}
                </button>
              ))}
            </div>
          </div>
          <button
            onClick={() => navigate('/staff/chatbot')}
            className="mt-4 w-full py-2.5 bg-slate-900 hover:bg-slate-800 text-white rounded-xl text-xs font-bold transition-all text-center"
          >
            Open Full Statutory RAG Chatbot
          </button>
        </div>
      </div>
    </div>
  );
};

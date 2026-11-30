import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../../hooks/useAuth';
import { StatCard } from '../../components/StatCard';
import {
  FileCheck, Sprout, CreditCard, MessageSquare, Bot,
  Calendar, ArrowRight, ShieldCheck, HelpCircle
} from 'lucide-react';
import api from '../../services/api';

export const FarmerDashboard: React.FC = () => {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [profile, setProfile] = useState<any>(null);
  const [applications, setApplications] = useState<any[]>([]);
  const [complaints, setComplaints] = useState<any[]>([]);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const memRes = await api.get('/api/members');
        if (memRes.data.length > 0) {
          setProfile(memRes.data[0]);
        }
        const appRes = await api.get('/api/applications');
        setApplications(appRes.data);
        const compRes = await api.get('/api/complaints');
        setComplaints(compRes.data);
      } catch (err) {
        console.error('Error loading farmer data:', err);
      }
    };
    fetchData();
  }, []);

  return (
    <div className="space-y-6">
      {/* Welcome Hero Banner */}
      <div className="relative overflow-hidden rounded-3xl bg-gradient-to-r from-emerald-800 via-teal-800 to-slate-900 p-8 text-white shadow-md">
        <div className="relative z-10 max-w-2xl">
          <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-emerald-500/20 text-emerald-300 text-xs font-semibold border border-emerald-400/30 mb-3">
            <ShieldCheck className="w-4 h-4" />
            <span>Verified Cooperative Member • {profile?.village || user?.society_id || 'SOC001'}</span>
          </div>
          <h1 className="text-2xl sm:text-3xl font-bold tracking-tight">
            Namaskara, {profile?.name || user?.full_name || 'Farmer Member'}!
          </h1>
          <p className="mt-2 text-sm text-emerald-100/90 leading-relaxed">
            Welcome to the Cooperative Society Farmer Portal ({profile?.society_id || user?.society_id || 'SOC001'}). Access your agricultural credit records,
            track crop support subsidies, and consult our AI legal policy assistant for cooperative rights.
          </p>
          <div className="mt-6 flex flex-wrap gap-3">
            <button
              onClick={() => navigate('/farmer/crop-loans')}
              className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-bold text-xs shadow-sm transition-all cursor-pointer"
            >
              <Sprout className="w-4 h-4" />
              <span>Apply / Track Crop Loans</span>
            </button>
            <button
              onClick={() => navigate('/farmer/chatbot')}
              className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-white text-emerald-900 font-bold text-xs hover:bg-emerald-50 shadow-sm transition-all"
            >
              <Bot className="w-4 h-4 text-emerald-700" />
              <span>Ask AI Policy Assistant</span>
            </button>
            <button
              onClick={() => navigate('/farmer/applications')}
              className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-emerald-700/80 hover:bg-emerald-700 text-white font-semibold text-xs border border-emerald-500/40 transition-all"
            >
              <span>Apply for Support</span>
              <ArrowRight className="w-4 h-4" />
            </button>
          </div>
        </div>
      </div>

      {/* Statistics Cards Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          title="Membership Status"
          value={profile?.membership_status || 'Active'}
          subtitle={`Member ID: ${profile?.member_id || 'Pending'}`}
          icon={FileCheck}
          color="emerald"
          onClick={() => navigate('/farmer/membership')}
        />
        <StatCard
          title="Registered Agricultural Land"
          value={`${profile?.land_acres ?? 0} Acres`}
          subtitle={`Primary Crop: ${profile?.primary_crop || 'Not specified'}`}
          icon={Sprout}
          color="blue"
          onClick={() => navigate('/farmer/profile')}
        />
        <StatCard
          title="Submitted Applications"
          value={applications.length}
          subtitle="Support requests & documents"
          icon={CreditCard}
          color="amber"
          onClick={() => navigate('/farmer/applications')}
        />
        <StatCard
          title="My Grievances"
          value={complaints.length}
          subtitle="Redressal tracking"
          icon={MessageSquare}
          color="purple"
          onClick={() => navigate('/farmer/complaints')}
        />
      </div>

      {/* Quick Action Grid & Guidance */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 bg-white rounded-2xl border border-slate-200/80 p-6 shadow-sm">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
              <Calendar className="w-4 h-4 text-emerald-600" />
              <span>Upcoming Society Meetings & Notices</span>
            </h2>
            <button
              onClick={() => navigate('/farmer/notices')}
              className="text-xs font-semibold text-emerald-700 hover:underline"
            >
              View all notices
            </button>
          </div>
          <div className="space-y-3">
            <div className="p-4 rounded-xl border border-slate-200/70 bg-slate-50/70 flex items-start justify-between">
              <div>
                <span className="inline-block px-2.5 py-0.5 rounded text-[11px] font-bold bg-emerald-100 text-emerald-800 mb-1">
                  General Body Meeting (AGM)
                </span>
                <h4 className="text-sm font-semibold text-slate-900">
                  Annual General Body Meeting for Year 2025-26
                </h4>
                <p className="text-xs text-slate-500 mt-1">
                  Date: 2026-05-20 • Venue: Society Registered Office • Notice issued: 2026-05-05
                </p>
              </div>
              <button
                onClick={() => navigate('/farmer/notices')}
                className="text-xs font-semibold text-emerald-700 bg-white px-3 py-1.5 rounded-lg border border-slate-200 shadow-2xs hover:bg-emerald-50"
              >
                View Agenda
              </button>
            </div>

            <div className="p-4 rounded-xl border border-slate-200/70 bg-slate-50/70 flex items-start justify-between">
              <div>
                <span className="inline-block px-2.5 py-0.5 rounded text-[11px] font-bold bg-amber-100 text-amber-800 mb-1">
                  Input Subsidy
                </span>
                <h4 className="text-sm font-semibold text-slate-900">
                  Kharif Season Fertilizer & Certified Seed Distribution
                </h4>
                <p className="text-xs text-slate-500 mt-1">
                  Subsidized fertilizers available at Mandya depot upon presentation of RTC land record.
                </p>
              </div>
              <button
                onClick={() => navigate('/farmer/applications')}
                className="text-xs font-semibold text-emerald-700 bg-white px-3 py-1.5 rounded-lg border border-slate-200 shadow-2xs hover:bg-emerald-50"
              >
                Apply
              </button>
            </div>
          </div>
        </div>

        {/* AI Quick Inquiry Widget */}
        <div className="bg-gradient-to-br from-slate-900 to-emerald-950 rounded-2xl p-6 text-white shadow-sm flex flex-col justify-between">
          <div>
            <div className="flex items-center gap-2 mb-3">
              <div className="p-2 rounded-lg bg-emerald-500/20 text-emerald-400">
                <Bot className="w-5 h-5" />
              </div>
              <h3 className="font-bold text-sm">Policy Intelligence Assistant</h3>
            </div>
            <p className="text-xs text-slate-300 leading-relaxed mb-4">
              Ask about member admission rules, voting rights, loan subsidies, or general body meeting procedures.
            </p>
            <div className="space-y-2">
              {[
                'What documents are required for membership?',
                'What is a general body meeting?',
                'How can I submit a complaint?'
              ].map((q, i) => (
                <button
                  key={i}
                  onClick={() => navigate('/farmer/chatbot')}
                  className="w-full text-left text-xs bg-white/10 hover:bg-white/20 p-2.5 rounded-xl border border-white/10 transition-colors text-slate-200"
                >
                  • {q}
                </button>
              ))}
            </div>
          </div>
          <button
            onClick={() => navigate('/farmer/chatbot')}
            className="mt-6 w-full py-2.5 bg-emerald-600 hover:bg-emerald-500 text-white rounded-xl text-xs font-bold transition-all shadow text-center"
          >
            Launch Full AI Assistant
          </button>
        </div>
      </div>
    </div>
  );
};

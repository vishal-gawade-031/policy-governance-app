import React, { useState, useEffect } from 'react';
import { Award, CheckCircle2, Shield, BookOpen } from 'lucide-react';
import { useAuth } from '../../hooks/useAuth';
import api from '../../services/api';

export const FarmerMembership: React.FC = () => {
  const { user } = useAuth();
  const [profile, setProfile] = useState<any>(null);

  useEffect(() => {
    const fetchProfile = async () => {
      try {
        const res = await api.get('/api/members');
        if (res.data.length > 0) {
          setProfile(res.data[0]);
        }
      } catch (err) {
        console.error('Error fetching member profile:', err);
      }
    };
    fetchProfile();
  }, []);

  const displayName = profile?.name || user?.full_name || 'Farmer Member';
  const societyId = profile?.society_id || user?.society_id || 'SOC001';
  const memberId = profile?.member_id || 'Pending';
  const status = profile?.membership_status || 'Active';

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-sm">
        <h1 className="text-xl font-bold text-slate-900 flex items-center gap-2 mb-1">
          <Award className="w-5 h-5 text-emerald-600" />
          <span>Membership Certificate & Rights</span>
        </h1>
        <p className="text-xs text-slate-500">
          Statutory membership standing pursuant to Section 16 & 19 of the Karnataka Co-operative Societies Act, 1959
        </p>

        {/* Certificate Card */}
        <div className="mt-6 p-8 rounded-3xl bg-gradient-to-br from-emerald-50 via-teal-50 to-white border-2 border-emerald-300 shadow-sm relative overflow-hidden">
          <div className="flex flex-col md:flex-row items-center justify-between gap-6">
            <div>
              <span className="text-[11px] font-bold uppercase tracking-wider text-emerald-800 bg-emerald-100 px-3 py-1 rounded-full">
                {status} Member Certificate
              </span>
              <h2 className="text-2xl font-bold text-slate-900 mt-2">
                {displayName}
              </h2>
              <p className="text-sm text-slate-600 mt-1">
                {societyId === 'SOC001'
                  ? 'Kaveri Farmers Cooperative Society (Reg No: SYN-KA-001)'
                  : `Registered Cooperative Society (${societyId})`}
              </p>
              <div className="mt-4 flex flex-wrap gap-4 text-xs font-semibold text-slate-700">
                <div>Member ID: <span className="text-emerald-700">{memberId}</span></div>
                <div>Village: <span className="text-emerald-700">{profile?.village || 'Registered Area'}</span></div>
                <div>Voting Status: <span className="text-emerald-700">Eligible (1 Vote)</span></div>
              </div>
            </div>
            <div className="w-24 h-24 rounded-full border-4 border-emerald-500/30 flex items-center justify-center bg-white shadow-inner">
              <CheckCircle2 className="w-12 h-12 text-emerald-600" />
            </div>
          </div>
        </div>

        {/* Statutory Rights & Responsibilities */}
        <div className="mt-8 grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="p-5 rounded-2xl bg-slate-50 border border-slate-200/80">
            <h3 className="text-sm font-bold text-slate-900 mb-3 flex items-center gap-2">
              <BookOpen className="w-4 h-4 text-emerald-600" />
              <span>Statutory Member Rights (Section 19 & 20)</span>
            </h3>
            <ul className="space-y-2 text-xs text-slate-600 leading-relaxed list-disc list-inside">
              <li>Right to attend, participate and cast one vote in General Body Meetings.</li>
              <li>Right to contest elections for the Board of Management.</li>
              <li>Right to receive declared annual patronage bonus and dividends.</li>
              <li>Right to inspect registered society bye-laws, balance sheets, and member registers.</li>
            </ul>
          </div>

          <div className="p-5 rounded-2xl bg-slate-50 border border-slate-200/80">
            <h3 className="text-sm font-bold text-slate-900 mb-3 flex items-center gap-2">
              <Shield className="w-4 h-4 text-blue-600" />
              <span>Statutory Member Duties</span>
            </h3>
            <ul className="space-y-2 text-xs text-slate-600 leading-relaxed list-disc list-inside">
              <li>Punctual repayment of sanctioned crop and agricultural credit loans.</li>
              <li>Timely intimation of agricultural land ownership changes or transfers.</li>
              <li>Adherence to registered society bye-laws and managing committee directives.</li>
              <li>Patronage of society services and participation in cooperative governance.</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
};

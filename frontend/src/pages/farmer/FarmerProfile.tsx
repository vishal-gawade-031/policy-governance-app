import React, { useState, useEffect } from 'react';
import { useAuth } from '../../hooks/useAuth';
import api from '../../services/api';
import { User, Sprout, MapPin, Phone, Shield, FileText } from 'lucide-react';

export const FarmerProfile: React.FC = () => {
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

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-sm">
        <h1 className="text-xl font-bold text-slate-900 flex items-center gap-2 mb-1">
          <User className="w-5 h-5 text-emerald-600" />
          <span>Member Profile & Agricultural Holdings</span>
        </h1>
        <p className="text-xs text-slate-500">
          Official member record registered under Karnataka Co-operative Societies Act, 1959
        </p>

        <div className="mt-6 grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="p-5 rounded-2xl bg-slate-50 border border-slate-200/70 space-y-4">
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-400">
              Personal & Identity Details
            </h3>
            <div>
              <div className="text-xs text-slate-500">Full Name</div>
              <div className="text-base font-bold text-slate-900">{profile?.name || user?.full_name}</div>
            </div>
            <div>
              <div className="text-xs text-slate-500">Member Registration ID</div>
              <div className="text-sm font-semibold text-emerald-800">{profile?.member_id || 'Pending'}</div>
            </div>
            <div>
              <div className="text-xs text-slate-500">Registered Phone</div>
              <div className="text-sm font-semibold text-slate-700">{profile?.phone_masked || 'Not provided'}</div>
            </div>
            <div>
              <div className="text-xs text-slate-500">Language Preference</div>
              <div className="text-sm font-semibold text-slate-700">{profile?.preferred_language || 'Kannada'}</div>
            </div>
          </div>

          <div className="p-5 rounded-2xl bg-slate-50 border border-slate-200/70 space-y-4">
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-400">
              Agricultural Land & Jurisdiction
            </h3>
            <div>
              <div className="text-xs text-slate-500">Registered Society</div>
              <div className="text-base font-bold text-slate-900">
                {(profile?.society_id || user?.society_id) === 'SOC001'
                  ? 'Kaveri Farmers Cooperative Society (SOC001)'
                  : profile?.society_id || user?.society_id || 'SOC001'}
              </div>
            </div>
            <div>
              <div className="text-xs text-slate-500">Village / Jurisdiction</div>
              <div className="text-sm font-semibold text-slate-800">{profile?.village || 'Not specified'}</div>
            </div>
            <div>
              <div className="text-xs text-slate-500">Land Holding (Acres)</div>
              <div className="text-sm font-semibold text-emerald-700">
                {profile?.land_acres ?? 0} Acres ({profile?.primary_crop || 'Not specified'})
              </div>
            </div>
            <div>
              <div className="text-xs text-slate-500">Membership Date</div>
              <div className="text-sm font-semibold text-slate-700">{profile?.member_since || 'Active'}</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

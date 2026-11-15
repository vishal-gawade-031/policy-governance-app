import React, { useState, useEffect } from 'react';
import api from '../../services/api';
import { Calendar, Bell, FileText, CheckCircle2 } from 'lucide-react';

export const FarmerNotices: React.FC = () => {
  const [meetings, setMeetings] = useState<any[]>([]);

  useEffect(() => {
    const fetchMeetings = async () => {
      try {
        const res = await api.get('/api/meetings');
        setMeetings(res.data);
      } catch (err) {
        console.error('Error fetching meetings:', err);
      }
    };
    fetchMeetings();
  }, []);

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-sm">
        <h1 className="text-xl font-bold text-slate-900 flex items-center gap-2 mb-1">
          <Calendar className="w-5 h-5 text-emerald-600" />
          <span>Society Notices & Statutory Meetings</span>
        </h1>
        <p className="text-xs text-slate-500">
          Official statutory notices published under Section 27 and Rule 14 of Karnataka Co-operative Societies Rules
        </p>

        <div className="mt-6 space-y-4">
          {meetings.map((m) => (
            <div
              key={m.id}
              className="p-5 rounded-2xl border border-slate-200/80 bg-slate-50/60 hover:bg-slate-50 transition-colors"
            >
              <div className="flex flex-wrap items-center justify-between gap-2 mb-2">
                <span className="px-3 py-1 rounded-full text-xs font-bold bg-emerald-100 text-emerald-800">
                  {m.meeting_type}
                </span>
                <span className="text-xs text-slate-500 font-medium">
                  Notice Issued: {m.notice_sent_date || '2026-02-05'}
                </span>
              </div>

              <h3 className="text-base font-bold text-slate-900 mt-1">
                {m.meeting_type} of Kaveri Farmers Cooperative Society
              </h3>

              <div className="mt-2 grid grid-cols-1 sm:grid-cols-2 gap-2 text-xs text-slate-600">
                <div>Scheduled Date: <strong className="text-slate-900">{m.scheduled_date}</strong></div>
                <div>Venue: <strong className="text-slate-900">{m.location}</strong></div>
              </div>

              {m.agenda && (
                <div className="mt-3 p-3 bg-white rounded-xl border border-slate-200/70 text-xs text-slate-700">
                  <span className="font-bold text-slate-900 block mb-1">Agenda of Business:</span>
                  {m.agenda}
                </div>
              )}

              {m.resolutions && m.resolutions.length > 0 && (
                <div className="mt-3 space-y-2">
                  <span className="font-bold text-slate-900 text-xs block">Approved Resolutions:</span>
                  {m.resolutions.map((r: any) => (
                    <div key={r.id} className="p-2.5 rounded-lg bg-emerald-50/50 border border-emerald-100 text-xs text-emerald-950">
                      <strong>{r.resolution_no}: {r.title}</strong> — {r.description}
                    </div>
                  ))}
                </div>
              )}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

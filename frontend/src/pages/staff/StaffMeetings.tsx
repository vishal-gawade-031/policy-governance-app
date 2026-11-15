import React, { useState, useEffect } from 'react';
import api from '../../services/api';
import { Calendar, PlusCircle, CheckCircle2, FileText, Users } from 'lucide-react';

export const StaffMeetings: React.FC = () => {
  const [meetings, setMeetings] = useState<any[]>([]);
  const [selectedMeeting, setSelectedMeeting] = useState<any>(null);
  const [showScheduleModal, setShowScheduleModal] = useState(false);
  const [showResModal, setShowResModal] = useState(false);
  const [meetingForm, setMeetingForm] = useState({
    society_id: 'SOC001',
    meeting_type: 'General Body',
    scheduled_date: '2026-07-20',
    location: 'Society Registered Office, Mandya',
    agenda: '1. Reading and approval of minutes; 2. Financial review; 3. Approval of credit policy;'
  });
  const [resForm, setResForm] = useState({
    resolution_no: 'RES-2026-04',
    title: '',
    description: '',
    status: 'PASSED',
    votes_for: 15,
    votes_against: 0
  });

  const loadMeetings = async () => {
    try {
      const res = await api.get('/api/meetings');
      setMeetings(res.data);
    } catch (err) {
      console.error('Error fetching meetings:', err);
    }
  };

  useEffect(() => {
    loadMeetings();
  }, []);

  const handleCreateMeeting = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post('/api/meetings', meetingForm);
      setShowScheduleModal(false);
      loadMeetings();
    } catch (err) {
      console.error('Error creating meeting:', err);
    }
  };

  const handleAddResolution = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedMeeting) return;
    try {
      await api.post(`/api/meetings/${selectedMeeting.id}/resolutions`, resForm);
      setShowResModal(false);
      setResForm({
        resolution_no: `RES-2026-${Math.floor(Math.random() * 90 + 10)}`,
        title: '',
        description: '',
        status: 'PASSED',
        votes_for: 15,
        votes_against: 0
      });
      loadMeetings();
    } catch (err) {
      console.error('Error adding resolution:', err);
    }
  };

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-sm">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <h1 className="text-xl font-bold text-slate-900 flex items-center gap-2">
              <Calendar className="w-5 h-5 text-emerald-600" />
              <span>Governance Meetings & Board Resolution Registry</span>
            </h1>
            <p className="text-xs text-slate-500 mt-1">
              General Body, Board, and Audit review meeting management pursuant to Section 27, 28 & Rule 14
            </p>
          </div>
          <button
            onClick={() => setShowScheduleModal(true)}
            className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-semibold text-xs shadow-sm"
          >
            <PlusCircle className="w-4 h-4" />
            <span>Schedule Meeting</span>
          </button>
        </div>

        {/* Meetings List */}
        <div className="mt-6 space-y-4">
          {meetings.map((m) => (
            <div key={m.id} className="p-5 rounded-2xl border border-slate-200 bg-slate-50/70">
              <div className="flex flex-wrap items-center justify-between gap-2 mb-2">
                <div className="flex items-center gap-2">
                  <span className="font-mono font-bold text-xs text-slate-700">{m.meeting_id}</span>
                  <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-100 text-emerald-800">
                    {m.meeting_type}
                  </span>
                  <span className="text-xs text-slate-500">Scheduled: <strong>{m.scheduled_date}</strong></span>
                </div>
                <div className="flex items-center gap-2">
                  <button
                    onClick={() => {
                      setSelectedMeeting(m);
                      setShowResModal(true);
                    }}
                    className="px-3 py-1 bg-white hover:bg-emerald-50 text-emerald-700 rounded-lg border border-slate-200 text-xs font-semibold shadow-2xs"
                  >
                    + Add Resolution
                  </button>
                </div>
              </div>

              <div className="text-xs text-slate-700 space-y-1">
                <div>Venue: <strong className="text-slate-900">{m.location}</strong></div>
                <div>Attendance: <strong className="text-slate-900">{m.attendance_count} Members present</strong></div>
                {m.agenda && (
                  <div className="mt-2 p-2.5 rounded-xl bg-white border border-slate-200/80 text-slate-600">
                    <strong>Agenda:</strong> {m.agenda}
                  </div>
                )}
              </div>

              {m.resolutions && m.resolutions.length > 0 && (
                <div className="mt-3 pt-3 border-t border-slate-200/80">
                  <span className="text-xs font-bold text-slate-900 block mb-2">
                    Board Resolutions Recorded ({m.resolutions.length}):
                  </span>
                  <div className="space-y-2">
                    {m.resolutions.map((r: any) => (
                      <div key={r.id} className="p-3 rounded-xl bg-white border border-emerald-200/80 text-xs flex items-start justify-between">
                        <div>
                          <span className="font-bold text-slate-900">{r.resolution_no}: {r.title}</span>
                          <p className="text-slate-600 mt-0.5">{r.description}</p>
                        </div>
                        <span className="px-2 py-0.5 rounded bg-emerald-100 text-emerald-800 text-[10px] font-bold shrink-0">
                          {r.status} ({r.votes_for} - {r.votes_against})
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* Schedule Meeting Modal */}
      {showScheduleModal && (
        <div className="fixed inset-0 bg-slate-900/60 backdrop-blur-xs flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 shadow-2xl border border-slate-200">
            <h3 className="text-base font-bold text-slate-900 mb-4">Schedule Statutory Meeting</h3>
            <form onSubmit={handleCreateMeeting} className="space-y-4 text-xs">
              <div>
                <label className="block font-semibold text-slate-700 mb-1">Meeting Type</label>
                <select
                  value={meetingForm.meeting_type}
                  onChange={(e) => setMeetingForm({ ...meetingForm, meeting_type: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-300 rounded-xl"
                >
                  <option value="General Body">General Body (AGM)</option>
                  <option value="Special General Body">Special General Body (SGM)</option>
                  <option value="Board">Board of Directors Meeting</option>
                  <option value="Audit Review">Audit Review Committee Meeting</option>
                </select>
              </div>
              <div>
                <label className="block font-semibold text-slate-700 mb-1">Scheduled Date</label>
                <input
                  type="date"
                  required
                  value={meetingForm.scheduled_date}
                  onChange={(e) => setMeetingForm({ ...meetingForm, scheduled_date: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-300 rounded-xl"
                />
              </div>
              <div>
                <label className="block font-semibold text-slate-700 mb-1">Location / Venue</label>
                <input
                  type="text"
                  required
                  value={meetingForm.location}
                  onChange={(e) => setMeetingForm({ ...meetingForm, location: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-300 rounded-xl"
                />
              </div>
              <div>
                <label className="block font-semibold text-slate-700 mb-1">Agenda Items</label>
                <textarea
                  rows={3}
                  value={meetingForm.agenda}
                  onChange={(e) => setMeetingForm({ ...meetingForm, agenda: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-300 rounded-xl"
                />
              </div>
              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowScheduleModal(false)}
                  className="px-4 py-2 text-slate-600 hover:bg-slate-100 rounded-xl font-semibold"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-5 py-2 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl font-bold shadow-sm"
                >
                  Issue Notice & Save
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Add Resolution Modal */}
      {showResModal && (
        <div className="fixed inset-0 bg-slate-900/60 backdrop-blur-xs flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 shadow-2xl border border-slate-200">
            <h3 className="text-base font-bold text-slate-900 mb-4">
              Record Resolution for {selectedMeeting?.meeting_id}
            </h3>
            <form onSubmit={handleAddResolution} className="space-y-4 text-xs">
              <div>
                <label className="block font-semibold text-slate-700 mb-1">Resolution Number</label>
                <input
                  type="text"
                  required
                  value={resForm.resolution_no}
                  onChange={(e) => setResForm({ ...resForm, resolution_no: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-300 rounded-xl"
                />
              </div>
              <div>
                <label className="block font-semibold text-slate-700 mb-1">Resolution Subject / Title</label>
                <input
                  type="text"
                  required
                  placeholder="e.g. Sanction of Seasonal Agricultural Loan Limits"
                  value={resForm.title}
                  onChange={(e) => setResForm({ ...resForm, title: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-300 rounded-xl"
                />
              </div>
              <div>
                <label className="block font-semibold text-slate-700 mb-1">Resolution Text</label>
                <textarea
                  rows={3}
                  required
                  placeholder="Resolved that..."
                  value={resForm.description}
                  onChange={(e) => setResForm({ ...resForm, description: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-300 rounded-xl"
                />
              </div>
              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowResModal(false)}
                  className="px-4 py-2 text-slate-600 hover:bg-slate-100 rounded-xl font-semibold"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-5 py-2 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl font-bold shadow-sm"
                >
                  Save Resolution
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

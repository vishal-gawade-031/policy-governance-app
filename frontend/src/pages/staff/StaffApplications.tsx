import React, { useState, useEffect } from 'react';
import api from '../../services/api';
import { FileCheck, CheckCircle2, XCircle, AlertCircle, Clock } from 'lucide-react';

export const StaffApplications: React.FC = () => {
  const [applications, setApplications] = useState<any[]>([]);
  const [selectedApp, setSelectedApp] = useState<any>(null);
  const [reviewNotes, setReviewNotes] = useState('');
  const [loading, setLoading] = useState(false);
  const [actionSuccess, setActionSuccess] = useState('');

  const loadApps = async () => {
    try {
      const res = await api.get('/api/applications');
      setApplications(res.data);
    } catch (err) {
      console.error('Error fetching applications:', err);
    }
  };

  useEffect(() => {
    loadApps();
  }, []);

  const handleDecision = async (status: string) => {
    if (!selectedApp) return;
    setLoading(true);
    try {
      await api.put(`/api/applications/${selectedApp.id}`, {
        status,
        reviewer_notes: reviewNotes || `Decision: ${status} recorded by Committee.`
      });
      setActionSuccess(`Application ${selectedApp.application_no} updated to ${status}`);
      setSelectedApp(null);
      setReviewNotes('');
      loadApps();
    } catch (err) {
      console.error('Error reviewing application:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-sm">
        <h1 className="text-xl font-bold text-slate-900 flex items-center gap-2 mb-1">
          <FileCheck className="w-5 h-5 text-emerald-600" />
          <span>Membership Application Scrutiny & Approval Workflow</span>
        </h1>
        <p className="text-xs text-slate-500">
          Verify land holdings, RTC documents, and approve or reject applicant admissions pursuant to Section 16 & Rule 13
        </p>

        {actionSuccess && (
          <div className="mt-4 p-3 rounded-xl bg-emerald-50 text-emerald-800 border border-emerald-200 text-xs font-semibold">
            {actionSuccess}
          </div>
        )}

        <div className="mt-6 overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 text-slate-600 uppercase tracking-wider font-semibold border-b border-slate-200">
              <tr>
                <th className="py-3 px-4">Application No</th>
                <th className="py-3 px-4">Applicant</th>
                <th className="py-3 px-4">Phone</th>
                <th className="py-3 px-4">Village</th>
                <th className="py-3 px-4">Land (Acres)</th>
                <th className="py-3 px-4">Crop</th>
                <th className="py-3 px-4">Applied Date</th>
                <th className="py-3 px-4">Status</th>
                <th className="py-3 px-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {applications.map((app) => (
                <tr key={app.id} className="hover:bg-slate-50/60">
                  <td className="py-3.5 px-4 font-mono font-semibold text-slate-800">{app.application_no}</td>
                  <td className="py-3.5 px-4 font-semibold text-slate-900">{app.applicant_name}</td>
                  <td className="py-3.5 px-4 text-slate-600">{app.applicant_phone}</td>
                  <td className="py-3.5 px-4 text-slate-600">{app.village}</td>
                  <td className="py-3.5 px-4 text-slate-700">{app.land_acres}</td>
                  <td className="py-3.5 px-4 text-slate-700">{app.primary_crop}</td>
                  <td className="py-3.5 px-4 text-slate-500">{app.applied_date}</td>
                  <td className="py-3.5 px-4">
                    <span className={`px-2 py-0.5 rounded-full text-xs font-bold inline-flex items-center gap-1 ${
                      app.status === 'APPROVED' ? 'bg-emerald-100 text-emerald-800' :
                      app.status === 'REJECTED' ? 'bg-rose-100 text-rose-800' :
                      app.status === 'NEEDS_DOCUMENTS' ? 'bg-amber-100 text-amber-800' :
                      'bg-blue-100 text-blue-800'
                    }`}>
                      {app.status}
                    </span>
                  </td>
                  <td className="py-3.5 px-4 text-right">
                    <button
                      onClick={() => {
                        setSelectedApp(app);
                        setReviewNotes(app.reviewer_notes || '');
                      }}
                      className="px-3 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-white font-semibold text-xs shadow-2xs"
                    >
                      Review
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Review Modal */}
      {selectedApp && (
        <div className="fixed inset-0 bg-slate-900/60 backdrop-blur-xs flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-3xl max-w-lg w-full p-6 shadow-2xl border border-slate-200">
            <h3 className="text-base font-bold text-slate-900 mb-2">
              Review Application: {selectedApp.application_no}
            </h3>
            <p className="text-xs text-slate-500 mb-4">
              Applicant: <strong>{selectedApp.applicant_name}</strong> • Village: <strong>{selectedApp.village}</strong> • Land: <strong>{selectedApp.land_acres} Acres</strong>
            </p>

            <div className="space-y-4 text-xs">
              <div>
                <label className="block font-semibold text-slate-700 mb-1">
                  Scrutiny & Committee Review Notes
                </label>
                <textarea
                  rows={3}
                  value={reviewNotes}
                  onChange={(e) => setReviewNotes(e.target.value)}
                  placeholder="Record reasons for decision (e.g. RTC land record verified with Revenue Inspector)..."
                  className="w-full px-3 py-2 border border-slate-300 rounded-xl"
                />
              </div>

              <div className="flex flex-wrap gap-2 pt-2 justify-end">
                <button
                  type="button"
                  onClick={() => setSelectedApp(null)}
                  className="px-3 py-2 text-slate-600 hover:bg-slate-100 rounded-xl font-semibold"
                >
                  Cancel
                </button>
                <button
                  type="button"
                  disabled={loading}
                  onClick={() => handleDecision('NEEDS_DOCUMENTS')}
                  className="px-3 py-2 bg-amber-600 hover:bg-amber-700 text-white rounded-xl font-bold flex items-center gap-1 shadow-sm"
                >
                  <AlertCircle className="w-3.5 h-3.5" />
                  <span>Request Documents</span>
                </button>
                <button
                  type="button"
                  disabled={loading}
                  onClick={() => handleDecision('REJECTED')}
                  className="px-3 py-2 bg-rose-600 hover:bg-rose-700 text-white rounded-xl font-bold flex items-center gap-1 shadow-sm"
                >
                  <XCircle className="w-3.5 h-3.5" />
                  <span>Reject</span>
                </button>
                <button
                  type="button"
                  disabled={loading}
                  onClick={() => handleDecision('APPROVED')}
                  className="px-4 py-2 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl font-bold flex items-center gap-1 shadow-sm"
                >
                  <CheckCircle2 className="w-3.5 h-3.5" />
                  <span>Approve & Admit Member</span>
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

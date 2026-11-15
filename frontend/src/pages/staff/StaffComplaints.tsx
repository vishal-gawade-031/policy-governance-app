import React, { useState, useEffect } from 'react';
import api from '../../services/api';
import { MessageSquare, CheckCircle2, Clock, UserCheck } from 'lucide-react';

export const StaffComplaints: React.FC = () => {
  const [complaints, setComplaints] = useState<any[]>([]);
  const [selectedComp, setSelectedComp] = useState<any>(null);
  const [resolutionText, setResolutionText] = useState('');
  const [assignee, setAssignee] = useState('');
  const [statusVal, setStatusVal] = useState('RESOLVED');
  const [loading, setLoading] = useState(false);

  const loadComplaints = async () => {
    try {
      const res = await api.get('/api/complaints');
      setComplaints(res.data);
    } catch (err) {
      console.error('Error fetching complaints:', err);
    }
  };

  useEffect(() => {
    loadComplaints();
  }, []);

  const handleUpdate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedComp) return;
    setLoading(true);
    try {
      await api.put(`/api/complaints/${selectedComp.id}`, {
        status: statusVal,
        assigned_to: assignee || selectedComp.assigned_to,
        resolution: resolutionText || selectedComp.resolution
      });
      setSelectedComp(null);
      setResolutionText('');
      loadComplaints();
    } catch (err) {
      console.error('Error updating complaint:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-sm">
        <h1 className="text-xl font-bold text-slate-900 flex items-center gap-2 mb-1">
          <MessageSquare className="w-5 h-5 text-emerald-600" />
          <span>Grievance Redressal Management Console</span>
        </h1>
        <p className="text-xs text-slate-500">
          Inquire into farmer grievances, assign responsible staff, and record official resolution orders
        </p>

        <div className="mt-6 overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 text-slate-600 uppercase tracking-wider font-semibold border-b border-slate-200">
              <tr>
                <th className="py-3 px-4">Grievance No</th>
                <th className="py-3 px-4">Complainant</th>
                <th className="py-3 px-4">Category</th>
                <th className="py-3 px-4">Description</th>
                <th className="py-3 px-4">Status</th>
                <th className="py-3 px-4">Assigned To</th>
                <th className="py-3 px-4">Resolution</th>
                <th className="py-3 px-4 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {complaints.map((c) => (
                <tr key={c.id} className="hover:bg-slate-50/60">
                  <td className="py-3.5 px-4 font-mono font-bold text-slate-800">{c.complaint_no}</td>
                  <td className="py-3.5 px-4 font-semibold text-slate-900">{c.complainant_name}</td>
                  <td className="py-3.5 px-4 text-slate-600">{c.category}</td>
                  <td className="py-3.5 px-4 text-slate-700 max-w-xs">{c.description}</td>
                  <td className="py-3.5 px-4">
                    <span className={`px-2 py-0.5 rounded-full text-xs font-bold inline-flex items-center gap-1 ${
                      c.status === 'RESOLVED' ? 'bg-emerald-100 text-emerald-800' : 'bg-amber-100 text-amber-800'
                    }`}>
                      {c.status}
                    </span>
                  </td>
                  <td className="py-3.5 px-4 text-slate-600">{c.assigned_to || 'Unassigned'}</td>
                  <td className="py-3.5 px-4 text-slate-600 italic max-w-xs truncate">{c.resolution || 'Pending'}</td>
                  <td className="py-3.5 px-4 text-right">
                    <button
                      onClick={() => {
                        setSelectedComp(c);
                        setAssignee(c.assigned_to || 'Asha Hegde (Secretary)');
                        setStatusVal(c.status);
                        setResolutionText(c.resolution || '');
                      }}
                      className="px-3 py-1 bg-slate-900 hover:bg-slate-800 text-white rounded-lg font-semibold text-xs shadow-2xs"
                    >
                      Update
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {selectedComp && (
        <div className="fixed inset-0 bg-slate-900/60 backdrop-blur-xs flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 shadow-2xl border border-slate-200">
            <h3 className="text-base font-bold text-slate-900 mb-2">
              Update Grievance: {selectedComp.complaint_no}
            </h3>
            <p className="text-xs text-slate-500 mb-4">
              Complainant: <strong>{selectedComp.complainant_name}</strong> • Category: <strong>{selectedComp.category}</strong>
            </p>

            <form onSubmit={handleUpdate} className="space-y-4 text-xs">
              <div>
                <label className="block font-semibold text-slate-700 mb-1">Status</label>
                <select
                  value={statusVal}
                  onChange={(e) => setStatusVal(e.target.value)}
                  className="w-full px-3 py-2 border border-slate-300 rounded-xl"
                >
                  <option value="UNDER_REVIEW">UNDER_REVIEW</option>
                  <option value="IN_PROGRESS">IN_PROGRESS</option>
                  <option value="RESOLVED">RESOLVED</option>
                  <option value="CLOSED">CLOSED</option>
                </select>
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">Assigned Officer</label>
                <input
                  type="text"
                  value={assignee}
                  onChange={(e) => setAssignee(e.target.value)}
                  className="w-full px-3 py-2 border border-slate-300 rounded-xl"
                />
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">Resolution Summary</label>
                <textarea
                  rows={3}
                  value={resolutionText}
                  onChange={(e) => setResolutionText(e.target.value)}
                  placeholder="Record resolution details..."
                  className="w-full px-3 py-2 border border-slate-300 rounded-xl"
                />
              </div>

              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setSelectedComp(null)}
                  className="px-4 py-2 text-slate-600 hover:bg-slate-100 rounded-xl font-semibold"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={loading}
                  className="px-5 py-2 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl font-bold shadow-sm"
                >
                  Save Updates
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

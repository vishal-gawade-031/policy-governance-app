import React, { useState, useEffect } from 'react';
import api from '../../services/api';
import { useAuth } from '../../hooks/useAuth';
import { FileText, PlusCircle, CheckCircle2, Clock, AlertCircle, XCircle } from 'lucide-react';

export const FarmerApplications: React.FC = () => {
  const { user } = useAuth();
  const [applications, setApplications] = useState<any[]>([]);
  const [showModal, setShowModal] = useState(false);
  const [formData, setFormData] = useState({
    applicant_name: user?.full_name || '',
    applicant_phone: '',
    village: '',
    land_acres: 2.0,
    primary_crop: 'Paddy',
    society_id: user?.society_id || 'SOC001'
  });
  const [loading, setLoading] = useState(false);
  const [successMsg, setSuccessMsg] = useState('');

  const loadApplications = async () => {
    try {
      const [appRes, memRes] = await Promise.all([
        api.get('/api/applications'),
        api.get('/api/members'),
      ]);
      setApplications(appRes.data);
      if (memRes.data.length > 0) {
        const m = memRes.data[0];
        setFormData((prev) => ({
          ...prev,
          applicant_name: prev.applicant_name || m.name || user?.full_name || '',
          village: prev.village || m.village || '',
          land_acres: m.land_acres ?? prev.land_acres,
          primary_crop: m.primary_crop || prev.primary_crop,
          society_id: m.society_id || user?.society_id || 'SOC001',
        }));
      }
    } catch (err) {
      console.error('Error fetching applications:', err);
    }
  };

  useEffect(() => {
    loadApplications();
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      await api.post('/api/applications', formData);
      setSuccessMsg('Membership application submitted successfully!');
      setShowModal(false);
      loadApplications();
    } catch (err) {
      console.error('Error creating application:', err);
    } finally {
      setLoading(false);
    }
  };

  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'APPROVED':
        return <span className="px-2.5 py-1 rounded-full text-xs font-bold bg-emerald-100 text-emerald-800 flex items-center gap-1"><CheckCircle2 className="w-3.5 h-3.5" /> Approved</span>;
      case 'NEEDS_DOCUMENTS':
        return <span className="px-2.5 py-1 rounded-full text-xs font-bold bg-amber-100 text-amber-800 flex items-center gap-1"><AlertCircle className="w-3.5 h-3.5" /> Needs Documents</span>;
      case 'REJECTED':
        return <span className="px-2.5 py-1 rounded-full text-xs font-bold bg-rose-100 text-rose-800 flex items-center gap-1"><XCircle className="w-3.5 h-3.5" /> Rejected</span>;
      default:
        return <span className="px-2.5 py-1 rounded-full text-xs font-bold bg-blue-100 text-blue-800 flex items-center gap-1"><Clock className="w-3.5 h-3.5" /> Pending Review</span>;
    }
  };

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-sm">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <h1 className="text-xl font-bold text-slate-900 flex items-center gap-2">
              <FileText className="w-5 h-5 text-emerald-600" />
              <span>Membership Applications & Requests</span>
            </h1>
            <p className="text-xs text-slate-500 mt-1">
              Submit new admission forms and track review status by the Society Committee
            </p>
          </div>
          <button
            onClick={() => setShowModal(true)}
            className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-semibold text-xs transition-all shadow-sm"
          >
            <PlusCircle className="w-4 h-4" />
            <span>New Application</span>
          </button>
        </div>

        {successMsg && (
          <div className="mt-4 p-3 rounded-xl bg-emerald-50 text-emerald-800 border border-emerald-200 text-xs font-semibold">
            {successMsg}
          </div>
        )}

        {/* Required Documents Guide */}
        <div className="mt-6 p-4 rounded-xl bg-blue-50/70 border border-blue-200/80 text-xs text-blue-900">
          <span className="font-bold block mb-1">Checklist of Mandatory Documents Required for Admission (Rule 13):</span>
          <p className="text-blue-700 leading-relaxed">
            1. Proof of Agricultural Land Holding (RTC Pahani) • 2. Aadhaar Identity Card • 3. Passport Size Photograph • 4. Declaration of Non-Disqualification under Section 17.
          </p>
        </div>

        {/* Table of Applications */}
        <div className="mt-6 overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 text-slate-600 uppercase tracking-wider font-semibold border-b border-slate-200">
              <tr>
                <th className="py-3 px-4">Application No</th>
                <th className="py-3 px-4">Applicant Name</th>
                <th className="py-3 px-4">Village</th>
                <th className="py-3 px-4">Land (Acres)</th>
                <th className="py-3 px-4">Crop</th>
                <th className="py-3 px-4">Applied Date</th>
                <th className="py-3 px-4">Status</th>
                <th className="py-3 px-4">Reviewer Remarks</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {applications.map((app) => (
                <tr key={app.id} className="hover:bg-slate-50/60">
                  <td className="py-3.5 px-4 font-mono font-semibold text-slate-800">{app.application_no}</td>
                  <td className="py-3.5 px-4 font-medium text-slate-900">{app.applicant_name}</td>
                  <td className="py-3.5 px-4 text-slate-600">{app.village}</td>
                  <td className="py-3.5 px-4 text-slate-700">{app.land_acres}</td>
                  <td className="py-3.5 px-4 text-slate-700">{app.primary_crop}</td>
                  <td className="py-3.5 px-4 text-slate-500">{app.applied_date}</td>
                  <td className="py-3.5 px-4">{getStatusBadge(app.status)}</td>
                  <td className="py-3.5 px-4 text-slate-600 max-w-xs truncate">{app.reviewer_notes || 'Under scrutiny'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Modal Dialog for Application */}
      {showModal && (
        <div className="fixed inset-0 bg-slate-900/60 backdrop-blur-xs flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-3xl max-w-lg w-full p-6 shadow-2xl border border-slate-200">
            <h3 className="text-base font-bold text-slate-900 mb-4">
              Submit Cooperative Membership Application
            </h3>
            <form onSubmit={handleSubmit} className="space-y-4 text-xs">
              <div>
                <label className="block font-semibold text-slate-700 mb-1">Applicant Full Name</label>
                <input
                  type="text"
                  required
                  value={formData.applicant_name}
                  onChange={(e) => setFormData({ ...formData, applicant_name: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-300 rounded-xl"
                />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Phone Number</label>
                  <input
                    type="text"
                    required
                    value={formData.applicant_phone}
                    onChange={(e) => setFormData({ ...formData, applicant_phone: e.target.value })}
                    className="w-full px-3 py-2 border border-slate-300 rounded-xl"
                  />
                </div>
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Village / Town</label>
                  <input
                    type="text"
                    required
                    value={formData.village}
                    onChange={(e) => setFormData({ ...formData, village: e.target.value })}
                    className="w-full px-3 py-2 border border-slate-300 rounded-xl"
                  />
                </div>
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Land Holding (Acres)</label>
                  <input
                    type="number"
                    step="0.1"
                    required
                    value={formData.land_acres}
                    onChange={(e) => setFormData({ ...formData, land_acres: parseFloat(e.target.value) })}
                    className="w-full px-3 py-2 border border-slate-300 rounded-xl"
                  />
                </div>
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Primary Crop</label>
                  <input
                    type="text"
                    required
                    value={formData.primary_crop}
                    onChange={(e) => setFormData({ ...formData, primary_crop: e.target.value })}
                    className="w-full px-3 py-2 border border-slate-300 rounded-xl"
                  />
                </div>
              </div>

              <div className="p-3 bg-slate-50 rounded-xl text-slate-500 text-[11px]">
                By submitting, the applicant certifies they are competent to contract and hold agricultural land in the society's area of operation.
              </div>

              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowModal(false)}
                  className="px-4 py-2 text-slate-600 hover:bg-slate-100 rounded-xl font-semibold"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={loading}
                  className="px-5 py-2 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl font-bold shadow-sm"
                >
                  {loading ? 'Submitting...' : 'Submit Application'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

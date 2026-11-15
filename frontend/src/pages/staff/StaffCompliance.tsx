import React, { useState, useEffect } from 'react';
import api from '../../services/api';
import { CheckSquare, AlertTriangle, CheckCircle2, Clock, XCircle, Filter, Sparkles } from 'lucide-react';

export const StaffCompliance: React.FC = () => {
  const [data, setData] = useState<any>(null);
  const [filter, setFilter] = useState('ALL');
  const [selectedCheck, setSelectedCheck] = useState<any>(null);
  const [evidenceDoc, setEvidenceDoc] = useState('');
  const [evalStatus, setEvalStatus] = useState('PASS');
  const [loading, setLoading] = useState(false);
  const [msg, setMsg] = useState('');

  const loadCompliance = async () => {
    try {
      const res = await api.get('/api/compliance');
      setData(res.data);
    } catch (err) {
      console.error('Error fetching compliance data:', err);
    }
  };

  useEffect(() => {
    loadCompliance();
  }, []);

  const handleRunCheck = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedCheck) return;
    setLoading(true);
    try {
      await api.post('/api/compliance/check', {
        society_id: selectedCheck.society_id,
        requirement_id: selectedCheck.requirement_id,
        status: evalStatus,
        evidence_document: evidenceDoc || 'verified_statutory_evidence.pdf',
        remarks: `Compliance evaluation conducted on ${new Date().toLocaleDateString()}`
      });
      setMsg(`Requirement check updated successfully to ${evalStatus}!`);
      setSelectedCheck(null);
      setEvidenceDoc('');
      loadCompliance();
    } catch (err) {
      console.error('Error evaluating check:', err);
    } finally {
      setLoading(false);
    }
  };

  const checks = data?.checks || [];
  const filteredChecks = filter === 'ALL' ? checks : checks.filter((c: any) => c.status === filter);
  const summary = data?.summary || { total_checks: 0, passed: 0, needs_review: 0, missing: 0, compliance_rate_percent: 0 };

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-sm">
        <h1 className="text-xl font-bold text-slate-900 flex items-center gap-2 mb-1">
          <CheckSquare className="w-5 h-5 text-emerald-600" />
          <span>Statutory Compliance Checklist & Verification Engine</span>
        </h1>
        <p className="text-xs text-slate-500">
          Rule-based compliance tracking combining Legal Evidence + Configured Rules + Document Proof under Karnataka Co-operative Societies Act, 1959
        </p>

        {/* Summary Metric Ribbon */}
        <div className="mt-6 grid grid-cols-2 sm:grid-cols-5 gap-3">
          <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 text-center">
            <span className="text-xs text-slate-500 block">Total Checks</span>
            <span className="text-xl font-bold text-slate-900">{summary.total_checks}</span>
          </div>
          <div className="p-4 rounded-xl bg-emerald-50 border border-emerald-200 text-center">
            <span className="text-xs text-emerald-700 block">Passed</span>
            <span className="text-xl font-bold text-emerald-800">{summary.passed}</span>
          </div>
          <div className="p-4 rounded-xl bg-amber-50 border border-amber-200 text-center">
            <span className="text-xs text-amber-700 block">Needs Review</span>
            <span className="text-xl font-bold text-amber-800">{summary.needs_review}</span>
          </div>
          <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-center">
            <span className="text-xs text-rose-700 block">Missing Proof</span>
            <span className="text-xl font-bold text-rose-800">{summary.missing}</span>
          </div>
          <div className="p-4 rounded-xl bg-blue-50 border border-blue-200 text-center col-span-2 sm:col-span-1">
            <span className="text-xs text-blue-700 block">Internal Compliance %</span>
            <span className="text-xl font-bold text-blue-800">{summary.compliance_rate_percent}%</span>
          </div>
        </div>

        {msg && (
          <div className="mt-4 p-3 rounded-xl bg-emerald-50 text-emerald-800 border border-emerald-200 text-xs font-semibold">
            {msg}
          </div>
        )}

        {/* Filter Pills */}
        <div className="mt-6 flex flex-wrap gap-2 text-xs font-semibold">
          {['ALL', 'PASS', 'NEEDS_REVIEW', 'MISSING'].map((f) => (
            <button
              key={f}
              onClick={() => setFilter(f)}
              className={`px-3 py-1.5 rounded-xl border transition-all ${
                filter === f
                  ? 'bg-slate-900 text-white border-slate-900 shadow-xs'
                  : 'bg-white text-slate-600 border-slate-200 hover:bg-slate-50'
              }`}
            >
              {f.replace('_', ' ')}
            </button>
          ))}
        </div>

        {/* Checks Table */}
        <div className="mt-4 overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 text-slate-600 uppercase tracking-wider font-semibold border-b border-slate-200">
              <tr>
                <th className="py-3 px-4">Code</th>
                <th className="py-3 px-4">Category</th>
                <th className="py-3 px-4">Statutory Requirement</th>
                <th className="py-3 px-4">Legal Reference</th>
                <th className="py-3 px-4">Status</th>
                <th className="py-3 px-4">Evidence Document</th>
                <th className="py-3 px-4 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {filteredChecks.map((c: any) => (
                <tr key={c.id} className="hover:bg-slate-50/60">
                  <td className="py-3.5 px-4 font-mono font-semibold text-slate-800">{c.requirement_code}</td>
                  <td className="py-3.5 px-4 font-semibold text-slate-700">{c.category}</td>
                  <td className="py-3.5 px-4 font-medium text-slate-900 max-w-xs">{c.title}</td>
                  <td className="py-3.5 px-4 text-slate-500 font-mono text-[11px]">{c.legal_reference}</td>
                  <td className="py-3.5 px-4">
                    <span className={`px-2.5 py-1 rounded-full text-xs font-bold inline-flex items-center gap-1 ${
                      c.status === 'PASS' ? 'bg-emerald-100 text-emerald-800' :
                      c.status === 'NEEDS_REVIEW' ? 'bg-amber-100 text-amber-800' :
                      'bg-rose-100 text-rose-800'
                    }`}>
                      {c.status}
                    </span>
                  </td>
                  <td className="py-3.5 px-4 text-slate-600 font-mono text-[11px]">
                    {c.evidence_document || <span className="text-slate-400 italic">None attached</span>}
                  </td>
                  <td className="py-3.5 px-4 text-right">
                    <button
                      onClick={() => {
                        setSelectedCheck(c);
                        setEvidenceDoc(c.evidence_document || '');
                        setEvalStatus(c.status);
                      }}
                      className="px-3 py-1.5 rounded-lg bg-emerald-700 hover:bg-emerald-600 text-white font-semibold text-xs shadow-2xs"
                    >
                      Run Check
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Compliance Issues Tracker */}
      <div className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-sm">
        <h3 className="text-base font-bold text-slate-900 mb-1 flex items-center gap-2">
          <AlertTriangle className="w-5 h-5 text-amber-500" />
          <span>Active Compliance Issues & Action Plans</span>
        </h3>
        <p className="text-xs text-slate-500 mb-4">
          Remediation tracking for statutory deficiencies identified during internal reviews or audits
        </p>

        <div className="space-y-3">
          {data?.issues?.map((issue: any) => (
            <div key={issue.id} className="p-4 rounded-xl border border-slate-200 bg-slate-50/70 text-xs flex flex-col md:flex-row md:items-center justify-between gap-3">
              <div>
                <div className="flex items-center gap-2 mb-1">
                  <span className="font-mono font-bold text-slate-800">{issue.issue_code}</span>
                  <span className="px-2 py-0.5 rounded bg-slate-200 text-slate-700 font-semibold text-[10px]">
                    {issue.category}
                  </span>
                  <span className={`px-2 py-0.5 rounded font-bold text-[10px] ${
                    issue.severity === 'HIGH' ? 'bg-rose-100 text-rose-800' : 'bg-amber-100 text-amber-800'
                  }`}>
                    {issue.severity} RISK
                  </span>
                </div>
                <p className="text-slate-900 font-medium">{issue.description}</p>
                <div className="mt-1 text-slate-500 text-[11px]">
                  Assigned To: <strong>{issue.assigned_to || 'Unassigned'}</strong> • Due Date: <strong>{issue.due_date}</strong>
                </div>
              </div>

              <div className="flex items-center gap-2 shrink-0">
                <span className={`px-2.5 py-1 rounded-full font-bold text-xs ${
                  issue.status === 'RESOLVED' ? 'bg-emerald-100 text-emerald-800' : 'bg-blue-100 text-blue-800'
                }`}>
                  {issue.status}
                </span>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Modal for Running / Updating Check */}
      {selectedCheck && (
        <div className="fixed inset-0 bg-slate-900/60 backdrop-blur-xs flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-3xl max-w-lg w-full p-6 shadow-2xl border border-slate-200">
            <h3 className="text-base font-bold text-slate-900 mb-2">
              Statutory Compliance Check: {selectedCheck.requirement_code}
            </h3>
            <p className="text-xs text-slate-600 mb-4">{selectedCheck.title}</p>
            <div className="p-3 bg-slate-50 rounded-xl border border-slate-200 text-xs mb-4">
              <span className="font-semibold block text-slate-700">Legal Reference:</span>
              <span className="text-slate-600">{selectedCheck.legal_reference}</span>
            </div>

            <form onSubmit={handleRunCheck} className="space-y-4 text-xs">
              <div>
                <label className="block font-semibold text-slate-700 mb-1">Compliance Status</label>
                <select
                  value={evalStatus}
                  onChange={(e) => setEvalStatus(e.target.value)}
                  className="w-full px-3 py-2 border border-slate-300 rounded-xl"
                >
                  <option value="PASS">PASS — Verified with supporting documents</option>
                  <option value="NEEDS_REVIEW">NEEDS_REVIEW — Document draft or pending seal</option>
                  <option value="MISSING">MISSING — Statutory evidence not uploaded</option>
                </select>
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">Evidence Document Name</label>
                <input
                  type="text"
                  value={evidenceDoc}
                  onChange={(e) => setEvidenceDoc(e.target.value)}
                  placeholder="e.g. agm_minutes_verified_signed.pdf"
                  className="w-full px-3 py-2 border border-slate-300 rounded-xl"
                />
              </div>

              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setSelectedCheck(null)}
                  className="px-4 py-2 text-slate-600 hover:bg-slate-100 rounded-xl font-semibold"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={loading}
                  className="px-5 py-2 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl font-bold shadow-sm"
                >
                  {loading ? 'Evaluating...' : 'Commit Evaluation'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

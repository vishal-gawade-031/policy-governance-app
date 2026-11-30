import React, { useState, useEffect } from 'react';
import {
  ShieldCheck, BarChart3, Sliders, Download, CheckCircle2, XCircle,
  Landmark, Plus, RefreshCw, AlertTriangle
} from 'lucide-react';
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Legend
} from 'recharts';
import api from '../../services/api';
import { CropLoanApplication, ScaleOfFinanceRule } from '../../types';

export const AdminCropLoans: React.FC = () => {
  const [tab, setTab] = useState<'approvals' | 'analytics' | 'rules'>('approvals');
  const [applications, setApplications] = useState<CropLoanApplication[]>([]);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [detail, setDetail] = useState<any>(null);
  const [analytics, setAnalytics] = useState<any>(null);
  const [rules, setRules] = useState<ScaleOfFinanceRule[]>([]);
  const [banner, setBanner] = useState<{ type: 'success' | 'error'; text: string } | null>(null);

  // Officer Decision Form
  const [sanctionedAmt, setSanctionedAmt] = useState('85000');
  const [interestRate, setInterestRate] = useState('12.0');
  const [repaymentMonths, setRepaymentMonths] = useState('12');
  const [repaymentCond, setRepaymentCond] = useState('Repayment within 12 months post-harvest as per KCC norms.');
  const [remarks, setRemarks] = useState('');

  // Scale of Finance Form
  const [ruleForm, setRuleForm] = useState({
    district: 'Mandya',
    crop_type: 'Paddy',
    season: 'Kharif',
    base_amount_per_acre: '25000',
    irrigation_bonus_percent: '10',
    kcc_input_component_percent: '15',
    contingency_percent: '5',
    max_acreage_cap: '10',
    rule_version: 'SOF-2026.2',
    effective_from: '2026-04-01',
    source_reference: 'District Level Technical Committee (DLTC) Karnataka',
  });

  const loadAll = async (focusId?: string) => {
    try {
      const [appsRes, anaRes, rulesRes] = await Promise.all([
        api.get<CropLoanApplication[]>('/api/crop-loans/applications'),
        api.get('/api/crop-loans/analytics'),
        api.get<ScaleOfFinanceRule[]>('/api/crop-loans/scale-of-finance'),
      ]);
      setApplications(appsRes.data);
      setAnalytics(anaRes.data);
      setRules(rulesRes.data);

      const target =
        focusId ||
        selectedId ||
        appsRes.data.find((a) => a.status === 'Recommended for Approval')?.application_id ||
        appsRes.data[0]?.application_id ||
        null;
      if (target) {
        setSelectedId(target);
        await loadDetail(target);
      }
    } catch (err) {
      console.error('Error loading admin crop loan portal:', err);
    }
  };

  const loadDetail = async (appId: string) => {
    const res = await api.get(`/api/crop-loans/applications/${appId}`);
    setDetail(res.data);
    const app = res.data.application;
    setSanctionedAmt(String(app.recommended_amount || app.requested_amount || 50000));
  };

  useEffect(() => {
    loadAll();
  }, []);

  const handleDecision = async (decision: 'APPROVED' | 'REJECTED') => {
    if (!selectedId) return;
    setBanner(null);
    try {
      await api.post(`/api/crop-loans/applications/${selectedId}/decision`, {
        decision,
        sanctioned_amount: decision === 'APPROVED' ? parseFloat(sanctionedAmt) || 0 : 0,
        interest_rate: parseFloat(interestRate) || 12.0,
        repayment_period_months: parseInt(repaymentMonths, 10) || 12,
        repayment_conditions: repaymentCond,
        approval_remarks: remarks || `${decision} by Authorized Officer.`,
      });
      setBanner({
        type: 'success',
        text: `Application ${selectedId} ${decision === 'APPROVED' ? 'APPROVED & Sanction Letter PDF generated' : 'REJECTED'}.`,
      });
      await loadAll(selectedId);
    } catch (err: any) {
      setBanner({ type: 'error', text: err?.response?.data?.detail || 'Decision action failed.' });
    }
  };

  const handleDisburse = async () => {
    if (!selectedId) return;
    setBanner(null);
    try {
      const res = await api.post(`/api/crop-loans/applications/${selectedId}/disburse`);
      setBanner({
        type: 'success',
        text: `SIMULATED Credit ₹${res.data.simulated_loan_credit.toLocaleString('en-IN')} posted to ${res.data.account_number_masked}. New Demo Balance: ₹${res.data.new_demo_balance.toLocaleString('en-IN')}`,
      });
      await loadAll(selectedId);
    } catch (err: any) {
      setBanner({ type: 'error', text: err?.response?.data?.detail || 'Simulated disbursement failed.' });
    }
  };

  const handleCreateRule = async (e: React.FormEvent) => {
    e.preventDefault();
    setBanner(null);
    try {
      await api.post('/api/crop-loans/scale-of-finance', {
        ...ruleForm,
        base_amount_per_acre: parseFloat(ruleForm.base_amount_per_acre) || 20000,
        irrigation_bonus_percent: parseFloat(ruleForm.irrigation_bonus_percent) || 10,
        kcc_input_component_percent: parseFloat(ruleForm.kcc_input_component_percent) || 15,
        contingency_percent: parseFloat(ruleForm.contingency_percent) || 5,
        max_acreage_cap: parseFloat(ruleForm.max_acreage_cap) || 10,
        is_active: true,
      });
      setBanner({ type: 'success', text: `Scale of Finance rule (${ruleForm.rule_version}) added.` });
      await loadAll();
    } catch (err: any) {
      setBanner({ type: 'error', text: err?.response?.data?.detail || 'Failed to add rule.' });
    }
  };

  const downloadBlob = async (url: string, filename: string) => {
    const res = await api.get(url, { responseType: 'blob' });
    const blobUrl = window.URL.createObjectURL(new Blob([res.data]));
    const a = document.createElement('a');
    a.href = blobUrl;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    window.URL.revokeObjectURL(blobUrl);
  };

  const app: CropLoanApplication | null = detail?.application || null;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-gradient-to-r from-slate-950 via-slate-900 to-emerald-950 rounded-3xl p-6 text-white flex flex-col md:flex-row md:items-center justify-between gap-4 border border-slate-800">
        <div>
          <span className="text-[11px] font-bold uppercase tracking-wider px-2.5 py-1 rounded-full bg-emerald-500/20 text-emerald-300 border border-emerald-500/30 inline-block mb-2">
            Authorized Officer & Registrar Crop Loan Central
          </span>
          <h1 className="text-2xl font-bold">Loan Approvals, Scale of Finance & Analytics</h1>
          <p className="text-xs text-slate-300 mt-1">
            AI never approves or rejects loans automatically. Authorized officers review verified applications, confirm sanctioned amounts, and configure official DLTC lending rules.
          </p>
        </div>
        <button
          onClick={() => loadAll(selectedId || undefined)}
          className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-semibold flex items-center gap-1.5 border border-slate-700 cursor-pointer self-start"
        >
          <RefreshCw className="w-4 h-4 text-emerald-400" />
          <span>Refresh Data</span>
        </button>
      </div>

      {/* Tab Switcher */}
      <div className="flex flex-wrap gap-2">
        <button
          onClick={() => setTab('approvals')}
          className={`px-4 py-2.5 rounded-xl text-xs font-bold flex items-center gap-1.5 cursor-pointer border ${
            tab === 'approvals' ? 'bg-slate-900 text-white border-slate-900' : 'bg-white text-slate-700 border-slate-200'
          }`}
        >
          <ShieldCheck className="w-4 h-4" />
          <span>Authorized Loan Approvals ({applications.length})</span>
        </button>
        <button
          onClick={() => setTab('analytics')}
          className={`px-4 py-2.5 rounded-xl text-xs font-bold flex items-center gap-1.5 cursor-pointer border ${
            tab === 'analytics' ? 'bg-slate-900 text-white border-slate-900' : 'bg-white text-slate-700 border-slate-200'
          }`}
        >
          <BarChart3 className="w-4 h-4" />
          <span>Admin Loan Analytics</span>
        </button>
        <button
          onClick={() => setTab('rules')}
          className={`px-4 py-2.5 rounded-xl text-xs font-bold flex items-center gap-1.5 cursor-pointer border ${
            tab === 'rules' ? 'bg-slate-900 text-white border-slate-900' : 'bg-white text-slate-700 border-slate-200'
          }`}
        >
          <Sliders className="w-4 h-4" />
          <span>Scale of Finance Rules ({rules.length})</span>
        </button>
      </div>

      {banner && (
        <div
          className={`p-4 rounded-2xl border text-xs font-semibold flex items-center gap-2 ${
            banner.type === 'success' ? 'bg-emerald-50 border-emerald-200 text-emerald-800' : 'bg-red-50 border-red-200 text-red-700'
          }`}
        >
          {banner.type === 'success' ? <CheckCircle2 className="w-4 h-4" /> : <AlertTriangle className="w-4 h-4" />}
          <span>{banner.text}</span>
        </div>
      )}

      {/* TAB 1: AUTHORIZED LOAN APPROVALS */}
      {tab === 'approvals' && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="bg-white rounded-2xl border border-slate-200 p-4 space-y-2.5 h-fit">
            <h2 className="text-sm font-bold text-slate-900">Applications for Review</h2>
            {applications.map((item) => (
              <button
                key={item.application_id}
                onClick={() => {
                  setSelectedId(item.application_id);
                  loadDetail(item.application_id);
                }}
                className={`w-full text-left p-3 rounded-xl border text-xs cursor-pointer ${
                  selectedId === item.application_id ? 'bg-emerald-50 border-emerald-400' : 'bg-white border-slate-200'
                }`}
              >
                <div className="flex items-center justify-between">
                  <span className="font-bold text-slate-900">{item.application_id}</span>
                  <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-slate-100 text-slate-700">
                    {item.status}
                  </span>
                </div>
                <div className="font-medium text-slate-700 mt-1">{item.applicant_name}</div>
                <div className="text-[11px] text-slate-500">
                  {item.district} • {item.crop_type} • Rec: ₹{item.recommended_amount.toLocaleString('en-IN')}
                </div>
              </button>
            ))}
          </div>

          <div className="lg:col-span-2 space-y-5">
            {!app || !detail ? (
              <div className="bg-white rounded-2xl border border-slate-200 p-10 text-center text-sm text-slate-400">
                Select an application on the left to review and sanction.
              </div>
            ) : (
              <>
                <div className="bg-white rounded-2xl border border-slate-200 p-5 space-y-4">
                  <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-3">
                    <div>
                      <h2 className="text-lg font-bold text-slate-900">
                        {app.application_id} — {app.applicant_name}
                      </h2>
                      <p className="text-xs text-slate-500">
                        {app.village}, {app.taluk}, {app.district} • Sy No: {app.survey_number} • Field Check: {app.field_verification_status}
                      </p>
                    </div>
                    <div className="flex flex-wrap gap-2">
                      {app.has_sanction_letter && (
                        <button
                          onClick={() =>
                            downloadBlob(
                              `/api/crop-loans/applications/${app.application_id}/sanction-letter`,
                              `Sanction_Letter_${app.application_id}.pdf`
                            )
                          }
                          className="px-3 py-1.5 rounded-xl bg-emerald-600 text-white text-xs font-bold flex items-center gap-1 cursor-pointer"
                        >
                          <Download className="w-3.5 h-3.5" />
                          <span>Sanction Letter PDF</span>
                        </button>
                      )}
                      {app.status === 'Approved' && (
                        <button
                          onClick={handleDisburse}
                          className="px-3 py-1.5 rounded-xl bg-amber-600 text-white text-xs font-bold flex items-center gap-1 cursor-pointer"
                        >
                          <Landmark className="w-3.5 h-3.5" />
                          <span>Simulate Disbursement</span>
                        </button>
                      )}
                    </div>
                  </div>

                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
                    <div className="p-3 rounded-xl bg-slate-50">
                      <div className="text-slate-500">Requested</div>
                      <div className="font-bold text-slate-900">₹{app.requested_amount.toLocaleString('en-IN')}</div>
                    </div>
                    <div className="p-3 rounded-xl bg-indigo-50">
                      <div className="text-indigo-700">Recommended</div>
                      <div className="font-bold text-indigo-900">₹{app.recommended_amount.toLocaleString('en-IN')}</div>
                    </div>
                    <div className="p-3 rounded-xl bg-emerald-50">
                      <div className="text-emerald-700">Sanctioned</div>
                      <div className="font-bold text-emerald-900">₹{app.sanctioned_amount.toLocaleString('en-IN')}</div>
                    </div>
                    <div className="p-3 rounded-xl bg-teal-50">
                      <div className="text-teal-700">Disbursed</div>
                      <div className="font-bold text-teal-900">₹{app.disbursed_amount.toLocaleString('en-IN')}</div>
                    </div>
                  </div>

                  {app.field_verification_notes && (
                    <div className="p-3 rounded-xl bg-slate-50 border border-slate-200 text-xs text-slate-700">
                      <strong>Staff Field Verification Notes:</strong> {app.field_verification_notes}
                    </div>
                  )}
                </div>

                {/* Officer Sanction Decision Panel */}
                {app.status !== 'Disbursed' && (
                  <div className="bg-white rounded-2xl border border-slate-200 p-5 space-y-4">
                    <h3 className="text-sm font-bold text-slate-900">
                      Society Manager / Authorized Officer Sanction Decision
                    </h3>
                    <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 text-xs">
                      <div>
                        <label className="block font-semibold text-slate-700 mb-1">Sanctioned Amount (INR)</label>
                        <input
                          type="number"
                          min="0"
                          step="500"
                          value={sanctionedAmt}
                          onChange={(e) => setSanctionedAmt(e.target.value)}
                          className="w-full px-3 py-2 rounded-xl border border-slate-300 font-bold"
                        />
                      </div>
                      <div>
                        <label className="block font-semibold text-slate-700 mb-1">Interest Rate (% p.a.)</label>
                        <input
                          type="number"
                          step="0.1"
                          value={interestRate}
                          onChange={(e) => setInterestRate(e.target.value)}
                          className="w-full px-3 py-2 rounded-xl border border-slate-300"
                        />
                      </div>
                      <div>
                        <label className="block font-semibold text-slate-700 mb-1">Repayment Tenure (Months)</label>
                        <input
                          type="number"
                          min="1"
                          value={repaymentMonths}
                          onChange={(e) => setRepaymentMonths(e.target.value)}
                          className="w-full px-3 py-2 rounded-xl border border-slate-300"
                        />
                      </div>
                      <div className="sm:col-span-3">
                        <label className="block font-semibold text-slate-700 mb-1">Repayment Conditions</label>
                        <input
                          type="text"
                          value={repaymentCond}
                          onChange={(e) => setRepaymentCond(e.target.value)}
                          className="w-full px-3 py-2 rounded-xl border border-slate-300"
                        />
                      </div>
                      <div className="sm:col-span-3">
                        <label className="block font-semibold text-slate-700 mb-1">Official Approval / Rejection Remarks</label>
                        <textarea
                          rows={2}
                          value={remarks}
                          onChange={(e) => setRemarks(e.target.value)}
                          placeholder="Record statutory sanction rationale..."
                          className="w-full px-3 py-2 rounded-xl border border-slate-300"
                        />
                      </div>
                    </div>

                    <div className="flex flex-wrap gap-3">
                      <button
                        type="button"
                        onClick={() => handleDecision('APPROVED')}
                        className="px-4 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs flex items-center gap-1.5 cursor-pointer"
                      >
                        <CheckCircle2 className="w-4 h-4" />
                        <span>Approve & Generate Sanction Letter</span>
                      </button>
                      <button
                        type="button"
                        onClick={() => handleDecision('REJECTED')}
                        className="px-4 py-2.5 rounded-xl bg-red-600 hover:bg-red-700 text-white font-bold text-xs flex items-center gap-1.5 cursor-pointer"
                      >
                        <XCircle className="w-4 h-4" />
                        <span>Reject Application</span>
                      </button>
                    </div>
                  </div>
                )}

                {/* Audit Trail */}
                {detail.audit_logs && detail.audit_logs.length > 0 && (
                  <div className="bg-white rounded-2xl border border-slate-200 p-5 space-y-2.5">
                    <h3 className="text-sm font-bold text-slate-900">Immutable Loan Audit Log</h3>
                    <div className="space-y-2 max-h-56 overflow-y-auto text-xs">
                      {detail.audit_logs.map((lg: any) => (
                        <div key={lg.id} className="p-2.5 rounded-xl bg-slate-50 border border-slate-200/70 flex items-center justify-between gap-2">
                          <div>
                            <span className="font-bold text-slate-800">{lg.action}</span>
                            <span className="text-slate-500 ml-2">
                              by {lg.actor_email} ({lg.actor_role})
                            </span>
                            {lg.new_status && (
                              <span className="ml-2 text-emerald-700 font-semibold">
                                {lg.previous_status ? `${lg.previous_status} → ` : ''}{lg.new_status}
                              </span>
                            )}
                          </div>
                          <span className="text-[10px] text-slate-400">
                            {lg.created_at ? new Date(lg.created_at).toLocaleString() : ''}
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </>
            )}
          </div>
        </div>
      )}

      {/* TAB 2: ADMIN ANALYTICS */}
      {tab === 'analytics' && analytics && (
        <div className="space-y-6">
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="bg-white rounded-2xl border border-slate-200 p-5">
              <div className="text-xs text-slate-500 font-semibold">Total Applications</div>
              <div className="text-2xl font-bold text-slate-900 mt-1">{analytics.summary.total_applications}</div>
              <div className="text-[11px] text-slate-400">
                Pending: {analytics.summary.pending_applications} | Approved: {analytics.summary.approved_applications} | Rejected: {analytics.summary.rejected_applications}
              </div>
            </div>
            <div className="bg-white rounded-2xl border border-slate-200 p-5">
              <div className="text-xs text-slate-500 font-semibold">Total Requested Amount</div>
              <div className="text-2xl font-bold text-slate-900 mt-1">
                ₹{analytics.summary.total_requested_amount.toLocaleString('en-IN')}
              </div>
            </div>
            <div className="bg-white rounded-2xl border border-slate-200 p-5">
              <div className="text-xs text-slate-500 font-semibold">Total Sanctioned Amount</div>
              <div className="text-2xl font-bold text-emerald-700 mt-1">
                ₹{analytics.summary.total_sanctioned_amount.toLocaleString('en-IN')}
              </div>
            </div>
            <div className="bg-white rounded-2xl border border-slate-200 p-5">
              <div className="text-xs text-slate-500 font-semibold">Total Disbursed (Simulated)</div>
              <div className="text-2xl font-bold text-amber-700 mt-1">
                ₹{analytics.summary.total_disbursed_amount.toLocaleString('en-IN')}
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="bg-white rounded-2xl border border-slate-200 p-5">
              <h3 className="text-sm font-bold text-slate-900 mb-4">Crop-wise Loan Demand vs Sanctioned (INR)</h3>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={analytics.crop_wise_stats}>
                    <XAxis dataKey="crop" tick={{ fontSize: 11 }} />
                    <YAxis tick={{ fontSize: 11 }} />
                    <Tooltip />
                    <Legend />
                    <Bar dataKey="requested_amount" name="Requested" fill="#64748b" radius={[4, 4, 0, 0]} />
                    <Bar dataKey="sanctioned_amount" name="Sanctioned" fill="#059669" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="bg-white rounded-2xl border border-slate-200 p-5">
              <h3 className="text-sm font-bold text-slate-900 mb-4">District-wise Sanctioned & Disbursed (INR)</h3>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={analytics.district_wise_stats}>
                    <XAxis dataKey="district" tick={{ fontSize: 11 }} />
                    <YAxis tick={{ fontSize: 11 }} />
                    <Tooltip />
                    <Legend />
                    <Bar dataKey="sanctioned_amount" name="Sanctioned" fill="#0284c7" radius={[4, 4, 0, 0]} />
                    <Bar dataKey="disbursed_amount" name="Disbursed" fill="#d97706" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-2xl border border-slate-200 p-5">
            <h3 className="text-sm font-bold text-slate-900 mb-3">Monthly Processing Statistics</h3>
            <table className="w-full text-left text-xs border-collapse">
              <thead>
                <tr className="border-b border-slate-200 text-slate-500">
                  <th className="py-2">Month</th>
                  <th className="py-2">Total Applications</th>
                  <th className="py-2">Approved / Disbursed</th>
                  <th className="py-2">Sanctioned Total</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {analytics.monthly_stats.map((m: any) => (
                  <tr key={m.month}>
                    <td className="py-2.5 font-bold">{m.month}</td>
                    <td className="py-2.5">{m.applications}</td>
                    <td className="py-2.5 text-emerald-700 font-semibold">{m.approved}</td>
                    <td className="py-2.5 font-bold">₹{m.sanctioned_amount.toLocaleString('en-IN')}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* TAB 3: SCALE OF FINANCE RULES */}
      {tab === 'rules' && (
        <div className="space-y-6">
          <form onSubmit={handleCreateRule} className="bg-white rounded-2xl border border-slate-200 p-5 space-y-4">
            <h2 className="text-sm font-bold text-slate-900">Configure Official Scale of Finance Rule Version</h2>
            <div className="grid grid-cols-1 sm:grid-cols-4 gap-3 text-xs">
              <input
                type="text"
                required
                placeholder="District"
                value={ruleForm.district}
                onChange={(e) => setRuleForm({ ...ruleForm, district: e.target.value })}
                className="px-3 py-2 rounded-xl border border-slate-300"
              />
              <input
                type="text"
                required
                placeholder="Crop Type"
                value={ruleForm.crop_type}
                onChange={(e) => setRuleForm({ ...ruleForm, crop_type: e.target.value })}
                className="px-3 py-2 rounded-xl border border-slate-300"
              />
              <input
                type="number"
                required
                placeholder="Base INR / Acre"
                value={ruleForm.base_amount_per_acre}
                onChange={(e) => setRuleForm({ ...ruleForm, base_amount_per_acre: e.target.value })}
                className="px-3 py-2 rounded-xl border border-slate-300"
              />
              <input
                type="text"
                required
                placeholder="Rule Version (e.g. SOF-2026.2)"
                value={ruleForm.rule_version}
                onChange={(e) => setRuleForm({ ...ruleForm, rule_version: e.target.value })}
                className="px-3 py-2 rounded-xl border border-slate-300"
              />
              <input
                type="text"
                required
                placeholder="Effective From (YYYY-MM-DD)"
                value={ruleForm.effective_from}
                onChange={(e) => setRuleForm({ ...ruleForm, effective_from: e.target.value })}
                className="px-3 py-2 rounded-xl border border-slate-300"
              />
              <input
                type="text"
                required
                placeholder="Official Source Reference"
                value={ruleForm.source_reference}
                onChange={(e) => setRuleForm({ ...ruleForm, source_reference: e.target.value })}
                className="sm:col-span-2 px-3 py-2 rounded-xl border border-slate-300"
              />
              <button
                type="submit"
                className="px-4 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold flex items-center justify-center gap-1.5 cursor-pointer"
              >
                <Plus className="w-4 h-4" />
                <span>Add Scale Rule</span>
              </button>
            </div>
          </form>

          <div className="bg-white rounded-2xl border border-slate-200 p-5 overflow-x-auto">
            <h3 className="text-sm font-bold text-slate-900 mb-3">Active District & Crop Scale of Finance Table</h3>
            <table className="w-full text-left text-xs border-collapse">
              <thead>
                <tr className="border-b border-slate-200 text-slate-500">
                  <th className="py-2 pr-3">District</th>
                  <th className="py-2 pr-3">Crop</th>
                  <th className="py-2 pr-3">Season</th>
                  <th className="py-2 pr-3">Base Rate / Acre</th>
                  <th className="py-2 pr-3">Irrigation %</th>
                  <th className="py-2 pr-3">KCC + Cont %</th>
                  <th className="py-2 pr-3">Version</th>
                  <th className="py-2">Effective From</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {rules.map((r) => (
                  <tr key={r.id}>
                    <td className="py-2.5 pr-3 font-bold text-slate-800">{r.district}</td>
                    <td className="py-2.5 pr-3">{r.crop_type}</td>
                    <td className="py-2.5 pr-3">{r.season}</td>
                    <td className="py-2.5 pr-3 font-bold text-emerald-700">₹{r.base_amount_per_acre.toLocaleString('en-IN')}</td>
                    <td className="py-2.5 pr-3">{r.irrigation_bonus_percent}%</td>
                    <td className="py-2.5 pr-3">{r.kcc_input_component_percent + r.contingency_percent}%</td>
                    <td className="py-2.5 pr-3 font-mono">{r.rule_version}</td>
                    <td className="py-2.5 text-slate-500">{r.effective_from}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
};

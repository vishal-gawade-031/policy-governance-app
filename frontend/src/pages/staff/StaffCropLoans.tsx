import React, { useState, useEffect } from 'react';
import {
  FileCheck2, Search, Eye, CheckCircle2, AlertTriangle, Edit3,
  Calculator, Landmark, RefreshCw, Download, ShieldAlert, Send
} from 'lucide-react';
import api from '../../services/api';
import { CropLoanApplication } from '../../types';

export const StaffCropLoans: React.FC = () => {
  const [applications, setApplications] = useState<CropLoanApplication[]>([]);
  const [statusFilter, setStatusFilter] = useState('ALL');
  const [search, setSearch] = useState('');
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [detail, setDetail] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [banner, setBanner] = useState<{ type: 'success' | 'error'; text: string } | null>(null);

  // Staff Review Form
  const [reviewStatus, setReviewStatus] = useState('Under Verification');
  const [fieldStatus, setFieldStatus] = useState('Verified');
  const [fieldNotes, setFieldNotes] = useState('');
  const [staffRemarks, setStaffRemarks] = useState('');

  // Inline OCR Correction
  const [editingExtId, setEditingExtId] = useState<number | null>(null);
  const [ocrForm, setOcrForm] = useState({
    extracted_name: '',
    extracted_survey_no: '',
    extracted_land_area: '',
    extracted_crop: '',
    review_reason: '',
  });

  const loadList = async (focusId?: string) => {
    setLoading(true);
    try {
      const params: any = {};
      if (statusFilter !== 'ALL') params.status = statusFilter;
      if (search.trim()) params.search = search.trim();
      const res = await api.get<CropLoanApplication[]>('/api/crop-loans/applications', { params });
      setApplications(res.data);
      const next = focusId || selectedId || (res.data[0]?.application_id ?? null);
      if (next) {
        setSelectedId(next);
        await loadDetail(next);
      } else {
        setDetail(null);
      }
    } catch (err) {
      console.error('Error loading staff crop loans:', err);
    } finally {
      setLoading(false);
    }
  };

  const loadDetail = async (appId: string) => {
    try {
      const res = await api.get(`/api/crop-loans/applications/${appId}`);
      setDetail(res.data);
      const app = res.data.application;
      setReviewStatus(
        ['Under Verification', 'Documents Required', 'Field Verification Pending', 'Recommended for Approval', 'Rejected'].includes(app.status)
          ? app.status
          : 'Under Verification'
      );
      setFieldStatus(app.field_verification_status || 'Pending');
      setFieldNotes(app.field_verification_notes || '');
      setStaffRemarks(app.staff_remarks || '');
    } catch (err) {
      console.error('Error loading detail:', err);
    }
  };

  useEffect(() => {
    loadList();
  }, [statusFilter]);

  const startEditOCR = (ext: any) => {
    setEditingExtId(ext.id);
    setOcrForm({
      extracted_name: ext.extracted_name || '',
      extracted_survey_no: ext.extracted_survey_no || '',
      extracted_land_area: ext.extracted_land_area ? String(ext.extracted_land_area) : '',
      extracted_crop: ext.extracted_crop || '',
      review_reason: ext.review_reason || '',
    });
  };

  const saveOCRCorrection = async (extId: number) => {
    setBanner(null);
    try {
      await api.put(`/api/crop-loans/extractions/${extId}/correct`, {
        extracted_name: ocrForm.extracted_name,
        extracted_survey_no: ocrForm.extracted_survey_no,
        extracted_land_area: ocrForm.extracted_land_area ? parseFloat(ocrForm.extracted_land_area) : null,
        extracted_crop: ocrForm.extracted_crop,
        review_reason: ocrForm.review_reason,
      });
      setEditingExtId(null);
      setBanner({ type: 'success', text: 'OCR extraction manually corrected and verification refreshed.' });
      if (selectedId) await loadDetail(selectedId);
    } catch (err: any) {
      setBanner({ type: 'error', text: err?.response?.data?.detail || 'Failed to save OCR correction.' });
    }
  };

  const handleRunVerification = async (notifyMissing: boolean) => {
    if (!selectedId) return;
    setBanner(null);
    try {
      const res = await api.post(`/api/crop-loans/applications/${selectedId}/verify-ocr?notify_if_missing=${notifyMissing}`);
      setBanner({
        type: 'success',
        text: `AI Verification Report updated: ${res.data.overall_status}${notifyMissing && res.data.missing_documents.length ? ' (Missing doc SMS sent)' : ''}.`,
      });
      await loadList(selectedId);
    } catch (err: any) {
      setBanner({ type: 'error', text: err?.response?.data?.detail || 'Verification failed.' });
    }
  };

  const handleRecalculate = async () => {
    if (!selectedId) return;
    try {
      const res = await api.post(`/api/crop-loans/applications/${selectedId}/recalculate`);
      setBanner({
        type: 'success',
        text: `Eligibility recalculated (${res.data.rule_version}): Indicative Eligible ₹${res.data.indicative_eligible_amount.toLocaleString('en-IN')}`,
      });
      await loadList(selectedId);
    } catch (err: any) {
      setBanner({ type: 'error', text: err?.response?.data?.detail || 'Calculation failed.' });
    }
  };

  const handleSaveReview = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedId) return;
    setBanner(null);
    try {
      await api.put(`/api/crop-loans/applications/${selectedId}/staff-review`, {
        status: reviewStatus,
        field_verification_status: fieldStatus,
        field_verification_notes: fieldNotes,
        staff_remarks: staffRemarks,
      });
      setBanner({ type: 'success', text: `Application ${selectedId} updated to '${reviewStatus}'.` });
      await loadList(selectedId);
    } catch (err: any) {
      setBanner({ type: 'error', text: err?.response?.data?.detail || 'Failed to update staff verification.' });
    }
  };

  const handleCreateDemoAccountForFarmer = async (userId: number, fullName: string) => {
    try {
      await api.post(`/api/crop-loans/demo-bank/account?target_user_id=${userId}`, {
        account_holder_name: fullName,
        initial_demo_balance: 5000,
      });
      setBanner({ type: 'success', text: 'Demo Bank Account opened for farmer (Balance ₹5,000).' });
      if (selectedId) await loadDetail(selectedId);
    } catch (err: any) {
      setBanner({ type: 'error', text: err?.response?.data?.detail || 'Could not create demo account.' });
    }
  };

  const handleSimulateDisbursement = async () => {
    if (!selectedId) return;
    setBanner(null);
    try {
      const res = await api.post(`/api/crop-loans/applications/${selectedId}/disburse`);
      setBanner({
        type: 'success',
        text: `SIMULATED Disbursement Complete! Prev: ₹${res.data.previous_demo_balance.toLocaleString('en-IN')} + Credit: ₹${res.data.simulated_loan_credit.toLocaleString('en-IN')} = New Demo Balance: ₹${res.data.new_demo_balance.toLocaleString('en-IN')} (Txn: ${res.data.transaction_id})`,
      });
      await loadList(selectedId);
    } catch (err: any) {
      setBanner({ type: 'error', text: err?.response?.data?.detail || 'Simulated disbursement failed.' });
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
      <div className="bg-slate-900 rounded-3xl p-6 text-white flex flex-col md:flex-row md:items-center justify-between gap-4 border border-slate-800">
        <div>
          <span className="text-[11px] font-bold uppercase tracking-wider px-2.5 py-1 rounded-full bg-emerald-500/20 text-emerald-300 border border-emerald-500/30 inline-block mb-2">
            Cooperative Society Staff Verification Desk
          </span>
          <h1 className="text-2xl font-bold">Crop Loan Document & Field Verification</h1>
          <p className="text-xs text-slate-300 mt-1">
            Inspect uploaded farmer documents, verify AI OCR extractions, record field inspections, and recommend applications to the Authorized Officer.
          </p>
        </div>
        <button
          onClick={() => loadList(selectedId || undefined)}
          className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-semibold flex items-center gap-1.5 border border-slate-700 cursor-pointer self-start"
        >
          <RefreshCw className="w-4 h-4 text-emerald-400" />
          <span>Refresh Queue</span>
        </button>
      </div>

      {banner && (
        <div
          className={`p-4 rounded-2xl border text-xs font-semibold flex items-center gap-2 ${
            banner.type === 'success'
              ? 'bg-emerald-50 border-emerald-200 text-emerald-800'
              : 'bg-red-50 border-red-200 text-red-700'
          }`}
        >
          {banner.type === 'success' ? <CheckCircle2 className="w-4 h-4 shrink-0" /> : <AlertTriangle className="w-4 h-4 shrink-0" />}
          <span>{banner.text}</span>
        </div>
      )}

      {/* Filters */}
      <div className="bg-white rounded-2xl border border-slate-200 p-4 flex flex-wrap items-center gap-3">
        <div className="flex-1 min-w-[220px] relative">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && loadList()}
            placeholder="Search by Application ID, Farmer Name, Village, Survey No..."
            className="w-full pl-9 pr-3 py-2 rounded-xl border border-slate-300 text-xs"
          />
        </div>
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="px-3 py-2 rounded-xl border border-slate-300 text-xs bg-white font-semibold"
        >
          <option value="ALL">All Statuses</option>
          <option value="Submitted">Submitted</option>
          <option value="Under Verification">Under Verification</option>
          <option value="Documents Required">Documents Required</option>
          <option value="Field Verification Pending">Field Verification Pending</option>
          <option value="Recommended for Approval">Recommended for Approval</option>
          <option value="Approved">Approved (Ready to Disburse)</option>
          <option value="Disbursed">Disbursed</option>
          <option value="Rejected">Rejected</option>
        </select>
        <button
          onClick={() => loadList()}
          className="px-4 py-2 rounded-xl bg-slate-900 hover:bg-slate-800 text-white text-xs font-bold cursor-pointer"
        >
          Apply Filter
        </button>
      </div>

      {/* Main Split View */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Queue List */}
        <div className="bg-white rounded-2xl border border-slate-200 p-4 space-y-2.5 h-fit">
          <h2 className="text-sm font-bold text-slate-900">Applications Queue ({applications.length})</h2>
          {loading ? (
            <div className="text-xs text-slate-400 py-8 text-center">Loading applications...</div>
          ) : applications.length === 0 ? (
            <div className="text-xs text-slate-500 py-8 text-center">No matching crop loan applications.</div>
          ) : (
            applications.map((item) => (
              <button
                key={item.application_id}
                onClick={() => {
                  setSelectedId(item.application_id);
                  loadDetail(item.application_id);
                }}
                className={`w-full text-left p-3 rounded-xl border text-xs transition-all cursor-pointer ${
                  selectedId === item.application_id
                    ? 'bg-emerald-50/70 border-emerald-400 shadow-2xs'
                    : 'bg-white border-slate-200 hover:border-slate-300'
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="font-bold text-slate-900">{item.application_id}</span>
                  <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-slate-100 text-slate-700">
                    {item.status}
                  </span>
                </div>
                <div className="font-medium text-slate-700 mt-1">{item.applicant_name}</div>
                <div className="text-slate-500 text-[11px] mt-0.5">
                  {item.district} • {item.crop_type} ({item.cultivated_area_acres} ac) • Req: ₹{item.requested_amount.toLocaleString('en-IN')}
                </div>
              </button>
            ))
          )}
        </div>

        {/* Selected Application Inspection */}
        <div className="lg:col-span-2 space-y-5">
          {!app || !detail ? (
            <div className="bg-white rounded-2xl border border-slate-200 p-10 text-center text-sm text-slate-400">
              Select a crop loan application to review documents, OCR extraction, and field verification.
            </div>
          ) : (
            <>
              {/* Farmer Summary */}
              <div className="bg-white rounded-2xl border border-slate-200 p-5 space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-3">
                  <div>
                    <h2 className="text-lg font-bold text-slate-900">
                      {app.application_id} — {app.applicant_name}
                    </h2>
                    <p className="text-xs text-slate-500">
                      Sy No: {app.survey_number} | {app.village}, {app.taluk}, {app.district} | Aadhaar: {app.aadhaar_masked || 'Not provided'}
                    </p>
                  </div>
                  <span className="text-xs font-bold px-3 py-1 rounded-full bg-emerald-100 text-emerald-800">
                    {app.status}
                  </span>
                </div>

                <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
                  <div className="p-2.5 rounded-xl bg-slate-50">
                    <div className="text-slate-500">Crop & Area</div>
                    <div className="font-bold text-slate-900">{app.crop_type} ({app.cultivated_area_acres} ac)</div>
                  </div>
                  <div className="p-2.5 rounded-xl bg-slate-50">
                    <div className="text-slate-500">Requested</div>
                    <div className="font-bold text-slate-900">₹{app.requested_amount.toLocaleString('en-IN')}</div>
                  </div>
                  <div className="p-2.5 rounded-xl bg-indigo-50">
                    <div className="text-indigo-700">Indicative Eligible</div>
                    <div className="font-bold text-indigo-900">₹{app.indicative_eligible_amount.toLocaleString('en-IN')}</div>
                  </div>
                  <div className="p-2.5 rounded-xl bg-emerald-50">
                    <div className="text-emerald-700">Recommended / Sanctioned</div>
                    <div className="font-bold text-emerald-900">
                      ₹{(app.sanctioned_amount > 0 ? app.sanctioned_amount : app.recommended_amount).toLocaleString('en-IN')}
                    </div>
                  </div>
                </div>
              </div>

              {/* AI Document Intelligence & Manual OCR Correction */}
              <div className="bg-white rounded-2xl border border-slate-200 p-5 space-y-4">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div>
                    <h3 className="text-sm font-bold text-slate-900 flex items-center gap-1.5">
                      <FileCheck2 className="w-4 h-4 text-emerald-600" />
                      <span>AI Document Verification & OCR Extraction Review</span>
                    </h3>
                    <p className="text-[11px] text-amber-700 font-medium mt-0.5">
                      Advisory Only: OCR values are NOT legally verified facts. Flagged/uncertain fields require human verification.
                    </p>
                  </div>
                  <div className="flex flex-wrap gap-2">
                    <button
                      type="button"
                      onClick={() => handleRunVerification(true)}
                      className="px-3 py-1.5 rounded-xl bg-amber-600 hover:bg-amber-700 text-white text-xs font-bold cursor-pointer"
                    >
                      Verify & Notify if Missing
                    </button>
                    <button
                      type="button"
                      onClick={handleRecalculate}
                      className="px-3 py-1.5 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs font-bold flex items-center gap-1 cursor-pointer"
                    >
                      <Calculator className="w-3.5 h-3.5" />
                      <span>Recalculate</span>
                    </button>
                  </div>
                </div>

                {/* Verification Report Box */}
                {detail.verification && (
                  <div className="p-3.5 rounded-xl bg-slate-50 border border-slate-200 space-y-2 text-xs">
                    <div className="flex items-center justify-between">
                      <span className="font-bold text-slate-800">
                        Verification Status: {detail.verification.overall_status}
                      </span>
                      <span className="text-[11px] font-semibold text-slate-600">
                        Confidence: {Math.round((detail.verification.confidence_score || 0) * 100)}%
                      </span>
                    </div>
                    {detail.verification.missing_documents?.length > 0 && (
                      <div className="text-amber-800 font-medium">
                        Missing Documents: {detail.verification.missing_documents.map((m: any) => m.label).join(', ')}
                      </div>
                    )}
                    {detail.verification.mismatches?.length > 0 && (
                      <div className="text-red-700 space-y-1">
                        {detail.verification.mismatches.map((mm: any, idx: number) => (
                          <div key={idx}>
                            • Mismatch [{mm.severity}] {mm.field}: Form="{mm.application_value}" vs OCR="{mm.extracted_value}"
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                )}

                {/* Uploaded Docs + Extractions */}
                <div className="space-y-3">
                  {(detail.documents || []).length === 0 ? (
                    <div className="text-xs text-slate-400 py-3">No documents uploaded by farmer yet.</div>
                  ) : (
                    detail.documents.map((doc: any) => {
                      const ext = (detail.extraction_results || []).find((e: any) => e.loan_document_id === doc.id);
                      const isEditing = ext && editingExtId === ext.id;
                      return (
                        <div key={doc.id} className="p-3.5 rounded-xl border border-slate-200 bg-white space-y-2 text-xs">
                          <div className="flex items-center justify-between gap-2">
                            <div>
                              <span className="font-bold uppercase text-emerald-700">{doc.document_type.replace('_', ' ')}</span>
                              <span className="text-slate-500 ml-2">{doc.file_name}</span>
                            </div>
                            <div className="flex items-center gap-2">
                              {ext && (
                                <span
                                  className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${
                                    ext.needs_human_review ? 'bg-amber-100 text-amber-800' : 'bg-emerald-100 text-emerald-800'
                                  }`}
                                >
                                  OCR: {Math.round((ext.confidence_score || 0) * 100)}% ({ext.ocr_engine})
                                </span>
                              )}
                              <button
                                type="button"
                                onClick={() => downloadBlob(`/api/crop-loans/documents/${doc.id}/preview`, doc.file_name)}
                                className="px-2 py-1 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold flex items-center gap-1 cursor-pointer"
                              >
                                <Eye className="w-3.5 h-3.5" />
                                <span>Preview</span>
                              </button>
                              {ext && !isEditing && (
                                <button
                                  type="button"
                                  onClick={() => startEditOCR(ext)}
                                  className="px-2 py-1 rounded-lg bg-blue-50 hover:bg-blue-100 text-blue-700 font-semibold flex items-center gap-1 cursor-pointer"
                                >
                                  <Edit3 className="w-3.5 h-3.5" />
                                  <span>Correct OCR</span>
                                </button>
                              )}
                            </div>
                          </div>

                          {ext && !isEditing && (
                            <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 pt-1 text-[11px] text-slate-600">
                              <div><strong>Name:</strong> {ext.extracted_name || '—'}</div>
                              <div><strong>Survey No:</strong> {ext.extracted_survey_no || '—'}</div>
                              <div><strong>Area:</strong> {ext.extracted_land_area ?? '—'}</div>
                              <div><strong>Crop:</strong> {ext.extracted_crop || '—'}</div>
                              <div className="col-span-full text-slate-500 italic">{ext.review_reason}</div>
                            </div>
                          )}

                          {ext && isEditing && (
                            <div className="p-3 rounded-xl bg-blue-50/50 border border-blue-200 space-y-2">
                              <div className="font-bold text-blue-900">Manual Staff OCR Correction</div>
                              <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
                                <input
                                  type="text"
                                  placeholder="Corrected Name"
                                  value={ocrForm.extracted_name}
                                  onChange={(e) => setOcrForm({ ...ocrForm, extracted_name: e.target.value })}
                                  className="px-2.5 py-1.5 rounded-lg border border-slate-300 bg-white"
                                />
                                <input
                                  type="text"
                                  placeholder="Survey Number"
                                  value={ocrForm.extracted_survey_no}
                                  onChange={(e) => setOcrForm({ ...ocrForm, extracted_survey_no: e.target.value })}
                                  className="px-2.5 py-1.5 rounded-lg border border-slate-300 bg-white"
                                />
                                <input
                                  type="number"
                                  step="0.1"
                                  placeholder="Area (Acres)"
                                  value={ocrForm.extracted_land_area}
                                  onChange={(e) => setOcrForm({ ...ocrForm, extracted_land_area: e.target.value })}
                                  className="px-2.5 py-1.5 rounded-lg border border-slate-300 bg-white"
                                />
                                <input
                                  type="text"
                                  placeholder="Crop Type"
                                  value={ocrForm.extracted_crop}
                                  onChange={(e) => setOcrForm({ ...ocrForm, extracted_crop: e.target.value })}
                                  className="px-2.5 py-1.5 rounded-lg border border-slate-300 bg-white"
                                />
                              </div>
                              <div className="flex gap-2">
                                <button
                                  type="button"
                                  onClick={() => saveOCRCorrection(ext.id)}
                                  className="px-3 py-1.5 rounded-lg bg-blue-600 text-white font-bold cursor-pointer"
                                >
                                  Save Correction
                                </button>
                                <button
                                  type="button"
                                  onClick={() => setEditingExtId(null)}
                                  className="px-3 py-1.5 rounded-lg bg-white border border-slate-300 text-slate-600 font-semibold cursor-pointer"
                                >
                                  Cancel
                                </button>
                              </div>
                            </div>
                          )}
                        </div>
                      );
                    })
                  )}
                </div>
              </div>

              {/* Staff Field Verification & Recommendation Form */}
              {!['Approved', 'Disbursed'].includes(app.status) && (
                <form onSubmit={handleSaveReview} className="bg-white rounded-2xl border border-slate-200 p-5 space-y-4">
                  <h3 className="text-sm font-bold text-slate-900">Record Field Verification & Verification Status</h3>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
                    <div>
                      <label className="block font-semibold text-slate-700 mb-1">Next Application Status</label>
                      <select
                        value={reviewStatus}
                        onChange={(e) => setReviewStatus(e.target.value)}
                        className="w-full px-3 py-2 rounded-xl border border-slate-300 bg-white font-semibold"
                      >
                        <option value="Under Verification">Under Verification</option>
                        <option value="Documents Required">Documents Required (Requests missing docs)</option>
                        <option value="Field Verification Pending">Field Verification Pending</option>
                        <option value="Recommended for Approval">Recommended for Approval</option>
                        <option value="Rejected">Rejected</option>
                      </select>
                    </div>
                    <div>
                      <label className="block font-semibold text-slate-700 mb-1">Field Inspection Result</label>
                      <select
                        value={fieldStatus}
                        onChange={(e) => setFieldStatus(e.target.value)}
                        className="w-full px-3 py-2 rounded-xl border border-slate-300 bg-white font-semibold"
                      >
                        <option value="Pending">Pending</option>
                        <option value="Verified">Verified (Standing Crop & Boundary OK)</option>
                        <option value="Issue Found">Issue Found</option>
                      </select>
                    </div>
                    <div className="sm:col-span-2">
                      <label className="block font-semibold text-slate-700 mb-1">Field Verification Notes</label>
                      <input
                        type="text"
                        value={fieldNotes}
                        onChange={(e) => setFieldNotes(e.target.value)}
                        placeholder="e.g. Inspected Survey No 142/2A, standing paddy crop irrigated via canal."
                        className="w-full px-3 py-2 rounded-xl border border-slate-300"
                      />
                    </div>
                    <div className="sm:col-span-2">
                      <label className="block font-semibold text-slate-700 mb-1">Staff Remarks / Missing Doc Request</label>
                      <textarea
                        rows={2}
                        value={staffRemarks}
                        onChange={(e) => setStaffRemarks(e.target.value)}
                        placeholder="Enter verification summary or note to farmer..."
                        className="w-full px-3 py-2 rounded-xl border border-slate-300"
                      />
                    </div>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-[11px] text-slate-500">
                      Final approval/sanctioning requires Society Manager / Authorized Officer.
                    </span>
                    <button
                      type="submit"
                      className="px-4 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs flex items-center gap-1.5 cursor-pointer"
                    >
                      <Send className="w-3.5 h-3.5" />
                      <span>Submit Verification Update</span>
                    </button>
                  </div>
                </form>
              )}

              {/* Simulated Demo Disbursement Card for Approved Loans */}
              {['Approved', 'Disbursement Pending', 'Disbursed'].includes(app.status) && (
                <div className="bg-amber-50/70 rounded-2xl border border-amber-300 p-5 space-y-3">
                  <div className="flex items-center justify-between">
                    <div>
                      <span className="text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded bg-amber-200 text-amber-900 inline-flex items-center gap-1">
                        <ShieldAlert className="w-3 h-3" /> DEMO / SIMULATION DISBURSEMENT MODULE
                      </span>
                      <h3 className="text-sm font-bold text-slate-900 mt-1">
                        Sanctioned Loan Credit Simulation (Not a Real Bank Transfer)
                      </h3>
                    </div>
                    {app.has_sanction_letter && (
                      <button
                        type="button"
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
                  </div>

                  {detail.farmer_demo_account ? (
                    <div className="p-3 rounded-xl bg-white border border-amber-200 text-xs flex flex-wrap items-center justify-between gap-3">
                      <div>
                        <div className="font-bold text-slate-800">
                          Demo Account: {detail.farmer_demo_account.account_number_masked} ({detail.farmer_demo_account.bank_name})
                        </div>
                        <div className="text-slate-600">
                          Current Demo Balance: <strong>₹{detail.farmer_demo_account.demo_balance.toLocaleString('en-IN')}</strong> | Sanctioned Amount: <strong>₹{app.sanctioned_amount.toLocaleString('en-IN')}</strong>
                        </div>
                      </div>
                      {app.status !== 'Disbursed' ? (
                        <button
                          type="button"
                          onClick={handleSimulateDisbursement}
                          className="px-4 py-2 rounded-xl bg-amber-600 hover:bg-amber-700 text-white font-bold text-xs flex items-center gap-1.5 cursor-pointer"
                        >
                          <Landmark className="w-4 h-4" />
                          <span>Initiate Simulated Disbursement</span>
                        </button>
                      ) : (
                        detail.disbursement?.transaction_id && (
                          <button
                            type="button"
                            onClick={() =>
                              downloadBlob(
                                `/api/crop-loans/demo-bank/transactions/${detail.disbursement.transaction_id}/receipt`,
                                `DEMO_Receipt_${detail.disbursement.transaction_id}.pdf`
                              )
                            }
                            className="px-3 py-2 rounded-xl bg-slate-900 text-white font-bold text-xs flex items-center gap-1.5 cursor-pointer"
                          >
                            <Download className="w-3.5 h-3.5" />
                            <span>DEMO Receipt PDF ({detail.disbursement.transaction_id})</span>
                          </button>
                        )
                      )}
                    </div>
                  ) : (
                    <div className="p-3 rounded-xl bg-white border border-amber-200 text-xs flex items-center justify-between">
                      <span className="text-slate-600">Farmer has not opened a Fictional Demo Bank Account yet.</span>
                      <button
                        type="button"
                        onClick={() => handleCreateDemoAccountForFarmer(app.user_id, app.applicant_name)}
                        className="px-3 py-1.5 rounded-xl bg-amber-600 text-white font-bold cursor-pointer"
                      >
                        Create Demo Account (₹5,000)
                      </button>
                    </div>
                  )}
                </div>
              )}
            </>
          )}
        </div>
      </div>
    </div>
  );
};

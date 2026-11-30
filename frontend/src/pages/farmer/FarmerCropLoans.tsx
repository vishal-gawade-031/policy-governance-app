import React, { useState, useEffect } from 'react';
import {
  Sprout, Plus, Upload, CheckCircle2, AlertTriangle,
  Download, Calculator, IndianRupee, Eye, Bell, RefreshCw, Percent, Lock
} from 'lucide-react';
import api from '../../services/api';
import { useAuth } from '../../hooks/useAuth';
import { CropLoanApplication } from '../../types';

const DOC_SLOTS = [
  { key: 'aadhaar_card', label: '1. Aadhaar Card', required: true },
  { key: 'rtc_pahani', label: '2. RTC / Pahani', required: true },
  { key: 'mutation_document', label: '3. Mutation Document', required: true },
  { key: 'bank_passbook', label: '4. Bank Passbook', required: true },
  { key: 'crop_details', label: '5. Crop Details', required: true },
  { key: 'other', label: '6. Other Supporting Docs', required: false },
];

const STATUS_BADGE: Record<string, string> = {
  'Submitted': 'bg-slate-100 text-slate-700 border-slate-200',
  'Under Verification': 'bg-blue-50 text-blue-700 border-blue-200',
  'Documents Required': 'bg-amber-50 text-amber-800 border-amber-300',
  'Field Verification Pending': 'bg-purple-50 text-purple-700 border-purple-200',
  'Recommended for Approval': 'bg-indigo-50 text-indigo-700 border-indigo-200',
  'Approved': 'bg-emerald-50 text-emerald-700 border-emerald-200',
  'Rejected': 'bg-red-50 text-red-700 border-red-200',
  'Disbursement Pending': 'bg-teal-50 text-teal-700 border-teal-200',
  'Disbursed': 'bg-emerald-600 text-white border-emerald-700',
};

const MAX_LOAN_PER_ACRE = 100000;
const FIXED_INTEREST_RATE = 12; // 12% per annum

export const FarmerCropLoans: React.FC = () => {
  const { user } = useAuth();
  const [memberProfile, setMemberProfile] = useState<any>(null);
  const [applications, setApplications] = useState<CropLoanApplication[]>([]);
  const [selectedAppId, setSelectedAppId] = useState<string | null>(null);
  const [detail, setDetail] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [showApplyForm, setShowApplyForm] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [uploadingSlot, setUploadingSlot] = useState<string | null>(null);
  const [bannerMsg, setBannerMsg] = useState<{ type: 'success' | 'error'; text: string } | null>(null);

  // 12% Interest Calculator state
  const [calcPrincipal, setCalcPrincipal] = useState('100000');
  const [calcMonths, setCalcMonths] = useState('12');

  // Application Form State
  const [form, setForm] = useState({
    applicant_name: user?.full_name?.replace(' (Farmer)', '') || '',
    phone: '',
    aadhaar_number: '',
    society_id: user?.society_id || 'SOC001',
    district: 'Mandya',
    other_district: '',
    taluk: 'Srirangapatna',
    village: '',
    survey_number: '',
    land_area_acres: '1.0',
    crop_type: 'Paddy',
    other_crop_type: '',
    season: 'Kharif',
    cultivated_area_acres: '1.0',
    irrigation_type: 'Irrigated',
    irrigation_source: 'Canal / Borewell',
    existing_loan_amount: '0',
    existing_loan_institution: '',
    requested_amount: '75000',
  });

  const loadAccountLandAndApps = async (focusAppId?: string) => {
    setLoading(true);
    try {
      const [appsRes, memRes] = await Promise.all([
        api.get<CropLoanApplication[]>('/api/crop-loans/applications'),
        api.get('/api/members').catch(() => ({ data: [] })),
      ]);

      const member = Array.isArray(memRes.data) && memRes.data.length > 0 ? memRes.data[0] : null;
      if (member) {
        setMemberProfile(member);
        const acctAcres = Number(member.land_acres) > 0 ? Number(member.land_acres) : 1.0;
        const maxForAcct = acctAcres * MAX_LOAN_PER_ACRE;
        const knownCrops = ['Paddy', 'Sugarcane', 'Ragi', 'Maize', 'Areca Nut', 'Coffee', 'Cotton'];
        const memberCrop = member.primary_crop || 'Paddy';

        setForm((prev) => ({
          ...prev,
          applicant_name: member.name || prev.applicant_name,
          society_id: member.society_id || prev.society_id,
          village: member.village || prev.village,
          land_area_acres: String(acctAcres),
          cultivated_area_acres: String(acctAcres),
          crop_type: knownCrops.includes(memberCrop) ? memberCrop : 'Others',
          other_crop_type: knownCrops.includes(memberCrop) ? '' : memberCrop,
          requested_amount: String(Math.min(Number(prev.requested_amount) || 75000, maxForAcct)),
        }));
      }

      setApplications(appsRes.data);
      const target = focusAppId || selectedAppId || (appsRes.data[0]?.application_id ?? null);
      if (target) {
        setSelectedAppId(target);
        await loadDetail(target);
      } else {
        setDetail(null);
      }
    } catch (err) {
      console.error('Error loading crop loans:', err);
    } finally {
      setLoading(false);
    }
  };

  const loadDetail = async (appId: string) => {
    try {
      const res = await api.get(`/api/crop-loans/applications/${appId}`);
      setDetail(res.data);
      const a = res.data?.application;
      if (a) {
        const amt = a.sanctioned_amount > 0 ? a.sanctioned_amount : a.requested_amount;
        if (amt > 0) setCalcPrincipal(String(amt));
      }
    } catch (err) {
      console.error('Error loading detail:', err);
    }
  };

  useEffect(() => {
    loadAccountLandAndApps();
  }, []);

  const accountLandLocked = Boolean(memberProfile && Number(memberProfile.land_acres) > 0);
  const landAcresNum = Math.max(0, parseFloat(form.land_area_acres) || 0);
  const maxAllowedLoan = Math.round(landAcresNum * MAX_LOAN_PER_ACRE);

  // 12% Interest Calculation values
  const principalNum = Math.max(0, parseFloat(calcPrincipal) || 0);
  const monthsNum = Math.max(1, parseInt(calcMonths, 10) || 12);
  const annualInterest12 = Math.round(principalNum * (FIXED_INTEREST_RATE / 100));
  const tenureSimpleInterest = Math.round(principalNum * (FIXED_INTEREST_RATE / 100) * (monthsNum / 12));
  const totalRepayableSimple = principalNum + tenureSimpleInterest;
  const monthlyRate = FIXED_INTEREST_RATE / 12 / 100;
  const emiReducing =
    principalNum > 0
      ? Math.round(
          (principalNum * monthlyRate * Math.pow(1 + monthlyRate, monthsNum)) /
            (Math.pow(1 + monthlyRate, monthsNum) - 1)
        )
      : 0;

  const handleSubmitApplication = async (e: React.FormEvent) => {
    e.preventDefault();
    setBannerMsg(null);

    if (!/^\d{10}$/.test(form.phone)) {
      setBannerMsg({
        type: 'error',
        text: 'Mobile number must be exactly 10 digits (no more, no less).',
      });
      return;
    }

    const reqAmt = parseFloat(form.requested_amount) || 0;
    const cultAcres = parseFloat(form.cultivated_area_acres) || 0;

    if (cultAcres > landAcresNum) {
      setBannerMsg({
        type: 'error',
        text: `Cultivated area (${cultAcres} acres) cannot exceed your account land area (${landAcresNum} acres).`,
      });
      return;
    }

    if (reqAmt <= 0 || reqAmt > maxAllowedLoan) {
      setBannerMsg({
        type: 'error',
        text: `Maximum loan allowed is ₹1,00,000 per acre. For ${landAcresNum} acre(s), you cannot request more than ₹${maxAllowedLoan.toLocaleString('en-IN')}.`,
      });
      return;
    }

    const finalDistrict =
      form.district === 'Others' && form.other_district.trim() ? form.other_district.trim() : form.district;
    const finalCrop =
      form.crop_type === 'Others' && form.other_crop_type.trim() ? form.other_crop_type.trim() : form.crop_type;

    setSubmitting(true);
    try {
      const payload = {
        applicant_name: form.applicant_name,
        phone: form.phone,
        aadhaar_number: form.aadhaar_number,
        society_id: form.society_id,
        district: finalDistrict,
        taluk: form.taluk,
        village: form.village,
        survey_number: form.survey_number,
        land_area_acres: landAcresNum,
        crop_type: finalCrop,
        season: form.season,
        cultivated_area_acres: cultAcres,
        irrigation_type: form.irrigation_type,
        irrigation_source: form.irrigation_source,
        existing_loan_amount: parseFloat(form.existing_loan_amount) || 0,
        existing_loan_institution: form.existing_loan_institution,
        requested_amount: reqAmt,
        preferred_language: 'en',
      };
      const res = await api.post('/api/crop-loans/applications', payload);
      const createdId = res.data.application.application_id;
      setBannerMsg({
        type: 'success',
        text: `Crop Loan Application ${createdId} submitted! Please upload your required documents below.`,
      });
      setShowApplyForm(false);
      await loadAccountLandAndApps(createdId);
    } catch (err: any) {
      setBannerMsg({
        type: 'error',
        text: err?.response?.data?.detail || 'Failed to submit crop loan application.',
      });
    } finally {
      setSubmitting(false);
    }
  };

  const handleFileUpload = async (docType: string, file?: File | null) => {
    if (!file || !selectedAppId) return;
    setUploadingSlot(docType);
    setBannerMsg(null);
    try {
      const fd = new FormData();
      fd.append('document_type', docType);
      fd.append('file', file);
      const res = await api.post(`/api/crop-loans/applications/${selectedAppId}/documents`, fd, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      setBannerMsg({
        type: 'success',
        text: `Uploaded ${file.name} (${Math.round((res.data.extraction?.confidence_score || 0) * 100)}% OCR confidence).`,
      });
      await loadAccountLandAndApps(selectedAppId);
    } catch (err: any) {
      setBannerMsg({
        type: 'error',
        text: err?.response?.data?.detail || 'Failed to upload document.',
      });
    } finally {
      setUploadingSlot(null);
    }
  };

  const downloadBlob = async (url: string, filename: string) => {
    try {
      const res = await api.get(url, { responseType: 'blob' });
      const blobUrl = window.URL.createObjectURL(new Blob([res.data]));
      const a = document.createElement('a');
      a.href = blobUrl;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(blobUrl);
    } catch (err: any) {
      setBannerMsg({
        type: 'error',
        text: err?.response?.data?.detail || 'Could not download file.',
      });
    }
  };

  const activeApp: CropLoanApplication | null = detail?.application || null;
  const totalRequested = applications.reduce((acc, a) => acc + (a.requested_amount || 0), 0);
  const totalSanctioned = applications.reduce((acc, a) => acc + (a.sanctioned_amount || 0), 0);
  const totalDisbursed = applications.reduce(
    (acc, a) => acc + (a.status === 'Disbursed' ? a.disbursed_amount || 0 : 0),
    0
  );

  const activePrincipal = activeApp
    ? activeApp.sanctioned_amount > 0
      ? activeApp.sanctioned_amount
      : activeApp.requested_amount
    : 0;
  const activeInterest12 = Math.round(activePrincipal * (FIXED_INTEREST_RATE / 100));

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-gradient-to-r from-slate-900 via-slate-900 to-emerald-950 rounded-3xl p-6 text-white flex flex-col md:flex-row md:items-center justify-between gap-4 border border-slate-800 shadow-sm">
        <div>
          <span className="text-[11px] font-bold uppercase tracking-wider px-2.5 py-1 rounded-full bg-emerald-500/20 text-emerald-300 border border-emerald-500/30 inline-block mb-2">
            AI-Powered Crop Loan & Document Portal
          </span>
          <h1 className="text-2xl font-bold tracking-tight">Farmer Crop Loan Dashboard & Applications</h1>
          <p className="text-xs text-slate-300 mt-1">
            Apply for crop loans (max ₹1,00,000 per acre at 12% p.a. interest), upload documents, and track approvals.
          </p>
        </div>
        <button
          onClick={() => setShowApplyForm(!showApplyForm)}
          className="px-4 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-xs flex items-center gap-1.5 shadow-sm cursor-pointer self-start md:self-auto"
        >
          <Plus className="w-4 h-4" />
          <span>Apply for Crop Loan</span>
        </button>
      </div>

      {bannerMsg && (
        <div
          className={`p-4 rounded-2xl border text-xs font-medium flex items-center gap-2 ${
            bannerMsg.type === 'success'
              ? 'bg-emerald-50 border-emerald-200 text-emerald-800'
              : 'bg-red-50 border-red-200 text-red-700'
          }`}
        >
          {bannerMsg.type === 'success' ? (
            <CheckCircle2 className="w-4 h-4 shrink-0" />
          ) : (
            <AlertTriangle className="w-4 h-4 shrink-0" />
          )}
          <span>{bannerMsg.text}</span>
        </div>
      )}

      {/* Farmer Loan KPI Summary */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-white rounded-2xl border border-slate-200/80 p-5 shadow-2xs">
          <div className="text-xs font-semibold text-slate-500 flex items-center gap-1.5">
            <IndianRupee className="w-3.5 h-3.5 text-slate-400" />
            <span>Total Requested Amount</span>
          </div>
          <div className="text-2xl font-bold text-slate-900 mt-1">₹{totalRequested.toLocaleString('en-IN')}</div>
          <div className="text-[11px] text-slate-400 mt-0.5">{applications.length} application(s)</div>
        </div>

        <div className="bg-white rounded-2xl border border-slate-200/80 p-5 shadow-2xs">
          <div className="text-xs font-semibold text-slate-500 flex items-center gap-1.5">
            <Percent className="w-3.5 h-3.5 text-indigo-500" />
            <span>Crop Loan Interest Rate</span>
          </div>
          <div className="text-2xl font-bold text-indigo-700 mt-1">{FIXED_INTEREST_RATE}% p.a.</div>
          <div className="text-[11px] text-slate-400 mt-0.5">
            Max Sanction Cap: ₹1,00,000 / acre
          </div>
        </div>

        <div className="bg-white rounded-2xl border border-slate-200/80 p-5 shadow-2xs">
          <div className="text-xs font-semibold text-slate-500 flex items-center gap-1.5">
            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
            <span>Total Sanctioned Amount</span>
          </div>
          <div className="text-2xl font-bold text-emerald-700 mt-1">₹{totalSanctioned.toLocaleString('en-IN')}</div>
          <div className="text-[11px] text-slate-400 mt-0.5">
            {activeApp?.approved_at ? `Approved: ${new Date(activeApp.approved_at).toLocaleDateString()}` : 'Requires officer approval'}
          </div>
        </div>

        <div className="bg-white rounded-2xl border border-slate-200/80 p-5 shadow-2xs">
          <div className="text-xs font-semibold text-slate-500 flex items-center gap-1.5">
            <Sprout className="w-3.5 h-3.5 text-teal-600" />
            <span>Disbursed Amount (Credited)</span>
          </div>
          <div className="text-2xl font-bold text-teal-700 mt-1">₹{totalDisbursed.toLocaleString('en-IN')}</div>
          <div className="text-[11px] text-slate-400 mt-0.5">
            {totalDisbursed > 0 ? 'Simulated Demo Account Credited' : 'Pending separate disbursement'}
          </div>
        </div>
      </div>

      {/* Interactive 12% Crop Loan Interest Calculator */}
      <div className="bg-white rounded-2xl border border-indigo-200/80 p-5 shadow-2xs space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-3">
          <div>
            <h2 className="text-sm font-bold text-slate-900 flex items-center gap-2">
              <Calculator className="w-4 h-4 text-indigo-600" />
              <span>Crop Loan Interest Calculator (12% Fixed Annual Rate)</span>
            </h2>
            <p className="text-xs text-slate-500">
              Calculate your 12% per annum interest, total repayment amount, and monthly installment before or after applying.
            </p>
          </div>
          <span className="text-xs font-bold px-3 py-1 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-200">
            Interest Rate: 12% p.a.
          </span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-5 gap-4 items-end text-xs">
          <div>
            <label className="block font-semibold text-slate-700 mb-1">Loan Amount (INR)</label>
            <input
              type="number"
              min="1000"
              step="1000"
              value={calcPrincipal}
              onChange={(e) => setCalcPrincipal(e.target.value)}
              className="w-full px-3 py-2 rounded-xl border border-slate-300 font-bold text-slate-900"
            />
          </div>
          <div>
            <label className="block font-semibold text-slate-700 mb-1">Repayment Tenure (Months)</label>
            <select
              value={calcMonths}
              onChange={(e) => setCalcMonths(e.target.value)}
              className="w-full px-3 py-2 rounded-xl border border-slate-300 bg-white font-semibold"
            >
              <option value="6">6 Months</option>
              <option value="12">12 Months (1 Year)</option>
              <option value="18">18 Months</option>
              <option value="24">24 Months (2 Years)</option>
              <option value="36">36 Months (3 Years)</option>
            </select>
          </div>
          <div className="p-3 rounded-xl bg-amber-50 border border-amber-200">
            <div className="text-amber-800 font-semibold">Interest (12% for {monthsNum}m)</div>
            <div className="text-base font-bold text-amber-950">₹{tenureSimpleInterest.toLocaleString('en-IN')}</div>
            <div className="text-[10px] text-amber-700">12m Interest: ₹{annualInterest12.toLocaleString('en-IN')}</div>
          </div>
          <div className="p-3 rounded-xl bg-emerald-50 border border-emerald-200">
            <div className="text-emerald-800 font-semibold">Total Repayment</div>
            <div className="text-base font-bold text-emerald-950">₹{totalRepayableSimple.toLocaleString('en-IN')}</div>
            <div className="text-[10px] text-emerald-700">Principal + 12% Interest</div>
          </div>
          <div className="p-3 rounded-xl bg-slate-50 border border-slate-200">
            <div className="text-slate-600 font-semibold">Est. Monthly EMI (12%)</div>
            <div className="text-base font-bold text-slate-900">₹{emiReducing.toLocaleString('en-IN')}/mo</div>
            <div className="text-[10px] text-slate-500">Reducing balance estimate</div>
          </div>
        </div>
      </div>

      {/* New Crop Loan Application Form */}
      {showApplyForm && (
        <form onSubmit={handleSubmitApplication} className="bg-white rounded-2xl border border-emerald-200 p-6 shadow-sm space-y-5">
          <div className="flex items-center justify-between border-b border-slate-100 pb-3">
            <div>
              <h2 className="text-base font-bold text-slate-900">New Crop Loan Application Form</h2>
              <p className="text-xs text-slate-500">
                Land holding is fetched from your Farmer Account. Maximum sanction limit is ₹1,00,000 per acre at 12% p.a. interest.
              </p>
            </div>
            <button
              type="button"
              onClick={() => setShowApplyForm(false)}
              className="text-xs text-slate-500 hover:text-slate-800 font-semibold cursor-pointer"
            >
              Cancel
            </button>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Applicant Full Name *</label>
              <input
                type="text"
                required
                value={form.applicant_name}
                onChange={(e) => setForm({ ...form, applicant_name: e.target.value })}
                className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">
                Mobile Number * (Exact 10 Digits)
              </label>
              <input
                type="text"
                inputMode="numeric"
                required
                minLength={10}
                maxLength={10}
                pattern="\d{10}"
                placeholder="10-digit mobile number"
                value={form.phone}
                onChange={(e) => {
                  const digitsOnly = e.target.value.replace(/\D/g, '').slice(0, 10);
                  setForm({ ...form, phone: digitsOnly });
                }}
                className={`w-full px-3 py-2 rounded-xl border text-sm ${
                  form.phone.length > 0 && form.phone.length !== 10
                    ? 'border-amber-400 bg-amber-50/40'
                    : 'border-slate-300'
                }`}
              />
              <span className={`text-[10px] ${form.phone.length === 10 ? 'text-emerald-700 font-semibold' : 'text-slate-500'}`}>
                {form.phone.length}/10 digits entered
              </span>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Aadhaar Number (Stored Masked)</label>
              <input
                type="text"
                placeholder="12-digit Aadhaar (optional)"
                value={form.aadhaar_number}
                onChange={(e) => setForm({ ...form, aadhaar_number: e.target.value })}
                className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">District *</label>
              <select
                value={form.district}
                onChange={(e) => setForm({ ...form, district: e.target.value })}
                className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm bg-white"
              >
                <option value="Mandya">Mandya</option>
                <option value="Shivamogga">Shivamogga</option>
                <option value="Belagavi">Belagavi</option>
                <option value="Mysuru">Mysuru</option>
                <option value="Hassan">Hassan</option>
                <option value="Others">Others</option>
              </select>
              {form.district === 'Others' && (
                <input
                  type="text"
                  placeholder="Specify district (optional)"
                  value={form.other_district}
                  onChange={(e) => setForm({ ...form, other_district: e.target.value })}
                  className="mt-2 w-full px-3 py-1.5 rounded-xl border border-slate-300 text-xs"
                />
              )}
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Taluk *</label>
              <input
                type="text"
                required
                value={form.taluk}
                onChange={(e) => setForm({ ...form, taluk: e.target.value })}
                className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Village *</label>
              <input
                type="text"
                required
                placeholder="e.g. K.R. Sagara"
                value={form.village}
                onChange={(e) => setForm({ ...form, village: e.target.value })}
                className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Survey Number *</label>
              <input
                type="text"
                required
                placeholder="e.g. 142/2A"
                value={form.survey_number}
                onChange={(e) => setForm({ ...form, survey_number: e.target.value })}
                className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1 flex items-center gap-1">
                <span>Account Land Area (Acres) *</span>
                {accountLandLocked && <Lock className="w-3 h-3 text-emerald-600" />}
              </label>
              <input
                type="number"
                step="0.1"
                min="0.1"
                required
                readOnly={accountLandLocked}
                value={form.land_area_acres}
                onChange={(e) => {
                  const val = e.target.value;
                  setForm({ ...form, land_area_acres: val, cultivated_area_acres: val });
                }}
                className={`w-full px-3 py-2 rounded-xl border text-sm font-semibold ${
                  accountLandLocked ? 'bg-emerald-50/70 border-emerald-300 text-emerald-900' : 'border-slate-300'
                }`}
              />
              <span className="text-[10px] text-emerald-700 font-medium">
                {accountLandLocked
                  ? `Fetched from your account (${landAcresNum} ac). Max Limit: ₹${maxAllowedLoan.toLocaleString('en-IN')}`
                  : `Max Limit (₹1L/acre): ₹${maxAllowedLoan.toLocaleString('en-IN')}`}
              </span>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Crop Type *</label>
              <select
                value={form.crop_type}
                onChange={(e) => setForm({ ...form, crop_type: e.target.value })}
                className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm bg-white"
              >
                <option value="Paddy">Paddy</option>
                <option value="Sugarcane">Sugarcane</option>
                <option value="Ragi">Ragi</option>
                <option value="Maize">Maize</option>
                <option value="Areca Nut">Areca Nut</option>
                <option value="Coffee">Coffee</option>
                <option value="Cotton">Cotton</option>
                <option value="Others">Others</option>
              </select>
              {form.crop_type === 'Others' && (
                <input
                  type="text"
                  placeholder="Specify crop name (optional)"
                  value={form.other_crop_type}
                  onChange={(e) => setForm({ ...form, other_crop_type: e.target.value })}
                  className="mt-2 w-full px-3 py-1.5 rounded-xl border border-slate-300 text-xs"
                />
              )}
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Cultivated Area (Acres) *</label>
              <input
                type="number"
                step="0.1"
                min="0.1"
                max={landAcresNum || undefined}
                required
                value={form.cultivated_area_acres}
                onChange={(e) => setForm({ ...form, cultivated_area_acres: e.target.value })}
                className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Season & Irrigation</label>
              <div className="grid grid-cols-2 gap-2">
                <select
                  value={form.season}
                  onChange={(e) => setForm({ ...form, season: e.target.value })}
                  className="px-2 py-2 rounded-xl border border-slate-300 text-xs bg-white"
                >
                  <option value="Kharif">Kharif</option>
                  <option value="Rabi">Rabi</option>
                  <option value="Annual">Annual</option>
                  <option value="Others">Others</option>
                </select>
                <select
                  value={form.irrigation_type}
                  onChange={(e) => setForm({ ...form, irrigation_type: e.target.value })}
                  className="px-2 py-2 rounded-xl border border-slate-300 text-xs bg-white"
                >
                  <option value="Irrigated">Irrigated</option>
                  <option value="Rainfed">Rainfed</option>
                  <option value="Others">Others</option>
                </select>
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">
                Requested Loan Amount (INR) *
              </label>
              <input
                type="number"
                min="1000"
                max={maxAllowedLoan || undefined}
                step="500"
                required
                value={form.requested_amount}
                onChange={(e) => {
                  setForm({ ...form, requested_amount: e.target.value });
                  setCalcPrincipal(e.target.value || '0');
                }}
                className={`w-full px-3 py-2 rounded-xl border text-sm font-semibold ${
                  (parseFloat(form.requested_amount) || 0) > maxAllowedLoan
                    ? 'border-red-400 bg-red-50 text-red-700'
                    : 'border-slate-300'
                }`}
              />
              <span className="text-[10px] text-slate-500">
                Max ₹1,00,000/acre → Limit: ₹{maxAllowedLoan.toLocaleString('en-IN')} | 12% Interest: ₹
                {Math.round((parseFloat(form.requested_amount) || 0) * 0.12).toLocaleString('en-IN')}/yr
              </span>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Existing Agricultural Loan (INR)</label>
              <input
                type="number"
                min="0"
                value={form.existing_loan_amount}
                onChange={(e) => setForm({ ...form, existing_loan_amount: e.target.value })}
                className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Interest Rate Applied</label>
              <div className="px-3 py-2 rounded-xl border border-indigo-200 bg-indigo-50/70 text-sm font-bold text-indigo-800">
                12% Fixed Annual Interest
              </div>
            </div>

            <div className="flex items-end">
              <button
                type="submit"
                disabled={submitting}
                className="w-full py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-sm cursor-pointer disabled:opacity-50"
              >
                {submitting ? 'Submitting...' : 'Submit Crop Loan Application'}
              </button>
            </div>
          </div>
        </form>
      )}

      {/* Workspace Split: Applications List + Selected Detail */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left List */}
        <div className="bg-white rounded-2xl border border-slate-200/90 p-4 shadow-2xs space-y-3 h-fit">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-bold text-slate-900">My Loan Applications</h2>
            <button
              onClick={() => loadAccountLandAndApps()}
              className="p-1.5 rounded-lg text-slate-400 hover:text-emerald-700 hover:bg-slate-50 cursor-pointer"
              title="Refresh"
            >
              <RefreshCw className="w-4 h-4" />
            </button>
          </div>
          {loading ? (
            <div className="text-xs text-slate-400 py-8 text-center">Loading crop loan applications...</div>
          ) : applications.length === 0 ? (
            <div className="text-xs text-slate-500 py-8 text-center">
              No crop loan applications yet. Click <strong>Apply for Crop Loan</strong> above to begin.
            </div>
          ) : (
            <div className="space-y-2.5">
              {applications.map((app) => (
                <button
                  key={app.application_id}
                  onClick={() => {
                    setSelectedAppId(app.application_id);
                    loadDetail(app.application_id);
                  }}
                  className={`w-full text-left p-3.5 rounded-xl border transition-all cursor-pointer ${
                    selectedAppId === app.application_id
                      ? 'bg-emerald-50/70 border-emerald-400 shadow-2xs'
                      : 'bg-white border-slate-200 hover:border-slate-300'
                  }`}
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-bold text-xs text-slate-900">{app.application_id}</span>
                    <span
                      className={`text-[10px] font-bold px-2 py-0.5 rounded-full border ${
                        STATUS_BADGE[app.status] || 'bg-slate-100 text-slate-700'
                      }`}
                    >
                      {app.status}
                    </span>
                  </div>
                  <div className="text-xs text-slate-600 mt-1">
                    {app.crop_type} • {app.land_area_acres} ac • {app.district}
                  </div>
                  <div className="flex items-center justify-between mt-2 text-[11px] text-slate-500">
                    <span>Req: ₹{app.requested_amount.toLocaleString('en-IN')}</span>
                    <span>Docs: {app.documents_count}</span>
                  </div>
                </button>
              ))}
            </div>
          )}
        </div>

        {/* Right Detail Panel */}
        <div className="lg:col-span-2 space-y-5">
          {!activeApp || !detail ? (
            <div className="bg-white rounded-2xl border border-slate-200 p-10 text-center text-sm text-slate-400">
              Select an application on the left to upload documents, inspect eligibility & 12% interest, and download sanction letters.
            </div>
          ) : (
            <>
              {/* Application Status Header Card */}
              <div className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-2xs space-y-4">
                <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-3">
                  <div>
                    <div className="flex items-center gap-2">
                      <h2 className="text-lg font-bold text-slate-900">{activeApp.application_id}</h2>
                      <span
                        className={`text-xs font-bold px-2.5 py-0.5 rounded-full border ${
                          STATUS_BADGE[activeApp.status] || 'bg-slate-100'
                        }`}
                      >
                        {activeApp.status}
                      </span>
                    </div>
                    <p className="text-xs text-slate-500 mt-0.5">
                      {activeApp.applicant_name} • Sy No: {activeApp.survey_number} • {activeApp.village}, {activeApp.taluk}, {activeApp.district}
                    </p>
                  </div>
                  <div className="flex flex-wrap gap-2">
                    {activeApp.has_sanction_letter && (
                      <button
                        onClick={() =>
                          downloadBlob(
                            `/api/crop-loans/applications/${activeApp.application_id}/sanction-letter`,
                            `Sanction_Letter_${activeApp.application_id}.pdf`
                          )
                        }
                        className="px-3 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold flex items-center gap-1.5 cursor-pointer"
                      >
                        <Download className="w-3.5 h-3.5" />
                        <span>Sanction Letter PDF</span>
                      </button>
                    )}
                    {detail.disbursement?.transaction_id && (
                      <button
                        onClick={() =>
                          downloadBlob(
                            `/api/crop-loans/demo-bank/transactions/${detail.disbursement.transaction_id}/receipt`,
                            `DEMO_Receipt_${detail.disbursement.transaction_id}.pdf`
                          )
                        }
                        className="px-3 py-2 rounded-xl bg-amber-600 hover:bg-amber-700 text-white text-xs font-bold flex items-center gap-1.5 cursor-pointer"
                      >
                        <Download className="w-3.5 h-3.5" />
                        <span>DEMO Receipt PDF</span>
                      </button>
                    )}
                  </div>
                </div>

                {/* Key Financial Numbers + 12% Interest Summary */}
                <div className="grid grid-cols-2 sm:grid-cols-5 gap-3 text-xs">
                  <div className="p-3 rounded-xl bg-slate-50 border border-slate-200/70">
                    <div className="text-slate-500">Requested</div>
                    <div className="font-bold text-slate-900 text-sm">₹{activeApp.requested_amount.toLocaleString('en-IN')}</div>
                  </div>
                  <div className="p-3 rounded-xl bg-indigo-50/70 border border-indigo-200/70">
                    <div className="text-indigo-700">Max Cap ({activeApp.land_area_acres} ac)</div>
                    <div className="font-bold text-indigo-900 text-sm">
                      ₹{(activeApp.land_area_acres * MAX_LOAN_PER_ACRE).toLocaleString('en-IN')}
                    </div>
                  </div>
                  <div className="p-3 rounded-xl bg-emerald-50/70 border border-emerald-200/70">
                    <div className="text-emerald-700">Sanctioned</div>
                    <div className="font-bold text-emerald-900 text-sm">
                      {activeApp.sanctioned_amount > 0 ? `₹${activeApp.sanctioned_amount.toLocaleString('en-IN')}` : 'Pending Officer'}
                    </div>
                  </div>
                  <div className="p-3 rounded-xl bg-amber-50/70 border border-amber-200/70">
                    <div className="text-amber-800">Interest (12% p.a.)</div>
                    <div className="font-bold text-amber-950 text-sm">₹{activeInterest12.toLocaleString('en-IN')}/yr</div>
                  </div>
                  <div className="p-3 rounded-xl bg-teal-50/70 border border-teal-200/70">
                    <div className="text-teal-700">Credited</div>
                    <div className="font-bold text-teal-900 text-sm">
                      {activeApp.status === 'Disbursed'
                        ? `₹${activeApp.disbursed_amount.toLocaleString('en-IN')}`
                        : 'Not Disbursed'}
                    </div>
                  </div>
                </div>

                {activeApp.staff_remarks && (
                  <div className="p-3 rounded-xl bg-amber-50 border border-amber-200 text-xs text-amber-900">
                    <strong>Society Staff Remarks:</strong> {activeApp.staff_remarks}
                  </div>
                )}
              </div>

              {/* Scale of Finance Eligibility Breakdown */}
              {detail.assessment && (
                <div className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-2xs space-y-3">
                  <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
                    <Calculator className="w-4 h-4 text-emerald-600" />
                    <span>Indicative Eligibility Breakdown ({detail.assessment.rule_version})</span>
                  </h3>
                  <div className="grid grid-cols-2 sm:grid-cols-5 gap-2 text-xs">
                    <div className="p-2.5 rounded-xl bg-slate-50 border border-slate-200/60">
                      <div className="text-slate-500">Base Finance</div>
                      <div className="font-bold text-slate-800">₹{detail.assessment.base_crop_finance.toLocaleString('en-IN')}</div>
                    </div>
                    <div className="p-2.5 rounded-xl bg-slate-50 border border-slate-200/60">
                      <div className="text-slate-500">Irrigation Bonus</div>
                      <div className="font-bold text-slate-800">+₹{detail.assessment.irrigation_component.toLocaleString('en-IN')}</div>
                    </div>
                    <div className="p-2.5 rounded-xl bg-slate-50 border border-slate-200/60">
                      <div className="text-slate-500">KCC Components</div>
                      <div className="font-bold text-slate-800">+₹{detail.assessment.kcc_additional_component.toLocaleString('en-IN')}</div>
                    </div>
                    <div className="p-2.5 rounded-xl bg-slate-50 border border-slate-200/60">
                      <div className="text-slate-500">Existing Loan</div>
                      <div className="font-bold text-red-700">-₹{detail.assessment.existing_loan_deduction.toLocaleString('en-IN')}</div>
                    </div>
                    <div className="p-2.5 rounded-xl bg-emerald-50 border border-emerald-200">
                      <div className="text-emerald-700">Net Eligible</div>
                      <div className="font-bold text-emerald-900">₹{detail.assessment.indicative_eligible_amount.toLocaleString('en-IN')}</div>
                    </div>
                  </div>
                </div>
              )}

              {/* Required 6 Documents Upload & AI Verification Status */}
              <div className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-2xs space-y-4">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
                    <Upload className="w-4 h-4 text-emerald-600" />
                    <span>Required Loan Documents & AI OCR Status</span>
                  </h3>
                  {detail.verification && (
                    <span className="text-[11px] font-bold px-2.5 py-1 rounded-full bg-slate-100 text-slate-700 border border-slate-200">
                      AI Check: {detail.verification.overall_status} ({Math.round((detail.verification.confidence_score || 0) * 100)}%)
                    </span>
                  )}
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  {DOC_SLOTS.map((slot) => {
                    const uploaded = (detail.documents || []).filter((d: any) => d.document_type === slot.key);
                    const latestDoc = uploaded[uploaded.length - 1];
                    return (
                      <div
                        key={slot.key}
                        className={`p-3.5 rounded-xl border text-xs flex flex-col justify-between gap-2 ${
                          latestDoc ? 'bg-emerald-50/40 border-emerald-200' : 'bg-slate-50 border-slate-200'
                        }`}
                      >
                        <div className="flex items-start justify-between gap-2">
                          <div>
                            <div className="font-bold text-slate-800">
                              {slot.label}
                              {slot.required && <span className="text-red-500 ml-1">*</span>}
                            </div>
                            {latestDoc ? (
                              <div className="text-[11px] text-emerald-700 mt-0.5 flex items-center gap-1">
                                <CheckCircle2 className="w-3.5 h-3.5" />
                                <span className="truncate max-w-[180px]">{latestDoc.file_name}</span>
                              </div>
                            ) : (
                              <div className="text-[11px] text-amber-700 mt-0.5">Not uploaded yet</div>
                            )}
                          </div>
                          {latestDoc && (
                            <button
                              type="button"
                              onClick={() =>
                                downloadBlob(`/api/crop-loans/documents/${latestDoc.id}/preview`, latestDoc.file_name)
                              }
                              className="p-1.5 rounded-lg bg-white border border-slate-200 text-slate-600 hover:text-emerald-700 cursor-pointer"
                              title="Download/Preview"
                            >
                              <Eye className="w-3.5 h-3.5" />
                            </button>
                          )}
                        </div>
                        <label className="inline-flex items-center justify-center gap-1.5 px-3 py-1.5 rounded-lg bg-white hover:bg-emerald-50 border border-slate-300 text-slate-700 font-semibold cursor-pointer">
                          <Upload className="w-3.5 h-3.5 text-emerald-600" />
                          <span>
                            {uploadingSlot === slot.key
                              ? 'Processing OCR...'
                              : latestDoc
                                ? 'Replace File'
                                : 'Upload PDF / Image'}
                          </span>
                          <input
                            type="file"
                            accept=".pdf,.png,.jpg,.jpeg"
                            className="hidden"
                            disabled={uploadingSlot === slot.key}
                            onChange={(e) => {
                              const f = e.target.files?.[0];
                              if (f) handleFileUpload(slot.key, f);
                              e.target.value = '';
                            }}
                          />
                        </label>
                      </div>
                    );
                  })}
                </div>

                {detail.verification && (
                  <div className="p-3 rounded-xl bg-slate-50 border border-slate-200 text-[11px] text-slate-600 whitespace-pre-line font-mono">
                    {detail.verification.verification_report_text}
                  </div>
                )}
              </div>

              {/* SMS Notifications (English Only) */}
              {detail.notifications && detail.notifications.length > 0 && (
                <div className="bg-white rounded-2xl border border-slate-200/90 p-5 shadow-2xs space-y-3">
                  <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
                    <Bell className="w-4 h-4 text-amber-500" />
                    <span>SMS Lifecycle Notifications</span>
                  </h3>
                  <div className="space-y-2">
                    {detail.notifications.map((n: any) => (
                      <div key={n.id} className="p-3 rounded-xl bg-slate-50 border border-slate-200/80 text-xs space-y-1">
                        <div className="flex items-center justify-between text-[10px] font-bold text-slate-500 uppercase">
                          <span>{n.event_type} • {n.delivery_mode}</span>
                          <span>{n.phone_masked}</span>
                        </div>
                        <p className="text-slate-800">{n.message_en}</p>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </>
          )}
        </div>
      </div>
    </div>
  );
};

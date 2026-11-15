import React, { useState, useEffect } from 'react';
import api from '../../services/api';
import { ShieldAlert, CheckCircle2, Clock, AlertTriangle, FileText, ArrowRight } from 'lucide-react';

export const StaffAudit: React.FC = () => {
  const [audits, setAudits] = useState<any[]>([]);

  useEffect(() => {
    const fetchAudits = async () => {
      try {
        const res = await api.get('/api/reports/audit');
        setAudits(res.data.data || []);
      } catch (err) {
        console.error('Error fetching audits:', err);
      }
    };
    fetchAudits();
  }, []);

  const auditChecklist = [
    { item: 'Cash Book & Day Book balanced and signed daily', ref: 'Rule 23', status: 'Compliant' },
    { item: 'General Ledger accounts reconciled with Bank Passbooks', ref: 'Section 63', status: 'Compliant' },
    { item: 'Loan ledger balances cross-verified with Section 33 declarations', ref: 'Section 32 & 33', status: 'Needs Review' },
    { item: 'Minutes of General Body & Board meetings signed and sealed', ref: 'Rule 14', status: 'Compliant' },
    { item: 'Stock register & dead stock register physically verified', ref: 'Departmental Rule', status: 'Needs Review' },
    { item: 'Statutory Reserve Fund investments verified with Apex Bank', ref: 'Section 58', status: 'Compliant' },
  ];

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-sm">
        <h1 className="text-xl font-bold text-slate-900 flex items-center gap-2 mb-1">
          <ShieldAlert className="w-5 h-5 text-emerald-600" />
          <span>Statutory Audit Preparation & Rectification Tracking</span>
        </h1>
        <p className="text-xs text-slate-500">
          Preparation module for statutory annual audits under Section 63 of Karnataka Co-operative Societies Act, 1959
        </p>

        {/* Audit Status Cards */}
        <div className="mt-6 grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="p-4 rounded-xl bg-slate-50 border border-slate-200">
            <span className="text-xs font-semibold text-slate-500 block">Current Cooperative Audit Year</span>
            <span className="text-lg font-bold text-slate-900">2025-2026 (Statutory)</span>
            <span className="text-xs text-emerald-700 font-semibold block mt-1">Status: Interim Audit Active</span>
          </div>
          <div className="p-4 rounded-xl bg-slate-50 border border-slate-200">
            <span className="text-xs font-semibold text-slate-500 block">Assigned Departmental Auditor</span>
            <span className="text-base font-bold text-slate-900">Senior Auditor of Co-op Societies</span>
            <span className="text-xs text-slate-500 block mt-1">Directorate of Cooperative Audit, Mandya</span>
          </div>
          <div className="p-4 rounded-xl bg-slate-50 border border-slate-200">
            <span className="text-xs font-semibold text-slate-500 block">Previous Year Audit Classification</span>
            <span className="text-2xl font-black text-emerald-700">CLASS 'A'</span>
            <span className="text-xs text-slate-500 block mt-1">Awarded for Year 2024-2025</span>
          </div>
        </div>

        {/* Audit Preparation Checklist */}
        <div className="mt-8">
          <h3 className="text-sm font-bold text-slate-900 mb-3 flex items-center gap-2">
            <FileText className="w-4 h-4 text-emerald-600" />
            <span>Statutory Audit Verification Checklist</span>
          </h3>
          <div className="space-y-2">
            {auditChecklist.map((c, i) => (
              <div key={i} className="p-3.5 rounded-xl border border-slate-200 bg-slate-50/50 flex items-center justify-between text-xs">
                <div>
                  <span className="font-semibold text-slate-800">{c.item}</span>
                  <span className="text-slate-500 ml-2 font-mono">({c.ref})</span>
                </div>
                <span className={`px-2.5 py-0.5 rounded-full font-bold ${
                  c.status === 'Compliant' ? 'bg-emerald-100 text-emerald-800' : 'bg-amber-100 text-amber-800'
                }`}>
                  {c.status}
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* Audit Observations & Action Items */}
        <div className="mt-8">
          <h3 className="text-sm font-bold text-slate-900 mb-3 flex items-center gap-2">
            <AlertTriangle className="w-4 h-4 text-amber-600" />
            <span>Audit Observations & Rectification Action Plans (Section 63(10))</span>
          </h3>
          <div className="p-4 rounded-xl border border-amber-200 bg-amber-50/40 text-xs text-slate-700 space-y-3">
            <div className="flex items-start justify-between">
              <div>
                <span className="font-bold text-slate-900">Query 1: Land Mortgage Charge Registers</span>
                <p className="text-slate-600 mt-1">
                  Ensure Sub-Registrar acknowledgment receipts for all medium-term loan declarations under Section 33 are bound and indexed.
                </p>
                <div className="text-[11px] text-slate-500 mt-1">Responsible: <strong>Kumar Naik (Accountant)</strong> • Due Date: <strong>2026-04-30</strong></div>
              </div>
              <span className="px-2 py-0.5 rounded bg-amber-100 text-amber-800 font-bold text-[10px]">IN PROGRESS</span>
            </div>

            <div className="pt-2 border-t border-amber-200/60 flex items-start justify-between">
              <div>
                <span className="font-bold text-slate-900">Query 2: Unclaimed Dividend Reserve Transfer</span>
                <p className="text-slate-600 mt-1">
                  Dividends unpaid beyond 3 years to be transferred to the Society Reserve Fund as mandated by bye-law clause 38.
                </p>
                <div className="text-[11px] text-slate-500 mt-1">Responsible: <strong>Asha Hegde (Secretary)</strong> • Due Date: <strong>2026-05-15</strong></div>
              </div>
              <span className="px-2 py-0.5 rounded bg-emerald-100 text-emerald-800 font-bold text-[10px]">RESOLVED</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

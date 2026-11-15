import React, { useState } from 'react';
import api from '../../services/api';
import { BarChart3, Download, FileText, CheckCircle2, Filter } from 'lucide-react';

export const AdminReports: React.FC = () => {
  const [reportType, setReportType] = useState('compliance');
  const [societyId, setSocietyId] = useState('');
  const [reportData, setReportData] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const fetchReport = async () => {
    setLoading(true);
    try {
      const endpoint = `/api/reports/${reportType}${societyId ? `?society_id=${societyId}` : ''}`;
      const res = await api.get(endpoint);
      setReportData(res.data);
    } catch (err) {
      console.error('Error fetching report:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleDownloadCSV = () => {
    const url = `${api.defaults.baseURL || 'http://localhost:8000'}/api/reports/${reportType}?export=csv${societyId ? `&society_id=${societyId}` : ''}`;
    window.open(url, '_blank');
  };

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-sm">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <h1 className="text-xl font-bold text-slate-900 flex items-center gap-2">
              <BarChart3 className="w-5 h-5 text-emerald-600" />
              <span>Statutory Reports & Regulatory CSV Exports</span>
            </h1>
            <p className="text-xs text-slate-500 mt-1">
              Generate structured reports and official returns for submission to the Registrar of Co-operative Societies
            </p>
          </div>
          <button
            onClick={handleDownloadCSV}
            className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs shadow-sm transition-all"
          >
            <Download className="w-4 h-4" />
            <span>Export CSV Data</span>
          </button>
        </div>

        {/* Controls Ribbon */}
        <div className="mt-6 p-4 rounded-xl bg-slate-50 border border-slate-200/80 flex flex-wrap items-center gap-4 text-xs">
          <div>
            <label className="block font-semibold text-slate-700 mb-1">Select Report Category</label>
            <select
              value={reportType}
              onChange={(e) => setReportType(e.target.value)}
              className="px-3 py-2 bg-white border border-slate-300 rounded-xl"
            >
              <option value="compliance">Statutory Compliance Verification Report</option>
              <option value="members">Cooperative Membership & Holdings Report</option>
              <option value="audit">Statutory Audit Preparation & Rectification Report</option>
              <option value="meetings">Governance & Meetings Minutes Report</option>
              <option value="complaints">Grievances & Redressal Audit Report</option>
            </select>
          </div>

          <div>
            <label className="block font-semibold text-slate-700 mb-1">Society Tenant Scope</label>
            <select
              value={societyId}
              onChange={(e) => setSocietyId(e.target.value)}
              className="px-3 py-2 bg-white border border-slate-300 rounded-xl"
            >
              <option value="">All Supervised Societies</option>
              <option value="SOC001">SOC001 — Kaveri Farmers Cooperative Society</option>
              <option value="SOC002">SOC002 — Malnad Growers Cooperative</option>
              <option value="SOC003">SOC003 — Raitha Seva Cooperative</option>
            </select>
          </div>

          <div className="self-end">
            <button
              onClick={fetchReport}
              disabled={loading}
              className="px-5 py-2 bg-slate-900 hover:bg-slate-800 text-white font-bold rounded-xl shadow-sm"
            >
              {loading ? 'Generating...' : 'Generate Report View'}
            </button>
          </div>
        </div>

        {/* Generated Report Summary & Table */}
        {reportData && (
          <div className="mt-6 space-y-4">
            <div className="p-4 rounded-xl bg-emerald-50/70 border border-emerald-200 flex items-center justify-between">
              <div>
                <span className="font-bold text-emerald-950 text-sm">{reportData.report_type}</span>
                <p className="text-xs text-emerald-700 mt-0.5">
                  Generated for official administrative records • Total Records: {reportData.total_members || reportData.total_checks || reportData.total_audit_records || reportData.total_meetings || reportData.total_complaints || 0}
                </p>
              </div>
              <button
                onClick={() => window.print()}
                className="px-3 py-1.5 bg-white text-emerald-800 border border-emerald-300 rounded-lg text-xs font-semibold shadow-2xs hover:bg-emerald-50"
              >
                Print / Save PDF
              </button>
            </div>

            <div className="overflow-x-auto border border-slate-200 rounded-xl">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-50 text-slate-600 font-semibold border-b border-slate-200">
                  <tr>
                    {reportData.data && reportData.data[0] && Object.keys(reportData.data[0]).map((key) => (
                      <th key={key} className="py-2.5 px-4 uppercase tracking-wider">{key.replace('_', ' ')}</th>
                    ))}
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {reportData.data?.map((row: any, idx: number) => (
                    <tr key={idx} className="hover:bg-slate-50/60">
                      {Object.values(row).map((val: any, valIdx: number) => (
                        <td key={valIdx} className="py-2.5 px-4 text-slate-700">{String(val || '')}</td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

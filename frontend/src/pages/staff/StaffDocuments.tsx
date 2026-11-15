import React, { useState, useEffect } from 'react';
import api from '../../services/api';
import { FileText, Upload, CheckCircle2, AlertCircle, FileSearch, Sparkles, Scale, Eye, Download, ExternalLink } from 'lucide-react';

export const StaffDocuments: React.FC = () => {
  const [documents, setDocuments] = useState<any[]>([]);
  const [file, setFile] = useState<File | null>(null);
  const [title, setTitle] = useState('');
  const [sourceType, setSourceType] = useState('Meeting Notice');
  const [uploading, setUploading] = useState(false);
  const [analysisResult, setAnalysisResult] = useState<any>(null);
  const [byelawComparison, setByelawComparison] = useState<any>(null);
  const [mode, setMode] = useState<'upload' | 'analyze' | 'compare'>('analyze');

  const loadDocs = async () => {
    try {
      const res = await api.get('/api/documents');
      setDocuments(res.data);
    } catch (err) {
      console.error('Error fetching documents:', err);
    }
  };

  const handleView = (id: number) => {
    const baseUrl = api.defaults.baseURL || 'http://localhost:8000';
    window.open(`${baseUrl}/api/documents/${id}/view`, '_blank');
  };

  const handleDownload = (id: number, title: string) => {
    const baseUrl = api.defaults.baseURL || 'http://localhost:8000';
    const link = document.createElement('a');
    link.href = `${baseUrl}/api/documents/${id}/download`;
    link.setAttribute('download', `${title}.pdf`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  useEffect(() => {
    loadDocs();
  }, []);

  const handleDocumentAction = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) return;

    setUploading(true);
    setAnalysisResult(null);
    setByelawComparison(null);

    const formData = new FormData();
    formData.append('file', file);

    try {
      if (mode === 'analyze') {
        const res = await api.post('/api/documents/review', formData, {
          headers: { 'Content-Type': 'multipart/form-data' }
        });
        setAnalysisResult(res.data);
      } else if (mode === 'compare') {
        const res = await api.post('/api/documents/compare-byelaws', formData, {
          headers: { 'Content-Type': 'multipart/form-data' }
        });
        setByelawComparison(res.data);
      } else {
        formData.append('title', title || file.name);
        formData.append('source_type', sourceType);
        formData.append('jurisdiction', 'Karnataka');
        formData.append('version_date', '2026');
        await api.post('/api/documents/upload', formData, {
          headers: { 'Content-Type': 'multipart/form-data' }
        });
        alert('Document uploaded and indexed successfully into RAG knowledge base!');
        loadDocs();
        setFile(null);
        setTitle('');
      }
    } catch (err: any) {
      alert(`Operation failed: ${err.response?.data?.detail || err.message}`);
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-sm">
        <h1 className="text-xl font-bold text-slate-900 flex items-center gap-2 mb-1">
          <FileText className="w-5 h-5 text-emerald-600" />
          <span>Document Management, Verification & Statutory Analysis</span>
        </h1>
        <p className="text-xs text-slate-500">
          Upload notices, minutes, resolutions, and bye-laws for automated checklist verification against KCS Act 1959
        </p>

        {/* Tab switcher */}
        <div className="mt-6 flex border-b border-slate-200 gap-4 text-xs font-bold">
          <button
            onClick={() => setMode('analyze')}
            className={`pb-3 border-b-2 transition-all flex items-center gap-1.5 ${
              mode === 'analyze'
                ? 'border-emerald-600 text-emerald-700'
                : 'border-transparent text-slate-500 hover:text-slate-900'
            }`}
          >
            <FileSearch className="w-4 h-4" />
            <span>Document Checklist Analyzer (Section 13)</span>
          </button>
          <button
            onClick={() => setMode('compare')}
            className={`pb-3 border-b-2 transition-all flex items-center gap-1.5 ${
              mode === 'compare'
                ? 'border-emerald-600 text-emerald-700'
                : 'border-transparent text-slate-500 hover:text-slate-900'
            }`}
          >
            <Scale className="w-4 h-4" />
            <span>Bye-Laws Statutory Comparator (Section 14)</span>
          </button>
          <button
            onClick={() => setMode('upload')}
            className={`pb-3 border-b-2 transition-all flex items-center gap-1.5 ${
              mode === 'upload'
                ? 'border-emerald-600 text-emerald-700'
                : 'border-transparent text-slate-500 hover:text-slate-900'
            }`}
          >
            <Upload className="w-4 h-4" />
            <span>Upload to Knowledge Base</span>
          </button>
        </div>

        {/* Action Form */}
        <form onSubmit={handleDocumentAction} className="mt-6 p-5 rounded-2xl bg-slate-50 border border-slate-200/80 space-y-4 text-xs">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <label className="block font-semibold text-slate-700 mb-1">Select PDF Document</label>
              <input
                type="file"
                accept=".pdf,.txt"
                required
                onChange={(e) => setFile(e.target.files?.[0] || null)}
                className="w-full text-xs text-slate-500 file:mr-3 file:py-2 file:px-4 file:rounded-xl file:border-0 file:text-xs file:font-semibold file:bg-emerald-600 file:text-white hover:file:bg-emerald-700"
              />
            </div>
            {mode === 'upload' && (
              <>
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Document Title</label>
                  <input
                    type="text"
                    required
                    value={title}
                    onChange={(e) => setTitle(e.target.value)}
                    placeholder="e.g. Registered Society Bye-laws 2026"
                    className="w-full px-3 py-2 border border-slate-300 rounded-xl"
                  />
                </div>
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Category / Type</label>
                  <select
                    value={sourceType}
                    onChange={(e) => setSourceType(e.target.value)}
                    className="w-full px-3 py-2 border border-slate-300 rounded-xl"
                  >
                    <option value="Meeting Notice">Meeting Notice</option>
                    <option value="Meeting Minutes">Meeting Minutes</option>
                    <option value="Board Resolution">Board Resolution</option>
                    <option value="Society Bye-Laws">Society Bye-Laws</option>
                    <option value="Audit Report">Audit Report</option>
                  </select>
                </div>
              </>
            )}
          </div>

          <div className="flex justify-end pt-2">
            <button
              type="submit"
              disabled={uploading || !file}
              className="px-5 py-2.5 bg-emerald-600 hover:bg-emerald-700 disabled:opacity-50 text-white font-bold rounded-xl shadow-sm flex items-center gap-2"
            >
              <Sparkles className="w-4 h-4" />
              <span>
                {uploading
                  ? 'Processing Document...'
                  : mode === 'analyze'
                  ? 'Run Statutory Checklist Analysis'
                  : mode === 'compare'
                  ? 'Compare Bye-Laws with KCS Act'
                  : 'Upload & Index to Vector Base'}
              </span>
            </button>
          </div>
        </form>

        {/* ANALYSIS RESULTS (Section 13) */}
        {analysisResult && (
          <div className="mt-8 p-6 rounded-2xl border-2 border-emerald-300 bg-white shadow-sm space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <span className="text-[10px] font-bold uppercase tracking-wider text-emerald-700 bg-emerald-100 px-2.5 py-0.5 rounded-full">
                  Automated Document Review Report
                </span>
                <h3 className="text-base font-bold text-slate-900 mt-1">
                  Document: {analysisResult.document_name} ({analysisResult.identified_type})
                </h3>
              </div>
              <span className={`px-3 py-1 rounded-full text-xs font-bold ${
                analysisResult.status === 'PASS' ? 'bg-emerald-100 text-emerald-800' : 'bg-amber-100 text-amber-800'
              }`}>
                Status: {analysisResult.status}
              </span>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
              <div className="p-4 rounded-xl bg-slate-50 border border-slate-200">
                <span className="font-bold text-slate-700 block mb-2">Statutory Field Checklist:</span>
                <div className="space-y-1.5">
                  {Object.entries(analysisResult.extracted_fields || {}).map(([key, val]) => (
                    <div key={key} className="flex items-center justify-between text-slate-600">
                      <span>{key}</span>
                      <span className={`font-semibold ${val === 'Present' ? 'text-emerald-700' : 'text-rose-600'}`}>
                        {val === 'Present' ? '✓ Present' : '✗ Missing'}
                      </span>
                    </div>
                  ))}
                </div>
              </div>

              <div className="p-4 rounded-xl bg-slate-50 border border-slate-200">
                <span className="font-bold text-slate-700 block mb-2">Applicable Legal Standard:</span>
                <p className="text-slate-800 font-semibold mb-1">{analysisResult.applicable_source}</p>
                <p className="text-slate-500 mb-3">Section/Rule: {analysisResult.applicable_section}</p>
                <span className="font-bold text-slate-700 block mb-1">Recommended Actions:</span>
                <ul className="list-disc list-inside space-y-1 text-slate-600">
                  {analysisResult.recommended_actions?.map((act: string, i: number) => (
                    <li key={i}>{act}</li>
                  ))}
                </ul>
              </div>
            </div>
          </div>
        )}

        {/* BYE-LAW COMPARISON RESULTS (Section 14) */}
        {byelawComparison && (
          <div className="mt-8 p-6 rounded-2xl border-2 border-blue-300 bg-white shadow-sm space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <span className="text-[10px] font-bold uppercase tracking-wider text-blue-700 bg-blue-100 px-2.5 py-0.5 rounded-full">
                  Policy Comparison Engine
                </span>
                <h3 className="text-base font-bold text-slate-900 mt-1">
                  Bye-Laws vs. Karnataka Co-operative Societies Statutory Framework
                </h3>
              </div>
              <span className="text-xs text-slate-500 font-medium">
                Provisions Analyzed: {byelawComparison.analyzed_provisions}
              </span>
            </div>

            <div className="space-y-3">
              {byelawComparison.results?.map((item: any, idx: number) => (
                <div key={idx} className="p-4 rounded-xl border border-slate-200 bg-slate-50/60 text-xs space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-slate-900 text-sm">{item.topic}</span>
                    <span className={`px-2.5 py-0.5 rounded-full text-[11px] font-bold ${
                      item.comparison_status === 'MATCH' ? 'bg-emerald-100 text-emerald-800' :
                      item.comparison_status === 'NEEDS_HUMAN_REVIEW' ? 'bg-amber-100 text-amber-800' :
                      'bg-rose-100 text-rose-800'
                    }`}>
                      {item.comparison_status}
                    </span>
                  </div>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-2 text-slate-600">
                    <div className="bg-white p-2.5 rounded-lg border border-slate-200/80">
                      <span className="font-semibold text-slate-500 block mb-0.5">Statutory Reference:</span>
                      <p className="text-slate-800">{item.statutory_source}</p>
                      <p className="text-[11px] text-slate-500 mt-1">{item.statutory_text}</p>
                    </div>
                    <div className="bg-white p-2.5 rounded-lg border border-slate-200/80">
                      <span className="font-semibold text-slate-500 block mb-0.5">Observation / Recommendation:</span>
                      <p className="text-slate-700">{item.observation}</p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
            <p className="text-[11px] text-slate-500 italic text-center">
              Note: Automated comparison provides guidance only. Formal statutory amendments require registration with the Registrar.
            </p>
          </div>
        )}

        {/* Existing Legal Documents Register */}
        <div className="mt-8">
          <h3 className="text-sm font-bold text-slate-900 mb-3">Registered Authoritative Documents in System</h3>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 text-slate-600 uppercase tracking-wider font-semibold border-b border-slate-200">
                <tr>
                  <th className="py-3 px-4">Source ID</th>
                  <th className="py-3 px-4">Title</th>
                  <th className="py-3 px-4">Type</th>
                  <th className="py-3 px-4">Jurisdiction</th>
                  <th className="py-3 px-4">Chunks</th>
                  <th className="py-3 px-4">Status</th>
                  <th className="py-3 px-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {documents.map((d) => (
                  <tr key={d.id} className="hover:bg-slate-50/60">
                    <td className="py-3.5 px-4 font-mono font-semibold text-slate-800">{d.source_id}</td>
                    <td className="py-3.5 px-4 font-medium text-slate-900">{d.title}</td>
                    <td className="py-3.5 px-4 text-slate-600">{d.source_type}</td>
                    <td className="py-3.5 px-4 text-slate-600">{d.jurisdiction}</td>
                    <td className="py-3.5 px-4 font-bold text-emerald-700">{d.total_chunks}</td>
                    <td className="py-3.5 px-4">
                      <span className="px-2 py-0.5 rounded-full text-xs font-bold bg-emerald-100 text-emerald-800">
                        {d.ingestion_status}
                      </span>
                    </td>
                    <td className="py-3.5 px-4 text-right">
                      <div className="flex items-center justify-end gap-1.5">
                        <button
                          onClick={() => handleView(d.id)}
                          className="px-2.5 py-1 bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold rounded-lg flex items-center gap-1 transition-colors"
                          title="View PDF Document inline in browser"
                        >
                          <Eye className="w-3.5 h-3.5 text-emerald-600" />
                          <span>View</span>
                        </button>
                        <button
                          onClick={() => handleDownload(d.id, d.title)}
                          className="px-2.5 py-1 bg-emerald-50 hover:bg-emerald-100 text-emerald-700 font-semibold rounded-lg flex items-center gap-1 transition-colors"
                          title="Download PDF file"
                        >
                          <Download className="w-3.5 h-3.5" />
                          <span>Download</span>
                        </button>
                        {d.source_url && (
                          <a
                            href={d.source_url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="p-1 text-slate-400 hover:text-slate-600 rounded"
                            title="Open Official Statutory Portal"
                          >
                            <ExternalLink className="w-3.5 h-3.5" />
                          </a>
                        )}
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
};

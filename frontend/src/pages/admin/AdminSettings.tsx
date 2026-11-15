import React, { useState, useEffect } from 'react';
import api from '../../services/api';
import { Settings, Shield, Bot, Database, CheckCircle2 } from 'lucide-react';

export const AdminSettings: React.FC = () => {
  const [settings, setSettings] = useState<any>(null);

  useEffect(() => {
    const fetchSettings = async () => {
      try {
        const res = await api.get('/api/admin/settings');
        setSettings(res.data);
      } catch (err) {
        console.error('Error fetching settings:', err);
      }
    };
    fetchSettings();
  }, []);

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-sm">
        <h1 className="text-xl font-bold text-slate-900 flex items-center gap-2 mb-1">
          <Settings className="w-5 h-5 text-emerald-600" />
          <span>System & Statutory AI Configuration</span>
        </h1>
        <p className="text-xs text-slate-500">
          Environment parameters, vector search hyperparameters, and RAG grounding controls
        </p>

        <div className="mt-6 space-y-6 text-xs">
          <div className="p-5 rounded-2xl bg-slate-50 border border-slate-200/80 space-y-3">
            <h3 className="font-bold text-sm text-slate-900 flex items-center gap-2">
              <Bot className="w-4 h-4 text-emerald-600" />
              <span>RAG Retrieval Hyperparameters</span>
            </h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-slate-500 mb-1">Top-K Retrieved Chunks</label>
                <input
                  type="text"
                  disabled
                  value={settings?.rag_top_k || 5}
                  className="w-full px-3 py-2 bg-white border border-slate-300 rounded-xl font-mono text-slate-800"
                />
              </div>
              <div>
                <label className="block text-slate-500 mb-1">Minimum Retrieval Similarity Threshold</label>
                <input
                  type="text"
                  disabled
                  value={settings?.similarity_threshold || 0.05}
                  className="w-full px-3 py-2 bg-white border border-slate-300 rounded-xl font-mono text-slate-800"
                />
              </div>
            </div>
          </div>

          <div className="p-5 rounded-2xl bg-slate-50 border border-slate-200/80 space-y-3">
            <h3 className="font-bold text-sm text-slate-900 flex items-center gap-2">
              <Database className="w-4 h-4 text-emerald-600" />
              <span>Configured Statutory Knowledge Sources</span>
            </h3>
            <div className="space-y-2">
              {settings?.statutory_acts_loaded?.map((act: string, idx: number) => (
                <div key={idx} className="p-3 rounded-xl bg-white border border-slate-200 text-slate-800 font-semibold flex items-center justify-between">
                  <span>{act}</span>
                  <span className="text-xs font-bold text-emerald-700 bg-emerald-100 px-2 py-0.5 rounded">
                    Verified Grounding Active
                  </span>
                </div>
              ))}
            </div>
          </div>

          <div className="p-5 rounded-2xl bg-slate-50 border border-slate-200/80 space-y-2">
            <h3 className="font-bold text-sm text-slate-900 flex items-center gap-2">
              <Shield className="w-4 h-4 text-emerald-600" />
              <span>Zero-Hallucination Legal Grounding Policy</span>
            </h3>
            <p className="text-slate-600 leading-relaxed">
              Strict legal rule enabled: Whenever retrieval confidence is insufficient, the system abstains and outputs
              <em>"I could not find sufficient supporting information in the configured knowledge base."</em>
              Fabrication of legal sections or citations is strictly prohibited.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

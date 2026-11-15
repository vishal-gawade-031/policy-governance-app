import React from 'react';
import { Link } from 'react-router-dom';
import { Landmark, Scale, BookOpen, ShieldCheck, ArrowLeft } from 'lucide-react';

export const AboutPage: React.FC = () => {
  return (
    <div className="min-h-screen bg-slate-50 py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-4xl mx-auto space-y-8">
        <Link to="/login" className="inline-flex items-center gap-1.5 text-xs font-bold text-emerald-700 hover:underline">
          <ArrowLeft className="w-4 h-4" />
          <span>Back to Portal Login</span>
        </Link>

        <div className="bg-white rounded-3xl border border-slate-200 p-8 shadow-sm space-y-6">
          <div className="flex items-center gap-3">
            <div className="w-12 h-12 rounded-2xl bg-emerald-600 text-white flex items-center justify-center">
              <Landmark className="w-6 h-6" />
            </div>
            <div>
              <h1 className="text-2xl font-bold text-slate-900">About the Project</h1>
              <p className="text-xs text-slate-500">
                AI-Powered Policy Intelligence and Governance Compliance System for Cooperative Societies
              </p>
            </div>
          </div>

          <div className="space-y-4 text-xs text-slate-700 leading-relaxed">
            <p>
              This application is a production-style academic project designed for agricultural credit and producer cooperative societies in Karnataka.
              It brings together cooperative administration, statutory document processing, and Retrieval-Augmented Generation (RAG) to ensure strict adherence to state cooperative laws.
            </p>

            <h3 className="text-sm font-bold text-slate-900 pt-2">Authoritative Statutory Sources:</h3>
            <ul className="list-disc list-inside space-y-1 text-slate-600">
              <li><strong>Karnataka Co-operative Societies Act, 1959</strong> (Act No. 11 of 1959)</li>
              <li><strong>Karnataka Co-operative Societies Rules, 1960 / 2013 Amendment</strong></li>
              <li><strong>Karnataka Souharda Sahakari Act, 1997</strong> (Karnataka Act No. 17 of 2000)</li>
              <li><strong>Registered Model Society Bye-laws</strong></li>
            </ul>

            <h3 className="text-sm font-bold text-slate-900 pt-2">Core Philosophy & Legal Data Rules:</h3>
            <p>
              The system operates under a strict anti-hallucination mandate. AI assistance provides rapid informational guidance and statutory citations with chapter, section, and page number evidence, but never replaces formal legal counsel. When evidence is insufficient, the system explicitly abstains rather than inventing legal rules.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

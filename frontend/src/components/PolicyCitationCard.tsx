import React from 'react';
import { BookOpen, Scale, AlertCircle, FileText, CheckCircle2 } from 'lucide-react';
import { SourceCitation } from '../types';

interface PolicyCitationCardProps {
  answer: string;
  sources: SourceCitation[];
  intent?: string;
  confidence?: number;
  disclaimer?: string;
}

export const PolicyCitationCard: React.FC<PolicyCitationCardProps> = ({
  answer,
  sources,
  intent,
  confidence,
  disclaimer,
}) => {
  const isInsufficient = answer.toLowerCase().includes('could not find sufficient');

  return (
    <div className="rounded-2xl border border-slate-200 bg-white shadow-sm overflow-hidden text-left">
      {/* Header bar */}
      <div className="bg-slate-900 text-white px-5 py-3.5 flex items-center justify-between border-b border-slate-800">
        <div className="flex items-center gap-2.5">
          <Scale className="w-5 h-5 text-amber-400" />
          <span className="font-semibold text-sm tracking-wide">
            Statutory Policy Intelligence & Compliance Verification
          </span>
        </div>
        <div className="flex items-center gap-2">
          {intent && (
            <span className="text-xs uppercase tracking-wider font-semibold px-2.5 py-0.5 rounded-full bg-slate-800 text-slate-300 border border-slate-700">
              {intent.replace('_', ' ')}
            </span>
          )}
          {confidence !== undefined && (
            <span className={`text-xs font-semibold px-2.5 py-0.5 rounded-full ${
              confidence > 0.3 ? 'bg-emerald-950 text-emerald-300 border border-emerald-800' : 'bg-amber-950 text-amber-300 border border-amber-800'
            }`}>
              Confidence: {Math.round(confidence * 100)}%
            </span>
          )}
        </div>
      </div>

      <div className="p-6 space-y-6">
        {/* ANSWER SECTION */}
        <div>
          <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-slate-400 mb-2">
            <CheckCircle2 className="w-4 h-4 text-emerald-600" />
            <span>Answer</span>
          </div>
          <div className={`p-4 rounded-xl text-slate-800 text-sm leading-relaxed border ${
            isInsufficient 
              ? 'bg-amber-50/70 border-amber-200 text-amber-900 font-medium'
              : 'bg-emerald-50/40 border-emerald-100'
          }`}>
            {answer}
          </div>
        </div>

        {/* SOURCES & CITATIONS SECTION */}
        {sources && sources.length > 0 && (
          <div>
            <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-slate-400 mb-3">
              <BookOpen className="w-4 h-4 text-blue-600" />
              <span>Statutory Sources & Evidence ({sources.length})</span>
            </div>
            <div className="space-y-3">
              {sources.map((src, idx) => (
                <div
                  key={idx}
                  className="p-4 rounded-xl border border-slate-200 bg-slate-50/70 hover:bg-slate-50 transition-colors"
                >
                  <div className="flex flex-wrap items-center justify-between gap-2 mb-2">
                    <span className="font-semibold text-slate-900 text-sm flex items-center gap-1.5">
                      <FileText className="w-4 h-4 text-slate-500" />
                      {src.document_name}
                    </span>
                    <div className="flex items-center gap-2">
                      {src.section && (
                        <span className="text-xs font-medium px-2 py-0.5 rounded bg-blue-100 text-blue-800">
                          {src.section}
                        </span>
                      )}
                      {src.page && (
                        <span className="text-xs font-medium px-2 py-0.5 rounded bg-slate-200 text-slate-700">
                          Page {src.page}
                        </span>
                      )}
                    </div>
                  </div>

                  <p className="text-xs text-slate-600 font-mono bg-white p-3 rounded-lg border border-slate-200/80 leading-relaxed max-h-40 overflow-y-auto">
                    "{src.excerpt}"
                  </p>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* DISCLAIMER */}
        <div className="pt-3 border-t border-slate-100 flex items-start gap-2.5 text-xs text-slate-500">
          <AlertCircle className="w-4 h-4 text-amber-500 shrink-0 mt-0.5" />
          <p>
            {disclaimer ||
              'Disclaimer: This output is provided by an informational compliance assistant and is not a substitute for formal statutory legal advice or authorized legal counsel.'}
          </p>
        </div>
      </div>
    </div>
  );
};

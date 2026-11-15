import React from 'react';
import { Link } from 'react-router-dom';
import { HelpCircle, ArrowLeft, Bot, Shield, Users } from 'lucide-react';

export const HelpPage: React.FC = () => {
  return (
    <div className="min-h-screen bg-slate-50 py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-4xl mx-auto space-y-8">
        <Link to="/login" className="inline-flex items-center gap-1.5 text-xs font-bold text-emerald-700 hover:underline">
          <ArrowLeft className="w-4 h-4" />
          <span>Back to Portal Login</span>
        </Link>

        <div className="bg-white rounded-3xl border border-slate-200 p-8 shadow-sm space-y-6">
          <div className="flex items-center gap-3">
            <div className="w-12 h-12 rounded-2xl bg-blue-600 text-white flex items-center justify-center">
              <HelpCircle className="w-6 h-6" />
            </div>
            <div>
              <h1 className="text-2xl font-bold text-slate-900">User Assistance & Frequently Asked Questions</h1>
              <p className="text-xs text-slate-500">
                Guide for Farmers, Staff, and Administrators
              </p>
            </div>
          </div>

          <div className="space-y-4 text-xs text-slate-700">
            <div className="p-4 rounded-xl bg-slate-50 border border-slate-200">
              <h4 className="font-bold text-slate-900 mb-1">How do I switch roles for testing?</h4>
              <p className="text-slate-600 leading-relaxed">
                Use the top navigation bar's "Quick Role Demo" switcher or sign in using the 1-click demo buttons on the login screen.
              </p>
            </div>

            <div className="p-4 rounded-xl bg-slate-50 border border-slate-200">
              <h4 className="font-bold text-slate-900 mb-1">What does the AI Policy Assistant cite?</h4>
              <p className="text-slate-600 leading-relaxed">
                Every statutory answer is backed by retrieved passages from the Karnataka Co-operative Societies Act 1959, Rules 2013, or Souharda Act 1997, along with the exact section and page number.
              </p>
            </div>

            <div className="p-4 rounded-xl bg-slate-50 border border-slate-200">
              <h4 className="font-bold text-slate-900 mb-1">How can I submit a new membership application?</h4>
              <p className="text-slate-600 leading-relaxed">
                Log in as a Farmer, navigate to "My Applications", and click "New Application". Staff can review and approve it from the Staff portal.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

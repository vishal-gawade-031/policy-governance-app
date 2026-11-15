import React from 'react';
import { ChatbotView } from '../../components/ChatbotView';

export const StaffChatbot: React.FC = () => {
  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-xl font-bold text-slate-900">
          Staff Statutory Policy & Compliance Assistant
        </h1>
        <p className="text-xs text-slate-500">
          Inquire into procedural rules, registers maintenance, general body meeting notice periods, auditor panels, and compliance duties.
        </p>
      </div>

      <ChatbotView
        roleTitle="Staff Statutory Assistant"
        defaultQuestions={[
          "What records should the society maintain at its registered office?",
          "What is the statutory notice period for general body meetings?",
          "Which rule applies to preparation of the panel of auditors?",
          "What are the disqualifications for directors under Section 29C?",
          "What are the rules regarding loan sanctioning and first charge under Section 32?",
          "How should surcharge proceedings under Section 69 be handled?"
        ]}
      />
    </div>
  );
};

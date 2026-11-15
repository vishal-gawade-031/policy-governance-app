import React from 'react';
import { ChatbotView } from '../../components/ChatbotView';

export const FarmerChatbot: React.FC = () => {
  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-xl font-bold text-slate-900">
          Farmer Member Policy & Compliance Assistant
        </h1>
        <p className="text-xs text-slate-500">
          Ask questions in simple language regarding membership, land eligibility, loans, crop support, or general body meetings.
        </p>
      </div>

      <ChatbotView
        roleTitle="Farmer Policy Assistant"
        defaultQuestions={[
          "What documents are required for membership?",
          "How can I check my membership status?",
          "What is an annual general body meeting?",
          "How can I submit a complaint?",
          "Where can I find society notices?",
          "What are the qualifications to join as a member?"
        ]}
      />
    </div>
  );
};

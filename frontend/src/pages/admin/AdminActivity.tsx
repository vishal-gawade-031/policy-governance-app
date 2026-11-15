import React, { useState, useEffect } from 'react';
import api from '../../services/api';
import { AlertCircle, Clock, Shield, User } from 'lucide-react';

export const AdminActivity: React.FC = () => {
  const [logs, setLogs] = useState<any[]>([]);

  useEffect(() => {
    const fetchLogs = async () => {
      try {
        const res = await api.get('/api/admin/activity');
        setLogs(res.data);
      } catch (err) {
        console.error('Error fetching activity logs:', err);
      }
    };
    fetchLogs();
  }, []);

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-sm">
        <h1 className="text-xl font-bold text-slate-900 flex items-center gap-2 mb-1">
          <AlertCircle className="w-5 h-5 text-emerald-600" />
          <span>System Activity Audit Logs & Traceability</span>
        </h1>
        <p className="text-xs text-slate-500">
          Immutable audit trail recording administrative actions, member submissions, approvals, and compliance evaluations
        </p>

        <div className="mt-6 overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 text-slate-600 uppercase tracking-wider font-semibold border-b border-slate-200">
              <tr>
                <th className="py-3 px-4">Log ID</th>
                <th className="py-3 px-4">Timestamp</th>
                <th className="py-3 px-4">User Email</th>
                <th className="py-3 px-4">Action</th>
                <th className="py-3 px-4">Entity Type</th>
                <th className="py-3 px-4">Entity ID</th>
                <th className="py-3 px-4">Details</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {logs.map((l) => (
                <tr key={l.id} className="hover:bg-slate-50/60">
                  <td className="py-3 px-4 font-mono font-bold text-slate-700">#{l.id}</td>
                  <td className="py-3 px-4 text-slate-500 font-mono text-[11px]">{l.timestamp}</td>
                  <td className="py-3 px-4 font-medium text-slate-900">{l.user_email || 'System'}</td>
                  <td className="py-3 px-4">
                    <span className="px-2 py-0.5 rounded bg-slate-100 text-slate-800 font-bold text-[10px]">
                      {l.action}
                    </span>
                  </td>
                  <td className="py-3 px-4 text-slate-600">{l.entity_type}</td>
                  <td className="py-3 px-4 font-mono text-slate-800">{l.entity_id}</td>
                  <td className="py-3 px-4 text-slate-700 max-w-sm">{l.details}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

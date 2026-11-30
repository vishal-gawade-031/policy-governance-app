import React, { useState, useEffect } from 'react';
import { Landmark, ShieldAlert, Download, PlusCircle, ArrowDownLeft, RefreshCw } from 'lucide-react';
import api from '../../services/api';
import { useAuth } from '../../hooks/useAuth';
import { DemoBankAccount } from '../../types';

export const FarmerDemoBank: React.FC = () => {
  const { user } = useAuth();
  const [account, setAccount] = useState<DemoBankAccount | null>(null);
  const [loading, setLoading] = useState(true);
  const [creating, setCreating] = useState(false);
  const [holderName, setHolderName] = useState(user?.full_name || '');
  const [initialBalance, setInitialBalance] = useState('5000');
  const [message, setMessage] = useState('');

  const loadAccount = async () => {
    setLoading(true);
    try {
      const res = await api.get('/api/crop-loans/demo-bank/account');
      setAccount(res.data.account || null);
    } catch (err) {
      console.error('Error loading demo bank account:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAccount();
  }, []);

  const handleCreateDemoAccount = async (e: React.FormEvent) => {
    e.preventDefault();
    setCreating(true);
    setMessage('');
    try {
      const res = await api.post('/api/crop-loans/demo-bank/account', {
        account_holder_name: holderName.trim() || user?.full_name,
        initial_demo_balance: parseFloat(initialBalance) || 5000,
      });
      setAccount(res.data.account);
      setMessage('Fictional DEMO bank account activated for academic simulation.');
    } catch (err: any) {
      setMessage(err?.response?.data?.detail || 'Could not create demo account.');
    } finally {
      setCreating(false);
    }
  };

  const downloadReceipt = async (txnId: string) => {
    const res = await api.get(`/api/crop-loans/demo-bank/transactions/${txnId}/receipt`, {
      responseType: 'blob',
    });
    const url = window.URL.createObjectURL(new Blob([res.data]));
    const a = document.createElement('a');
    a.href = url;
    a.download = `DEMO_Receipt_${txnId}.pdf`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    window.URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-6">
      {/* Prominent Simulation Disclaimer Banner */}
      <div className="rounded-3xl bg-gradient-to-r from-amber-700 via-amber-600 to-orange-700 p-6 text-white shadow-sm border border-amber-500">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div className="space-y-1">
            <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-black/25 text-amber-100 text-[11px] font-bold uppercase tracking-wider">
              <ShieldAlert className="w-3.5 h-3.5" />
              <span>DEMO / SIMULATION BANKING MODULE</span>
            </div>
            <h1 className="text-2xl font-bold">Fictional Farmer Demo Bank Account</h1>
            <p className="text-xs text-amber-100 max-w-2xl">
              Academic MCA Project Demonstration Only. Demo balances, masked account numbers, and loan credits are simulated ledger records — NEVER actual banking or NEFT/RTGS transfers.
            </p>
          </div>
          <button
            onClick={loadAccount}
            className="px-3.5 py-2 rounded-xl bg-black/20 hover:bg-black/30 text-white text-xs font-semibold flex items-center gap-1.5 self-start cursor-pointer"
          >
            <RefreshCw className="w-4 h-4" />
            <span>Refresh Ledger</span>
          </button>
        </div>
      </div>

      {message && (
        <div className="p-3.5 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs font-semibold">
          {message}
        </div>
      )}

      {loading ? (
        <div className="bg-white rounded-2xl border border-slate-200 p-8 text-center text-sm text-slate-400">
          Loading DEMO banking ledger...
        </div>
      ) : !account ? (
        <form onSubmit={handleCreateDemoAccount} className="bg-white rounded-2xl border border-slate-200 p-6 max-w-lg space-y-4 shadow-2xs">
          <div className="flex items-center gap-2.5">
            <Landmark className="w-5 h-5 text-amber-600" />
            <h2 className="text-base font-bold text-slate-900">Open Fictional Demo Bank Account</h2>
          </div>
          <p className="text-xs text-slate-500">
            Create a simulated cooperative savings account to test approved crop loan disbursement and downloadable transaction receipts.
          </p>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Account Holder Name</label>
            <input
              type="text"
              required
              value={holderName}
              onChange={(e) => setHolderName(e.target.value)}
              className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Starting Demo Balance (INR)</label>
            <input
              type="number"
              min="0"
              max="100000"
              value={initialBalance}
              onChange={(e) => setInitialBalance(e.target.value)}
              className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm"
            />
          </div>
          <button
            type="submit"
            disabled={creating}
            className="px-4 py-2.5 rounded-xl bg-amber-600 hover:bg-amber-700 text-white font-bold text-xs flex items-center gap-1.5 cursor-pointer"
          >
            <PlusCircle className="w-4 h-4" />
            <span>{creating ? 'Creating...' : 'Create Demo Bank Account'}</span>
          </button>
        </form>
      ) : (
        <div className="space-y-6">
          {/* Account Card */}
          <div className="bg-white rounded-2xl border border-slate-200/90 p-6 shadow-2xs grid grid-cols-1 md:grid-cols-4 gap-4 items-center">
            <div>
              <div className="text-[10px] font-bold uppercase tracking-wider text-amber-700">DEMO ACCOUNT (SIMULATION)</div>
              <div className="text-base font-bold text-slate-900 mt-1">{account.account_holder_name}</div>
              <div className="text-xs text-slate-500">{account.bank_name}</div>
            </div>
            <div>
              <div className="text-xs text-slate-500">Masked Account Number</div>
              <div className="text-lg font-mono font-bold text-slate-800">{account.account_number_masked}</div>
              <div className="text-[11px] text-slate-400">IFSC: {account.ifsc_code}</div>
            </div>
            <div>
              <div className="text-xs text-slate-500">Demo Account ID</div>
              <div className="text-sm font-semibold text-slate-800">{account.account_id}</div>
            </div>
            <div className="p-4 rounded-2xl bg-amber-50 border border-amber-200 text-right">
              <div className="text-[11px] font-bold uppercase text-amber-800">Simulated Demo Balance</div>
              <div className="text-2xl font-extrabold text-amber-950">₹{account.demo_balance.toLocaleString('en-IN')}</div>
            </div>
          </div>

          {/* Transaction History */}
          <div className="bg-white rounded-2xl border border-slate-200/90 p-6 shadow-2xs space-y-4">
            <h2 className="text-base font-bold text-slate-900">Simulated Transaction History</h2>
            {account.transactions.length === 0 ? (
              <p className="text-xs text-slate-500">
                No simulated loan disbursement credits recorded yet. Once an Approved crop loan is disbursed by authorized staff, the credit entry and receipt will appear here.
              </p>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left border-collapse text-xs">
                  <thead>
                    <tr className="border-b border-slate-200 text-slate-500 font-semibold">
                      <th className="py-2.5 pr-3">Transaction ID</th>
                      <th className="py-2.5 pr-3">Loan ID</th>
                      <th className="py-2.5 pr-3">Previous Balance</th>
                      <th className="py-2.5 pr-3">Simulated Credit</th>
                      <th className="py-2.5 pr-3">New Demo Balance</th>
                      <th className="py-2.5 pr-3">Date</th>
                      <th className="py-2.5 text-right">Receipt</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {account.transactions.map((txn) => (
                      <tr key={txn.transaction_id} className="hover:bg-slate-50/80">
                        <td className="py-3 pr-3 font-mono font-bold text-slate-800">
                          {txn.transaction_id}
                          <span className="ml-1.5 text-[10px] px-1.5 py-0.5 rounded bg-amber-100 text-amber-800">SIMULATED</span>
                        </td>
                        <td className="py-3 pr-3 font-semibold text-slate-700">{txn.loan_application_id || '-'}</td>
                        <td className="py-3 pr-3 text-slate-600">₹{txn.previous_balance.toLocaleString('en-IN')}</td>
                        <td className="py-3 pr-3 font-bold text-emerald-700">
                          <span className="inline-flex items-center gap-0.5">
                            <ArrowDownLeft className="w-3.5 h-3.5" />+₹{txn.amount.toLocaleString('en-IN')}
                          </span>
                        </td>
                        <td className="py-3 pr-3 font-bold text-slate-900">₹{txn.new_balance.toLocaleString('en-IN')}</td>
                        <td className="py-3 pr-3 text-slate-500">
                          {txn.created_at ? new Date(txn.created_at).toLocaleString() : '-'}
                        </td>
                        <td className="py-3 text-right">
                          <button
                            onClick={() => downloadReceipt(txn.transaction_id)}
                            className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-amber-600 hover:bg-amber-700 text-white font-semibold cursor-pointer"
                          >
                            <Download className="w-3.5 h-3.5" />
                            <span>Receipt PDF</span>
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

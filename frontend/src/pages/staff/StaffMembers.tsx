import React, { useState, useEffect } from 'react';
import api from '../../services/api';
import { Users, Search, PlusCircle, Filter } from 'lucide-react';

export const StaffMembers: React.FC = () => {
  const [members, setMembers] = useState<any[]>([]);
  const [search, setSearch] = useState('');
  const [showModal, setShowModal] = useState(false);
  const [formData, setFormData] = useState({
    society_id: 'SOC001',
    name: '',
    village: '',
    phone_masked: '',
    land_acres: 0,
    primary_crop: 'Paddy',
    preferred_language: 'Kannada'
  });
  const [loading, setLoading] = useState(false);

  const loadMembers = async () => {
    try {
      const res = await api.get(`/api/members${search ? `?search=${encodeURIComponent(search)}` : ''}`);
      setMembers(res.data);
    } catch (err) {
      console.error('Error fetching members:', err);
    }
  };

  useEffect(() => {
    loadMembers();
  }, [search]);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      await api.post('/api/members', formData);
      setShowModal(false);
      setFormData({
        society_id: 'SOC001',
        name: '',
        village: '',
        phone_masked: '',
        land_acres: 0,
        primary_crop: 'Paddy',
        preferred_language: 'Kannada'
      });
      loadMembers();
    } catch (err) {
      console.error('Error creating member:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-sm">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <h1 className="text-xl font-bold text-slate-900 flex items-center gap-2">
              <Users className="w-5 h-5 text-emerald-600" />
              <span>Members Directory & Share Register</span>
            </h1>
            <p className="text-xs text-slate-500 mt-1">
              Maintained under Section 16 of KCS Act 1959 and Rule 13 of Karnataka Co-operative Societies Rules
            </p>
          </div>
          <button
            onClick={() => setShowModal(true)}
            className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-semibold text-xs shadow-sm"
          >
            <PlusCircle className="w-4 h-4" />
            <span>Add Member</span>
          </button>
        </div>

        {/* Search Bar */}
        <div className="mt-6 flex items-center gap-3">
          <div className="relative flex-1">
            <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-3" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search by member name, ID (e.g. F0001), or village..."
              className="w-full pl-10 pr-4 py-2.5 rounded-xl border border-slate-300 text-xs focus:ring-2 focus:ring-emerald-500 focus:outline-none"
            />
          </div>
        </div>

        {/* Members Table */}
        <div className="mt-6 overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 text-slate-600 uppercase tracking-wider font-semibold border-b border-slate-200">
              <tr>
                <th className="py-3 px-4">Member ID</th>
                <th className="py-3 px-4">Full Name</th>
                <th className="py-3 px-4">Village</th>
                <th className="py-3 px-4">Phone</th>
                <th className="py-3 px-4">Land (Acres)</th>
                <th className="py-3 px-4">Primary Crop</th>
                <th className="py-3 px-4">Status</th>
                <th className="py-3 px-4">Language</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {members.map((m) => (
                <tr key={m.id} className="hover:bg-slate-50/60">
                  <td className="py-3.5 px-4 font-mono font-semibold text-slate-800">{m.member_id}</td>
                  <td className="py-3.5 px-4 font-semibold text-slate-900">{m.name}</td>
                  <td className="py-3.5 px-4 text-slate-600">{m.village}</td>
                  <td className="py-3.5 px-4 text-slate-500">{m.phone_masked || '98XXXX0000'}</td>
                  <td className="py-3.5 px-4 text-slate-700">{m.land_acres}</td>
                  <td className="py-3.5 px-4 text-slate-700">{m.primary_crop || 'Paddy'}</td>
                  <td className="py-3.5 px-4">
                    <span className="px-2.5 py-1 rounded-full text-xs font-bold bg-emerald-100 text-emerald-800">
                      {m.membership_status}
                    </span>
                  </td>
                  <td className="py-3.5 px-4 text-slate-500">{m.preferred_language}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {showModal && (
        <div className="fixed inset-0 bg-slate-900/60 backdrop-blur-xs flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 shadow-2xl border border-slate-200">
            <h3 className="text-base font-bold text-slate-900 mb-4">Admit New Cooperative Member</h3>
            <form onSubmit={handleCreate} className="space-y-4 text-xs">
              <div>
                <label className="block font-semibold text-slate-700 mb-1">Full Name</label>
                <input
                  type="text"
                  required
                  value={formData.name}
                  onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-300 rounded-xl"
                />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Village</label>
                  <input
                    type="text"
                    required
                    value={formData.village}
                    onChange={(e) => setFormData({ ...formData, village: e.target.value })}
                    className="w-full px-3 py-2 border border-slate-300 rounded-xl"
                  />
                </div>
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Phone</label>
                  <input
                    type="text"
                    value={formData.phone_masked}
                    onChange={(e) => setFormData({ ...formData, phone_masked: e.target.value })}
                    placeholder="98XXXX1234"
                    className="w-full px-3 py-2 border border-slate-300 rounded-xl"
                  />
                </div>
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Land (Acres)</label>
                  <input
                    type="number"
                    step="0.1"
                    required
                    value={formData.land_acres}
                    onChange={(e) => setFormData({ ...formData, land_acres: parseFloat(e.target.value) })}
                    className="w-full px-3 py-2 border border-slate-300 rounded-xl"
                  />
                </div>
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Primary Crop</label>
                  <input
                    type="text"
                    value={formData.primary_crop}
                    onChange={(e) => setFormData({ ...formData, primary_crop: e.target.value })}
                    className="w-full px-3 py-2 border border-slate-300 rounded-xl"
                  />
                </div>
              </div>

              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowModal(false)}
                  className="px-4 py-2 text-slate-600 hover:bg-slate-100 rounded-xl font-semibold"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={loading}
                  className="px-5 py-2 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl font-bold shadow-sm"
                >
                  {loading ? 'Saving...' : 'Register Member'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

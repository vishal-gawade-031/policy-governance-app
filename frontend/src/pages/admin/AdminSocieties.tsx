import React, { useState, useEffect } from 'react';
import api from '../../services/api';
import { Building2, PlusCircle, CheckCircle2, MapPin } from 'lucide-react';

export const AdminSocieties: React.FC = () => {
  const [societies, setSocieties] = useState<any[]>([]);
  const [showModal, setShowModal] = useState(false);
  const [newSoc, setNewSoc] = useState({
    society_id: '',
    name: '',
    society_type: 'Agricultural Credit',
    district: 'Mandya',
    taluk: 'Srirangapatna',
    registration_no: '',
    bye_law_version: '3.1'
  });

  const loadSocieties = async () => {
    try {
      const res = await api.get('/api/admin/societies');
      setSocieties(res.data);
    } catch (err) {
      console.error('Error fetching societies:', err);
    }
  };

  useEffect(() => {
    loadSocieties();
  }, []);

  const handleCreateSoc = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post('/api/admin/societies', newSoc);
      setShowModal(false);
      setNewSoc({
        society_id: '',
        name: '',
        society_type: 'Agricultural Credit',
        district: 'Mandya',
        taluk: 'Srirangapatna',
        registration_no: '',
        bye_law_version: '3.1'
      });
      loadSocieties();
    } catch (err) {
      console.error('Error creating society:', err);
    }
  };

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-sm">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <h1 className="text-xl font-bold text-slate-900 flex items-center gap-2">
              <Building2 className="w-5 h-5 text-emerald-600" />
              <span>Registered Cooperative Societies Directory</span>
            </h1>
            <p className="text-xs text-slate-500 mt-1">
              Supervised agricultural credit and producer societies registered under Karnataka Co-operative Societies Act, 1959
            </p>
          </div>
          <button
            onClick={() => setShowModal(true)}
            className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-semibold text-xs shadow-sm"
          >
            <PlusCircle className="w-4 h-4" />
            <span>Register Society</span>
          </button>
        </div>

        <div className="mt-6 grid grid-cols-1 md:grid-cols-3 gap-6">
          {societies.map((soc) => (
            <div key={soc.id} className="p-5 rounded-2xl border border-slate-200 bg-slate-50/70 space-y-3">
              <div className="flex items-center justify-between">
                <span className="font-mono font-bold text-xs text-emerald-800 bg-emerald-100 px-2 py-0.5 rounded">
                  {soc.society_id}
                </span>
                <span className="text-xs font-bold text-emerald-700">● {soc.status}</span>
              </div>
              <h3 className="text-base font-bold text-slate-900 leading-snug">{soc.name}</h3>
              <div className="text-xs text-slate-600 space-y-1">
                <div>Type: <strong>{soc.society_type}</strong></div>
                <div>Jurisdiction: <strong>{soc.taluk}, {soc.district}</strong></div>
                <div>Reg No: <span className="font-mono">{soc.registration_no}</span></div>
                <div>Registered Bye-Law Version: <strong>v{soc.bye_law_version}</strong></div>
                <div>Registered Members: <strong>{soc.members_count || 20}+</strong></div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {showModal && (
        <div className="fixed inset-0 bg-slate-900/60 backdrop-blur-xs flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 shadow-2xl border border-slate-200">
            <h3 className="text-base font-bold text-slate-900 mb-4">Register New Cooperative Society</h3>
            <form onSubmit={handleCreateSoc} className="space-y-4 text-xs">
              <div>
                <label className="block font-semibold text-slate-700 mb-1">Society Name</label>
                <input
                  type="text"
                  required
                  placeholder="e.g. Tungabhadra Farmers Cooperative Society"
                  value={newSoc.name}
                  onChange={(e) => setNewSoc({ ...newSoc, name: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-300 rounded-xl"
                />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">District</label>
                  <input
                    type="text"
                    required
                    value={newSoc.district}
                    onChange={(e) => setNewSoc({ ...newSoc, district: e.target.value })}
                    className="w-full px-3 py-2 border border-slate-300 rounded-xl"
                  />
                </div>
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Taluk</label>
                  <input
                    type="text"
                    required
                    value={newSoc.taluk}
                    onChange={(e) => setNewSoc({ ...newSoc, taluk: e.target.value })}
                    className="w-full px-3 py-2 border border-slate-300 rounded-xl"
                  />
                </div>
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Society Type</label>
                  <select
                    value={newSoc.society_type}
                    onChange={(e) => setNewSoc({ ...newSoc, society_type: e.target.value })}
                    className="w-full px-3 py-2 border border-slate-300 rounded-xl"
                  >
                    <option value="Agricultural Credit">Agricultural Credit</option>
                    <option value="Producer Cooperative">Producer Cooperative</option>
                    <option value="Marketing Cooperative">Marketing Cooperative</option>
                  </select>
                </div>
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Bye-law Version</label>
                  <input
                    type="text"
                    required
                    value={newSoc.bye_law_version}
                    onChange={(e) => setNewSoc({ ...newSoc, bye_law_version: e.target.value })}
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
                  className="px-5 py-2 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl font-bold shadow-sm"
                >
                  Register Society
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

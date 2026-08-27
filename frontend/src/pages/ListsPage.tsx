import { useFetch } from '../hooks/useFetch';
import { listsApi } from '../services/api';
import { useState } from 'react';
import { Trash2, Search, Filter } from 'lucide-react';

const ListsPage = () => {
  const [activeTab, setActiveTab] = useState<'blocklist' | 'allowlist'>('blocklist');
  const { data, loading, error, refetch } = useFetch(() => listsApi.getList(activeTab), [activeTab]);
  
  const [newDomain, setNewDomain] = useState('');
  const [ruleType, setRuleType] = useState<'blocklist' | 'allowlist'>('blocklist');
  const [adding, setAdding] = useState(false);

  // Sync rule type with active tab when tab changes
  const handleTabChange = (tab: 'blocklist' | 'allowlist') => {
    setActiveTab(tab);
    setRuleType(tab);
  };

  const handleAdd = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newDomain) return;
    setAdding(true);
    try {
      await listsApi.addEntry(newDomain, ruleType, 'Manual addition');
      setNewDomain('');
      // If we added to the currently active tab, refresh it
      if (ruleType === activeTab) {
        refetch();
      }
    } catch (err: any) {
      alert(err.message || 'Failed to add');
    } finally {
      setAdding(false);
    }
  };

  const handleRemove = async (id: string) => {
    try {
      await listsApi.removeEntry(id);
      refetch();
    } catch (err) {
      alert('Failed to remove');
    }
  };

  return (
    <div className="mx-auto max-w-7xl space-y-6 p-6 pb-20">
      {/* Page Header */}
      <div className="flex items-end justify-between">
        <div>
          <h1 className="font-headline-lg text-on-surface">Allow / Block Lists</h1>
          <p className="mt-1 font-body-sm text-on-surface-variant">Manage custom domain filtering rules and exemptions.</p>
        </div>
      </div>

      {/* Tabs */}
      <div className="border-b border-outline-variant">
        <div className="flex gap-6">
          <button 
            type="button"
            aria-current={activeTab === 'blocklist' ? 'page' : undefined}
            onClick={() => handleTabChange('blocklist')}
            className={`border-b-2 pb-3 font-body-md transition-colors ${
              activeTab === 'blocklist' 
                ? 'border-primary text-primary' 
                : 'border-transparent text-on-surface-variant hover:text-on-surface'
            }`}
          >
            Blocklist
          </button>
          <button 
            type="button"
            aria-current={activeTab === 'allowlist' ? 'page' : undefined}
            onClick={() => handleTabChange('allowlist')}
            className={`border-b-2 pb-3 font-body-md transition-colors ${
              activeTab === 'allowlist' 
                ? 'border-primary text-primary' 
                : 'border-transparent text-on-surface-variant hover:text-on-surface'
            }`}
          >
            Allowlist
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-4">
        {/* Sidebar form */}
        <div className="col-span-1 space-y-6">
          <div className="rounded-[16px] bg-[#0A0B0E] border border-white/5 shadow-2xl flex flex-col overflow-hidden relative">
            {/* Subtle top edge highlight */}
            <div className="absolute top-0 left-0 right-0 h-[1px] bg-gradient-to-r from-transparent via-white/10 to-transparent"></div>
            
            {/* Header */}
            <div className="flex items-center justify-between px-5 py-4 border-b border-white/5">
              <h3 className="text-[14px] font-medium text-white/90 tracking-wide">Add Domain</h3>
            </div>
            
            <form onSubmit={handleAdd} className="p-5 space-y-5">
              <div>
                <label className="mb-2 block text-[12px] font-medium text-white/50 tracking-wide">
                  Domain or IP <span className="text-red-500/80">*</span>
                </label>
                <input 
                  type="text" 
                  placeholder="example.com" 
                  required
                  value={newDomain}
                  onChange={(e) => setNewDomain(e.target.value)}
                  className="w-full rounded-[8px] border border-white/5 bg-[#121318] p-3 text-[13px] text-white/90 placeholder:text-white/20 focus:border-white/10 focus:outline-none transition-colors"
                />
              </div>
              
              <div>
                <label className="mb-2 block text-[12px] font-medium text-white/50 tracking-wide">
                  Rule Type <span className="text-red-500/80">*</span>
                </label>
                <select 
                  value={ruleType}
                  onChange={(e) => setRuleType(e.target.value as 'blocklist' | 'allowlist')}
                  className="w-full rounded-[8px] border border-white/5 bg-[#121318] p-3 text-[13px] text-white/90 focus:border-white/10 focus:outline-none transition-colors appearance-none"
                  style={{ backgroundImage: `url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='rgba(255,255,255,0.2)'%3E%3Cpath stroke-linecap='round' stroke-linejoin='round' stroke-width='2' d='M19 9l-7 7-7-7'%3E%3C/path%3E%3C/svg%3E")`, backgroundRepeat: 'no-repeat', backgroundPosition: 'right 0.75rem center', backgroundSize: '1rem' }}
                >
                  <option value="blocklist" className="bg-[#121318]">Block (Blackhole)</option>
                  <option value="allowlist" className="bg-[#121318]">Allow (Bypass)</option>
                </select>
              </div>
              
              <div className="pt-3 flex items-center justify-end gap-3">
                <button 
                  type="button"
                  className="px-5 py-2 rounded-[8px] border border-white/5 bg-transparent text-[13px] font-medium text-white/60 hover:bg-white/5 hover:text-white/90 transition-all duration-200"
                  onClick={() => setNewDomain('')}
                >
                  Cancel
                </button>
                <button 
                  type="submit"
                  disabled={adding || !newDomain}
                  className="px-5 py-2 rounded-[8px] border border-white/10 bg-white/5 text-[13px] font-medium text-white/90 hover:bg-white/10 disabled:opacity-50 disabled:hover:bg-white/5 transition-all duration-200"
                >
                  {adding ? 'Adding...' : 'Add'}
                </button>
              </div>
            </form>
          </div>
        </div>
        
        {/* Table */}
        <div className="col-span-1 lg:col-span-3">
          <div className="glass-card flex flex-col h-full">
            
            <div className="flex items-center justify-between border-b border-outline-variant/30 px-6 py-4">
              <div className="relative w-64">
                <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-on-surface-variant" size={16} />
                <input 
                  type="text" 
                  placeholder="Search list..." 
                  className="w-full rounded-lg border border-outline-variant bg-surface-container-lowest px-4 py-1.5 pl-9 font-body-sm text-on-surface placeholder:text-on-surface-variant focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
                />
              </div>
              <button type="button" className="premium-button flex items-center gap-2 px-3 py-1.5 font-body-sm text-on-surface">
                <Filter size={16} /> Filter
              </button>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left">
                <thead>
                  <tr className="border-b border-outline-variant/30 bg-surface-container-highest/20 text-on-surface-variant">
                    <th className="px-6 py-3 font-body-sm font-medium">Domain</th>
                    <th className="px-6 py-3 font-body-sm font-medium">Status</th>
                    <th className="px-6 py-3 font-body-sm font-medium">Source</th>
                    <th className="px-6 py-3 font-body-sm font-medium">Date Added</th>
                    <th className="px-6 py-3 font-body-sm font-medium text-right">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {loading ? (
                    <tr><td colSpan={5} className="px-6 py-8 text-center text-on-surface-variant">Loading...</td></tr>
                  ) : error ? (
                    <tr><td colSpan={5} className="px-6 py-8 text-center text-error">{error}</td></tr>
                  ) : !data || data.length === 0 ? (
                    <tr><td colSpan={5} className="px-6 py-8 text-center text-on-surface-variant">No entries found</td></tr>
                  ) : (
                    data.map((entry) => (
                      <tr key={entry.id} className="border-b border-outline-variant/50 transition-colors hover:bg-white/[0.02]">
                        <td className="px-6 py-4 font-code-sm text-on-surface">{entry.domain}</td>
                        <td className="px-6 py-4">
                          <span className={`inline-flex rounded-full px-2 py-0.5 font-code-sm text-xs ${
                            activeTab === 'blocklist' ? 'bg-error/20 text-error' : 'bg-success/20 text-success'
                          }`}>
                            {activeTab === 'blocklist' ? 'Blocked' : 'Allowed'}
                          </span>
                        </td>
                        <td className="px-6 py-4 font-code-sm text-xs text-on-surface-variant capitalize">{entry.addedBy || 'Manual'}</td>
                        <td className="px-6 py-4 font-code-sm text-xs text-on-surface-variant">{new Date(entry.dateAdded).toLocaleDateString()}</td>
                        <td className="px-6 py-4 text-right">
                          <button 
                            type="button"
                            aria-label="Remove entry"
                            onClick={() => handleRemove(entry.id)}
                            className="text-on-surface-variant hover:text-error transition-colors"
                          >
                            <Trash2 size={18} />
                          </button>
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>

          </div>
        </div>
      </div>
    </div>
  );
};

export default ListsPage;

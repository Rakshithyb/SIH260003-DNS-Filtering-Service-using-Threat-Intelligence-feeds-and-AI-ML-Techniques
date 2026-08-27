import { useFetch } from '../hooks/useFetch';
import { settingsApi } from '../services/api';
import { useState, useEffect } from 'react';
import { Save, Server, Bell, Shield } from 'lucide-react';
import type { Settings } from '../types';

const SettingsPage = () => {
  const { data, loading, error, refetch } = useFetch(() => settingsApi.get());
  const [settings, setSettings] = useState<Partial<Settings>>({});
  const [saving, setSaving] = useState(false);
  const [activeTab, setActiveTab] = useState('Security Policies');

  const [blockedTldsInput, setBlockedTldsInput] = useState('');
  const [blockedPatternsInput, setBlockedPatternsInput] = useState('');

  useEffect(() => {
    if (data) {
      setSettings(data);
      setBlockedTldsInput(data.blockedTlds?.join(', ') || '');
      setBlockedPatternsInput(data.blockedPatterns?.join(', ') || '');
    }
  }, [data]);

  const handleSave = async () => {
    setSaving(true);
    try {
      const tlds = blockedTldsInput.split(',').map(s => s.trim()).filter(s => s);
      const patterns = blockedPatternsInput.split(',').map(s => s.trim()).filter(s => s);
      await settingsApi.update({
        mlThreshold: settings.mlThreshold,
        notifyEmail: settings.notifyEmail,
        notifySlack: settings.notifySlack,
        blockedTlds: tlds,
        blockedPatterns: patterns
      });
      refetch();
    } catch (err: any) {
      alert(err.message || 'Failed to save settings');
    } finally {
      setSaving(false);
    }
  };

  const handleDiscard = () => {
    if (data) {
      setSettings(data);
      setBlockedTldsInput(data.blockedTlds?.join(', ') || '');
      setBlockedPatternsInput(data.blockedPatterns?.join(', ') || '');
    }
  };

  if (loading) return <div className="p-6 text-on-surface-variant font-body-md">Loading settings...</div>;
  if (error) return <div className="p-6 text-error font-body-md">Error: {error}</div>;

  return (
    <div className="mx-auto max-w-5xl space-y-6 p-6 pb-20">
      {/* Page Header */}
      <div className="flex items-end justify-between">
        <div>
          <h1 className="font-headline-lg text-on-surface">Settings</h1>
          <p className="mt-1 font-body-sm text-on-surface-variant">Manage organization settings, security policies, and team access.</p>
        </div>
        <div className="flex items-center gap-3">
          <button 
            type="button"
            onClick={handleDiscard}
            disabled={saving}
            className="premium-button px-4 py-2 font-body-sm text-on-surface disabled:opacity-50"
          >
            Discard Changes
          </button>
          <button 
            type="button"
            onClick={handleSave}
            disabled={saving}
            className="premium-button px-4 py-2 font-body-sm text-primary border border-primary/50 disabled:opacity-50 flex items-center gap-2"
          >
            <Save size={16} />
            {saving ? 'Saving...' : 'Save Configuration'}
          </button>
        </div>
      </div>

      {/* Tabs */}
      <div className="border-b border-outline-variant overflow-x-auto">
        <div className="flex gap-6 min-w-max">
          {['General', 'Security Policies', 'Team', 'API & Integrations'].map((tab) => (
            <button 
              type="button"
              key={tab}
              aria-current={activeTab === tab ? 'page' : undefined}
              onClick={() => setActiveTab(tab)}
              className={`border-b-2 pb-3 font-body-md transition-colors ${
                activeTab === tab 
                  ? 'border-primary text-primary' 
                  : 'border-transparent text-on-surface-variant hover:text-on-surface'
              }`}
            >
              {tab}
            </button>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        {/* Main Content Area */}
        <div className="col-span-1 lg:col-span-2 space-y-6">
          
          {/* AI Detection Threshold */}
          <div className="glass-card px-6 py-5">
            <h2 className="font-headline-md text-on-surface">AI Detection Threshold</h2>
            <p className="mt-1 font-body-sm text-on-surface-variant mb-6">
              A lower threshold blocks more domains (higher false positive rate), while a higher threshold blocks fewer domains (higher false negative rate).
            </p>
            <div className="space-y-4">
              <div className="flex justify-between items-center">
                <label className="text-on-surface-variant font-body-sm">Confidence Score Threshold for Blocking</label>
                <span className="font-code-md text-primary bg-primary/10 px-2 py-1 rounded">{settings.mlThreshold}%</span>
              </div>
              <input 
                type="range" 
                min="50" 
                max="99" 
                className="w-full accent-primary"
                value={settings.mlThreshold || 85}
                onChange={(e) => setSettings({...settings, mlThreshold: parseInt(e.target.value)})}
              />
            </div>
          </div>

          {/* Administrative Policies */}
          <div className="glass-card px-6 py-5">
            <h2 className="font-headline-md text-on-surface flex items-center gap-2">
              <Shield size={18} className="text-primary" />
              Administrative Policies
            </h2>
            <div className="mt-6 space-y-5">
              <div>
                <label className="mb-1 block font-body-sm font-medium text-on-surface">Blocked TLDs</label>
                <p className="mb-2 font-body-sm text-on-surface-variant">Comma-separated list of top-level domains to block automatically.</p>
                <textarea
                  className="w-full rounded-lg border border-outline-variant bg-surface-container-lowest p-3 font-code-sm text-on-surface placeholder:text-on-surface-variant focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
                  rows={2}
                  placeholder="e.g. xyz, top, click"
                  value={blockedTldsInput}
                  onChange={(e) => setBlockedTldsInput(e.target.value)}
                ></textarea>
              </div>
              <div>
                <label className="mb-1 block font-body-sm font-medium text-on-surface">Blocked Patterns</label>
                <p className="mb-2 font-body-sm text-on-surface-variant">Literal substrings. Any domain containing these patterns will be blocked.</p>
                <textarea
                  className="w-full rounded-lg border border-outline-variant bg-surface-container-lowest p-3 font-code-sm text-on-surface placeholder:text-on-surface-variant focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
                  rows={3}
                  placeholder="e.g. login-update, verify-account"
                  value={blockedPatternsInput}
                  onChange={(e) => setBlockedPatternsInput(e.target.value)}
                ></textarea>
              </div>
            </div>
          </div>

          {/* Threat Intelligence Feeds */}
          <div className="glass-card px-6 py-5">
            <h2 className="font-headline-md text-on-surface flex items-center gap-2 mb-4">
              <Server size={18} className="text-primary" /> 
              Threat Intelligence Feeds
            </h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {data?.feeds.map((feed) => (
                <div key={feed.name} className="flex flex-col justify-between glass-card p-4">
                  <div className="flex items-start justify-between">
                    <h3 className="font-body-md font-medium text-on-surface">{feed.name}</h3>
                    <span className={`inline-flex items-center rounded-full px-2 py-0.5 font-code-sm text-xs ${
                      feed.status === 'active' 
                        ? 'bg-success/20 text-success' 
                        : 'bg-error/20 text-error'
                    }`}>
                      {feed.status}
                    </span>
                  </div>
                  <p className="mt-3 font-code-sm text-xs text-on-surface-variant">
                    Sync: {new Date(feed.lastSynced).toLocaleString()}
                  </p>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Sidebar Settings Area */}
        <div className="col-span-1 space-y-6">
          <div className="glass-card px-6 py-5">
            <h2 className="font-headline-md text-on-surface flex items-center gap-2 mb-4">
              <Bell size={18} className="text-primary" />
              Notifications
            </h2>
            <div className="space-y-4">
              <label className="flex items-center justify-between cursor-pointer">
                <span className="font-body-sm text-on-surface">Email alerts (Score &gt; 95%)</span>
                <div className="relative inline-block w-10 h-5 align-middle select-none">
                  <input 
                    type="checkbox" 
                    className="toggle-checkbox absolute block w-5 h-5 rounded-full bg-on-surface border-4 appearance-none cursor-pointer border-surface-container-highest transition-transform duration-200 ease-in-out checked:translate-x-5 checked:bg-primary checked:border-primary"
                    checked={settings.notifyEmail || false}
                    onChange={(e) => setSettings({...settings, notifyEmail: e.target.checked})}
                    style={{ WebkitAppearance: 'none' }}
                  />
                  <label className="toggle-label block overflow-hidden h-5 rounded-full bg-surface-container-highest cursor-pointer"></label>
                </div>
              </label>
              
              <label className="flex items-center justify-between cursor-pointer">
                <span className="font-body-sm text-on-surface">Slack Webhook</span>
                <div className="relative inline-block w-10 h-5 align-middle select-none">
                  <input 
                    type="checkbox" 
                    className="toggle-checkbox absolute block w-5 h-5 rounded-full bg-on-surface border-4 appearance-none cursor-pointer border-surface-container-highest transition-transform duration-200 ease-in-out checked:translate-x-5 checked:bg-primary checked:border-primary"
                    checked={settings.notifySlack || false}
                    onChange={(e) => setSettings({...settings, notifySlack: e.target.checked})}
                    style={{ WebkitAppearance: 'none' }}
                  />
                  <label className="toggle-label block overflow-hidden h-5 rounded-full bg-surface-container-highest cursor-pointer"></label>
                </div>
              </label>
            </div>
          </div>
          
          <div className="glass-card p-5">
            <h3 className="font-headline-sm text-on-surface mb-2">Need help?</h3>
            <p className="font-body-sm text-on-surface-variant mb-4">Review our documentation for detailed guidance on security policies.</p>
            <button type="button" className="w-full premium-button px-4 py-2 font-body-sm text-on-surface">
              View Documentation
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default SettingsPage;

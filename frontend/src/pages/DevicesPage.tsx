import React, { useState, useEffect } from 'react';
import { devicesApi } from '../services/api';
import { Server, Activity, Search, Edit2, Check, X } from 'lucide-react';

interface Device {
  id: string;
  macAddress: string | null;
  currentIp: string;
  hostname: string | null;
  displayName: string | null;
  deviceType: string | null;
  operatingSystem: string | null;
  identitySource: string | null;
  identityConfidence: number | null;
  firstSeen: string;
  lastSeen: string;
  queryCount: number;
  blockedQueries: number;
  status: string;
  recentSecurityEvents?: {
    id: string;
    domain: string;
    baseDomain: string;
    severity: string;
    action: string;
    lastSeen: string;
  }[];
}

const DevicesPage: React.FC = () => {
  const [devices, setDevices] = useState<Device[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editName, setEditName] = useState('');

  const handleRename = async (id: string) => {
    try {
      const updated = await devicesApi.updateDevice(id, editName);
      setDevices(devices.map(d => d.id === id ? updated : d));
      setEditingId(null);
    } catch (error) {
      console.error("Failed to rename device", error);
    }
  };

  const fetchDevices = async () => {
    try {
      const data = await devicesApi.getAll();
      setDevices(data);
    } catch (error) {
      console.error("Failed to fetch devices", error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDevices();
    const interval = setInterval(fetchDevices, 10000); // refresh every 10s
    return () => clearInterval(interval);
  }, []);

  const filteredDevices = devices.filter(d => {
    const term = search.toLowerCase();
    return (d.currentIp || '').toLowerCase().includes(term) || 
           (d.hostname || '').toLowerCase().includes(term) ||
           (d.displayName || '').toLowerCase().includes(term) ||
           (d.macAddress || '').toLowerCase().includes(term) ||
           (d.deviceType || '').toLowerCase().includes(term);
  });

  return (
    <div className="mx-auto max-w-7xl space-y-6 p-6 pb-20">
      <div className="flex items-end justify-between">
        <div>
          <h1 className="font-headline-lg text-on-surface">Device Management</h1>
          <p className="mt-1 font-body-sm text-on-surface-variant">View and manage devices on your network.</p>
        </div>
      </div>

      <div className="glass-card flex flex-col min-h-[500px]">
        <div className="flex items-center justify-between border-b border-outline-variant/30 px-6 py-4 flex-shrink-0 bg-transparent">
          <div className="relative w-96">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-on-surface-variant" size={16} />
            <input 
              type="text" 
              placeholder="Search by IP, hostname, or MAC..." 
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full rounded-lg border border-outline-variant bg-surface-container-lowest px-4 py-1.5 pl-9 font-code-sm text-on-surface placeholder:text-on-surface-variant focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
            />
          </div>
        </div>

        <div className="flex-1 overflow-y-auto custom-scrollbar p-6">
          {loading && devices.length === 0 ? (
            <div className="text-center text-on-surface-variant font-body-sm py-8">Loading devices...</div>
          ) : filteredDevices.length === 0 ? (
            <div className="text-center text-on-surface-variant font-body-sm py-8">No devices found.</div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {filteredDevices.map(device => (
                <div key={device.id} className="glass-card p-5 border border-outline-variant/30 hover:border-primary/50 transition-colors">
                  <div className="flex items-start justify-between">
                    <div className="flex items-center gap-3">
                      <div className="rounded-full bg-primary/20 p-2 text-primary">
                        <Server size={20} />
                      </div>
                      <div>
                        {editingId === device.id ? (
                          <div className="flex items-center gap-2">
                            <input
                              type="text"
                              value={editName}
                              onChange={(e) => setEditName(e.target.value)}
                              className="rounded border border-outline bg-surface px-2 py-1 text-sm text-on-surface focus:outline-none focus:ring-1 focus:ring-primary w-40"
                              autoFocus
                            />
                            <button type="button" aria-label="Confirm rename" onClick={() => handleRename(device.id)} className="text-success hover:text-success/80">
                              <Check size={16} />
                            </button>
                            <button type="button" aria-label="Cancel rename" onClick={() => setEditingId(null)} className="text-error hover:text-error/80">
                              <X size={16} />
                            </button>
                          </div>
                        ) : (
                          <div className="flex items-center gap-2">
                            <h3 className="font-headline-sm text-on-surface">
                              {device.displayName || device.hostname || "Unknown Device"}
                            </h3>
                            <button 
                              type="button"
                              onClick={() => { setEditingId(device.id); setEditName(device.displayName || device.hostname || ''); }}
                              className="text-on-surface-variant hover:text-primary transition-colors"
                              title="Rename Device"
                              aria-label="Rename Device"
                            >
                              <Edit2 size={14} />
                            </button>
                          </div>
                        )}
                        <p className="font-body-sm text-on-surface-variant">{device.currentIp}</p>
                      </div>
                    </div>
                    <span className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 font-code-sm text-xs font-medium uppercase ${device.status === 'active' ? 'bg-success/20 text-success' : 'bg-surface-variant text-on-surface-variant'}`}>
                      <Activity size={12} />
                      {device.status}
                    </span>
                  </div>
                  
                  <div className="mt-6 space-y-3">
                    {device.deviceType && device.deviceType !== 'unknown' && (
                      <div className="flex justify-between items-center">
                        <span className="font-body-sm text-xs text-on-surface-variant">Device Type</span>
                        <span className="font-code-sm text-on-surface capitalize">{device.deviceType}</span>
                      </div>
                    )}
                    {device.operatingSystem && device.operatingSystem !== 'unknown' && (
                      <div className="flex justify-between items-center">
                        <span className="font-body-sm text-xs text-on-surface-variant">OS</span>
                        <span className="font-code-sm text-on-surface">{device.operatingSystem}</span>
                      </div>
                    )}
                    {device.macAddress && (
                      <div className="flex justify-between items-center">
                        <span className="font-body-sm text-xs text-on-surface-variant">MAC Address</span>
                        <span className="font-code-sm text-on-surface">{device.macAddress}</span>
                      </div>
                    )}
                    <div className="flex justify-between items-center">
                      <span className="font-body-sm text-xs text-on-surface-variant">Total Queries</span>
                      <span className="font-code-sm text-on-surface">{device.queryCount.toLocaleString()}</span>
                    </div>
                    <div className="flex justify-between items-center">
                      <span className="font-body-sm text-xs text-on-surface-variant">First Seen</span>
                      <span className="font-code-sm text-on-surface">{new Date(device.firstSeen).toLocaleDateString()}</span>
                    </div>
                    <div className="flex justify-between items-center">
                      <span className="font-body-sm text-xs text-on-surface-variant">Last Seen</span>
                      <span className="font-code-sm text-on-surface">{new Date(device.lastSeen).toLocaleString()}</span>
                    </div>

                    {device.recentSecurityEvents && device.recentSecurityEvents.length > 0 && (
                      <div className="pt-4 mt-4 border-t border-outline-variant/30">
                        <span className="block font-label-caps text-on-surface-variant mb-2 text-[10px]">Recent Security Events</span>
                        <div className="space-y-2">
                          {device.recentSecurityEvents.map(evt => (
                            <div key={evt.id} className="flex justify-between items-center bg-surface-container-highest p-2 rounded">
                              <span className="font-code-sm text-xs text-on-surface truncate max-w-[150px]" title={evt.domain || evt.baseDomain}>
                                {evt.domain || evt.baseDomain}
                              </span>
                              <span className="font-code-sm text-[10px] bg-error/20 text-error px-1.5 py-0.5 rounded uppercase">
                                {evt.action || 'BLOCKED'}
                              </span>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default DevicesPage;

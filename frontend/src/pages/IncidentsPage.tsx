import React, { useState, useEffect } from 'react';
import { incidentsApi } from '../services/api';
import { Filter, ShieldAlert, AlertTriangle, Info, CheckCircle } from 'lucide-react';

interface Incident {
  id: string;
  severity: 'high' | 'medium' | 'low';
  status: 'active' | 'resolved';
  sourceIp: string;
  baseDomain: string;
  startTime: string;
  lastSeen: string;
  queryCount: number;
  detectionSignals: string[];
}

const IncidentsPage: React.FC = () => {
  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedIncident, setSelectedIncident] = useState<Incident | null>(null);
  const [filterStatus, setFilterStatus] = useState<'all' | 'active' | 'resolved'>('active');

  const fetchIncidents = async () => {
    try {
      const data = await incidentsApi.getAll();
      setIncidents(data);
      if (selectedIncident) {
        const updatedSelected = data.find((i: Incident) => i.id === selectedIncident.id);
        if (updatedSelected) setSelectedIncident(updatedSelected);
      }
    } catch (error) {
      console.error("Failed to fetch incidents", error);
    } finally {
      setLoading(false);
    }
  };

  const updateIncidentStatus = async (id: string, newStatus: 'active' | 'resolved') => {
    try {
      await incidentsApi.updateStatus(id, newStatus);
      fetchIncidents();
    } catch (error) {
      console.error("Failed to update incident status", error);
    }
  };

  useEffect(() => {
    fetchIncidents();
    const interval = setInterval(fetchIncidents, 5000);
    return () => clearInterval(interval);
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  const filteredIncidents = incidents.filter(inc => {
    if (filterStatus === 'all') return true;
    return inc.status === filterStatus;
  });

  const getSeverityStyles = (severity: string, status: string) => {
    if (status === 'resolved') {
      return {
        card: 'glass-card border-success/30 hover:border-success/50',
        iconBg: 'bg-success/20 text-success',
        badge: 'bg-success px-2 py-0.5 text-on-success',
        icon: <CheckCircle size={20} />
      };
    }
    switch (severity) {
      case 'high':
        return {
          card: 'glass-card border-error/30 hover:border-error/50',
          iconBg: 'bg-error/20 text-error',
          badge: 'bg-error px-2 py-0.5 text-on-error',
          icon: <ShieldAlert size={20} />
        };
      case 'medium':
        return {
          card: 'glass-card border-tertiary/30 hover:border-tertiary/50',
          iconBg: 'bg-tertiary/20 text-tertiary',
          badge: 'bg-tertiary px-2 py-0.5 text-on-tertiary',
          icon: <AlertTriangle size={20} />
        };
      default:
        return {
          card: 'glass-card border-primary/30 hover:border-primary/50',
          iconBg: 'bg-primary/20 text-primary',
          badge: 'bg-primary px-2 py-0.5 text-on-primary',
          icon: <Info size={20} />
        };
    }
  };

  return (
    <div className="mx-auto max-w-7xl space-y-6 p-6 pb-20">
      {/* Page Header */}
      <div className="flex items-end justify-between">
        <div>
          <h1 className="font-headline-lg text-on-surface">Incident Management</h1>
          <p className="mt-1 font-body-sm text-on-surface-variant">Review, investigate, and resolve flagged security events.</p>
        </div>
        <div className="flex items-center gap-3">
          <select 
            value={filterStatus}
            onChange={(e) => setFilterStatus(e.target.value as any)}
            className="flex items-center gap-2 rounded-lg border border-outline-variant bg-surface-container px-3 py-1.5 font-body-sm text-on-surface focus:outline-none focus:ring-1 focus:ring-primary appearance-none cursor-pointer"
          >
            <option value="active">Status: Active</option>
            <option value="resolved">Status: Resolved</option>
            <option value="all">Status: All</option>
          </select>
          <button type="button" className="premium-button flex items-center gap-2 px-3 py-1.5 font-body-sm text-on-surface">
            <Filter size={16} /> Filter
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        {/* Incidents List */}
        <div className="col-span-1 lg:col-span-2 space-y-4">
          {loading ? (
            <div className="text-on-surface-variant font-body-sm">Loading incidents...</div>
          ) : filteredIncidents.length === 0 ? (
            <div className="glass-card p-8 text-center text-on-surface-variant font-body-sm">
              No incidents found for the selected filter.
            </div>
          ) : (
            filteredIncidents.map((inc) => {
              const styles = getSeverityStyles(inc.severity, inc.status);
              const isSelected = selectedIncident?.id === inc.id;
              
              return (
                <div 
                  key={inc.id}
                  onClick={() => setSelectedIncident(inc)}
                  className={`p-5 transition-colors cursor-pointer ${styles.card} ${isSelected ? 'ring-1 ring-primary border-primary' : ''}`}
                >
                  <div className="flex items-start justify-between">
                    <div className="flex items-start gap-4">
                      <div className={`mt-1 rounded-full p-2 ${styles.iconBg}`}>
                        {styles.icon}
                      </div>
                      <div>
                        <div className="flex items-center gap-3">
                          <h3 className="font-headline-sm text-on-surface">{inc.baseDomain}</h3>
                          <span className={`inline-flex rounded-full font-code-sm text-xs font-medium uppercase ${styles.badge}`}>
                            {inc.status === 'resolved' ? 'Resolved' : inc.severity}
                          </span>
                        </div>
                        <p className="mt-1 font-body-sm text-on-surface-variant">
                          {inc.detectionSignals.join(', ')}
                        </p>
                        
                        <div className="mt-4 flex flex-wrap gap-6">
                          <div>
                            <span className="block font-body-sm text-xs text-on-surface-variant">Source IP</span>
                            <span className="font-code-sm text-on-surface">{inc.sourceIp}</span>
                          </div>
                          <div>
                            <span className="block font-body-sm text-xs text-on-surface-variant">Query Count</span>
                            <span className="font-code-sm text-on-surface">{inc.queryCount}</span>
                          </div>
                          <div>
                            <span className="block font-body-sm text-xs text-on-surface-variant">First Seen</span>
                            <span className="font-code-sm text-on-surface">{new Date(inc.startTime).toLocaleString()}</span>
                          </div>
                          <div>
                            <span className="block font-body-sm text-xs text-on-surface-variant">Last Seen</span>
                            <span className="font-code-sm text-on-surface">{new Date(inc.lastSeen).toLocaleString()}</span>
                          </div>
                        </div>
                      </div>
                    </div>
                    
                    <div className="flex flex-col gap-2">
                      {inc.status === 'active' ? (
                        <button 
                          type="button"
                          onClick={(e) => { e.stopPropagation(); updateIncidentStatus(inc.id, 'resolved'); }}
                          className="premium-button text-success border border-success/30 px-3 py-1.5 font-body-sm"
                        >
                          Resolve
                        </button>
                      ) : (
                        <button 
                          type="button"
                          onClick={(e) => { e.stopPropagation(); updateIncidentStatus(inc.id, 'active'); }}
                          className="premium-button text-on-surface px-3 py-1.5 font-body-sm"
                        >
                          Reopen
                        </button>
                      )}
                    </div>
                  </div>
                </div>
              );
            })
          )}
        </div>

        {/* Investigation Pane */}
        <div className="col-span-1 space-y-6">
          <div className="glass-card p-5 sticky top-6">
            <h3 className="font-headline-sm text-on-surface">Investigation Details</h3>
            
            {selectedIncident ? (
              <div className="mt-4 space-y-4">
                <div>
                  <span className="block font-label-caps text-on-surface-variant mb-1 text-xs">Security Incident</span>
                  <div className="rounded bg-surface-container-lowest p-3 border border-outline-variant/30 space-y-3">
                    <div>
                      <span className="block font-body-sm text-[10px] text-on-surface-variant mb-1 uppercase">Domain</span>
                      <div className="font-code-sm text-on-surface break-all">{selectedIncident.domain || selectedIncident.baseDomain}</div>
                    </div>
                    <div>
                      <span className="block font-body-sm text-[10px] text-on-surface-variant mb-1 uppercase">Source IP</span>
                      <div className="font-code-sm text-on-surface">{selectedIncident.sourceIp}</div>
                    </div>
                  </div>
                </div>

                {selectedIncident.finalReason && (
                  <div>
                    <span className="block font-label-caps text-on-surface-variant mb-1 text-xs mt-4">Why?</span>
                    <div className="rounded border border-outline-variant/30 bg-surface-container-highest overflow-hidden">
                      <div className="p-4 space-y-4">
                        {selectedIncident.threatIntelMatch === 1 && (
                          <div>
                            <span className="block font-label-caps text-on-surface-variant mb-1 text-[10px]">Threat Intelligence</span>
                            <div className="flex items-center gap-2">
                              <span className="font-code-sm text-error bg-error/10 px-2 py-0.5 rounded">MATCH</span>
                              {selectedIncident.threatIntelSources && selectedIncident.threatIntelSources.length > 0 && (
                                <span className="font-body-sm text-on-surface-variant">Source: {selectedIncident.threatIntelSources.join(', ')}</span>
                              )}
                            </div>
                          </div>
                        )}
                        
                        {selectedIncident.mlScore !== undefined && selectedIncident.mlScore > 0 && (
                          <div>
                            <span className="block font-label-caps text-on-surface-variant mb-1 text-[10px]">ML Risk Score</span>
                            <div className="flex items-center gap-2">
                              <span className={`font-code-sm px-2 py-0.5 rounded ${selectedIncident.mlScore > 80 ? 'text-error bg-error/10' : 'text-tertiary bg-tertiary/10'}`}>
                                {selectedIncident.mlScore.toFixed(1)}%
                              </span>
                            </div>
                          </div>
                        )}
                        
                        {selectedIncident.ruleMatch && (
                          <div>
                            <span className="block font-label-caps text-on-surface-variant mb-1 text-[10px]">Rule</span>
                            <span className="font-body-sm text-on-surface capitalize">{selectedIncident.ruleMatch.replace('_', ' ')}</span>
                            {selectedIncident.ruleReason && <span className="block text-xs text-on-surface-variant mt-0.5">{selectedIncident.ruleReason}</span>}
                          </div>
                        )}
                        
                        <div className="pt-2 border-t border-outline-variant/30">
                          <span className="block font-label-caps text-on-surface-variant mb-1 text-[10px]">Final Reason</span>
                          <span className="font-body-sm text-on-surface">{selectedIncident.finalReason}</span>
                        </div>

                        {selectedIncident.dnsResponse && (
                          <div className="pt-2 border-t border-outline-variant/30">
                            <span className="block font-label-caps text-on-surface-variant mb-1 text-[10px]">DNS Response</span>
                            <span className="font-code-sm text-on-surface">{selectedIncident.dnsResponse}</span>
                          </div>
                        )}
                      </div>
                    </div>
                  </div>
                )}

                <div>
                  <span className="block font-label-caps text-on-surface-variant mb-1 text-xs mt-4">Correlated Activity</span>
                  <div className="rounded border border-outline-variant/30 bg-surface-container-lowest p-3 flex gap-6">
                    <div>
                      <span className="block font-body-sm text-[10px] text-on-surface-variant mb-1 uppercase">Queries</span>
                      <div className="font-code-sm text-on-surface">{selectedIncident.queryCount}</div>
                    </div>
                    <div>
                      <span className="block font-body-sm text-[10px] text-on-surface-variant mb-1 uppercase">First Seen</span>
                      <div className="font-code-sm text-on-surface">{new Date(selectedIncident.startTime).toLocaleTimeString()}</div>
                    </div>
                    <div>
                      <span className="block font-body-sm text-[10px] text-on-surface-variant mb-1 uppercase">Last Seen</span>
                      <div className="font-code-sm text-on-surface">{new Date(selectedIncident.lastSeen).toLocaleTimeString()}</div>
                    </div>
                  </div>
                </div>

                <div className="pt-4 border-t border-outline-variant space-y-3">
                  <p className="font-body-sm text-on-surface-variant text-sm">
                    Select "Resolve" if this activity is benign or has been mitigated. Select "Reopen" if the threat persists. You can also explicitly allow or block the target domain.
                  </p>
                  
                  <div className="flex gap-3 mt-4">
                    <button 
                      type="button"
                      onClick={async () => {
                        try {
                          await fetch(`http://localhost:8000/api/incidents/${selectedIncident.id}/action`, {
                            method: 'POST',
                            headers: {
                              'Content-Type': 'application/json',
                              'Authorization': `Bearer ${localStorage.getItem('token')}`
                            },
                            body: JSON.stringify({ action: 'block_domain' })
                          });
                          alert('Domain added to Blocklist.');
                        } catch (e) {
                          console.error(e);
                        }
                      }}
                      className="premium-button text-error border border-error/30 px-4 py-2 font-body-sm flex-1"
                    >
                      Block Domain
                    </button>
                    
                    <button 
                      type="button"
                      onClick={async () => {
                        try {
                          await fetch(`http://localhost:8000/api/incidents/${selectedIncident.id}/action`, {
                            method: 'POST',
                            headers: {
                              'Content-Type': 'application/json',
                              'Authorization': `Bearer ${localStorage.getItem('token')}`
                            },
                            body: JSON.stringify({ action: 'allow_domain' })
                          });
                          alert('Domain added to Allowlist.');
                        } catch (e) {
                          console.error(e);
                        }
                      }}
                      className="premium-button text-success border border-success/30 px-4 py-2 font-body-sm flex-1"
                    >
                      Allow Domain
                    </button>
                  </div>
                </div>
              </div>
            ) : (
              <div className="mt-4 font-body-sm text-on-surface-variant text-center py-8">
                Select an incident from the list to view its investigation details.
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default IncidentsPage;

import { useLiveFeed } from '../hooks/useLiveFeed';
import { queriesApi } from '../services/api';
import { Search, X, Copy, Bot, AlertTriangle } from 'lucide-react';
import { useState } from 'react';
import type { DNSQuery } from '../types';

const VerdictBadge = ({ verdict }: { verdict: string }) => {
  if (verdict === 'blocked') {
    return <span className="inline-flex rounded-full bg-error/20 px-2 py-0.5 font-code-sm text-xs text-error">Blocked</span>;
  }
  if (verdict === 'allowed') {
    return <span className="inline-flex rounded-full bg-success/20 px-2 py-0.5 font-code-sm text-xs text-success">Allowed</span>;
  }
  return <span className="inline-flex rounded-full bg-tertiary/20 px-2 py-0.5 font-code-sm text-xs text-tertiary">Flagged</span>;
};

const LiveFeedPage = () => {
  const { queries, loading: feedLoading, error: feedError, isPaused, setIsPaused } = useLiveFeed(5000);
  const [selectedQuery, setSelectedQuery] = useState<DNSQuery | null>(null);
  const [filter, setFilter] = useState<'all' | 'blocked' | 'allowed'>('all');
  const [search, setSearch] = useState('');

  const filteredQueries = queries.filter(q => {
    if (filter !== 'all' && q.verdict !== filter) return false;
    if (search && !q.domain.includes(search) && !q.sourceIp.includes(search)) return false;
    return true;
  });

  const handleMarkFalsePositive = async (id: string) => {
    if (!window.confirm("Are you sure you want to mark this domain as a false positive? It will be added to the allowlist.")) return;
    try {
      await queriesApi.markFalsePositive(id);
      alert('Domain marked as false positive and added to allowlist.');
      setSelectedQuery(null);
    } catch (e: any) {
      alert(e.response?.data?.detail || 'Failed to mark as false positive');
    }
  };

  return (
    <div className="mx-auto max-w-7xl space-y-6 p-6 pb-20 flex flex-col h-[calc(100vh-80px)]">
      {/* Page Header */}
      <div className="flex items-end justify-between flex-shrink-0">
        <div>
          <h1 className="font-headline-lg text-on-surface">Live DNS Feed</h1>
          <p className="mt-1 font-body-sm text-on-surface-variant">Real-time stream of all DNS queries and resolution actions.</p>
        </div>
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2">
            <div className={`h-2 w-2 rounded-full ${isPaused ? 'bg-surface-variant' : 'bg-success animate-pulse-slow'}`}></div>
            <span className="font-code-sm text-on-surface-variant">{isPaused ? 'Paused' : 'Live'}</span>
          </div>
          <button
            type="button"
            onClick={() => setIsPaused(!isPaused)}
            className="premium-button px-4 py-2 font-body-sm text-on-surface"
          >
            {isPaused ? 'Resume Feed' : 'Pause Feed'}
          </button>
        </div>
      </div>

      <div className="flex flex-1 gap-6 overflow-hidden min-h-0">
        <div className="flex-1 glass-card flex flex-col min-h-0">
          {/* Filters / Search */}
          <div className="flex items-center justify-between border-b border-outline-variant/30 px-6 py-4 flex-shrink-0 bg-transparent">
            <div className="relative w-96">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-on-surface-variant" size={16} />
              <input
                type="text"
                placeholder="Search domains or IPs..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                className="w-full rounded-lg border border-outline-variant bg-surface-container-lowest px-4 py-1.5 pl-9 font-code-sm text-on-surface placeholder:text-on-surface-variant focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
              />
            </div>
            <div className="flex gap-2">
              <button
                type="button"
                aria-pressed={filter === 'all'}
                onClick={() => setFilter('all')}
                className={`rounded-lg px-3 py-1.5 font-body-sm transition-colors ${filter === 'all' ? 'bg-surface-container-highest text-on-surface' : 'text-on-surface-variant hover:bg-surface-container-highest hover:text-on-surface'}`}
              >
                All
              </button>
              <button
                type="button"
                aria-pressed={filter === 'blocked'}
                onClick={() => setFilter('blocked')}
                className={`rounded-lg px-3 py-1.5 font-body-sm transition-colors ${filter === 'blocked' ? 'bg-surface-container-highest text-on-surface' : 'text-on-surface-variant hover:bg-surface-container-highest hover:text-on-surface'}`}
              >
                Blocked
              </button>
              <button
                type="button"
                aria-pressed={filter === 'allowed'}
                onClick={() => setFilter('allowed')}
                className={`rounded-lg px-3 py-1.5 font-body-sm transition-colors ${filter === 'allowed' ? 'bg-surface-container-highest text-on-surface' : 'text-on-surface-variant hover:bg-surface-container-highest hover:text-on-surface'}`}
              >
                Allowed
              </button>
            </div>
          </div>

          {/* Feed Table */}
          <div className="flex-1 overflow-y-auto custom-scrollbar">
            <table className="w-full text-left">
              <thead className="sticky top-0 bg-surface-container/95 backdrop-blur z-10 border-b border-outline-variant/30 text-on-surface-variant font-label-caps uppercase">
                <tr>
                  <th className="px-6 py-3 font-medium">Timestamp</th>
                  <th className="px-6 py-3 font-medium">Source IP</th>
                  <th className="px-6 py-3 font-medium">Query</th>
                  <th className="px-6 py-3 font-medium">Action</th>
                  <th className="px-6 py-3 font-medium text-right">Risk Score</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-outline-variant/10">
                {feedLoading && queries.length === 0 ? (
                  <tr><td colSpan={5} className="px-6 py-8 text-center font-body-sm text-on-surface-variant">Loading live feed...</td></tr>
                ) : feedError ? (
                  <tr><td colSpan={5} className="px-6 py-8 text-center font-body-sm text-error">Error: {feedError}</td></tr>
                ) : filteredQueries.length === 0 ? (
                  <tr><td colSpan={5} className="px-6 py-8 text-center font-body-sm text-on-surface-variant">No data matched criteria.</td></tr>
                ) : (
                  filteredQueries.map((q) => (
                    <tr
                      key={q.id}
                      onClick={() => setSelectedQuery(q)}
                      className={`transition-colors cursor-pointer ${selectedQuery?.id === q.id ? 'bg-white/[0.04]' : 'hover:bg-white/[0.02]'}`}
                    >
                      <td className="px-6 py-3 font-code-sm text-on-surface-variant whitespace-nowrap">
                        {(() => {
                          const d = new Date(q.timestamp);
                          const time = d.toLocaleTimeString([], { hour12: false, hour: '2-digit', minute: '2-digit', second: '2-digit' });
                          const ms = d.getMilliseconds().toString().padStart(3, '0');
                          return `${time}.${ms}`;
                        })()}
                      </td>
                      <td className="px-6 py-3 font-code-sm text-on-surface">
                        {q.deviceDisplayName || q.deviceHostname ? (
                          <div className="flex flex-col">
                            <span className="font-headline-sm">{q.deviceDisplayName || q.deviceHostname}</span>
                            <span className="text-on-surface-variant text-xs">{q.sourceIp}</span>
                          </div>
                        ) : (
                          q.sourceIp
                        )}
                      </td>
                      <td className={`px-6 py-3 font-code-sm truncate max-w-[200px] xl:max-w-md ${q.verdict === 'blocked' ? 'text-error font-medium' : 'text-on-surface'}`} title={q.domain}>
                        {q.domain}
                      </td>
                      <td className="px-6 py-3 whitespace-nowrap">
                        <VerdictBadge verdict={q.verdict} />
                      </td>
                      <td className={`px-6 py-3 text-right font-code-sm ${q.riskScore !== undefined && q.riskScore > 75 ? 'text-error' :
                          q.riskScore !== undefined && q.riskScore > 50 ? 'text-tertiary' : 'text-success'
                        }`}>
                        {q.riskScore !== undefined ? q.riskScore.toFixed(1) : '-'}
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>

        {/* Detail Panel */}
        {selectedQuery && (
          <div className="w-[400px] flex-shrink-0 glass-card flex flex-col min-h-0">
            <div className="px-6 py-4 border-b border-outline-variant/30 flex items-center justify-between bg-transparent relative flex-shrink-0">
              {selectedQuery.verdict === 'blocked' && <div className="absolute bottom-0 left-0 w-full h-[1px] bg-gradient-to-r from-error/50 to-transparent"></div>}
              <h3 className="font-headline-sm text-on-surface">Query Details</h3>
              <button type="button" aria-label="Close query details" onClick={() => setSelectedQuery(null)} className="text-on-surface-variant hover:text-on-surface transition-colors">
                <X size={20} />
              </button>
            </div>

            <div className="flex-1 overflow-y-auto p-6 space-y-6 custom-scrollbar">
              <div>
                <span className="block font-label-caps text-on-surface-variant mb-2 uppercase tracking-wider text-xs">Requested Domain</span>
                <div className={`font-code-md p-3 rounded-lg border break-all select-all ${selectedQuery.verdict === 'blocked' ? 'text-error bg-error/5 border-error/20' : 'text-on-surface bg-surface-container-lowest border-outline-variant/30'}`}>
                  {selectedQuery.domain}
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <span className="block font-label-caps text-on-surface-variant mb-2 uppercase tracking-wider text-xs">Timestamp</span>
                  <div className="font-code-sm text-on-surface">
                    {(() => {
                      const d = new Date(selectedQuery.timestamp);
                      const ms = d.getMilliseconds().toString().padStart(3, '0');
                      return `${d.toLocaleString().replace(',', '')}.${ms}`;
                    })()}
                  </div>
                </div>
                <div>
                  <span className="block font-label-caps text-on-surface-variant mb-2 uppercase tracking-wider text-xs">Verdict & Risk</span>
                  <div className="flex items-center gap-2">
                    <VerdictBadge verdict={selectedQuery.verdict} />
                    {selectedQuery.riskScore !== undefined && (
                      <span className={`text-xs font-bold ${selectedQuery.riskScore > 75 ? 'text-error' : selectedQuery.riskScore > 50 ? 'text-tertiary' : 'text-success'}`}>
                        ({selectedQuery.riskScore}/100)
                      </span>
                    )}
                  </div>
                </div>
              </div>

              {selectedQuery.finalReason ? (
                <div className="rounded-lg border border-outline-variant/30 bg-surface-container-highest overflow-hidden">
                  <div className="px-4 py-3 bg-surface-container-highest border-b border-outline-variant/30">
                    <h4 className="font-label-caps text-on-surface text-xs uppercase tracking-wider flex items-center gap-2">
                      <AlertTriangle size={14} className={selectedQuery.verdict === 'blocked' ? 'text-error' : 'text-primary'} />
                      Why {selectedQuery.verdict === 'blocked' ? 'was this blocked?' : 'was this flagged?'}
                    </h4>
                  </div>
                  <div className="p-4 space-y-4">
                    {selectedQuery.threatIntelMatch === 1 && (
                      <div>
                        <span className="block font-label-caps text-on-surface-variant mb-1 text-[10px]">Threat Intelligence</span>
                        <div className="flex items-center gap-2">
                          <span className="font-code-sm text-error bg-error/10 px-2 py-0.5 rounded">MATCH</span>
                          {selectedQuery.threatIntelSources && selectedQuery.threatIntelSources.length > 0 && (
                            <span className="font-body-sm text-on-surface-variant">Source: {selectedQuery.threatIntelSources.join(', ')}</span>
                          )}
                        </div>
                      </div>
                    )}

                    {selectedQuery.mlScore !== undefined && selectedQuery.mlScore > 0 && (
                      <div>
                        <span className="block font-label-caps text-on-surface-variant mb-1 text-[10px]">ML Risk Score</span>
                        <div className="flex items-center gap-2">
                          <span className={`font-code-sm px-2 py-0.5 rounded ${selectedQuery.mlScore > 80 ? 'text-error bg-error/10' : 'text-tertiary bg-tertiary/10'}`}>
                            {selectedQuery.mlScore.toFixed(1)}%
                          </span>
                        </div>
                      </div>
                    )}

                    {selectedQuery.ruleMatch && (
                      <div>
                        <span className="block font-label-caps text-on-surface-variant mb-1 text-[10px]">Rule</span>
                        <span className="font-body-sm text-on-surface capitalize">{selectedQuery.ruleMatch.replace('_', ' ')}</span>
                        {selectedQuery.ruleReason && <span className="block text-xs text-on-surface-variant mt-0.5">{selectedQuery.ruleReason}</span>}
                      </div>
                    )}

                    <div className="pt-2 border-t border-outline-variant/30">
                      <span className="block font-label-caps text-on-surface-variant mb-1 text-[10px]">Final Reason</span>
                      <span className="font-body-sm text-on-surface">{selectedQuery.finalReason}</span>
                    </div>

                    {selectedQuery.dnsResponse && (
                      <div className="pt-2 border-t border-outline-variant/30">
                        <span className="block font-label-caps text-on-surface-variant mb-1 text-[10px]">DNS Response</span>
                        <span className="font-code-sm text-on-surface">{selectedQuery.dnsResponse}</span>
                      </div>
                    )}
                  </div>
                </div>
              ) : selectedQuery.reasons && selectedQuery.reasons.length > 0 && (
                <div className="rounded-lg p-4 border border-outline-variant/30 bg-surface-container-highest">
                  <div className="font-label-caps text-on-surface mb-2 flex items-center gap-2 text-xs uppercase tracking-wider">
                    <AlertTriangle size={14} className="text-error" /> Explanation
                  </div>
                  <ul className="list-disc pl-5 space-y-1 font-body-sm text-on-surface-variant">
                    {selectedQuery.reasons.map((r, i) => (
                      <li key={i}>{r}</li>
                    ))}
                  </ul>
                </div>
              )}

              <div>
                <span className="block font-label-caps text-on-surface-variant mb-2 uppercase tracking-wider text-xs">Network Context</span>
                <table className="w-full text-left text-xs font-code-sm">
                  <tbody className="divide-y divide-outline-variant/20">
                    <tr>
                      <td className="py-2 text-on-surface-variant w-1/3">Source IP</td>
                      <td className="py-2 text-on-surface">{selectedQuery.sourceIp}</td>
                    </tr>
                    <tr>
                      <td className="py-2 text-on-surface-variant">Category</td>
                      <td className="py-2 text-on-surface uppercase">{selectedQuery.category || 'Uncategorized'}</td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>

            <div className="p-4 border-t border-outline-variant/30 bg-transparent flex gap-2 flex-shrink-0">
              {selectedQuery.verdict !== 'allowed' && (
                <button
                  type="button"
                  onClick={() => handleMarkFalsePositive(selectedQuery.id)}
                  className="premium-button flex-1 text-primary py-2 font-body-sm font-medium"
                >
                  Mark as False Positive
                </button>
              )}
              <button type="button" className="premium-button text-on-surface w-10 p-0 hover:bg-surface-variant transition-colors" title="Copy Details" aria-label="Copy Details">
                <Copy size={20} />
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default LiveFeedPage;

import React, { useState, useEffect } from 'react';
import { threatsApi } from '../services/api';
import { ShieldAlert, Search, Database } from 'lucide-react';

interface Threat {
  id: string;
  domain: string;
  source: string;
  category: string;
  dateAdded: string;
}

interface FeedStatus {
  name: string;
  status: string;
  lastSync: string | null;
  indicatorCount: number;
  errorMessage: string | null;
}

const ThreatsPage: React.FC = () => {
  const [threats, setThreats] = useState<Threat[]>([]);
  const [totalIndicators, setTotalIndicators] = useState<number>(0);
  const [feeds, setFeeds] = useState<FeedStatus[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');

  const fetchThreats = async () => {
    try {
      const data = await threatsApi.getAll();
      setThreats(data.threats || []);
      setTotalIndicators(data.totalIndicators || 0);
      setFeeds(data.feeds || []);
    } catch (error) {
      console.error("Failed to fetch threats", error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchThreats();
  }, []);

  const filteredThreats = threats.filter(t => 
    t.domain.toLowerCase().includes(search.toLowerCase()) || 
    t.source.toLowerCase().includes(search.toLowerCase()) ||
    t.category.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div className="mx-auto max-w-7xl space-y-6 p-6 pb-20">
      <div className="flex items-end justify-between">
        <div>
          <h1 className="font-headline-lg text-on-surface">Threat Intelligence Center</h1>
          <p className="mt-1 font-body-sm text-on-surface-variant">Read-only view of aggregated threat indicators and malicious domains.</p>
        </div>
      </div>
      
      {feeds.length > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          {feeds.map((feed, index) => {
            const isError = feed.status === 'ERROR' || feed.status === 'DOWN';
            const badgeColor = feed.status === 'ACTIVE' 
              ? 'bg-white/10 text-white/90 border-white/20' 
              : feed.status === 'SYNCING' 
                ? 'bg-blue-500/10 text-blue-400 border-blue-500/20' 
                : 'bg-red-500/10 text-red-400 border-red-500/20';

            return (
              <div 
                key={feed.name} 
                className="relative h-72 rounded-[24px] bg-[#0f1115] border border-white/5 overflow-hidden flex flex-col transition-all duration-300 hover:border-white/10"
              >
                {/* Subtle top-light gradient effect */}
                <div className="absolute top-0 left-1/2 -translate-x-1/2 w-3/4 h-32 bg-white/[0.02] blur-3xl rounded-full pointer-events-none"></div>

                {/* Decorative Background SVG based on index to emulate reference variations */}
                <div className="absolute inset-0 opacity-40 pointer-events-none">
                  {index % 3 === 0 && (
                    // Concentric Radar Style
                    <svg className="w-full h-full" viewBox="0 0 400 300" fill="none">
                      <circle cx="200" cy="250" r="80" stroke="rgba(255,255,255,0.05)" strokeWidth="1" strokeDasharray="4 4" />
                      <circle cx="200" cy="250" r="140" stroke="rgba(255,255,255,0.05)" strokeWidth="1" strokeDasharray="4 4" />
                      <circle cx="200" cy="250" r="200" stroke="rgba(255,255,255,0.05)" strokeWidth="1" strokeDasharray="4 4" />
                      <circle cx="120" cy="190" r="3" fill="rgba(255,255,255,0.3)" />
                      <circle cx="260" cy="140" r="4" fill="rgba(255,255,255,0.8)" className="animate-pulse" />
                      <circle cx="260" cy="140" r="12" stroke="rgba(255,255,255,0.2)" strokeWidth="1" />
                    </svg>
                  )}
                  {index % 3 === 1 && (
                    // Line Graph Style
                    <svg className="w-full h-full" viewBox="0 0 400 300" fill="none">
                      <path d="M50 200 L100 220 L150 170 L200 150 L250 180 L300 110 L350 130" stroke="rgba(255,255,255,0.1)" strokeWidth="1.5" />
                      <path d="M50 210 L100 230 L150 180 L200 160 L250 190 L300 120 L350 140" stroke="rgba(255,255,255,0.03)" strokeWidth="1" />
                      <circle cx="200" cy="150" r="4" fill="rgba(255,255,255,0.8)" className="animate-pulse" />
                      <circle cx="200" cy="150" r="10" stroke="rgba(255,255,255,0.2)" strokeWidth="1" />
                    </svg>
                  )}
                  {index % 3 === 2 && (
                    // Layered Stack Style
                    <svg className="w-full h-full" viewBox="0 0 400 300" fill="none">
                      <path d="M120 100 L280 100 L250 120 L150 120 Z" stroke="rgba(255,255,255,0.15)" strokeWidth="1" fill="rgba(255,255,255,0.02)" />
                      <path d="M130 130 L270 130 L240 150 L160 150 Z" stroke="rgba(255,255,255,0.1)" strokeWidth="1" />
                      <path d="M120 200 L280 200 L250 220 L150 220 Z" stroke="rgba(255,255,255,0.4)" strokeWidth="1.5" fill="rgba(255,255,255,0.05)" className="animate-pulse" />
                      <path d="M110 230 L290 230 L260 250 L140 250 Z" stroke="rgba(255,255,255,0.05)" strokeWidth="1" />
                    </svg>
                  )}
                </div>

                {/* Status Badge */}
                <div className="absolute top-5 right-5 z-20">
                  <span className={`text-[10px] font-medium tracking-widest px-3 py-1 rounded-full border backdrop-blur-md ${badgeColor}`}>
                    {feed.status}
                  </span>
                </div>

                {/* Content pinned to bottom */}
                <div className="absolute bottom-0 left-0 right-0 p-6 bg-gradient-to-t from-[#0f1115] via-[#0f1115]/90 to-transparent z-10 pt-20">
                  <h3 className="font-headline-sm text-white/90 mb-1">{feed.name}</h3>
                  <div className="font-body-sm text-white/40 leading-relaxed">
                    {isError ? (
                      <span className="text-red-400/80">{feed.errorMessage || 'Connection failed'}</span>
                    ) : (
                      <>
                        <span className="text-white/70 font-medium">{feed.indicatorCount.toLocaleString()}</span> indicators securely loaded and evaluated. Synced {feed.lastSync ? new Date(feed.lastSync).toLocaleTimeString() : 'never'}.
                      </>
                    )}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}

      <div className="glass-card flex flex-col min-h-[500px]">
        <div className="flex items-center justify-between border-b border-outline-variant/30 px-6 py-4 flex-shrink-0 bg-transparent">
          <div className="relative w-96">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-on-surface-variant" size={16} />
            <input 
              type="text" 
              placeholder="Search domains, sources, or categories..." 
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full rounded-lg border border-outline-variant bg-surface-container-lowest px-4 py-1.5 pl-9 font-code-sm text-on-surface placeholder:text-on-surface-variant focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
            />
          </div>
          <div className="flex items-center gap-2 font-body-sm text-on-surface-variant">
            <Database size={16} />
            <span>{totalIndicators.toLocaleString()} Indicators Loaded</span>
          </div>
        </div>

        <div className="flex-1 overflow-y-auto custom-scrollbar">
          <table className="w-full text-left">
            <thead className="sticky top-0 bg-surface-container/95 backdrop-blur z-10 border-b border-outline-variant/30 text-on-surface-variant font-label-caps uppercase">
              <tr>
                <th className="px-6 py-3 font-medium">Domain</th>
                <th className="px-6 py-3 font-medium">Category</th>
                <th className="px-6 py-3 font-medium">Source Feed</th>
                <th className="px-6 py-3 font-medium text-right">Date Added</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-outline-variant/10">
              {loading && threats.length === 0 ? (
                <tr><td colSpan={4} className="px-6 py-8 text-center font-body-sm text-on-surface-variant">Loading threat data...</td></tr>
              ) : filteredThreats.length === 0 ? (
                <tr><td colSpan={4} className="px-6 py-8 text-center font-body-sm text-on-surface-variant">No threats found.</td></tr>
              ) : (
                filteredThreats.map(threat => (
                  <tr key={threat.id} className="hover:bg-surface-container-highest/30 transition-colors">
                    <td className="px-6 py-3 font-code-sm text-on-surface">
                      <div className="flex items-center gap-2">
                        <ShieldAlert size={14} className="text-error flex-shrink-0" />
                        {threat.domain}
                      </div>
                    </td>
                    <td className="px-6 py-3 font-code-sm text-on-surface uppercase">
                      {threat.category}
                    </td>
                    <td className="px-6 py-3 font-code-sm text-on-surface-variant">
                      {threat.source}
                    </td>
                    <td className="px-6 py-3 font-code-sm text-on-surface-variant text-right">
                      {new Date(threat.dateAdded).toLocaleDateString()}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default ThreatsPage;

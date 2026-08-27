import { useState } from 'react';
import { Search, Bot, ShieldAlert, CheckCircle, AlertTriangle, Shield, Check, Info } from 'lucide-react';
import { lookupApi } from '../services/api';
import type { DomainCheckResult } from '../types';

const DomainLookupPage = () => {
  const [domain, setDomain] = useState('');
  const [result, setResult] = useState<DomainCheckResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleLookup = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!domain) return;
    
    setLoading(true);
    setError('');
    try {
      const data = await lookupApi.checkDomain(domain);
      setResult(data);
    } catch (err: any) {
      setError(err.message || 'Lookup failed');
    } finally {
      setLoading(false);
    }
  };

  const getVerdictStyles = (verdict: string) => {
    if (verdict === 'blocked') {
      return {
        card: 'glass-card border-error/30',
        badge: 'bg-error text-on-error',
        iconBg: 'bg-error/20 text-error',
        glow: 'bg-error/20',
        icon: <ShieldAlert size={32} />
      };
    }
    if (verdict === 'allowed') {
      return {
        card: 'glass-card border-success/30',
        badge: 'bg-success text-on-success',
        iconBg: 'bg-success/20 text-success',
        glow: 'bg-success/20',
        icon: <CheckCircle size={32} />
      };
    }
    return {
      card: 'glass-card border-tertiary/30',
      badge: 'bg-tertiary text-on-tertiary',
      iconBg: 'bg-tertiary/20 text-tertiary',
      glow: 'bg-tertiary/20',
      icon: <AlertTriangle size={32} />
    };
  };

  return (
    <div className="mx-auto max-w-7xl space-y-6 p-6 pb-20">
      {/* Header & Search */}
      <div className="flex items-end justify-between">
        <div>
          <h1 className="font-headline-lg text-on-surface">Domain Intelligence</h1>
          <p className="mt-1 font-body-sm text-on-surface-variant">Perform deep AI-driven analysis on any domain.</p>
        </div>
      </div>

      <div className="glass-card p-6">
        <form onSubmit={handleLookup} className="flex gap-4">
          <div className="relative flex-1">
            <Search className="absolute left-4 top-1/2 -translate-y-1/2 text-on-surface-variant" size={20} />
            <input 
              type="text" 
              placeholder="Enter domain to analyze (e.g., suspicious-login-update.com)" 
              value={domain}
              onChange={(e) => setDomain(e.target.value)}
              className="w-full rounded-lg border border-outline-variant bg-surface-container-lowest py-3 pl-12 pr-4 font-code-md text-on-surface placeholder:text-on-surface-variant focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
            />
          </div>
          <button 
            type="submit"
            disabled={loading}
            aria-busy={loading}
            className="premium-button px-6 py-3 font-body-md font-medium text-primary border border-primary/50 disabled:opacity-50"
          >
            {loading ? 'Analyzing...' : 'Analyze Domain'}
          </button>
        </form>
      </div>

      {error && (
        <div className="rounded-xl border border-error/50 bg-error/10 p-4 text-error font-body-md">
          {error}
        </div>
      )}

      {result && (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
          {/* Analysis Results */}
          <div className="col-span-1 lg:col-span-2 space-y-6">
            
            {/* Primary Verdict Card */}
            <div className={`p-6 relative overflow-hidden ${getVerdictStyles(result.verdict).card}`}>
              <div className={`absolute -right-10 -top-10 w-40 h-40 ${getVerdictStyles(result.verdict).glow} rounded-full blur-3xl pointer-events-none`}></div>
              <div className="flex items-start justify-between relative z-10">
                <div>
                  <div className="flex items-center gap-3">
                    <span className={`inline-flex rounded-full px-2 py-0.5 font-code-sm text-xs font-medium uppercase tracking-wider ${getVerdictStyles(result.verdict).badge}`}>
                      {result.verdict === 'blocked' ? 'Critical Risk' : result.verdict === 'allowed' ? 'Safe' : 'Suspicious'}
                    </span>
                    <span className="font-code-md text-on-surface-variant">
                      Score: <span className={result.confidenceScore > 80 ? 'text-error font-bold' : result.confidenceScore > 50 ? 'text-tertiary font-bold' : 'text-success font-bold'}>{result.confidenceScore.toFixed(0)}/100</span>
                    </span>
                  </div>
                  <h2 className="mt-2 font-code-lg text-2xl text-on-surface">{result.domain}</h2>
                  <p className="mt-2 font-body-md text-on-surface-variant max-w-2xl">
                    {result.verdict === 'blocked' 
                      ? 'This domain exhibits strong characteristics of a malicious domain. AI models or threat feeds flag structural similarity to known malicious patterns.' 
                      : result.verdict === 'allowed'
                      ? 'This domain appears safe and does not match known threat indicators or suspicious lexical patterns.'
                      : 'This domain shows some suspicious characteristics but lacks definitive threat indicators.'}
                  </p>
                </div>
                <div className={`rounded-full p-4 ${getVerdictStyles(result.verdict).iconBg}`}>
                  {getVerdictStyles(result.verdict).icon}
                </div>
              </div>
            </div>

            {/* Feature Analysis */}
            <div className="glass-card p-6">
              <h3 className="font-headline-sm text-on-surface mb-4">Lexical Feature Analysis</h3>
              <div className="grid grid-cols-2 gap-4">
                <div className="rounded-lg bg-surface-container-lowest p-4 border border-outline-variant/30">
                  <span className="block font-body-sm text-on-surface-variant text-sm">Entropy</span>
                  <div className="mt-1 flex items-end justify-between">
                    <span className="font-code-md text-on-surface text-xl">{result.features.entropy.toFixed(2)}</span>
                    <span className="font-body-sm text-xs text-on-surface-variant">Bits/Char</span>
                  </div>
                </div>
                
                <div className="rounded-lg bg-surface-container-lowest p-4 border border-outline-variant/30">
                  <span className="block font-body-sm text-on-surface-variant text-sm">Domain Length</span>
                  <div className="mt-1 flex items-end justify-between">
                    <span className="font-code-md text-on-surface text-xl">{result.domain.length}</span>
                    <span className="font-body-sm text-xs text-on-surface-variant">Chars</span>
                  </div>
                </div>

                <div className="rounded-lg bg-surface-container-lowest p-4 border border-outline-variant/30">
                  <span className="block font-body-sm text-on-surface-variant text-sm">Typosquat Similarity</span>
                  <div className="mt-1 flex items-end justify-between">
                    <span className="font-code-md text-on-surface text-xl">{(result.features.typosquatSimilarity * 100).toFixed(1)}%</span>
                    <span className="font-body-sm text-xs text-on-surface-variant">Match</span>
                  </div>
                </div>

                <div className="rounded-lg bg-surface-container-lowest p-4 border border-outline-variant/30">
                  <span className="block font-body-sm text-on-surface-variant text-sm">TLD Risk</span>
                  <div className="mt-1 flex items-end justify-between">
                    <span className={`font-code-md text-xl uppercase ${result.features.tldRiskLevel === 'high' ? 'text-error' : result.features.tldRiskLevel === 'medium' ? 'text-tertiary' : 'text-success'}`}>{result.features.tldRiskLevel}</span>
                    <span className="font-body-sm text-xs text-on-surface-variant">Level</span>
                  </div>
                </div>
              </div>

              {result.features.suspiciousKeywordsFound.length > 0 && (
                <div className="mt-4 rounded-lg bg-error/5 border border-error/20 p-4">
                  <span className="block font-body-sm text-on-surface-variant text-sm mb-2">Suspicious Keywords Detected</span>
                  <div className="flex flex-wrap gap-2">
                    {result.features.suspiciousKeywordsFound.map(kw => (
                      <span key={kw} className="rounded bg-error/10 px-2 py-1 font-code-sm text-xs text-error border border-error/20">{kw}</span>
                    ))}
                  </div>
                </div>
              )}
            </div>

            {/* AI Insight */}
            {result.aiOnlyDetection && (
              <div className="rounded-xl border border-primary/30 bg-primary/10 p-6 relative overflow-hidden group">
                <div className="flex items-start gap-4 relative z-10">
                  <div className="rounded-full bg-primary/20 p-3 text-primary">
                    <Bot size={24} />
                  </div>
                  <div>
                    <h3 className="font-headline-sm text-primary">AI-Zero Day Intercept</h3>
                    <p className="mt-1 font-body-sm text-on-surface">This domain was not present in any threat feeds or manual blocklists. It was intercepted entirely based on its lexical properties matching known threat patterns.</p>
                  </div>
                </div>
              </div>
            )}
          </div>
          
          {/* Context Sidebar */}
          <div className="col-span-1 space-y-6">
            <div className="glass-card p-6">
              <h3 className="font-headline-sm text-on-surface">Intelligence Sources</h3>
              <p className="mt-1 font-body-sm text-on-surface-variant text-sm">Which engines contributed to this verdict.</p>
              
              <div className="mt-6 space-y-4">
                <div className="flex items-center justify-between border-b border-outline-variant/30 pb-4">
                  <div className="flex items-center gap-3">
                    <Bot size={18} className="text-primary" />
                    <span className="font-body-md text-on-surface">Sentra AI Engine</span>
                  </div>
                  {result.detectionSource === 'ai_model' ? (
                    <Check size={18} className="text-primary" />
                  ) : (
                    <span className="text-on-surface-variant">-</span>
                  )}
                </div>
                <div className="flex items-center justify-between border-b border-outline-variant/30 pb-4">
                  <div className="flex items-center gap-3">
                    <Shield size={18} className="text-success" />
                    <span className="font-body-md text-on-surface">Threat Feeds</span>
                  </div>
                  {result.detectionSource === 'threat_intel' ? (
                    <Check size={18} className="text-success" />
                  ) : (
                    <span className="text-on-surface-variant">-</span>
                  )}
                </div>
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-3">
                    <Info size={18} className="text-tertiary" />
                    <span className="font-body-md text-on-surface">Manual Rules</span>
                  </div>
                  {result.detectionSource === 'manual_rule' ? (
                    <Check size={18} className="text-tertiary" />
                  ) : (
                    <span className="text-on-surface-variant">-</span>
                  )}
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default DomainLookupPage;

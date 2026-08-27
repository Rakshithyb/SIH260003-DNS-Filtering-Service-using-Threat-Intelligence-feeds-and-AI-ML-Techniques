import { useFetch } from '../hooks/useFetch';
import { analyticsApi } from '../services/api';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip as RechartsTooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import { Calendar, ChevronDown, Activity, ShieldAlert, Brain, Siren, CheckCircle, ShieldCheck, Monitor } from 'lucide-react';

const COLORS = ['#498fff', '#ffb4ab', '#ffb68b', '#22C55E', '#c9aaff'];

const AnalyticsPage = () => {
  const { data, loading, error } = useFetch(() => analyticsApi.getSummary());

  if (loading) return <div className="p-6 text-on-surface-variant font-body-md">Loading analytics...</div>;
  if (error || !data) return <div className="p-6 text-error font-body-md">Error: {error || 'No data'}</div>;

  return (
    <div className="mx-auto max-w-7xl space-y-6 p-6 pb-20">
      {/* Page Header */}
      <div className="flex items-end justify-between">
        <div>
          <h1 className="font-headline-lg text-on-surface">Analytics Overview</h1>
          <p className="mt-1 font-body-sm text-on-surface-variant">Real-time DNS filtering metrics and threat intelligence data.</p>
        </div>
        <div className="flex items-center gap-3">
          <button type="button" className="flex items-center gap-2 rounded-lg border border-outline-variant bg-surface-container px-3 py-1.5 cursor-pointer">
            <Calendar size={16} className="text-on-surface-variant" />
            <span className="font-body-sm text-on-surface">Last 24 Hours</span>
            <ChevronDown size={16} className="text-on-surface-variant" />
          </button>
          <button type="button" className="premium-button px-4 py-2 font-body-sm text-on-surface">
            Export Report
          </button>
        </div>
      </div>

      {/* Top Metrics */}
      <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-5">
        {/* Metric 1 */}
        <div className="glass-card p-5">
          <div className="flex items-center justify-between">
            <span className="font-body-sm text-on-surface-variant">Total Queries</span>
            <Activity size={16} className="text-primary" />
          </div>
          <div className="mt-4 flex items-baseline gap-2">
            <span className="font-code-md text-3xl font-medium text-on-surface">{data.totalQueries.toLocaleString()}</span>
          </div>
        </div>
        
        {/* Metric 2 */}
        <div className="glass-card p-5">
          <div className="flex items-center justify-between">
            <span className="font-body-sm text-on-surface-variant">Blocked Threats</span>
            <ShieldAlert size={16} className="text-error" />
          </div>
          <div className="mt-4 flex items-baseline gap-2">
            <span className="font-code-md text-3xl font-medium text-on-surface">{data.blockedQueries.toLocaleString()}</span>
          </div>
        </div>

        {/* Metric 3 */}
        <div className="glass-card p-5">
          <div className="flex items-center justify-between">
            <span className="font-body-sm text-on-surface-variant">AI Precision</span>
            <Brain size={16} className="text-tertiary" />
          </div>
          <div className="mt-4 flex items-baseline gap-2">
            <span className="font-code-md text-3xl font-medium text-on-surface">{(data.modelPrecision * 100).toFixed(1)}%</span>
          </div>
        </div>
        
        {/* Metric 4 */}
        <div className="glass-card p-5">
          <div className="flex items-center justify-between">
            <span className="font-body-sm text-on-surface-variant">Active Incidents</span>
            <Siren size={16} className="text-error" />
          </div>
          <div className="mt-4 flex items-baseline gap-2">
            <span className="font-code-md text-3xl font-medium text-on-surface">{data.activeIncidents}</span>
            <span className="font-body-sm text-on-surface-variant">Needs review</span>
          </div>
        </div>

        {/* Metric 5 */}
        <div className="glass-card p-5">
          <div className="flex items-center justify-between">
            <span className="font-body-sm text-on-surface-variant">Total Devices</span>
            <Monitor size={16} className="text-primary" />
          </div>
          <div className="mt-4 flex items-baseline gap-2">
            <span className="font-code-md text-3xl font-medium text-on-surface">{data.totalDevices}</span>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
        <div className="glass-card p-5 flex items-center justify-between">
          <div>
            <span className="font-body-sm text-on-surface-variant block mb-1">Allowed Queries</span>
            <span className="font-code-md text-2xl font-medium text-on-surface">{data.allowedQueries.toLocaleString()}</span>
          </div>
          <ShieldCheck size={24} className="text-success opacity-50" />
        </div>
        <div className="glass-card p-5 flex items-center justify-between">
          <div>
            <span className="font-body-sm text-on-surface-variant block mb-1">Resolved Incidents</span>
            <span className="font-code-md text-2xl font-medium text-on-surface">{data.resolvedIncidents}</span>
          </div>
          <CheckCircle size={24} className="text-success opacity-50" />
        </div>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        {/* Main Chart */}
        <div className="col-span-1 lg:col-span-2 glass-card p-6">
          <div className="flex items-center justify-between mb-6">
            <h3 className="font-headline-sm text-on-surface">Query Volume & Threat Detections (24h)</h3>
          </div>
          <div className="h-72 w-full rounded-lg border border-outline-variant/30 bg-surface-container-lowest p-4">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.blocksOverTime} margin={{ top: 5, right: 20, bottom: 5, left: -20 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#313441" vertical={false} />
                <XAxis 
                  dataKey="timestamp" 
                  stroke="#8d919a" 
                  tickFormatter={(val) => new Date(val).getHours() + ':00'}
                  tick={{ fontSize: 12, fontFamily: 'IBM Plex Mono' }}
                  axisLine={false}
                  tickLine={false}
                />
                <YAxis stroke="#8d919a" tick={{ fontSize: 12, fontFamily: 'IBM Plex Mono' }} axisLine={false} tickLine={false} />
                <RechartsTooltip 
                  contentStyle={{ backgroundColor: '#181c22', borderColor: '#43474e', color: '#e1e2e9', borderRadius: '8px' }}
                  labelFormatter={(val) => new Date(val as string).toLocaleString()}
                />
                <Bar dataKey="count" fill="#ffb4ab" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
        
        {/* Secondary Chart */}
        <div className="col-span-1 glass-card p-6">
          <div className="mb-6">
            <h3 className="font-headline-sm text-on-surface">Risk Score Distribution</h3>
          </div>
          <div className="h-72 w-full rounded-lg border border-outline-variant/30 bg-surface-container-lowest p-4">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.riskDistribution} margin={{ top: 5, right: 10, bottom: 5, left: -20 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#313441" vertical={false} />
                <XAxis dataKey="source" stroke="#8d919a" tick={{ fontSize: 12, fontFamily: 'IBM Plex Mono' }} axisLine={false} tickLine={false} />
                <YAxis stroke="#8d919a" tick={{ fontSize: 12, fontFamily: 'IBM Plex Mono' }} axisLine={false} tickLine={false} />
                <RechartsTooltip contentStyle={{ backgroundColor: '#181c22', borderColor: '#43474e', color: '#e1e2e9', borderRadius: '8px' }} />
                <Bar dataKey="count" fill="#c9aaff" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        {/* Detection Source */}
        <div className="col-span-1 glass-card p-6">
          <div className="mb-6">
            <h3 className="font-headline-sm text-on-surface">Detection Source</h3>
          </div>
          <div className="h-64 w-full rounded-lg border border-outline-variant/30 bg-surface-container-lowest p-4">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={data.detectionSourceBreakdown}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={80}
                  paddingAngle={5}
                  dataKey="count"
                  nameKey="source"
                >
                  {data.detectionSourceBreakdown.map((_, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <RechartsTooltip contentStyle={{ backgroundColor: '#181c22', borderColor: '#43474e', color: '#e1e2e9', borderRadius: '8px' }} />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Threat Category */}
        <div className="col-span-1 glass-card p-6">
          <div className="mb-6">
            <h3 className="font-headline-sm text-on-surface">Threat Categories</h3>
          </div>
          <div className="h-64 w-full rounded-lg border border-outline-variant/30 bg-surface-container-lowest p-4">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.threatCategoryBreakdown} layout="vertical" margin={{ top: 5, right: 10, bottom: 5, left: 10 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#313441" horizontal={true} vertical={false} />
                <XAxis type="number" stroke="#8d919a" axisLine={false} tickLine={false} />
                <YAxis dataKey="category" type="category" stroke="#8d919a" width={80} tick={{ fontSize: 12, fill: '#e1e2e9' }} axisLine={false} tickLine={false} />
                <RechartsTooltip contentStyle={{ backgroundColor: '#181c22', borderColor: '#43474e', color: '#e1e2e9', borderRadius: '8px' }} />
                <Bar dataKey="count" fill="#ffb68b" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Top Blocked Domains */}
        <div className="col-span-1 glass-card p-6 flex flex-col h-full">
          <div className="mb-6">
            <h3 className="font-headline-sm text-on-surface">Top Blocked Domains</h3>
          </div>
          <div className="flex-1 rounded-lg border border-outline-variant/30 bg-surface-container-lowest overflow-y-auto p-4 custom-scrollbar">
            <table className="w-full text-left">
              <thead>
                <tr className="border-b border-outline-variant text-on-surface-variant font-body-sm">
                  <th className="pb-2 font-medium">Domain</th>
                  <th className="pb-2 font-medium text-right">Count</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-outline-variant/10">
                {data.topBlockedDomains.map((item, idx) => (
                  <tr key={idx} className="hover:bg-white/[0.02] transition-colors">
                    <td className="py-3 font-code-sm text-on-surface truncate pr-2" title={item.domain}>{item.domain}</td>
                    <td className="py-3 font-code-sm text-right text-error">{item.count.toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AnalyticsPage;

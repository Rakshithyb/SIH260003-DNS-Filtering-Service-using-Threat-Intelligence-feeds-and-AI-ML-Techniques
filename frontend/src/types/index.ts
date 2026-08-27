export interface DNSQuery {
  id: string;
  timestamp: string;
  domain: string;
  sourceIp: string;
  deviceDisplayName?: string;
  deviceHostname?: string;
  verdict: "blocked" | "allowed" | "flagged";
  detectionSource: "threat_intel" | "ai_model" | "manual_rule";
  confidenceScore: number;
  category?: "phishing" | "malware" | "dga" | "spam" | "typosquat" | "tunneling" | "policy" | null;
  riskScore: number;
  reasons: string[];
  
  // Phase 5 Structured Security Evidence
  deviceId?: string;
  action?: string;
  threatCategory?: string;
  mlScore?: number;
  threatIntelMatch?: number;
  threatIntelSources?: string[];
  ruleMatch?: string;
  ruleReason?: string;
  finalReason?: string;
  dnsResponse?: string;
}

export interface Incident {
  id: string;
  queryId?: string;
  deviceId?: string;
  domain?: string;
  action?: string;
  severity: 'high' | 'medium' | 'low';
  status: 'active' | 'resolved';
  sourceIp: string;
  baseDomain: string;
  startTime: string;
  lastSeen: string;
  queryCount: number;
  detectionSignals: string[];
  
  threatCategory?: string;
  threatScore?: number;
  mlScore?: number;
  threatIntelMatch?: number;
  threatIntelSources?: string[];
  ruleMatch?: string;
  ruleReason?: string;
  finalReason?: string;
  dnsResponse?: string;
}

export interface DomainCheckResult {
  domain: string;
  verdict: "blocked" | "allowed" | "flagged";
  confidenceScore: number;
  detectionSource: "threat_intel" | "ai_model" | "manual_rule";
  aiOnlyDetection: boolean;
  features: {
    entropy: number;
    suspiciousKeywordsFound: string[];
    domainLengthScore: number;
    tldRiskLevel: "low" | "medium" | "high";
    typosquatSimilarity: number;
    domainAgeDays: number | null;
  };
  riskScore: number;
  reasons: string[];
}

export interface AnalyticsSummary {
  blocksOverTime: { timestamp: string; count: number }[];
  detectionSourceBreakdown: { source: string; count: number }[];
  topBlockedDomains: { domain: string; count: number }[];
  threatCategoryBreakdown: { category: string; count: number }[];
  falsePositiveRate: number;
  avgDetectionLatencyMs: number;
  modelPrecision: number;
  modelRecall: number;
  totalQueries: number;
  allowedQueries: number;
  blockedQueries: number;
  riskDistribution: { source: string; count: number }[];
  activeIncidents: number;
  resolvedIncidents: number;
  incidentsBySeverity: { source: string; count: number }[];
  totalDevices: number;
}

export interface ListEntry {
  id: string;
  domain: string;
  listType: "blocklist" | "allowlist";
  addedBy: "system" | "admin";
  reason: string;
  dateAdded: string;
}

export interface Settings {
  mlThreshold: number;
  feeds: { name: string; status: "active" | "down"; lastSynced: string }[];
  notifyEmail: boolean;
  notifySlack: boolean;
  blockedTlds: string[];
  blockedPatterns: string[];
}

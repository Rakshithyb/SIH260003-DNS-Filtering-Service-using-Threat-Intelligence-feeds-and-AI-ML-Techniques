import time
import threading
from collections import OrderedDict
from typing import Dict, Tuple, List, Set
from dnslib import QTYPE

class BehaviorTracker:
    def __init__(self, window_seconds=60, max_clients=10000, max_domains_per_client=1000):
        self.window = window_seconds
        self.max_clients = max_clients
        self.max_domains_per_client = max_domains_per_client
        
        self.lock = threading.Lock()
        
        # LRU mapping: source_ip -> { 'timestamp': float, 'queries': [], 'txt_queries': 0 }
        self.clients: OrderedDict[str, dict] = OrderedDict()
        
        # LRU mapping: (source_ip, base_domain) -> { 'timestamp': float, 'subdomains': set() }
        self.diversity: OrderedDict[Tuple[str, str], dict] = OrderedDict()

    def _cleanup_old(self, current_time: float):
        # We don't do full iteration cleanup on every call to avoid O(N).
        # We just rely on LRU eviction and on-access filtering.
        pass
        
    def _get_base_domain(self, domain: str) -> str:
        parts = domain.split(".")
        if len(parts) >= 2:
            return ".".join(parts[-2:])
        return domain

    def _get_subdomain(self, domain: str) -> str:
        parts = domain.split(".")
        if len(parts) > 2:
            return ".".join(parts[:-2])
        return ""

    def analyze_behavior(self, source_ip: str, domain: str, qtype: int) -> Tuple[float, float, List[str]]:
        """
        Returns (tunneling_score, anomaly_score, reasons)
        """
        current_time = time.time()
        base_domain = self._get_base_domain(domain)
        subdomain = self._get_subdomain(domain)
        
        tunneling_score = 0.0
        anomaly_score = 0.0
        reasons = []

        with self.lock:
            # 1. Update client query rates
            if source_ip not in self.clients:
                self.clients[source_ip] = {'timestamp': current_time, 'queries': [], 'txt_queries': 0}
            self.clients.move_to_end(source_ip)
            
            client_data = self.clients[source_ip]
            client_data['timestamp'] = current_time
            
            # Filter old queries (keep queries within the window)
            client_data['queries'] = [q for q in client_data['queries'] if current_time - q[0] <= self.window]
            client_data['queries'].append((current_time, qtype))
            
            # Enforce hard limit to prevent OOM on UDP flood
            if len(client_data['queries']) > 1000:
                client_data['queries'] = client_data['queries'][-1000:]
            
            client_data['txt_queries'] = sum(1 for q in client_data['queries'] if q[1] == QTYPE.TXT)
            
            # 2. Update diversity
            div_key = (source_ip, base_domain)
            if div_key not in self.diversity:
                self.diversity[div_key] = {'timestamp': current_time, 'subdomains': set()}
            self.diversity.move_to_end(div_key)
            
            div_data = self.diversity[div_key]
            # Reset set if window expired
            if current_time - div_data['timestamp'] > self.window:
                div_data['subdomains'] = set()
            
            div_data['timestamp'] = current_time
            if subdomain:
                if len(div_data['subdomains']) < self.max_domains_per_client:
                    div_data['subdomains'].add(subdomain)
                
            # Evict LRU if needed
            if len(self.clients) > self.max_clients:
                self.clients.popitem(last=False)
            if len(self.diversity) > self.max_clients * 10:
                self.diversity.popitem(last=False)

            # --- Analysis ---
            q_count = len(client_data['queries'])
            sub_count = len(div_data['subdomains'])
            
            if q_count > 100:
                anomaly_score += 40.0
                reasons.append(f"Query burst: {q_count} queries in {self.window}s")
                
            if q_count > 300:
                anomaly_score += 30.0
                tunneling_score += 20.0
            
            if sub_count > 20:
                tunneling_score += 40.0
                anomaly_score += 20.0
                reasons.append(f"High subdomain diversity: {sub_count} subdomains for {base_domain}")
                
            if sub_count > 50:
                tunneling_score += 30.0
                
            # Subdomain length
            if len(subdomain) > 50:
                tunneling_score += 30.0
                reasons.append(f"Unusually long subdomain label ({len(subdomain)} chars)")
                
            if qtype == QTYPE.TXT and client_data['txt_queries'] > 10:
                tunneling_score += 40.0
                reasons.append(f"Abnormal TXT query frequency ({client_data['txt_queries']} queries)")

        tunneling_score = min(100.0, tunneling_score)
        anomaly_score = min(100.0, anomaly_score)
        
        # We only want to surface the reasons if the score is somewhat significant
        if tunneling_score < 30 and anomaly_score < 30:
            reasons = []

        return tunneling_score, anomaly_score, reasons

behavior_tracker = BehaviorTracker()

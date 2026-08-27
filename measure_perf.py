import socket
import time
from dnslib import DNSRecord

DNS_HOST = "127.0.0.1"
DNS_PORT = 5354
TEST_DOMAIN = "google.com"

def measure_latency():
    # 1. Cold Cache
    q = DNSRecord.question(TEST_DOMAIN)
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(5.0)
    
    start = time.time()
    try:
        s.sendto(q.pack(), (DNS_HOST, DNS_PORT))
        data, addr = s.recvfrom(1024)
        end = time.time()
        cold_latency = (end - start) * 1000
    except Exception as e:
        print(f"Cold query failed: {e}")
        return
    
    # 2. Warm Cache (100 iterations)
    warm_latencies = []
    success = 0
    for _ in range(100):
        start = time.time()
        try:
            s.sendto(q.pack(), (DNS_HOST, DNS_PORT))
            data, addr = s.recvfrom(1024)
            warm_latencies.append((time.time() - start) * 1000)
            success += 1
        except Exception:
            pass
            
    s.close()
    
    avg_warm = sum(warm_latencies) / len(warm_latencies) if warm_latencies else 0
    max_warm = max(warm_latencies) if warm_latencies else 0
    min_warm = min(warm_latencies) if warm_latencies else 0
    
    print("--- PERFORMANCE VALIDATION ---")
    print(f"Cold Cache Latency: {cold_latency:.2f} ms")
    print(f"Warm Cache Latency (Avg): {avg_warm:.2f} ms")
    print(f"Warm Cache Latency (Min): {min_warm:.2f} ms")
    print(f"Warm Cache Latency (Max): {max_warm:.2f} ms")
    print(f"Successful Requests (Warm): {success}/100")

if __name__ == "__main__":
    measure_latency()

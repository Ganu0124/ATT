import socket
import urllib.request
import urllib.error
import time

urls = [
    'http://localhost:3000',
    'http://localhost:8000/api/v1',
    'http://localhost:8000/health',
    'http://localhost:8000/ready',
    'https://att.amrita.edu',
    'https://att-api.amrita.edu/api/v1'
]

print(f"{'URL':<35} | {'Status / Result':<30} | {'Time (ms)':<10} | {'Environment':<18} | {'Deployed?'}")
print('-' * 115)

for u in urls:
    t0 = time.perf_counter()
    status_str = 'UNKNOWN'
    deployed = 'NO'
    env = 'Local Dev/Staging' if 'localhost' in u else 'Production Target'
    
    # Check DNS first for public URLs
    host = u.split('://')[1].split('/')[0].split(':')[0]
    if 'amrita.edu' in host:
        try:
            ip = socket.gethostbyname(host)
            status_str = f'DNS Resolved: {ip}'
        except Exception as e:
            status_str = f'DNS Failed (NXDOMAIN): {type(e).__name__}'
            ms = (time.perf_counter() - t0) * 1000
            print(f"{u:<35} | {status_str:<30} | {ms:<10.2f} | {env:<18} | {'NOT PROVISIONED'}")
            continue

    try:
        req = urllib.request.Request(u, headers={'User-Agent': 'ATT-Auditor/2.0'})
        with urllib.request.urlopen(req, timeout=3) as resp:
            ms = (time.perf_counter() - t0) * 1000
            status_str = f'HTTP {resp.status} {resp.reason}'
            deployed = 'LIVE / RUNNING'
    except urllib.error.HTTPError as e:
        ms = (time.perf_counter() - t0) * 1000
        status_str = f'HTTP {e.code} {e.reason}'
        deployed = 'LIVE (Responding)'
    except Exception as e:
        ms = (time.perf_counter() - t0) * 1000
        status_str = f'Connection Refused: {type(e).__name__}'
        deployed = 'NOT RUNNING'
        
    print(f"{u:<35} | {status_str:<30} | {ms:<10.2f} | {env:<18} | {deployed}")

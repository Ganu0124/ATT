import sys
from pathlib import Path

backend_dir = Path("D:/ATT/backend")
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from app.main import app
from app.core.config import settings

print("=" * 60)
print(f"Backend Name: {settings.APP_NAME} v{settings.APP_VERSION}")
print(f"Environment: {settings.ENVIRONMENT}")
print(f"Allow Offline Fallback: {settings.ALLOW_OFFLINE_FALLBACK}")
print(f"Total Routes Registered: {len(app.routes)}")

routes_by_tag = {}
for r in app.routes:
    path = getattr(r, 'path', None) or getattr(r, 'prefix', str(r))
    methods = getattr(r, 'methods', None)
    m_str = ",".join(methods) if methods else "MOUNT"
    routes_by_tag.setdefault(m_str, []).append(path)

for m, paths in routes_by_tag.items():
    print(f"[{m}] ({len(paths)} endpoints):")
    for p in paths[:5]:
        print(f"  {p}")
    if len(paths) > 5:
        print(f"  ... and {len(paths)-5} more")

print("=" * 60)

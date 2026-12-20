from pathlib import Path
import os

p = Path("dashboard/app.py")
s = p.read_text(encoding="utf-8")

old = 'API_URL = "http://127.0.0.1:8000"'
new = 'API_URL = os.getenv("LEPTOSENSE_API_URL", "http://127.0.0.1:8000")'

if old not in s:
    print("Original API_URL not found.")
    raise SystemExit(1)

if "import os" not in s:
    s = s.replace(
        "from pathlib import Path",
        "import os\nfrom pathlib import Path",
        1
    )

s = s.replace(old, new, 1)
p.write_text(s, encoding="utf-8")

print("SUCCESS: Dashboard API URL updated.")

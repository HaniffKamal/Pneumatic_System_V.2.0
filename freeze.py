"""Render every Flask page to static HTML in dist/ for Cloudflare hosting."""
import shutil
from pathlib import Path

from app import app

OUT = Path("dist")

PAGES = [
    "/",
    "/system/modeling",
    "/system/analysis",
    "/control/pid",
    "/control/state-space",
    "/simulink/modeling",
    "/simulink/control",
    "/simulink/simscape",
]

if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir()

shutil.copytree("static", OUT / "static")

for route in PAGES:
    # Uses a request context rather than app.test_client(), which breaks
    # with the pinned Flask 2.0 + Werkzeug 2.3 combination.
    with app.test_request_context(route):
        resp = app.full_dispatch_request()
    if resp.status_code != 200:
        raise SystemExit(f"{route} returned {resp.status_code}")
    target = OUT / route.strip("/") / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(resp.data)
    print(f"built {target}")

# 404 page: same as the Flask app (shows the home page)
shutil.copy(OUT / "index.html", OUT / "404.html")
print("done")

import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.test import Client

c = Client()

def show(label, resp):
    print(f"\n== {label} == status={resp.status_code}")
    try:
        print(resp.json() if resp["Content-Type"].startswith("application/json") else f"<{resp['Content-Type']}, {len(resp.content)} bytes>")
    except Exception:
        print(resp.content[:300])

# Register
r = c.post("/api/auth/register/", {
    "username": "alice", "email": "alice@example.com", "password": "SuperSecret123",
}, content_type="application/json")
show("register", r)
access = r.json()["access"]
headers = {"HTTP_AUTHORIZATION": f"Bearer {access}"}

# Login
r = c.post("/api/auth/login/", {"username": "alice@example.com", "password": "SuperSecret123"}, content_type="application/json")
show("login (by email)", r)

# Profile
r = c.get("/api/auth/profile/", **headers)
show("profile", r)

# Knowledge base list
r = c.get("/api/knowledge-base/", **headers)
show("knowledge base list (count)", r)
print("count:", r.json()["count"])

# Upload report
with open("/tmp/sample_report.txt", "rb") as f:
    r = c.post("/api/reports/upload/", {
        "file": f, "report_name": "Panel A", "hospital_name": "City Diagnostics"
    }, **headers)
show("upload", r)
report_id = r.json()["id"]

# Report detail
r = c.get(f"/api/reports/{report_id}/", **headers)
show("report detail", r)

# Report list + search
r = c.get("/api/reports/?hospital=City", **headers)
show("report search by hospital", r)

# Dashboard stats
r = c.get("/api/dashboard/stats/", **headers)
show("dashboard stats", r)

# Health trends
r = c.get("/api/reports/trends/", **headers)
show("health trends", r)

# Chat
r = c.post("/api/chat/", {"question": "What is Hemoglobin?", "report_id": report_id}, content_type="application/json", **headers)
show("chat: what is hemoglobin", r)

r = c.post("/api/chat/", {"question": "What is the capital of France?"}, content_type="application/json", **headers)
show("chat: off-topic (should be refused)", r)

# PDF download
r = c.get(f"/api/reports/{report_id}/download/summary-pdf/", **headers)
show("download summary pdf", r)

r = c.get(f"/api/reports/{report_id}/download/full-pdf/", **headers)
show("download full pdf", r)

print("\nALL SMOKE TESTS EXECUTED")

"""Regenerate docs/API_SPECIFICATION.md from a C-flow checkout:  python tools/gen_api_spec.py <C-flow path> <docs out dir>"""
import pathlib, sys, tempfile
root, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
sys.path.insert(0, str(root / "backend"))
from app.core.config import Settings  # noqa: E402
from app.main import create_app  # noqa: E402
spec = create_app(Settings(data_dir=tempfile.mkdtemp(), environment="test")).openapi()["paths"]
public = {("get", "/api/v1/health"), ("post", "/api/v1/auth/login"), ("get", "/api/v1/auth/session")}
rows = []
for path in sorted(spec):
    for m, op in spec[path].items():
        body = op.get("requestBody", {}).get("content", {}).get("application/json", {}).get("schema", {}).get("$ref", "").split("/")[-1] or ("(free JSON)" if op.get("requestBody") else "—")
        ok = next((c for c in op["responses"] if c.startswith("2")), "200")
        sch = op["responses"][ok].get("content", {}).get("application/json", {}).get("schema", {})
        resp = sch.get("$ref", "").split("/")[-1] or ("list[" + sch.get("items", {}).get("$ref", "").split("/")[-1] + "]" if sch.get("type") == "array" else "object")
        auth = "public" if (m, path) in public else "session" + (" + CSRF if cookie" if m != "get" else "")
        q = ", ".join(p["name"] for p in op.get("parameters", []) if p["in"] == "query") or "—"
        rows.append(f"| {m.upper()} | `{path.replace('/api/v1', '')}` | {auth} | {body} | {ok} {resp} | {q} |")
print(f"{len(rows)} endpoints (table rows only; the prose sections of API_SPECIFICATION.md are maintained by hand)")
(out / "api_endpoints_table.md").write_text("| Method | Path | Auth | Request schema | Success response | Query parameters |\n|---|---|---|---|---|---|\n" + "\n".join(rows) + "\n")

"""Shared Octo API client, .env loader, and step test context."""

import json
import os
import sys
import urllib.error
import urllib.request
import uuid
from pathlib import Path

DEFAULT_BASE_URL = "https://api-octo.levit8.dev"


def load_dotenv(env_path: Path | None = None) -> None:
    """Load key=value pairs from .env into os.environ without overwriting existing vars."""
    path = env_path or Path(__file__).resolve().parent / ".env"
    if not path.is_file():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


class OctoClient:
    """Zero-dependency REST client for the Octo API."""

    def __init__(self, api_key: str, base_url: str = DEFAULT_BASE_URL):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")

    @classmethod
    def from_env(cls) -> "OctoClient":
        load_dotenv()
        api_key = os.environ.get("OCTO_API_KEY", "").strip()
        if not api_key:
            print("Error: OCTO_API_KEY is not set in environment or .env", file=sys.stderr)
            sys.exit(2)
        base_url = os.environ.get("OCTO_BASE_URL", DEFAULT_BASE_URL).strip() or DEFAULT_BASE_URL
        return cls(api_key=api_key, base_url=base_url)

    def request(self, method: str, path: str, body=None, timeout: int = 30):
        url = f"{self.base_url}{path}"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Accept": "application/json",
        }
        data = None
        if body is not None:
            data = json.dumps(body).encode("utf-8")
            headers["Content-Type"] = "application/json"

        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read().decode("utf-8")
                return resp.status, json.loads(raw) if raw else None
        except urllib.error.HTTPError as e:
            raw = e.read().decode("utf-8")
            try:
                return e.code, json.loads(raw)
            except Exception:
                return e.code, raw

    def upload_file(self, path: str, fields: dict, filename: str, content: bytes):
        boundary = f"----OctoTestBoundary{uuid.uuid4().hex}"
        parts = [
            (
                f"--{boundary}\r\n"
                f'Content-Disposition: form-data; name="{k}"\r\n\r\n'
                f"{v}\r\n"
            ).encode("utf-8")
            for k, v in fields.items()
        ]
        parts.append(
            (
                f"--{boundary}\r\n"
                f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'
                f"Content-Type: text/plain\r\n\r\n"
            ).encode("utf-8")
            + content
            + f"\r\n--{boundary}--\r\n".encode("utf-8")
        )
        body = b"".join(parts)
        url = f"{self.base_url}{path}"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": f"multipart/form-data; boundary={boundary}",
            "Accept": "application/json",
        }
        req = urllib.request.Request(url, data=body, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                raw = resp.read().decode("utf-8")
                return resp.status, json.loads(raw) if raw else None
        except urllib.error.HTTPError as e:
            raw = e.read().decode("utf-8")
            try:
                return e.code, json.loads(raw)
            except Exception:
                return e.code, raw


class StepContext:
    """Tracks pass/fail counts, created test resources, and shared state across steps."""

    def __init__(self, client: OctoClient):
        self.client = client
        self.run_id = uuid.uuid4().hex[:6]
        self.passed = 0
        self.failed = 0
        self.created_entity_ids: list[str] = []
        self.created_schema_keys: list[str] = []
        self.state: dict = {}

    def check(self, name: str, status: int, expected, body=None) -> bool:
        ok = status in expected if isinstance(expected, (tuple, list, set)) else status == expected
        preview = json.dumps(body)[:160] if body is not None else ""
        if ok:
            self.passed += 1
            print(f"  [PASS] {name} (HTTP {status}) {preview}")
        else:
            self.failed += 1
            print(f"  [FAIL] {name} (HTTP {status}, expected {expected}) {preview}")
        return ok


def run_standalone(step_fn) -> None:
    """Allow any step module to be executed directly from the CLI."""
    client = OctoClient.from_env()
    ctx = StepContext(client)
    step_fn(ctx)
    print(f"\nSummary: {ctx.passed} passed, {ctx.failed} failed")
    sys.exit(1 if ctx.failed else 0)

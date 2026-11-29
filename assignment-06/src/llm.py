"""One function for all model calls. Backends: Claude Code CLI (default) or Anthropic Messages API."""
import json, os, subprocess, tempfile, urllib.request

CLI_MODEL = os.environ.get("A6_CLI_MODEL", "sonnet")
API_MODEL = os.environ.get("A6_API_MODEL", "claude-sonnet-5-5")


def call_model(system: str, prompt: str, timeout: int = 240) -> str:
    """Return the model's text. Retries once. Backend chosen by A6_BACKEND=cli|api (default cli)."""
    backend = os.environ.get("A6_BACKEND", "cli")
    last = None
    for _ in range(2):
        try:
            return _api(system, prompt, timeout) if backend == "api" else _cli(system, prompt, timeout)
        except Exception as e:  # noqa: BLE001
            last = e
    raise RuntimeError(f"model call failed twice: {last}")


def _cli(system, prompt, timeout):
    with tempfile.TemporaryDirectory() as empty:  # empty cwd: no project context is loaded
        cmd = ["claude", "-p", prompt, "--model", CLI_MODEL, "--output-format", "json",
               "--system-prompt", system, "--tools", "", "--no-session-persistence",
               "--disable-slash-commands", "--strict-mcp-config", "--setting-sources", ""]
        r = subprocess.run(cmd, cwd=empty, capture_output=True, text=True, timeout=timeout)
        if r.returncode != 0:
            raise RuntimeError(r.stderr[:300])
        data = json.loads(r.stdout)
        if data.get("is_error"):
            raise RuntimeError(str(data.get("result"))[:300])
        log = os.environ.get("A6_USAGE_LOG")  # optional: one JSON line per call (tokens, cost, time) for cost reports
        if log:
            with open(log, "a", encoding="utf-8") as f:
                f.write(json.dumps({"usage": data.get("usage"), "total_cost_usd": data.get("total_cost_usd"),
                                    "duration_ms": data.get("duration_ms")}) + "\n")
        return data["result"]


def _api(system, prompt, timeout):  # not exercised in this assignment (no API key available)
    body = json.dumps({"model": API_MODEL, "max_tokens": 4000, "system": system,
                       "messages": [{"role": "user", "content": prompt}]}).encode()
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", body, {
        "content-type": "application/json", "anthropic-version": "2023-06-01",
        "x-api-key": os.environ["ANTHROPIC_API_KEY"]})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read())["content"][0]["text"]

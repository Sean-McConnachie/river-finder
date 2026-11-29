"""The Cloudflare Worker that starts the live-rain job every hour (.github/rain-trigger/worker.js, rf-t26.15)."""

import json
import shutil
import subprocess
from pathlib import Path

import pytest

WORKER = Path(__file__).resolve().parents[1] / ".github" / "rain-trigger" / "worker.js"
API = "https://api.github.com/repos/Sean-McConnachie/river-finder/actions/workflows/rain.yml"

# Runs worker.js's scheduled handler against a fake GitHub: each answer is [status, json body] or "throw"
# (a network error). Prints the requests made and the handler's result or error.
RUNNER = """
import { pathToFileURL } from 'node:url';
const [worker, answers, env] = [process.argv[2], JSON.parse(process.argv[3]), JSON.parse(process.argv[4])];
const calls = [];
globalThis.fetch = async (url, init) => {
  calls.push({ url, method: init.method, headers: init.headers, body: init.body ?? null });
  const a = answers.shift();
  if (a === undefined) throw new Error('unexpected request ' + init.method + ' ' + url);
  if (a === 'throw') throw new TypeError('network error');
  return new Response(a[1] == null ? null : JSON.stringify(a[1]), { status: a[0] });
};
const mod = await import(pathToFileURL(worker).href);
let result = null, error = null;
try { result = await mod.default.scheduled({ cron: '7 * * * *' }, env, {}); } catch (e) { error = String(e.message); }
console.log(JSON.stringify({ calls, result, error, left: answers.length }));
"""


def run(tmp_path, answers, env=None):
    (tmp_path / "run.mjs").write_text(RUNNER)
    env = {"GITHUB_TOKEN": "test-token", "RETRY_WAIT_MS": "0"} if env is None else env
    r = subprocess.run(["node", str(tmp_path / "run.mjs"), str(WORKER), json.dumps(answers), json.dumps(env)],
                       capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stderr
    *logs, last = r.stdout.strip().splitlines()
    out = json.loads(last)
    out["logs"] = logs  # the Worker's console.log lines
    return out


def steps(out):
    return [(c["method"], c["url"]) for c in out["calls"]]


pytestmark = pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")


def test_active_workflow_is_started_on_main(tmp_path):
    out = run(tmp_path, [[200, {"state": "active"}], [204, None]])
    assert out["error"] is None and out["left"] == 0
    assert steps(out) == [("GET", API), ("POST", API + "/dispatches")]
    assert json.loads(out["calls"][1]["body"]) == {"ref": "main"}
    for c in out["calls"]:
        h = c["headers"]
        assert h["Authorization"] == "Bearer test-token"
        assert h["Accept"] == "application/vnd.github+json"
        assert h["User-Agent"]  # GitHub refuses requests without one
    assert out["result"] == "rain.yml: started on main" and out["logs"] == [out["result"]]


def test_dispatch_answering_200_with_run_details_counts_as_started(tmp_path):
    out = run(tmp_path, [[200, {"state": "active"}], [200, {"workflow_run_id": 1}]])
    assert out["error"] is None and out["result"] == "rain.yml: started on main"


def test_workflow_disabled_for_inactivity_is_enabled_then_started(tmp_path):
    out = run(tmp_path, [[200, {"state": "disabled_inactivity"}], [204, None], [204, None]])
    assert out["error"] is None
    assert steps(out) == [("GET", API), ("PUT", API + "/enable"), ("POST", API + "/dispatches")]
    assert "enabled again" in out["result"]


def test_manual_pause_is_kept(tmp_path):
    out = run(tmp_path, [[200, {"state": "disabled_manually"}]])
    assert out["error"] is None and steps(out) == [("GET", API)]
    assert "paused" in out["result"]


def test_unexpected_state_fails(tmp_path):
    out = run(tmp_path, [[200, {"state": "deleted"}]])
    assert "unexpected state deleted" in out["error"] and steps(out) == [("GET", API)]


def test_bad_token_fails_without_retry(tmp_path):
    out = run(tmp_path, [[401, {"message": "Bad credentials"}]])
    assert "HTTP 401" in out["error"] and "Bad credentials" in out["error"]
    assert len(out["calls"]) == 1


def test_server_errors_and_network_errors_are_retried(tmp_path):
    out = run(tmp_path, [[502, None], [200, {"state": "active"}], "throw", [204, None]])
    assert out["error"] is None and out["left"] == 0
    assert steps(out) == [("GET", API), ("GET", API), ("POST", API + "/dispatches"), ("POST", API + "/dispatches")]


def test_gives_up_after_three_tries(tmp_path):
    out = run(tmp_path, [[503, None], [503, None], [503, None]])
    assert "HTTP 503" in out["error"] and len(out["calls"]) == 3


def test_missing_token_fails_before_any_request(tmp_path):
    out = run(tmp_path, [], env={})
    assert "GITHUB_TOKEN" in out["error"] and out["calls"] == []

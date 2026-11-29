// Hourly trigger for the live-rain job (.github/workflows/rain.yml), run as a Cloudflare Worker
// cron. GitHub's own schedule started only about 1 in 9 hourly runs (rf-t26.15) and was removed from
// rain.yml on 2026-11-29. Runs started through the API start every time, so this Worker is the only
// hourly trigger.
// Setup, checks and pausing: docs/live-rain.md "Hourly trigger".
//
// Each cron event:
//   1. reads the workflow's state;
//   2. "disabled_inactivity" (GitHub's 60-day rule for public repositories): enables it again;
//      "disabled_manually" (paused in the Actions tab): logs "paused" and stops; the pause stays;
//   3. starts the workflow on main (workflow_dispatch).
// GitHub 5xx answers and network errors are retried. Any other failure (an expired or revoked
// token gives 401) throws, so the cron event shows as failed in the Cloudflare dashboard.
//
// Secret GITHUB_TOKEN: a fine-grained token for this repository only, with Actions: Read and write.
// It is stored only in Cloudflare (Worker secret), never in the repository.

const REPO = "Sean-McConnachie/river-finder";
const WORKFLOW = "rain.yml";
const REF = "main";
const API = `https://api.github.com/repos/${REPO}/actions/workflows/${WORKFLOW}`;
const TRIES = 3;
const RETRY_WAIT_MS = 10_000;

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function github(method, url, env, body) {
  const headers = {
    Authorization: `Bearer ${env.GITHUB_TOKEN}`,
    Accept: "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
    "User-Agent": "river-finder-rain-trigger", // GitHub refuses API requests without one
  };
  if (body !== undefined) headers["Content-Type"] = "application/json";
  const wait = Number(env.RETRY_WAIT_MS ?? RETRY_WAIT_MS);
  for (let attempt = 1; ; attempt++) {
    let r;
    try {
      r = await fetch(url, { method, headers, body: body === undefined ? undefined : JSON.stringify(body) });
    } catch (err) {
      if (attempt < TRIES) { await sleep(wait); continue; }
      throw new Error(`${method} ${url}: ${err}`);
    }
    if (r.ok) return r;
    if (r.status >= 500 && attempt < TRIES) { await sleep(wait); continue; }
    const text = (await r.text()).slice(0, 300);
    throw new Error(`${method} ${url}: HTTP ${r.status} ${text}`);
  }
}

async function trigger(env) {
  if (!env.GITHUB_TOKEN) throw new Error("the GITHUB_TOKEN secret is not set");
  const wf = await (await github("GET", API, env)).json();
  let note = "";
  if (wf.state === "disabled_manually") {
    const msg = `${WORKFLOW}: paused in the Actions tab (disabled_manually); not started`;
    console.log(msg);
    return msg;
  }
  if (wf.state === "disabled_inactivity") {
    await github("PUT", `${API}/enable`, env);
    note = " (enabled again: GitHub had disabled it for inactivity)";
  } else if (wf.state !== "active") {
    throw new Error(`${WORKFLOW}: unexpected state ${wf.state}`);
  }
  await github("POST", `${API}/dispatches`, env, { ref: REF });
  const msg = `${WORKFLOW}: started on ${REF}${note}`;
  console.log(msg);
  return msg;
}

export default {
  async scheduled(controller, env) {
    return trigger(env);
  },
};

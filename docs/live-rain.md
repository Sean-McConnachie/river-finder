# Live rain: the hourly job

`.github/workflows/rain.yml` (bead rf-t26.9) publishes upstream rain for every reach the site draws,
every hour, with no server. The map layer that reads it is rf-t26.10. The same job publishes the rain map
(rf-3kq): the ECMWF rain field itself per window, as small images ("Rain map" below).

## How it works

Each run is started every hour at :07 UTC by a Cloudflare Worker ("Hourly trigger" below) or by hand from the
Actions tab. `rain.yml` has no schedule of its own (removed 2026-11-29: GitHub ran about 1 slot in 9):

1. checks out the code and, into `rain-data/`, the **`rain-inputs`** branch (~35 MB);
2. `uv sync --frozen --no-dev`: runtime dependencies only (~300 MB of wheels, ~15 s cold);
3. `river-finder rain ecmwf --data rain-data --no-cache --retries 7`: the observed window, the 24 h
   up to the latest whole hour ("now"), and the next 24 h from the hour after it, from Open-Meteo's
   hourly copy of ECMWF IFS (~36 MB, ~1 min). Each observed hour comes from the newest IFS run that
   has it: leads 1-6 of the runs before the latest, then the latest run's own leads up to now (5-11 h
   after its base time; `[ecmwf] obs_leads = [1, 18]` in `config/rainfall.toml`). Beside each buffer it
   keeps the hourly grids the buffer took (`grid_obs_ecmwf.npz`, `grid_fc_ecmwf.npz`, ~0.4 and ~0.8 MB on
   a wet day; never published), for the rain map;
4. `river-finder rain totals --data rain-data`: upstream mm per reach and window (~8 s);
5. `river-finder rain publish --data rain-data --out $RUNNER_TEMP/rain-out`: `index.json` plus one
   `<region>.bin.gz` per national region and the ten rain-map images `rainmap_<obs|fc>_<x>h.png` (~4 s);
6. `.github/scripts/rain-branch.sh push`: one orphan commit (author github-actions[bot], message =
   the run times and the forecast run's age), force-pushed to the **`rain`** branch. The branch only
   ever holds the latest files.

The job is stateless: step 3 rebuilds both 24 h buffers from scratch each time, so nothing is
carried between runs. Measured on 2026-11-20 in a fresh directory: 24/24 observed and 24/24
forecast hours, 35.7 MB in 101 requests, 57 s; totals 7.6 s; publish 4.0 s.

Failures email the owner, so the job fails only on real errors:

| `rain ecmwf` | meaning | job |
|---|---|---|
| exit 0 | data fetched | totals, publish, push |
| exit 75 | no run published yet, or the bucket did not answer after its retries (HTTP 429/5xx are retried with doubling backoff) | warning; the published files stay. Fails once they are `STALE_HOURS` (12) old |
| exit 124 | the fetch took over 12 min | same as 75 |
| anything else | a bug or a changed data format | fails |

When no newer ECMWF run is out yet, the job still publishes: same runs, honest times
(`index.json` gives every run's age). The observed window ends at "now" unless no run has published
the newest hours within 18 h of its base time (ECMWF or Open-Meteo hours late); it then ends at the
newest hour one has, and `observed.hours_behind_now` says by how much. `scaled` in `index.json` is
true only once gauge scale factors (rf-t26.5, `docs/rainfall-scaling.md`) are applied and may be
published; until then it is false and every reach's scale bits read 1 (raw). This job has no factor
file (`rain scale` runs locally), and `[scaling] publish = false` (rf-t26.14: gauge licences) keeps
published values raw anyway; `index.json` `scaling` says which. "Gauge scaling in the job" below is
the design for running it here.

## Hourly trigger (Cloudflare Worker)

GitHub's schedule is not reliable for this job (rf-t26.15): from 2026-11-21 to 2026-11-29 it started
22 of about 190 hourly slots, 4-12 h apart. Every run that started worked, and runs started through the
API start every time. So a Cloudflare Worker cron (`.github/rain-trigger/worker.js`, free plan: 5 cron
triggers per account, 100,000 requests a day; this uses 2-3 requests an hour) asks GitHub to start the
job every hour at :07 UTC. Each time it reads the workflow's state and then:

| state | what the Worker does |
|---|---|
| `active` | starts the job on `main` (workflow_dispatch) |
| `disabled_inactivity` (GitHub's 60-day rule) | enables the workflow again, then starts the job |
| `disabled_manually` (paused in the Actions tab) | nothing: logs "paused", so a pause stays a pause |
| anything else | fails |

GitHub 5xx answers and network errors are retried (3 tries, 10 s apart). Other errors (401: the
token expired or was revoked) fail the cron event, which the Worker's page in the Cloudflare
dashboard shows. The Worker is the only hourly trigger: `rain.yml` lost its GitHub schedule on
2026-11-29 (the owner's choice). If the Worker stops (token expired or revoked, cron trigger deleted,
workflow disabled by hand), no run starts and nothing emails: the published files age, and the site
hides the rain layer once they are 12 h old (`staleHours` in `core/rain.js`). A run started by hand in
the same hour does no harm: the `concurrency` group queues it, and it publishes the same files with
newer times. Tests: `tests/test_rain_trigger.py` (a fake GitHub API; needs node).

### Set it up (about 10 minutes, once)

The token goes only into Cloudflare. Never commit it or paste it anywhere else.

1. **GitHub token.** github.com: Settings -> Developer settings -> Personal access tokens ->
   Fine-grained tokens -> Generate new token.
   - Name `river-finder rain trigger`; resource owner `Sean-McConnachie`.
   - Expiration: "No expiration" (allowed for a personal account), or a date (GitHub emails before
     it expires; the Worker then fails until the secret is replaced).
   - Repository access: only `river-finder`.
   - Permissions -> Repository permissions -> **Actions: Read and write** (Metadata: read is added
     by itself). Nothing else.
   - That lets the token start, cancel, re-run, enable and disable workflows and delete run logs in
     this repository only. It cannot read or change code, settings or secrets.
2. **Cloudflare** (free account, no card): dash.cloudflare.com -> Workers & Pages -> Create ->
   Worker ("Start with Hello World") -> name `river-finder-rain-trigger` -> Deploy. Then:
   - Edit code: replace everything with `.github/rain-trigger/worker.js` -> Deploy.
   - Settings -> Variables and Secrets -> Add: type **Secret**, name `GITHUB_TOKEN`, value the
     token -> Deploy.
   - Settings -> Trigger events -> Add -> Cron Triggers -> `7 * * * *` -> Add.
   - Optional: Settings -> Domains & Routes -> turn off the workers.dev route (the Worker needs no
     public URL).

   Or from the command line, in `.github/rain-trigger/`: `npx wrangler login`,
   `npx wrangler deploy` (reads `wrangler.toml`: name, cron, logs on, no public URL), then
   `npx wrangler secret put GITHUB_TOKEN`.
3. **Check** after the next :07: Actions tab -> Live rain shows a `workflow_dispatch` run by the
   token's owner, and the Worker's logs (Cloudflare dashboard -> the Worker -> Logs) show
   `rain.yml: started on main`.

To change the token: Settings -> Variables and Secrets -> edit `GITHUB_TOKEN` (or
`npx wrangler secret put GITHUB_TOKEN`). To stop the Worker: delete its cron trigger, or the Worker.

## Gauge scaling in the job (design, not built)

`rain scale` (`docs/rainfall-scaling.md`) runs locally for now. The hourly job is stateless, and
scaling needs state that grows from day to day:

- the gauge cache `rain/gauges/` (`sites.json` and `series/`: ~0.8 MB; `gauges_hourly.npz` + `.json`:
  ~0.3 MB);
- the cell store `rain/scaling/ecmwf_cells.npz` (ECMWF at the 189 gauge cells: 92 kB for 30 days);
- the factor file `rain/scaling/factors_ecmwf.json` (72 kB) and its append-only history
  (`.history.jsonl`, ~13 kB per new version).

The proposal is a separate daily job and a small extra step in the hourly one. A daily job with a
GitHub schedule would meet the same dropped runs as the hourly one did; start it from the Worker too
(a second cron trigger) or accept a late day.

1. **A daily workflow** (for example `rain-scale.yml`, once a day at an off-peak minute). It checks
   out `rain-inputs` (the weights and `scaling_zones.npz` give the zones) and a **`rain-scaling`**
   branch (the gauge cache and `rain/scaling/`) into one data directory. Then it runs `rain gauges --data DIR` (incremental:
   ~6 min wall clock and ~4.6 MB from the three councils, which run in parallel; ~19 min on an empty
   cache) and `rain scale --data DIR`. A day's ~24 new hours from Open-Meteo cost ~18 MB and ~25 s.
   The first backfill of an empty store costs ~380 MB and ~10 min (8 days from Open-Meteo, the rest
   from ECMWF's GRIB files). Last, it force-pushes `rain-scaling` as one orphan commit, as the hourly
   job does with `rain` (~1.5 MB; the history file keeps the record of every version, so git history is
   not needed). A failed council keeps its cached gauges, and their new hours read `not_fetched`.
   The guard rails then hold the factors (gauges with less than 80 % of the hours drop out, and a
   region with fewer than 3 gauges goes back to factor 1).
2. **The hourly job** gets one step before `rain ecmwf`: download `rain/scaling/factors_ecmwf.json`
   from the `rain-scaling` branch into `rain-data/rain/scaling/` (raw.githubusercontent.com, ~0.1 MB,
   under a second; a failed download leaves no file, which means factor 1, version 0). `rain ecmwf`
   then scales the buffers, and `rain totals` sums scaled values. While `[scaling] publish = false`,
   `rain publish` sums the raw values again (+~8 s: it loads the network and accumulates a second
   time), so until rf-t26.14 is settled the step can simply be left out and the job stays as it is.
3. **To check first**, with a `workflow_dispatch` run: do the council servers answer GitHub's runners?
   TDC resets 4-6 % of the connections from the development container, and ECan's Hilltop server
   resets all of them, so ECan comes from its portal. The 60-day rule applies to the daily workflow
   too.

## Where the files are

- Inputs, branch `rain-inputs`: `manifest.json` (files, sizes, sha256, the national build: segment
  table time, weights and network build times, viewer index time; config values; code commit) and
  `rain/weights_ecmwf.npz` (+ `.json`), `rain/network.npz`, `rain/scaling_zones.npz` (+ `.json`: the
  scaling zone of every catchment, rf-t26.16, `docs/rainfall-scaling.md` "Zones"), `rain/viewer.json`
  (site region ids -> network regions with their reach counts). Laid out like a data directory, so
  `--data` points at it. Inputs without the zone file (built before rf-t26.16) still work: the job
  then keeps its buffers per region and says so; it has no factors yet, so nothing changes.
- Outputs, branch `rain`: `index.json`, `<region>.bin.gz` and `rainmap_<obs|fc>_<x>h.png`, read by the
  site from `https://raw.githubusercontent.com/Sean-McConnachie/river-finder/rain/index.json` (CORS `*`,
  cached 5 min). About 14 MB plain, 2.1 MB gzipped in all on a dry day (Canterbury, the largest, 2.5 MB
  plain, 0.47 MB gzipped); 15.3 MB plain, 3.2 MB gzipped on the wet 2026-11-30 (Canterbury 2.9 / 0.62 MB).
  The rain map adds ten PNGs of 1.4-3.0 kB, 21.5 kB in all (2026-11-30), and 6.6 kB to `index.json` (now 18 kB).
- The format (the contract for rf-t26.10) is in the docstring of `src/river_finder/rainfall/live.py`;
  `decode_region` there is the reference decoder. Per reach in viewer order: upstream mm for the past
  and next 1/3/6/12/24 h (0.1 mm), upstream area (m³ = mm × area_km2 × 1000), network flags,
  missing hours, products and scaling per window. A region file whose `n` differs from the site's
  reach count belongs to another national build and must not be drawn.
- The three 5 m reference areas (kaimai, karangahake, tutamoe) are not published: their reaches have
  no clean link to the national ones (only 82-87 % lie within 150 m of a national reach). Their
  national regions (Waikato, Bay of Plenty, Northland) carry the rain.

## Rain map (rf-3kq)

The site's "Rain map" layer (`pages/map/58-rainmap.js`, in the Rain group beside the river layer) draws the
rain field like a radar map, past or next 1, 3, 6, 12 or 24 h. It is ECMWF IFS model rain on its 0.1° grid
(cells about 8 by 11 km), not radar: the past hours are the first hours of recent IFS runs (the model's
short-range forecast standing in for observed rain), the next hours one run's forecast, all raw (no gauge
scaling). The legend says so, with the valid window, the run and its age.

- `rain ecmwf` keeps each buffer's hourly grids (`overlay.GridStore`): a field is kept only where the buffer
  took it, and slots the buffer dropped or replaced are cleared, so the grids always hold the buffer's hours
  from the same runs and leads.
- `rain publish` sums, for each window of `totals.npz`, exactly the hours that window summed (same hour,
  product, run and lead; anything else counts as missing and is listed), rounds to 0.01 mm and bins the cells
  into the classes 0.2, 0.5, 2, 5, 10, 25, 50 and 100+ mm (under 0.2 mm: transparent; the sea is not masked).
  One 8-bit palette PNG per kind and window, one pixel per cell, rows north to south (uniform in latitude),
  index 0 transparent, the river layer's light ramp as palette.
- `index.json` (format `river-finder live rain v1.1`, still `schema` 1, so the river layer reads it as before)
  gains `overlay`: grid, `bounds` and `corners` (EPSG:4326 cell edges), `breaks_mm`, `palette`, and per image
  `start`, `end`, `runs`, `leads`, `missing_hours`, `max_mm`, `wet_cells`, `bytes`, `sha256`. The format is in
  the docstring of `src/river_finder/rainfall/overlay.py`; `null` when the job has no grid store.
- The site decodes each PNG itself (inflate through `DecompressionStream`), places each canvas row by its
  latitude in Web Mercator (a plain stretch between the corners would put the middle of the country 3-4 cells
  off), paints the classes with its theme's ramp into a MapLibre canvas source under the region outlines (cells
  drawn sharp), and hides the layer with a message once `index.json` is over 12 h old, as the river layer does.

## Refresh `rain-inputs` after a national rebuild

After `nz score` / `nz viewer` change the reaches, rebuild the weights if the reach table changed,
then rebuild and push the inputs. `rain inputs` copies `network.npz` when it is current and otherwise
builds it from `segments_table.pkl`; it refuses inputs whose reach counts differ from the viewer
data in `data/viewer_nz/regions_index.json`, and a missing or stale scaling zone file (rf-t26.16).
Refresh the inputs also after a change of `[[scaling.zones]]` (after `rain zones`).

```bash
uv run river-finder rain weights --grid ecmwf          # only if segments_table.pkl changed (~2 min)
uv run river-finder rain zones                         # catchment -> scaling zone (~10 s)
rm -rf /tmp/rain-inputs
uv run river-finder rain inputs --out /tmp/rain-inputs # ~35 MB; prints the regions and their reach counts
cd /tmp/rain-inputs
git init -q -b rain-inputs
git add -A
git commit -q -m "rain inputs: national build of $(jq -r .national_build.segments_table.mtime manifest.json)"
git push --force https://github.com/Sean-McConnachie/river-finder.git HEAD:refs/heads/rain-inputs
gh workflow run rain.yml -R Sean-McConnachie/river-finder   # new rain files now, not at the next :07
```

Push the inputs and run the job when the new site build is deployed (`web pages --push`): until both
match, the site sees a different `n` and hides the rain layer. The force-push keeps one commit, so
old inputs do not pile up in the repository.

## Pause, resume, check

- Pause: Actions tab -> Live rain -> `...` -> Disable workflow, or `gh workflow disable rain.yml`.
  The hourly Worker sees `disabled_manually` and starts nothing until it is enabled again.
  Resume: `gh workflow enable rain.yml`. A run on demand: `gh workflow run rain.yml`.
- Runs: `gh run list --workflow rain.yml`; the newest files: `index.json` on the `rain` branch
  (`generated`, `summary`, `ecmwf.runs`).
- **60-day rule**: in a public repository GitHub disables scheduled workflows after 60 days without
  repository activity. `rain.yml` has no schedule since 2026-11-29, so the rule should not touch it;
  if GitHub ever does disable it for inactivity, the Worker enables it again before starting it.
  A workflow disabled by hand stays disabled: the Worker logs "paused" and starts nothing.

## Local run

The same steps against a scratch directory (writes nothing under `data/`; measured 2026-11-30: ecmwf 57 s for
35.6 MB in 101 requests, totals ~10 s, publish 2.5 s):

```bash
uv run river-finder rain inputs --out /tmp/rain-job
uv run river-finder rain ecmwf --data /tmp/rain-job --no-cache --retries 7
uv run river-finder rain totals --data /tmp/rain-job
uv run river-finder rain publish --data /tmp/rain-job --out /tmp/rain-out
```

Clones and `git fetch` also download the `rain` (~2 MB, new every hour) and `rain-inputs` (~35 MB)
branches. To skip them in a checkout (git 2.29+):
`git config --add remote.origin.fetch '^refs/heads/rain'` and the same with `'^refs/heads/rain-inputs'`.

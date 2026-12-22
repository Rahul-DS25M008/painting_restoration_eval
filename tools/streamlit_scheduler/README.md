# Streamlit availability scheduler

The Cloudflare Worker dispatches the [availability workflow](../../.github/workflows/streamlit-availability.yml)
on `main`. GitHub Actions runs the [Playwright checker](../check_streamlit_availability.py)
against the [production museum](https://fhtw-painting-restoration-main.streamlit.app/).
The Cloudflare dashboard controls recurring dispatch. The 30-minute schedule
continues until changed or disabled. Repository pushes alone do not update a
dashboard-managed Worker or its secret.

## Current monitoring

- Open the foyer, check eight principal room links and a decoded image, and test the visitor dialog.
- Open Case Explorer and verify five images and comparison controls.
- Check the Study Design alcove and both supplementary entrances. Open Physical Damage, inspect the ten previews and five comparison images, then check detail, mask, enlargement, case switching, four seeds and prompt information.
- Read the Actions summary to distinguish direct public access from a fallback pass. These checks cover selected interactions. Other pages and scientific outputs require separate verification.

For token rotation with unchanged permissions, update the Worker's `GITHUB_TOKEN`
secret, deploy the version containing it, then verify the next automatic
dispatch and its GitHub Actions result. No repository token update is needed.
See the [archive index](../../docs/archive/README.md) for the original migration and canary history.

## Temporary direct-route fallback

Every check first tries the normal public URL. If navigation or rendered readiness
fails within a two-minute budget, it tries the same deployment at
https://fhtw-painting-restoration-main.streamlit.app/~/+/.
Both routes share the existing ten-minute browser budget. Visible Streamlit
application exceptions remain failures rather than being bypassed.

The fallback must pass the same room and interaction checks.
A successful fallback makes the workflow pass, with a warning annotation and
job summary explicitly stating that the public entry remains unavailable.
JSON output records `fallback_used`, `primary_status`, `primary_error` and the
checked `url`. If the fallback also fails, the workflow fails normally.
While waiting, compact logs show frame paths, headings and decoded-image counts
to distinguish a stuck hosting page from missing application content or images.
They do not dump page HTML, embedded image data or URL query strings.

The runner uses full Chromium in its new headless mode. The fallback starts a
fresh browser context after closing the primary context, so it does not inherit
the failed page's cookies or cache. JavaScript, failed HTTP requests and WebSocket
errors are logged with URL credentials and query strings removed. Public-page
screenshots and sanitized diagnostics are retained as Actions artifacts for seven
days, including when the live check fails. No browser credentials or HAR files
are collected. The application readiness requirements remain unchanged.

Fresh-browser investigation also reproduced HTTP 500 responses for Streamlit's
own JavaScript modules and an HTML response where a stylesheet was expected.
A loaded shell cannot recover those failed imports merely by waiting. When a
same-app startup JavaScript/CSS request fails, the checker permits at most two
reloads per route, preserving successfully cached files and the overall deadline.
Unrelated analytics failures do not trigger reloads. A reload alone never counts
as success: the actual dashboard and interaction checks must still pass.

The public URL is tried first on every run. A fallback pass confirms access
through the alternate entry only. Workflow, checker, scheduler and selected
physical-study changes on `main` also trigger a one-off check. To verify the
recurring trigger, match the next Worker invocation with a `workflow_dispatch` run.

## Files

- `worker.mjs`: complete Worker code to paste into the Cloudflare editor.
- `worker.test.mjs`: offline Node tests with mocked requests; no real token needed.
- `.gitignore`: excludes local secret files and optional tool caches.

## Recommended setup: Cloudflare dashboard only

No Node installation, deployment CLI, custom domain, paid plan or GitHub
repository integration is needed for this route. Do not import the thesis repo
into Cloudflare Builds; only the Worker code is needed. UI labels may vary slightly.

### 1. Keep the existing workflow available

Keep `.github/workflows/streamlit-availability.yml` enabled on `main` with
`workflow_dispatch`. The Worker calls this exact workflow in
`Rahul-DS25M008/painting_restoration_eval`. The workflow already checks the fixed
public app URL: https://fhtw-painting-restoration-main.streamlit.app/.

Do not delete or disable the availability workflow after setup. It remains the
execution engine. The canary and native GitHub cron were removed and committed
after successful verification. The Cloudflare dashboard owns the live schedule.

### 2. Create a narrowly scoped GitHub token

In GitHub, open your personal Settings -> Developer settings -> Personal access
tokens -> Fine-grained tokens -> Generate new token.

- Token name: `Cloudflare Streamlit scheduler`.
- Resource owner: `Rahul-DS25M008`.
- Repository access: **Only select repositories**, then `painting_restoration_eval`.
- Repository permission: **Actions: Read and write**.
- Leave other permissions unchanged; Metadata read access is automatic.
- Set an explicit expiry (for example, 90 days), and record a reminder to rotate
  it before that date. Do not use a broader classic token for convenience.

Generate and copy the token directly into the Cloudflare secret in step 4.
Do not paste it into chat, source code, a screenshot, a commit, a terminal command
or a plaintext Cloudflare variable. Actions write is required to dispatch; it is
not restricted to this one workflow by GitHub, so keep repository access narrow.

### 3. Create the Worker and paste its code

1. Sign in to https://dash.cloudflare.com/ and use the Workers Free plan.
2. Go to **Workers & Pages** and create a new Worker using the basic starter
   (the Hello World/editor route if offered), not a GitHub repository import.
3. Name it `streamlit-keepalive-dispatcher` and create/deploy the starter.
4. Open **Edit code**. Replace the entire starter JavaScript module with the
   contents of `worker.mjs` in this directory. It can remain named `worker.js`
   in the dashboard; the source is standard module JavaScript.
5. Deploy the updated code.

An HTTP preview returning **404 with "Scheduled dispatcher only" is intentional**.
Opening its URL cannot dispatch a workflow. No authenticated HTTP trigger or
public dispatch endpoint is required. You can disable workers.dev and preview
URLs under Domains & Routes if the dashboard offers those options; cron still works.

### 4. Add the secret and enable logs

In the Worker -> **Settings -> Variables and Secrets -> Add**:

- Type: **Secret**.
- Name: `GITHUB_TOKEN` (exact spelling).
- Value: the fine-grained token from step 2.
- Deploy/save the change.

Return to **Deployments** and confirm that the version containing `Add secret:
GITHUB_TOKEN` is the active deployment at 100%. If it appears only in Version
History, deploy/promote that version; saving a version is not proof it is active.

Enable **Workers Logs** in the Worker's observability settings if not already
enabled. The Worker logs safe dispatch metadata, including the resulting GitHub
run link when returned. It never prints the token or arbitrary API response bodies.

Do not add the token as a GitHub Actions secret. Cloudflare, not the workflow,
uses it. The workflow retains its existing read-only repository permissions.

### 5. Prove automatic triggering before switching to the final schedule

Open Worker -> **Settings -> Triggers -> Cron Triggers** (some screens label this
Trigger Events). Add **one temporary test schedule**:

```text
7,17,27,37,47,57 * * * *
```

This fires at those UTC minutes. Allow up to 15 minutes for trigger propagation;
the Past Cron Events view can lag by up to 30 minutes for a new Worker. Leave the
configuration unchanged while testing, and check Workers Logs and GitHub Actions.
Do not leave this ten-minute schedule running after the test.

Verify the complete chain:

1. Cloudflare records an automatic cron invocation and a log with
   `status: dispatch_accepted_not_health_verified` and a `run_url`.
2. A new run appears in [GitHub Actions](https://github.com/Rahul-DS25M008/painting_restoration_eval/actions/workflows/streamlit-availability.yml).
3. Its event is **workflow_dispatch**, not schedule. That is correct: Cloudflare
   called the same API used to dispatch a workflow manually.
4. That run finishes successfully and the browser-check log reports `status: ready`.
5. Repeat for a second automatic invocation to demonstrate recurrence.

A successful Worker invocation only proves dispatch acceptance, not app readiness.
The Worker does not poll the resulting job. Use the GitHub run result for that.
A manually launched Actions run does not prove that Cloudflare cron works.

### 6. Set the operating schedule

After two successful automatic tests, **replace**, rather than supplement, the
temporary schedule with:

```text
*/30 * * * *
```

The current chosen interval is every 30 minutes: 48 checks per day. The example
above fires at minutes 00 and 30 UTC. The exact minute offset depends on the deployed trigger. The actual schedule is configured exclusively
in Cloudflare; this guide does not create or override it.

To switch to hourly checks, replace the Cloudflare trigger with
`0 * * * *` (24 checks per day). No GitHub workflow change or Worker-code redeploy
is needed for a dashboard-only cron change. Update this guide when the operating
interval changes so the documentation stays accurate. Vienna summer time is UTC+2;
winter is UTC+1. All cron times are UTC.

Confirm there is exactly **one** Cloudflare cron trigger, then verify at least one
automatic run after each interval change. No local deployment configuration is
required for this dashboard-managed setup.

## Maintenance and troubleshooting

| Observation | What to check |
| --- | --- |
| No Cloudflare invocation | Cron saved, correct Worker/account, UTC time and propagation/log delay. |
| Missing GITHUB_TOKEN | Add a Secret with the exact name and deploy it. |
| GitHub HTTP 401 | Token expired, revoked or entered incorrectly. |
| GitHub HTTP 403/404 | Repository selection, Actions write permission, workflow enabled on main, account policy or rate limit. A 404 can also hide inaccessible resources. |
| GitHub HTTP 422 | Workflow/branch/dispatch configuration does not match the fixed target. |
| Network timeout or GitHub server error | Check Actions before retrying: GitHub might already have accepted the dispatch. There is no automatic POST retry. |
| invalid_fetch_receiver | Redeploy the latest worker.mjs; it preserves globalThis as the fetch receiver. |
| invalid_redirect_option | Redeploy the latest worker.mjs: it uses manual redirect handling, not error. The workerd runtime rejects error mode before sending the request. All 3xx responses are rejected without following them or forwarding the token. |
| invalid_request_header_check_secret_format | Re-enter the Secret as the raw token only, with no quotes, Bearer prefix or line breaks. Do not share its value. |
| timeout_api_unavailable | Check the deployed runtime compatibility date and share only the safe error classification. |
| Dispatch accepted, Actions failed | Read the GitHub job log; dispatch success is not dashboard health. |
| Actions succeeded, app later sleeps | Review gaps in successful runs, token expiry and Streamlit service state; this does not guarantee always-on hosting. |
| Preview returns 404 | Expected: ordinary HTTP requests cannot trigger the scheduled check. |

Enable GitHub Actions failure notifications in your account's notification
settings. Those report failed runs, not absent invocations; periodically check
that recent runs actually exist. No separate dead-man's-switch monitor is included.
Rotate the token before expiry by updating the Cloudflare Secret and deploying it.
Revoke the old token after a successful test. Never share secret-bearing screenshots.

To stop the schedule, remove the Cloudflare cron trigger; for complete retirement,
also revoke its GitHub token. Before an important presentation, independently open
the Streamlit app and confirm it is ready.

## Optional local checks

The dashboard route above is sufficient. No npm packages are required for the
offline tests; Node 22+ can run these from this directory:

```powershell
node --check worker.mjs
node --test worker.test.mjs
```

These commands only check local code; they do not deploy or change the schedule.
Manage deployments, secrets and cron through the Cloudflare dashboard. Dashboard
code edits do not update this repository automatically; keep `worker.mjs` in sync.
Local tests mock GitHub and are not evidence of a live Cloudflare deployment.
Node's request implementation is not a substitute for workerd runtime validation:
in particular, Node accepts redirect error mode while workerd rejects it. The
Worker therefore uses manual mode and explicitly rejects redirects.

## Official references (checked 2026-09-04)

- [Cloudflare dashboard setup](https://developers.cloudflare.com/workers/get-started/dashboard/).
- [Cron setup, UTC scheduling, propagation and event history](https://developers.cloudflare.com/workers/configuration/cron-triggers/).
- [Cloudflare secrets](https://developers.cloudflare.com/workers/configuration/secrets/).
- [Cloudflare scheduled handler](https://developers.cloudflare.com/workers/runtime-apis/handlers/scheduled/).
- [Cloudflare free-tier limits](https://developers.cloudflare.com/workers/platform/limits/).
- [GitHub dispatch API and fine-grained token permissions](https://docs.github.com/en/rest/actions/workflows#create-a-workflow-dispatch-event).
- [GitHub personal access tokens](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens).
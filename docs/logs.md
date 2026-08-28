# Build log

Debugging notes from building and deploying sqlbench — a benchmarked
text-to-SQL agent running on Azure Container Apps.

---

## 2026-08-16 — uvicorn/fastapi installed but "command not found"

**Expected:** `uvicorn --version` works after pip install  
**Got:** `zsh: command not found: uvicorn`  
**Checked:** pip install output — it had printed a WARNING naming the exact  
install path, which I'd scrolled past  
**Root cause:** `pip3 install` without a venv active defaults to a per-user  
location (`~/Library/Python/3.9/bin`) that isn't on a fresh Mac's PATH  
**Fix:** appended that folder to PATH in `~/.zshrc`, then `source ~/.zshrc`  
**Next time I'd check first:** read pip's full output — it names the missing  
PATH folder in the warning, no guessing needed

## 2026-08-16 — download.py pulling 878MB when ~100MB was needed

**Expected:** a container image small enough to cold-start quickly
**Got:** `data/` was 878MB — the full Spider dataset, 169 databases
**Checked:** compared per-database sizes (`du -sh` + `sort -rh`) against the
`db_id` values actually referenced by the validation split. Four databases
accounted for 96% of the size; only one of them (`wta_1`) was ever used
**Root cause:** `snapshot_download` had no filter — pulled the entire repo
**Fix:** built `allow_patterns` from `set(ds["db_id"])`, cutting 878MB → 101MB
**Next time I'd check first:** before downloading a dataset repo wholesale,
check whether the library supports a pattern/filter argument — most do

## 2026-08-21 — az login hangs with no output

**Expected:** browser opens, sign-in completes
**Got:** terminal frozen, no error, no prompt. Ctrl+C traceback pointed at
Python internals, not the real cause
**Checked:** `curl https://login.microsoftonline.com` — TLS handshake fine, so
not a network block. `--use-device-code` printed a code, but the browser step
returned "Your sign-in was successful but does not meet the criteria to access
this resource"
**Root cause:** Conditional Access policy on the university tenant blocking the
CLI device-code flow specifically — credentials were fine, the *method* wasn't
**Fix:** used Azure Cloud Shell (already authenticated via the portal session)
**Next time I'd check first:** if az login hangs with zero output, try
`--use-device-code` immediately, then Cloud Shell — don't debug the local install

## 2026-08-21 — wrong Azure subscription active by default

**Expected:** commands running against Azure for Students
**Got:** `az account show` named a university-managed subscription instead
**Root cause:** signing into a multi-subscription tenant doesn't select the
intended subscription
**Fix:** `az account set --subscription "Azure for Students"`
**Next time I'd check first:** `az account show` immediately after any login,
before running anything that creates resources

## 2026-08-21 — Azure Container Registry blocked in West Europe

**Expected:** `az acr create` succeeds in westeurope, same region as everything else
**Got:** `RequestDisallowedByAzure` — a vague "best available regions" policy
error, across multiple regions. Also hit `MissingSubscriptionRegistration`
along the way (the `Microsoft.ContainerRegistry` provider wasn't registered)
**Checked:** `az policy assignment list` found an assignment named
"Allowed resource deployment regions"; querying its parameters returned the
actual allowed list — five regions, West Europe not among them
**Fix:** registered the provider, then created the registry in `swedencentral`
**Next time I'd check first:** before creating a new Azure resource type, run
`az policy assignment list` once — don't discover region restrictions
service by service

## 2026-08-27 — container crash-looping with zero console output

**Expected:** app starts in Container Apps and responds at its public URL
**Got:** the URL hung indefinitely. System logs showed "Probe of StartUp failed
with status code: 1" repeated 883 times, then the container was killed.
Console logs were completely empty every time
**Checked:** live log streaming (`--follow`) — kept missing the crash window,
since the container dies faster than the stream attaches, and scale-to-zero
means no replica exists to attach to. Log Analytics query — also empty
**Root cause:** two bugs, revealed one at a time —

1. Python buffers `print()` output; on an abrupt crash the buffer never

flushes, so the error was lost rather than absent. The silence *was* the clue
2. once output was visible: `anthropic` was never added to `requirements.txt`,
so the container died on `from anthropic import Anthropic` at import time,
before uvicorn ever bound to a port — which is exactly why the startup
probe never got a response
**Fix:** added `ENV PYTHONUNBUFFERED=1` to the Dockerfile (made the crash
visible), which exposed the missing dependency (the actual bug)
**Next time I'd check first:** set `PYTHONUNBUFFERED=1` in any Python Dockerfile
from the start. "Container starts then silently dies" is nearly undebuggable
without it — and an empty log is information, not an absence of information
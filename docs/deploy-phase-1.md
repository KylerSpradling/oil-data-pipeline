# Deploy phase 1: `main` to the XPS (1a + 1b)

The simple first version of the deploy. The full design (branch deploys) is in [deployment-guide.md](deployment-guide.md); the phase plan is in [decisions.md](decisions.md) (2026-12-12).

| Phase | Result |
|---|---|
| **1a** | Click **Run workflow** → `main` is cloned (if missing) or pulled on the XPS → conda env updated → ✅/❌ in GitHub |
| **1b** | Same, plus `.env` is written from GitHub Secrets on every deploy |

---

## The big picture

Two files, running on two different computers:

| File | Runs on | Job | SQL analogy |
|---|---|---|---|
| `.github/workflows/deploy.yml` | GitHub's runner (a temporary Ubuntu VM), then sends commands over SSH | Reach the XPS, get the code there, hand over | SQL Agent **job** |
| `Scripts/deploy.ps1` | The XPS | Project setup (conda update) | The **stored procedure** the job calls |

```
GitHub runner                               XPS
─────────────                               ───
Run workflow clicked
Join Tailscale (private network)
SSH to XPS  ─────────────────────────────►  PowerShell session opens
            ── clone or pull main ───────►  code (incl. deploy.ps1) now on disk
            ── [1b] write .env ──────────►  .env written
            ── run deploy.ps1 ───────────►  conda env update
            ◄── exit code 0 / non-zero ──
✅ / ❌
```

The workflow never carries `deploy.ps1` over. It tells the XPS to pull first, then runs the copy that's now on disk.

**Terms**
- **Workflow:** a YAML file in `.github/workflows/` that GitHub runs.
- **Runner:** the computer that runs the workflow. Here it's GitHub-hosted: created fresh, deleted after, knows nothing you don't give it.
- **Action:** a prebuilt step you `uses:`, like a library function (e.g. `tailscale/github-action`).
- **Secret:** an encrypted value stored in the repo settings, read as `${{ secrets.NAME }}`, hidden as `***` in logs.
- **Exit code:** the number a program returns when it ends. `0` = success, anything else = failure.

---

## Prerequisites (one-time setup)

Follow these from [deployment-guide.md](deployment-guide.md) and tick their checkpoints:

- [x] **Step 1:** SSH server on the XPS, with PowerShell as the default shell
- [x] **Step 2:** deploy key pair (public key on the XPS, private key for GitHub)
- [x] **Step 3:** Tailscale `tag:ci` policy + OAuth client
- [x] **Step 4:** secrets. For **1a** only these five:

| Secret | Value |
|---|---|
| `XPS_HOST` | XPS Tailscale IP or MagicDNS name |
| `XPS_USERNAME` | Windows username |
| `XPS_SSH_KEY` | Private key, including the `BEGIN`/`END` lines |
| `TS_OAUTH_CLIENT_ID` | From Step 3 |
| `TS_OAUTH_SECRET` | From Step 3 |

Do the PowerShell warm-up (roadmap phase 0) before writing `deploy.ps1`.

### Setup notes (done 2026-12-30)

**Step 1: SSH server**
- `sshd` was already Running / Automatic, and `DefaultShell` was already set to PowerShell.
- Verified from the desktop: `ssh kyler@<xps-tailscale-ip>` lands at a `PS` prompt, `hostname` = `XPS-SERVER`, PowerShell 5.1.

**Step 2: deploy key**
- The `xps_deploy` pair was made on 2026-11-28 and its public key was already on the XPS.
- Verified: `ssh -i "$HOME\.ssh\xps_deploy" kyler@<xps-tailscale-ip>` logs in with **no password prompt**, which proves the right file and permissions.
- Because `kyler` is an administrator, the XPS only reads `C:\ProgramData\ssh\administrators_authorized_keys`, never `C:\Users\kyler\.ssh\authorized_keys`. Admin SSH logins get full rights with no UAC prompt, so admin keys live in a file only elevated admins can edit.
- Keep the desktop copy of the private key until deploys work, then delete it or move it to a password manager.
- To check: the deploy key should **not** log in as `logreader` (an old history line tried it).

**Step 3: Tailscale**
- Backed up the default policy before editing (outside the repo).
- Save 1 (no access change): `tagOwners` → `tag:ci` owned by `autogroup:admin`; `hosts` → `xps` = the XPS's Tailscale IP.
- Save 2: main grant `src` changed from `*` to `autogroup:member` (`*` includes tagged devices); added `tag:ci` → `xps` on `tcp:22`; added `tests` (runner accepts `xps:22`, denied `xps:1433`; my user accepts `xps:22` and `xps:1433`). Saved with tests passing.
- Verified after Save 2: desktop SSH and SQL Server both still work.
- No devices were tagged beforehand (desktop, iPhone, MacBook, XPS are all personal), so `autogroup:member` covers them all.
- OAuth client: in the current UI it's **Settings → Trust credentials → New credential**. Scopes: **Keys → Auth Keys: Write** with tag **`tag:ci`** only. Everything else unticked (**not** "OAuth applications: Write", which would let it create more credentials).
- An OAuth client, not an **auth key**: auth keys expire after 90 days at most, and the deploy would break when they did. The OAuth client mints a fresh short-lived key on each run.

**Step 4: secrets**
- All five are set: `XPS_HOST`, `XPS_USERNAME`, `XPS_SSH_KEY` (2026-11-28), `TS_OAUTH_CLIENT_ID`, `TS_OAUTH_SECRET` (2026-12-30).
- `XPS_SSH_KEY` is confirmed to be the right key: the first `deploy.yml` run logged in without `Permission denied (publickey)`.

**Two credentials, two jobs:** the Tailscale OAuth client gets the runner **onto the network** as `tag:ci` (reach the door); the SSH deploy key **logs it in** to the XPS (open the door). A leaked Tailscale secret alone only reaches port 22, which still needs the key.

---

## Phase 1a

### 1a.1 Write `Scripts/deploy.ps1` ✅ (2026-12-12)

**Requirements**
- [x] Works out the project folder from its own location (`$PSScriptRoot`), with no hardcoded path
- [x] Runs `conda env update` for env `oil-data-pipeline` against the project's `environment.yml`
- [x] Calls conda by **full path** (`$HOME\miniconda3\Scripts\conda.exe`, XPS only). Over SSH, your profile may not load, so plain `conda` can be "not recognized"
- [x] Checks the conda path exists first (`Test-Path`), and `exit 1` with a message if not
- [x] Checks the update succeeded (`$?`), and `exit 1` with a message if not
- [x] Does **not** clone or pull (that's the workflow's job, see below)
- [x] No `--prune` (it never removes packages; safer default)

**PowerShell used:** `$Variables`, `Write-Host`, `$PSScriptRoot`, `$HOME`, `Split-Path -Parent`, `Test-Path`, `&` to run a program held in a variable, `if (-not ...) { }`, `$?`, `exit 1`.

**Lessons worth remembering**
- **Two kinds of failure:** a program that ran and failed sets `$LASTEXITCODE` to non-zero; a program that never ran (not found, wrong path) only prints a PowerShell error and leaves `$LASTEXITCODE` unchanged. `$?` catches both, but must be checked on the very next line.
- **Loud isn't the same as stopped:** after a red error the script carries on. Only `exit 1` makes the run end as a failure, and the exit code is all GitHub sees.
- **Relative paths** resolve from the terminal's current folder, not the script's folder. Hence building paths from `$PSScriptRoot`.
- **Testing on the desktop** covers only the failure path (it has anaconda, not miniconda). The success path is tested on the XPS. Use `-NoProfile` on test runs so your PowerShell profile doesn't hide problems.

**Checkpoint**
- [x] Desktop: prints the conda path, then the "not found" message; `$LASTEXITCODE` = 1
- [x] Desktop: same project folder printed when run from `C:\` (full path to the script)
- [x] XPS: after `git pull`, `powershell -NoProfile -ExecutionPolicy Bypass -File .\Scripts\deploy.ps1` updates conda and prints "deployment completed!"; `$LASTEXITCODE` = 0
- [ ] XPS: `powershell -NoProfile -Command "conda --version"`. Does plain `conda` work without the profile? (Confirms whether the full path was strictly needed)

### 1a.2 Where does clone-if-missing live?

Answer this before writing the workflow: **in `deploy.yml` or in `deploy.ps1`?** Picture a brand-new repo the XPS has never seen.

<details>
<summary>Check your answer</summary>

In the **workflow**. On a fresh machine, `deploy.ps1` doesn't exist on the XPS until the repo is cloned, so it can't be the thing that does the cloning. The workflow's SSH commands do clone-or-pull, and only then call `deploy.ps1`.
</details>

### Before 1a.3: hello-world workflow

Learn YAML and the Actions tab on their own, before adding Tailscale and SSH.

**Requirements**
- [x] A small file in `.github/workflows/` (`hello.yml`), triggered by `workflow_dispatch`, one job on `ubuntu-latest`
- [ ] One `run:` step that prints the branch and repo name using `${{ github.* }}` expressions (currently prints "Hello World" only; stretch goal)

**Checkpoint**
- [x] Pushed to `main`; GitHub → **Actions** shows a **Run workflow** button
- [x] Clicking it shows ✅ (2026-12-30, after a GitHub billing lock cleared; see [notes.md](notes.md)). The log prints "Hello World"; printing the branch is the unfinished stretch goal above

Delete it (or turn it into `deploy.yml`) once it has done its job.

### 1a.3 Write `.github/workflows/deploy.yml` (in progress)

**Build pieces**
| Piece | Adds | Status |
|---|---|---|
| 1 | `name`, manual trigger, `permissions`, job + `runs-on` | ✅ |
| 2 | Step: join Tailscale (`tailscale/github-action@v4`) | ✅ |
| 3 | Step: SSH to the XPS (`appleboy/ssh-action@v1`), script only prints the hostname | ✅ Run green; log shows `Connected to: XPS-SERVER` (2026-12-30) |
| 4 | Clone if missing, else `git pull --ff-only` | ⬜ Next |
| 5 | Run `deploy.ps1`, pass its exit code back | ⬜ |

**Requirements**
- [x] `name:` shown in the Actions tab
- [x] Trigger: **manual only** (`workflow_dispatch`). No `push`, no `pull_request`. On a public repo, a stranger's PR must never run a workflow that has your secrets
- [x] `permissions: contents: read`
- [x] One job, `runs-on: ubuntu-latest`
- [x] Step 1: join Tailscale with `tailscale/github-action`, using the two `TS_` secrets and `tag:ci`. Checked 2026-12-30: latest release v4.4.0; inputs `oauth-client-id`, `oauth-secret`, `tags` (`authkey` is deprecated in favour of OAuth)
- [ ] Step 2: SSH to the XPS with `appleboy/ssh-action` (latest v1.2.5), using the three `XPS_` secrets (connection verified). Its `script:` is PowerShell that runs **on the XPS** and:
  - [ ] sets the project path: `$HOME\Documents\XPS-Server\<repo>` (use `${{ github.event.repository.name }}` so the file works in other repos)
  - [ ] **if the folder exists:** `git pull --ff-only` from `main`
  - [ ] **if not:** create the parent folder, then `git clone` `main` into it
  - [ ] checks `$LASTEXITCODE` after git, stops on failure
  - [ ] runs `Scripts\deploy.ps1` and passes its exit code back (`exit $LASTEXITCODE`)

**Two kinds of variables in one file:**
- `${{ ... }}` is filled in **by GitHub, before** the script is sent to the XPS.
- `$Name` is a **PowerShell** variable, filled in **on the XPS**.

**The repo is public**, so a plain `https://github.com/<owner>/<repo>.git` URL clones without a token. (The full guide adds a token for private repos.)

**Think about:** the **Run workflow** button always offers a branch dropdown. If someone picks `feature/x`, what should happen: deploy `main` anyway, or refuse? Make sure your script does what you decide.

**Gotcha:** the **Run workflow** button only appears once the file is on the default branch (`main`).

**YAML lessons**
- Indentation shows structure (2 spaces, never tabs); `-` starts a list item (each step).
- `run:` runs a shell command on the runner; `uses:` runs a prebuilt action, pinned with `@v<major>`; `with:` passes its inputs (like stored procedure parameters).
- `script: |` makes the indented lines below plain text. It's required even for one line when the text contains `: `, and it keeps PowerShell's `:`, `{}`, `#` and `$` away from YAML.
- Everything outside `script:` runs on the runner; everything inside runs on the XPS.

**What the first green run proved (2026-12-30)**
- The OAuth credential + `tag:ci` let the runner join, and it left afterwards ("Post Join Tailscale").
- The Tailscale grant lets `tag:ci` reach the XPS on port 22, and `XPS_HOST` is correct.
- `XPS_SSH_KEY` is the right key (no `Permission denied (publickey)`).
- `appleboy/ssh-action` runs scripts fine on a Windows host with PowerShell as the default shell.

**Checkpoint**
- [x] GitHub → **Actions** shows the workflow with a **Run workflow** button
- [x] A run with the hostname-only script goes ✅ and prints `Connected to: XPS-SERVER`

### 1a.4 Test both paths

1. **Pull path:** before clicking, check what's about to ship (`git log origin/main -5`). Run the workflow. Expect ✅, and the log shows the pull and the conda update.
2. **Run it again:** still ✅ (nothing to pull is fine). That proves reruns are safe.
3. **Clone path:** on the XPS, rename the project folder (e.g. to `oil-data-pipeline-old`) and run the workflow. Expect a fresh clone and ✅.
   - The fresh clone has **no `.env`** (it's gitignored, so it never comes from GitHub). Copy it across from the `-old` folder by hand, then check that the scheduled task still runs. *This manual copy is exactly what 1b removes.*
   - Once a scheduled run succeeds, delete the `-old` folder.
4. **Failure path:** break something on purpose (e.g. a typo in the conda path on a test commit). Expect ❌ in GitHub, not a false ✅. Then fix it.

**Phase 1a done when**
- [ ] Pull, rerun, clone and failure paths all behave as expected
- [ ] The scheduled task still runs from `$HOME\Documents\XPS-Server\oil-data-pipeline`
- [ ] Roadmap item ticked, decision row status updated

---

## Phase 1b: write `.env` from Secrets

**Why:** after a fresh clone the pipeline can't run until someone copies `.env` by hand. Writing it from Secrets makes GitHub the single source of truth, so any deploy produces a ready-to-run folder.

### 1b.1 Add four secrets

| Secret | Value |
|---|---|
| `DB_SERVER` | SQL Server as seen **from the XPS** (e.g. `localhost\SQLEXPRESS`) |
| `DB_NAME` | `OilAnalytics` |
| `DB_USER` | SQL login |
| `DB_PASSWORD` | SQL password |

Also include any other keys your current `.env` has (compare against `.env.example`), e.g. `SERVER_LOG`.

### 1b.2 Add the `.env` step to the workflow script

**Requirements**
- [ ] Runs **after** clone/pull (the folder must exist) and **before** `deploy.ps1`
- [ ] Writes one `KEY=value` line per setting to `<project>\.env`, replacing the old file
- [ ] Writes with **`-Encoding ASCII`**. PowerShell 5.1's `UTF8` adds a hidden BOM (byte-order mark) at the start of the file, and `dotenv_values` then reads the first key as `﻿DB_SERVER` instead of `DB_SERVER`
- [ ] Never prints the values (no `Write-Host` of the file or the password)

**Gotcha:** inside **double** quotes, PowerShell treats `$` as a variable, so a password containing `$` gets mangled. Use **single** quotes around lines holding secrets. (A password containing `'` breaks single quotes, so avoid that character.)

**Think about:** what does `git pull` do to `.env`? Why does that make it safe to write `.env` before *or* after the pull on later deploys, but not before the clone on the first one?

### 1b.3 Test

1. Back up your current `.env` on the XPS (outside the project folder), then delete the one in the project folder.
2. Run the workflow. Expect ✅ and a new `.env`.
3. Compare the keys without showing the password:
   ```powershell
   Get-Content .env | Select-String -NotMatch PASSWORD
   ```
4. Run the pipeline (or the scheduled task) once. It should connect to SQL Server and load.
5. Delete the backup once a scheduled run succeeds.

**Phase 1b done when**
- [ ] A deploy with no `.env` on the XPS produces a working one
- [ ] The scheduled task runs with the generated `.env`
- [ ] Roadmap item ticked, decision row status updated

---

## When something fails

See the **Troubleshooting** table at the end of [deployment-guide.md](deployment-guide.md). Most first-run failures are Tailscale (timeout), SSH keys (`Permission denied (publickey)`), or the SSH shell still being `cmd.exe` (odd parse errors).

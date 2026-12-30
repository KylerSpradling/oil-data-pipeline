# Deployment guide

One-click deployment from GitHub to the XPS server. It works for the **first deploy** (nothing on the server yet) and every deploy after, for **any branch**.

Design decisions behind this guide are in [decisions.md](decisions.md) (2026-11-28 rows).

**Status:** in progress. Steps marked ⚠️ **Verify** haven't been tested on the XPS yet.

## Build phases (2026-12-12)

This guide describes the **full** design (phase 2). It's being built in layers, so a failure points to one cause:

| Phase | What it adds | Which parts of this guide apply |
|---|---|---|
| **0** | `practice.ps1` warm-up: PowerShell basics, run by hand | None yet |
| **1a** | Deploy `main` only, to the existing folder `$HOME\Documents\XPS-Server\<repo>` (no branch subfolder). Clone if missing, otherwise `git pull --ff-only`, then run `deploy.ps1` (conda update). `.env` stays hand-managed on the XPS | Steps 1–3; Step 4 **without** the four `DB_*` secrets; Steps 5–6 minus the branch-folder and `.env` parts. **Skip Step 7** (the folder doesn't move) |
| **1b** | Write `.env` from GitHub Secrets | Add the `DB_*` secrets and the `.env` block from Step 6 |
| **2** (later) | Branch deploys to `<repo>\<branch>` folders and per-branch logs | Everything, including Step 7 and "Feature-branch deploys" |

Until phase 2, feature branches run by hand on the dev machine and merge to `main` when done. Decision in [decisions.md](decisions.md) (2026-12-12).

**Building phase 1a/1b? Use [deploy-phase-1.md](deploy-phase-1.md)**, a simpler step-by-step guide for those phases.

---

## How it works

```mermaid
flowchart TB
    A["You: GitHub → Actions → Deploy to XPS<br/>→ pick a branch → Run workflow"] --> B["GitHub-hosted runner (Ubuntu)"]
    B --> C["Step 1: join the tailnet<br/>(tailscale/github-action)"]
    C --> D["Step 2: SSH to the XPS as kyler"]
    D --> E{"Branch folder exists?"}
    E -- no --> F["git clone --branch"]
    E -- yes --> G["git pull --ff-only"]
    F --> H["Write .env from GitHub Secrets"]
    G --> H
    H --> I["Run Scripts\deploy.ps1<br/>(conda env update)"]
    I --> J["✅ / ❌ shown in GitHub"]
```

**Responsibilities:**

| Piece | Job | Same in every repo? |
|---|---|---|
| `.github/workflows/deploy.yml` | Reach the XPS, get the code (clone or pull), write `.env` | Yes, copy unchanged |
| `Scripts/deploy.ps1` | Project setup once the code is there (conda) | No, per project |
| GitHub Secrets | Connection details and DB credentials | Set per repo |

**Folder layout on the XPS:**

```
$HOME\Documents\XPS-Server\
└── oil-data-pipeline\
    ├── main\                    ← deploy from main (this is what Task Scheduler runs)
    └── feature\
        └── eia-prices\          ← deploy from feature/eia-prices

C:\ETL\logs\                     ← SMB share (logreader: read-only)
└── oil-data-pipeline\
    ├── main\
    └── feature\eia-prices\
```

**Key concepts:**
- **The runner is a temporary computer GitHub lends you.** It's created fresh for each run and deleted afterwards, so it knows nothing unless the secrets tell it.
- **Pushing never deploys.** Only clicking **Run workflow** does. Before deploying `main`, check what's about to ship: `git log origin/main -5`.
- **`${{ ... }}` vs `$Name`:** `${{ }}` is filled in by GitHub *before* anything is sent to the XPS. `$Name` is a PowerShell variable, filled in *on the XPS*.

---

## Step 1: XPS — SSH server with PowerShell as the shell

**Why:** the runner runs commands on the XPS over SSH, and the workflow's commands are PowerShell. Windows OpenSSH starts `cmd.exe` by default.

1. Check the SSH server is installed and running (elevated PowerShell):
   ```powershell
   Get-Service sshd        # Status: Running, StartType: Automatic
   ```
   If it's missing: `Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0`, then `Start-Service sshd` and `Set-Service sshd -StartupType Automatic`.

2. Make PowerShell the default SSH shell:
   ```powershell
   New-ItemProperty -Path "HKLM:\SOFTWARE\OpenSSH" -Name DefaultShell `
     -Value "C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe" `
     -PropertyType String -Force
   ```

3. Note the PowerShell version (the scripts below stick to syntax that works on 5.1):
   ```powershell
   $PSVersionTable.PSVersion
   ```

**Checkpoint**
- [ ] `sshd` is running and set to Automatic
- [ ] An SSH session to the XPS lands at a `PS C:\...>` prompt, not `C:\...>`

---

## Step 2: Deploy key pair

**Why:** the runner can't type a password. It proves who it is with a private key, and the XPS checks it against the matching public key.

**Rules we settled:**
- One key pair **per identity**: this pair is for GitHub Actions only. If you also want to SSH in from a laptop, make a separate pair *on that laptop*.
- The **private** key lives only in GitHub Secrets. The XPS holds **public** keys only.
- If a public key leaks, nothing happens. If the private key leaks, rotate it: make a new pair, replace the line on the XPS, update the secret.

1. On any computer, generate the pair:
   ```bash
   ssh-keygen -t ed25519 -f ~/.ssh/xps_deploy -N "" -C "github-actions-deploy"
   ```
   This creates `xps_deploy` (private) and `xps_deploy.pub` (public).

2. Add the **public** key to the XPS. `kyler` is an **administrator**, so Windows OpenSSH reads a different file from the usual per-user one:
   ```
   C:\ProgramData\ssh\administrators_authorized_keys
   ```
   Add the contents of `xps_deploy.pub` as one line. That file **must** be restricted to Administrators and SYSTEM, or sshd ignores it silently (elevated PowerShell):
   ```powershell
   icacls "C:\ProgramData\ssh\administrators_authorized_keys" /inheritance:r /grant "Administrators:F" /grant "SYSTEM:F"
   ```

3. Load the **private** key into GitHub (Step 4), then decide what happens to the local file: delete it (you can always regenerate), or keep it deliberately in a password manager. Don't leave a forgotten copy lying around.

**Checkpoint**
- [ ] `administrators_authorized_keys` contains the public key, with Administrators + SYSTEM only
- [ ] From the computer holding the key, over Tailscale: `ssh -i ~/.ssh/xps_deploy <windows-username>@<xps-tailscale-name>` connects with no password prompt

---

## Step 3: Tailscale — let the runner reach the XPS

**Why:** the XPS's Tailscale address only works inside your private tailnet. GitHub's runner is a machine on the internet, so without this step SSH just times out. Making the repo public does **not** change this.

**What the policy is:** one file in your Tailscale account (not in this repo) that acts as the tailnet's firewall. It says which devices can reach which, and on which ports. The runner isn't a person, so it gets a **tag** (`tag:ci`) as its identity, and the rules refer to the tag.

1. **Open the policy editor:** [Tailscale admin console](https://login.tailscale.com/admin) → **Access controls**. Get the XPS's Tailscale IP from the **Machines** page.

2. **Edit the policy** (this uses the `grants` syntax; replace `100.x.y.z` with the XPS's IP):
   ```jsonc
   {
     // The tag the GitHub runner uses. Only admins can assign it.
     "tagOwners": {
       "tag:ci": ["autogroup:admin"],
     },

     // Nickname for the XPS so rules are readable.
     "hosts": {
       "xps": "100.x.y.z",
     },

     "grants": [
       // Your own devices: full access. Was "src": ["*"], but "*" includes
       // tagged devices, which would let the runner reach everything.
       {"src": ["autogroup:member"], "dst": ["*"], "ip": ["*"]},

       // GitHub runners: SSH to the XPS only.
       {"src": ["tag:ci"], "dst": ["xps"], "ip": ["tcp:22"]},
     ],

     // Keep your existing "ssh" section unchanged (Tailscale SSH, not Windows OpenSSH).

     // Checked on every save. Save is refused if a test fails.
     "tests": [
       {"src": "tag:ci", "accept": ["xps:22"], "deny": ["xps:1433"]},
     ],
   }
   ```

   | Part | Meaning |
   |---|---|
   | `tagOwners` | Creates `tag:ci`. It must exist before the OAuth client can use it |
   | `hosts` | Lets rules say `xps` instead of an IP |
   | Grant 1, `autogroup:member` | Devices belonging to people (Mac, desktop, XPS). Tagged devices **don't** count, so the runner is excluded |
   | Grant 2 | The runner can reach only TCP 22 on the XPS |
   | `tests` | Proves the runner can reach SSH but not SQL Server (1433) |

   **The trap:** the default policy's grant uses `"src": ["*"]`, and `*` includes tagged devices. Adding grant 2 without changing grant 1 leaves the runner able to reach everything.

3. **Save,** then check that your Mac still reaches SQL Server on the XPS. If it doesn't, grant 1 is wrong; the editor keeps a history you can revert to.

4. **Create an OAuth client:** **Settings** → **OAuth clients** → **Generate**, with write access to **Auth Keys** and the tag `tag:ci`. (As of 2026-12-30 the page is **Settings → Trust credentials → New credential**; tick only **Keys → Auth Keys: Write** with `tag:ci`, and leave "OAuth applications" unticked. Don't use **Keys → Generate auth key**: that's a different thing, and it expires.) (The [tailscale/github-action README](https://github.com/tailscale/github-action) lists the current required scopes.) Save the client ID and secret for Step 4.

The runner joins as a temporary device and is removed automatically after the run.

**Checkpoint**
- [ ] Policy saved, and its test passed
- [ ] The Mac can still reach SQL Server on the XPS
- [ ] An OAuth client ID + secret (with `tag:ci`) are ready

---

## Step 4: GitHub Secrets

Repo → **Settings** → **Secrets and variables** → **Actions** → **New repository secret**.

| Secret | Value |
|---|---|
| `XPS_HOST` | The XPS's Tailscale IP or MagicDNS name |
| `XPS_USERNAME` | Windows username (`kyler`) |
| `XPS_SSH_KEY` | Full contents of the **private** key, including the `-----BEGIN` / `-----END` lines |
| `TS_OAUTH_CLIENT_ID` | From Step 3 |
| `TS_OAUTH_SECRET` | From Step 3 |
| `DB_SERVER` | SQL Server host as seen *from the XPS* (e.g. `localhost\SQLEXPRESS`) |
| `DB_NAME` | `OilAnalytics` |
| `DB_USER` | SQL login |
| `DB_PASSWORD` | SQL password |

**Why secrets:** they're encrypted, never shown again after saving, and hidden (`***`) in workflow logs. Accepted risk: anyone who controls your GitHub account can read them. Use 2FA.

**Faster with the GitHub CLI**, which is handy for future repos. Read values from a file or prompt rather than typing them into the command, so they don't end up in your shell history:
```bash
gh secret set XPS_SSH_KEY --repo <owner>/<repo> < ~/.ssh/xps_deploy
gh secret set DB_PASSWORD --repo <owner>/<repo>          # prompts for the value
```

**Checkpoint**
- [ ] All nine secrets are listed under the repo's Actions secrets

---

## Step 5: `Scripts/deploy.ps1` — project setup

Runs **on the XPS, after** the workflow has pulled the code. It doesn't clone or pull; the workflow does that.

> **Done (2026-12-12).** The committed [Scripts/deploy.ps1](../Scripts/deploy.ps1) is the source of truth; it also checks the conda path with `Test-Path` before using it. The example below is kept for reference. Details in [deploy-phase-1.md](deploy-phase-1.md) (1a.1).

```powershell
# deploy.ps1 - project setup. Run by the deploy workflow AFTER clone/pull.

# 1. Project folder = one level above this script (works for any branch folder)
$ProjectPath = Split-Path -Parent $PSScriptRoot
Write-Host "Project folder: $ProjectPath"

# 2. Call conda by full path. Over SSH, the PowerShell profile that puts
#    conda on PATH may not load, so plain `conda` can be "not recognized".
$Conda = "$HOME\miniconda3\Scripts\conda.exe"

# 3. Make the conda environment match environment.yml
Write-Host "Updating conda environment..."
& $Conda env update -n oil-data-pipeline -f "$ProjectPath\environment.yml"
if ($LASTEXITCODE -ne 0) {
    Write-Host "Conda update failed."
    exit 1
}

Write-Host "Deployment complete!"
```

**Notes:**
- **`$PSScriptRoot`** is the folder the running script is in, like `%~dp0` in a `.bat`. `Split-Path -Parent` goes up one level, like `dirname`.
- **`&`** runs a program whose path is in a variable or quotes.
- **`$LASTEXITCODE`** holds the exit code of the last external program (`0` = success). PowerShell does **not** stop on a failed external command by itself, so without this check a failed update still reports success.
- **No `--prune`:** all branches share one conda environment. Pruning would let an older branch remove packages `main` needs. (Open decision; see decisions.md.)
- **Verify** the conda path: `Test-Path "$HOME\miniconda3\Scripts\conda.exe"` (it matches `run_crossings.bat`).

**Checkpoint**
- [ ] Run by hand on the XPS from the project folder: `powershell -ExecutionPolicy Bypass -File .\Scripts\deploy.ps1`. It prints the project folder, updates conda, and prints "Deployment complete!"
- [ ] Break it on purpose (point it at `environment-typo.yml`). It prints "Conda update failed." Then change it back.

---

## Step 6: `.github/workflows/deploy.yml`

```yaml
name: Deploy to XPS

on:
  workflow_dispatch:            # manual button only; pushing never deploys

permissions:
  contents: read                # the per-run GITHUB_TOKEN can only read this repo

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - name: Join Tailscale
        uses: tailscale/github-action@v3      # check the README for the latest major version
        with:
          oauth-client-id: ${{ secrets.TS_OAUTH_CLIENT_ID }}
          oauth-secret: ${{ secrets.TS_OAUTH_SECRET }}
          tags: tag:ci

      - name: Clone or pull, write .env, run deploy.ps1
        uses: appleboy/ssh-action@v1
        with:
          host: ${{ secrets.XPS_HOST }}
          username: ${{ secrets.XPS_USERNAME }}
          key: ${{ secrets.XPS_SSH_KEY }}
          script: |
            $Repo   = "${{ github.event.repository.name }}"
            $Branch = "${{ github.ref_name }}"
            $Path   = "$HOME\Documents\XPS-Server\$Repo\" + $Branch.Replace('/', '\')
            $Url    = "https://x-access-token:${{ secrets.GITHUB_TOKEN }}@github.com/${{ github.repository }}.git"
            Write-Host "Deploying $Branch to $Path"

            if (Test-Path $Path) {
              git -C $Path pull --ff-only $Url $Branch
              if ($LASTEXITCODE -ne 0) { Write-Host "git pull failed"; exit 1 }
            } else {
              New-Item -ItemType Directory -Path (Split-Path -Parent $Path) -Force | Out-Null
              git clone --branch $Branch $Url $Path
              if ($LASTEXITCODE -ne 0) { Write-Host "git clone failed"; exit 1 }
              git -C $Path remote set-url origin "https://github.com/${{ github.repository }}.git"
            }

            $LogDir = "C:\ETL\logs\$Repo\" + $Branch.Replace('/', '\')
            @(
              'DB_SERVER=${{ secrets.DB_SERVER }}'
              'DB_NAME=${{ secrets.DB_NAME }}'
              'DB_USER=${{ secrets.DB_USER }}'
              'DB_PASSWORD=${{ secrets.DB_PASSWORD }}'
              "SERVER_LOG=$LogDir"
            ) | Set-Content -Path "$Path\.env" -Encoding ASCII

            powershell -ExecutionPolicy Bypass -File "$Path\Scripts\deploy.ps1"
            exit $LASTEXITCODE
```

**Line by line (the `script:` part):**

| Line(s) | What it does |
|---|---|
| `$Repo`, `$Branch` | GitHub fills in the repo name and the branch you picked in the dropdown, so the file works unchanged in any repo |
| `$Path` | `...\XPS-Server\<repo>\<branch>`. `feature/x` becomes `feature\x` (a nested folder) |
| `$Url` | The repo address with the temporary per-run token, so cloning works while the repo is private. The token expires when the job ends |
| `if (Test-Path $Path)` | Folder exists → `pull --ff-only`. This only moves forward; if the XPS copy was changed locally it fails instead of merging |
| `else` | Folder missing → create the parent, clone that branch, then remove the token from the saved remote URL so it isn't stored on disk. **This is the out-of-the-box first deploy** |
| `$LASTEXITCODE` checks | Stop with ❌ if git failed |
| `@( ... ) \| Set-Content` | Rewrites `.env` from secrets on every deploy, so GitHub is the single source of truth. Each branch logs to its own folder |
| `-Encoding ASCII` | PowerShell 5.1's `UTF8` writes a hidden BOM, which makes `dotenv_values` read the first key as `\ufeffDB_SERVER` |
| Single quotes around secret lines | Inside double quotes, PowerShell would treat a `$` in your password as a variable. Single quotes keep it literal. (A password containing `'` would break this, so avoid that character) |
| Last two lines | Hand over to the repo's `deploy.ps1` and pass its success or failure back to GitHub |

**Security notes:**
- `workflow_dispatch` only: no `pull_request` trigger. Once the repo is public, a stranger's pull request must never be able to run this workflow with your secrets.
- Only branches that contain `deploy.yml` appear in the dropdown. Create branches from `main` after this file is merged.

**Verified (2026-12-30):** `appleboy/ssh-action@v1` runs the `script:` on the Windows XPS in PowerShell; a one-line script printed `Connected to: XPS-SERVER`. Multi-line scripts are still to be confirmed in phase 1a Piece 4. If they fail with odd parsing errors, the fallback is a plain `run:` step that pipes the script to `powershell -Command -` over `ssh`.

**Checkpoint**
- [ ] `deploy.yml` is committed and pushed to `main`
- [ ] GitHub → **Actions** shows "Deploy to XPS" with a **Run workflow** button and a branch dropdown

---

## Step 7: First deploy and switching over

The existing clone sits at `...\XPS-Server\oil-data-pipeline` (no branch folder). The new layout puts `main` *inside* that folder, so move the old clone out of the way first.

1. **On the XPS**, check the old clone for anything not on GitHub:
   ```powershell
   cd "$HOME\Documents\XPS-Server\oil-data-pipeline"
   git status
   ```
   Expect only gitignored files (`.env`, `logs\`). Any modified tracked files mean something was edited on the XPS. Find out why before continuing.
2. Rename it: `Rename-Item "$HOME\Documents\XPS-Server\oil-data-pipeline" "oil-data-pipeline-old"`.
3. **On GitHub:** Actions → Deploy to XPS → Run workflow → branch `main`. Watch the logs.
4. **On the XPS**, check the result:
   ```powershell
   Test-Path "$HOME\Documents\XPS-Server\oil-data-pipeline\main\src\load_crossings.py"
   Get-Content "$HOME\Documents\XPS-Server\oil-data-pipeline\main\.env" | Select-String -NotMatch PASSWORD
   ```
5. **Run it again.** The second run should take the `pull` path and still go green.
6. **Point Task Scheduler at the new folder:**
   - Program: `...\XPS-Server\oil-data-pipeline\main\run_crossings.bat`
   - Start in: `...\XPS-Server\oil-data-pipeline\main`
   - Run it once by hand from Task Scheduler.
7. Logs now land in `C:\ETL\logs\oil-data-pipeline\main`. Check the new log file and that `logreader` can see it over the share.
8. Once a scheduled run succeeds, delete `oil-data-pipeline-old`.

**Checkpoint**
- [ ] First run (clone) , second run (pull) 
- [ ] Scheduled task runs from `...\main` and writes to `C:\ETL\logs\oil-data-pipeline\main`
- [ ] Old clone deleted

---

## Feature-branch deploys

Pick `feature/<name>` in the dropdown and it deploys to `...\oil-data-pipeline\feature\<name>`, with its own `.env` and logs.

Shared with `main`, so be aware:
- **Conda environment:** packages a feature adds also appear for `main` (accepted).
- **Database:** same DB secrets, so a feature run writes to the **real** `OilAnalytics` tables. (Open decision: separate test DB.)
- **Cleanup:** after a feature merges, delete its folder on the XPS by hand.

---

## Adding another repo later

1. Copy `.github/workflows/deploy.yml` unchanged.
2. Write that repo's own `Scripts/deploy.ps1` (environment name, any setup steps).
3. Set its secrets with `gh secret set` (Step 4). The SSH key and Tailscale client can be reused.
4. Run the workflow. The first run clones it.

---

## Troubleshooting

| Symptom | Likely cause |
|---|---|
| "Join Tailscale" fails | Wrong OAuth client ID/secret, the client lacks the `tag:ci` scope, or `tag:ci` isn't in `tagOwners` |
| SSH step times out | Tailscale grant doesn't allow `tag:ci` → `xps` on `tcp:22`, the `hosts` IP is wrong, `XPS_HOST` is wrong, or `sshd` isn't running |
| `Permission denied (publickey)` | The key is in the per-user `authorized_keys` instead of `administrators_authorized_keys`, wrong permissions on that file (Step 2), or the secret is missing the BEGIN/END lines |
| Odd parse errors like `'$Repo' is not recognized` | The SSH default shell is still `cmd.exe` (Step 1) |
| `git clone` / `git pull` asks for credentials or hangs | Token missing from the URL, or `permissions: contents: read` was removed |
| `git pull` fails "Not possible to fast-forward" | Someone changed files on the XPS. Fix it there, then redeploy |
| `conda ... not recognized` / path not found | Wrong `$Conda` path in `deploy.ps1`. Check with `where.exe conda` in an interactive session |
| Pipeline can't find `DB_SERVER` | `.env` written with a BOM. Check `-Encoding ASCII` |
| `git` or `python` "not recognized" | Not on the system PATH for SSH sessions. Install for all users, or use full paths |

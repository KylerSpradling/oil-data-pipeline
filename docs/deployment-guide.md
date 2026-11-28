# Deployment Guide

> **⚠️ Outdated: being rewritten.** This was the original plan. The current design (see [decisions.md](decisions.md), 2026-11-28) differs: the XPS uses **conda**, not venv; code lives at `$HOME\Documents\XPS-Server\<repo>\<branch>`, not `C:\Projects`; GitHub's runner joins the tailnet with `tailscale/github-action`; the workflow clones or pulls, then runs `Scripts/deploy.ps1`. Sections 1–3 (OpenSSH, keys, secrets) still apply. Admin accounts read keys from `C:\ProgramData\ssh\administrators_authorized_keys`.

One-click deployment from GitHub that handles initial setup AND ongoing updates.

---

## What You'll Build

A GitHub Actions workflow that:
- Connects to your XPS via SSH
- Clones the repo (first time) or pulls latest (updates)
- Sets up the Python environment
- Installs dependencies

When you're done, you'll click a button in GitHub and your XPS will be fully deployed.

---

## Prerequisites

You already have these:
- [x] Remote access to XPS via Tailscale
- [x] Can connect via Remote Desktop

---

## Section 1: Enable SSH on Windows

**What you'll learn:** SSH server setup on Windows.

**Why it matters:** GitHub Actions needs to run commands on your XPS remotely. SSH provides that secure tunnel.

### Steps

1. Open PowerShell **as Administrator** on your XPS

2. Install OpenSSH Server:
   ```powershell
   Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0
   ```

3. Start the service:
   ```powershell
   Start-Service sshd
   ```

4. Set it to start automatically on boot:
   ```powershell
   Set-Service -Name sshd -StartupType Automatic
   ```

5. Verify it's running:
   ```powershell
   Get-Service sshd
   ```
   Should show `Status: Running`

### What just happened?

You installed an SSH server - the same thing that runs on Linux servers everywhere. Your Windows machine can now accept SSH connections, which means other machines (like GitHub's servers) can run commands on it remotely.

### Checkpoint

- [ ] `Get-Service sshd` shows Running
- [ ] StartupType is Automatic

---

## Section 2: SSH Key Authentication

**What you'll learn:** Public/private key pairs - how machines authenticate without passwords.

**Why it matters:** GitHub Actions can't type your password. Keys let it prove its identity automatically.

### The concept

SSH keys come in pairs:
- **Private key:** Secret. Never share. GitHub will use this to prove it's authorized.
- **Public key:** Safe to share. Goes on your XPS. It's like a lock that only your private key can open.

### Steps

1. On your **Mac**, generate a key pair:
   ```bash
   ssh-keygen -t ed25519 -f ~/.ssh/xps_deploy -N ""
   ```
   This creates two files:
   - `~/.ssh/xps_deploy` (private key)
   - `~/.ssh/xps_deploy.pub` (public key)

2. View your public key:
   ```bash
   cat ~/.ssh/xps_deploy.pub
   ```
   Copy this entire line.

3. On your **XPS**, create the authorized_keys file:
   ```powershell
   # Create .ssh folder if it doesn't exist
   mkdir $env:USERPROFILE\.ssh -Force

   # Open the authorized_keys file
   notepad $env:USERPROFILE\.ssh\authorized_keys
   ```
   Paste your public key and save.

4. On your **Mac**, test the connection:
   ```bash
   ssh -i ~/.ssh/xps_deploy <your-windows-username>@<xps-tailscale-ip>
   ```
   You should get a PowerShell prompt without entering a password.

### What just happened?

You told your XPS "trust anyone who has this private key." When GitHub connects, it'll present that private key, your XPS checks it against the public key, and grants access - no password needed.

### Checkpoint

- [ ] Can SSH from Mac to XPS without a password prompt
- [ ] Connection drops you into PowerShell

---

## Section 3: GitHub Secrets

**What you'll learn:** Storing sensitive values securely in GitHub.

**Why it matters:** Credentials should never be in code. Anyone could read them. Secrets are encrypted and only exposed to workflows at runtime.

### Steps

1. Go to your GitHub repo → **Settings** → **Secrets and variables** → **Actions**

2. Click **New repository secret** and add each of these:

   | Name | Value |
   |------|-------|
   | `XPS_HOST` | Your XPS Tailscale IP (e.g., `100.x.x.x`) |
   | `XPS_USERNAME` | Your Windows username |
   | `XPS_SSH_KEY` | Contents of `~/.ssh/xps_deploy` (the private key - run `cat ~/.ssh/xps_deploy` on Mac) |

### What just happened?

You stored your connection details in GitHub's encrypted vault. Your workflow can reference them as `${{ secrets.XPS_HOST }}` without the actual values ever appearing in code or logs.

### Checkpoint

- [ ] Three secrets configured: XPS_HOST, XPS_USERNAME, XPS_SSH_KEY
- [ ] Secrets show as "Updated just now" in GitHub

---

## Section 4: The Deployment Script

**What you'll learn:** Idempotent scripts - code that produces the same result whether run once or 100 times.

**Why it matters:** This is infrastructure as code. Instead of "do these steps in order," you say "make it look like this." The script figures out what's needed.

### The concept

An idempotent deploy script asks:
- Does the repo exist? No → clone it. Yes → pull latest.
- Does the venv exist? No → create it. Yes → skip.
- Are dependencies installed? Install/update them.

Same script works for first deploy and every deploy after.

### Steps

1. Create `scripts/deploy.ps1` in your repo:

```powershell
# deploy.ps1 - Idempotent deployment script
# Works for initial setup AND updates

$ProjectPath = "C:\Projects\oil-data-pipeline"
$RepoUrl = "https://github.com/<your-username>/oil-data-pipeline.git"

# Step 1: Clone or pull
if (Test-Path $ProjectPath) {
    Write-Host "Repository exists. Pulling latest..."
    Set-Location $ProjectPath
    git pull --ff-only origin main
} else {
    Write-Host "Cloning repository..."
    New-Item -ItemType Directory -Path "C:\Projects" -Force | Out-Null
    git clone $RepoUrl $ProjectPath
    Set-Location $ProjectPath
}

# Step 2: Create venv if missing
if (-not (Test-Path "$ProjectPath\venv")) {
    Write-Host "Creating virtual environment..."
    python -m venv venv
} else {
    Write-Host "Virtual environment exists."
}

# Step 3: Install/update dependencies
Write-Host "Installing dependencies..."
& "$ProjectPath\venv\Scripts\pip.exe" install --upgrade pip
& "$ProjectPath\venv\Scripts\pip.exe" install pandas requests sqlalchemy pyodbc python-dotenv

Write-Host "Deployment complete!"
```

2. Update the `$RepoUrl` with your actual GitHub username.

3. Commit and push this file.

### What about .env?

The script doesn't create `.env` (your database credentials). Two options:

- **Option A:** Create it manually once on the XPS. The script won't touch it.
- **Option B:** Store DB credentials in GitHub Secrets and have the script create it. (More automated, but puts credentials in GitHub.)

Option A is simpler and keeps database credentials off GitHub entirely.

### Checkpoint

- [ ] `scripts/deploy.ps1` created and committed
- [ ] Repo URL is correct
- [ ] File is pushed to GitHub

---

## Section 5: GitHub Actions Workflow

**What you'll learn:** GitHub Actions syntax and `workflow_dispatch` for manual triggers.

**Why it matters:** This is the "Deploy" button. It connects everything - when you click it, GitHub SSHs to your XPS and runs your script.

### Steps

1. Create `.github/workflows/deploy.yml` in your repo:

```yaml
name: Deploy to XPS

on:
  workflow_dispatch:  # Manual trigger only - you click to deploy

jobs:
  deploy:
    runs-on: ubuntu-latest

    steps:
      - name: Deploy via SSH
        uses: appleboy/ssh-action@v1
        with:
          host: ${{ secrets.XPS_HOST }}
          username: ${{ secrets.XPS_USERNAME }}
          key: ${{ secrets.XPS_SSH_KEY }}
          script: |
            powershell -ExecutionPolicy Bypass -File C:\Projects\oil-data-pipeline\scripts\deploy.ps1
```

2. Commit and push.

### Wait - chicken and egg problem?

The workflow runs `deploy.ps1` from `C:\Projects\oil-data-pipeline`, but on first deploy, that folder doesn't exist yet.

Good catch. For the **very first deploy**, we need the workflow to handle the clone inline. Update the workflow:

```yaml
name: Deploy to XPS

on:
  workflow_dispatch:

jobs:
  deploy:
    runs-on: ubuntu-latest

    steps:
      - name: Deploy via SSH
        uses: appleboy/ssh-action@v1
        with:
          host: ${{ secrets.XPS_HOST }}
          username: ${{ secrets.XPS_USERNAME }}
          key: ${{ secrets.XPS_SSH_KEY }}
          script: |
            powershell -ExecutionPolicy Bypass -Command "
              \$ProjectPath = 'C:\Projects\oil-data-pipeline'
              \$RepoUrl = 'https://github.com/<your-username>/oil-data-pipeline.git'

              if (Test-Path \$ProjectPath) {
                Set-Location \$ProjectPath
                git pull --ff-only origin main
              } else {
                New-Item -ItemType Directory -Path 'C:\Projects' -Force | Out-Null
                git clone \$RepoUrl \$ProjectPath
                Set-Location \$ProjectPath
              }

              if (-not (Test-Path 'venv')) {
                python -m venv venv
              }

              & venv\Scripts\pip.exe install --upgrade pip
              & venv\Scripts\pip.exe install pandas requests sqlalchemy pyodbc python-dotenv

              Write-Host 'Deployment complete!'
            "
```

3. Update `<your-username>` and push.

### What just happened?

You created a workflow that:
- Only runs when you click "Run workflow" (not on every push)
- Connects to your XPS via SSH using your secrets
- Runs PowerShell commands that set up everything

### Checkpoint

- [ ] `.github/workflows/deploy.yml` exists
- [ ] File is pushed to GitHub
- [ ] In GitHub → Actions, you see "Deploy to XPS" workflow

---

## Section 6: Deploy

**What you'll learn:** Running workflows, reading logs, verifying deployments.

**Why it matters:** Knowing how to trigger and debug deployments is essential.

### Steps

1. Go to GitHub → **Actions** → **Deploy to XPS**

2. Click **Run workflow** → **Run workflow**

3. Click into the running workflow to watch the logs

4. Wait for green checkmark

5. Verify on your XPS:
   ```powershell
   # Check the repo exists
   Test-Path C:\Projects\oil-data-pipeline

   # Check venv exists
   Test-Path C:\Projects\oil-data-pipeline\venv

   # Check dependencies installed
   C:\Projects\oil-data-pipeline\venv\Scripts\pip.exe list
   ```

### Create your .env file

If this was a fresh deploy, you still need to create the `.env` file once:

```powershell
cd C:\Projects\oil-data-pipeline
notepad .env
```

Add your database credentials:
```
DB_SERVER=your_server
DB_NAME=your_database
DB_USER=your_username
DB_PASSWORD=your_password
```

This only needs to be done once. Future deploys won't touch it.

### Checkpoint

- [ ] Workflow ran successfully (green checkmark)
- [ ] Code exists on XPS at `C:\Projects\oil-data-pipeline`
- [ ] Virtual environment exists
- [ ] Dependencies are installed
- [ ] `.env` file created with credentials
- [ ] Pipeline runs: `.\venv\Scripts\python.exe src/load_crossings.py`

---

## You're Done!

You now have one-click deployment. When you push code to GitHub:
1. Go to Actions → Deploy to XPS → Run workflow
2. Your XPS gets updated

The first deploy sets everything up. Every deploy after just pulls the latest code.

---

## Troubleshooting

### SSH connection refused
- Verify OpenSSH is running: `Get-Service sshd`
- Check Windows Firewall allows port 22
- Verify your Tailscale IP is correct in secrets

### Workflow fails with "permission denied"
- Check `XPS_SSH_KEY` secret contains the full private key (including `-----BEGIN` and `-----END` lines)
- Verify `authorized_keys` on XPS has your public key

### "git is not recognized"
- Git may not be installed on XPS, or not in PATH
- Install Git for Windows: https://git-scm.com/download/win

### "python is not recognized"
- Python may not be in PATH
- Reinstall Python and check "Add to PATH" during installation

---

## Next Step: Task Scheduler

Now that deployment works, set up Task Scheduler to run the pipeline automatically. You already know how to do this - just point it at:

- Program: `C:\Projects\oil-data-pipeline\venv\Scripts\python.exe`
- Arguments: `src/load_crossings.py`
- Start in: `C:\Projects\oil-data-pipeline`

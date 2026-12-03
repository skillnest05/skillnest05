# SkillNest OS — Deployment & GitHub Actions Setup Guide

This repository powers the **`@skillnest05`** GitHub Profile (`github.com/skillnest05/skillnest05`) with a Cyber-Arcade Synthgrid Bento layout, automated GitHub contribution & repository stats SVGs, and a live **Commit Runner** Hall of Fame synced from [`skillnest-arcade`](https://github.com/skillnest05/skillnest-arcade).

---

## Architecture Overview

- **Profile Generator (`scripts/generate_svgs.py`, `scripts/svg_builders.py`, `scripts/github_client.py`)**: Builds 14 crisp Synthgrid SVGs in `assets/` and cache-busts `?v=<ts>` query params in `README.md`.
- **Leaderboard Updater (`scripts/leaderboard.py`)**: Validates handles (`^[a-zA-Z0-9_-]{2,20}$`), scores (`1`–`500000`), and combos (`1`–`50`), retains personal bests, keeps the top 10 in `data/leaderboard.json`, and updates `assets/arcade-cabinet.svg`.
- **GitHub Actions Workflows**:
  - `.github/workflows/sync-profile.yml` (**`Sync Profile SVGs`**): Runs every 6 hours (`0 */6 * * *`), on `workflow_dispatch`, and on pushes to `main` modifying `scripts/**`, `data/projects.json`, or `.github/workflows/sync-profile.yml`.
  - `.github/workflows/update-leaderboard.yml` (**`Update Arcade Leaderboard`**): Triggered by `repository_dispatch` (`types: [score-submitted]`) from the Vercel-hosted `skillnest-arcade` backend.

---

## Step 1: Create Both GitHub Repositories & Push `main`

Create the following two repositories under the **`skillnest05`** GitHub account:

1. **`https://github.com/skillnest05/skillnest05`**
   - Visibility: **Public** *(required so GitHub renders your profile README and `raw.githubusercontent.com/skillnest05/skillnest05/main/data/leaderboard.json` is publicly readable by the arcade).*
   - Do **not** initialize with a README, `.gitignore`, or license (local history already exists).
2. **`https://github.com/skillnest05/skillnest-arcade`**
   - Visibility: **Public** (recommended) or Private.
   - Do **not** initialize with a README, `.gitignore`, or license.

Push `main` from each local repository folder using standard `git` commands:

### 1a. Push `skillnest05`

```bash
cd skillnest05
git checkout main
git merge --ff-only feat/skillnest-os
git remote add origin https://github.com/skillnest05/skillnest05.git
git push -u origin main
```

### 1b. Push `skillnest-arcade`

```bash
cd skillnest-arcade
git checkout main
git merge --ff-only feat/commit-runner
git remote add origin https://github.com/skillnest05/skillnest-arcade.git
git push -u origin main
```

> **Note:** On Windows PowerShell, `cd` into each folder path as needed. If `origin` already exists, update it with `git remote set-url origin <url>`.

---

## Step 2: Create a Fine-Grained Personal Access Token (PAT)

`skillnest-arcade` triggers `.github/workflows/update-leaderboard.yml` via the GitHub `repository_dispatch` API (`POST /repos/skillnest05/skillnest05/dispatches`). Create a minimally scoped Fine-Grained PAT for this:

1. Open **GitHub → Settings → Developer settings → Personal access tokens → Fine-grained tokens → Generate new token**.
2. **Token name:** `skillnest-arcade-dispatch`
3. **Resource owner:** `skillnest05`
4. **Expiration:** Choose your preferred rotation window (e.g., 90 days or custom).
5. **Repository access:** Select **Only select repositories** → **`skillnest05/skillnest05`**.
6. **Repository permissions:**
   - **Contents:** **`Read and write`** *(required by GitHub to authorize `repository_dispatch` events).*
   - Leave all other repository and account permissions at **No access**.
7. Click **Generate token** and copy the token value (`github_pat_...`) — you will paste it into Vercel as `GITHUB_DISPATCH_TOKEN`.

---

## Step 3: Deploy `skillnest-arcade` to Vercel

1. Go to [vercel.com/new](https://vercel.com/new) and import **`skillnest05/skillnest-arcade`** (Framework Preset: **Next.js**).
2. Generate a random 64-character hex secret for `ARCADE_HMAC_SECRET`:
   ```bash
   node -e "console.log(require('crypto').randomBytes(32).toString('hex'))"
   ```
   *(Or `openssl rand -hex 32`.)*
3. Under **Environment Variables** (enable for **Production** and **Preview**), add:

   | Name | Value | Notes |
   | --- | --- | --- |
   | `ARCADE_HMAC_SECRET` | `<64-char-hex-secret>` | Required in production; signs & verifies `/api/run/start` and `/api/score` tokens. |
   | `GITHUB_DISPATCH_TOKEN` | `<fine-grained-pat-from-step-2>` | Fine-grained PAT scoped to `skillnest05/skillnest05` with `Contents: Read and write`. |
   | `GITHUB_REPO_OWNER` | `skillnest05` | Target GitHub account/owner for leaderboard & dispatch. |
   | `GITHUB_REPO_NAME` | `skillnest05` | Target profile repository name. |

4. Click **Deploy**.
5. Once live, verify the deployment endpoints:
   - `GET https://<your-arcade-domain>/api/leaderboard` returns JSON with `entries`.
   - Play a quick run (> 2 seconds) and submit a score to confirm `LIVE GITHUB DISPATCHED` and verify the `Update Arcade Leaderboard` workflow runs in `skillnest05/skillnest05`.

---

## Step 4: Custom Domain / `ARCADE_URL` & Initial GitHub Actions Sync

### 4a. Update `arcadeUrl` if your Vercel domain differs

By default, `data/projects.json` and `README.md` point to `https://skillnest-arcade.vercel.app`:

- If your Vercel deployment uses a custom domain or different `.vercel.app` URL:
  1. Edit **`data/projects.json`** and update `"arcadeUrl"` to your live URL (e.g., `"https://arcade.yourdomain.com"`).
  2. Update the two `<a href="https://skillnest-arcade.vercel.app">` links in **`README.md`** (around the `commit-horizon.svg` and `arcade-cabinet.svg` tags) to match.
  3. Commit and push to `main` — pushing changes to `data/projects.json` automatically triggers `Sync Profile SVGs` to embed the updated URL inside the generated SVGs.

> **Local override:** When running `scripts/generate_svgs.py` manually, you can also override the URL via the `ARCADE_URL` environment variable or `--arcade-url <url>` flag (precedence: `--arcade-url` → `ARCADE_URL` → `data/projects.json` `arcadeUrl` → `https://skillnest-arcade.vercel.app`).

### 4b. Verify Workflow Permissions & Run `Sync Profile SVGs` Once

1. In `github.com/skillnest05/skillnest05`, go to **Settings → Actions → General → Workflow permissions** and confirm **Read and write permissions** is selected (so `GITHUB_TOKEN` can commit regenerated SVGs back to `main`).
2. Open the **Actions** tab in `skillnest05/skillnest05`.
3. Select **Sync Profile SVGs** (`sync-profile.yml`) in the left sidebar.
4. Click **Run workflow** → Branch: `main` → **Run workflow**.
5. Wait for the job to complete and verify your profile at `https://github.com/skillnest05` displays the live contribution horizon, repository stage cards, and arcade cabinet leaderboard.

---

## Local Development & Verification

Run the Python test suite and offline SVG generation check from the `skillnest05` directory:

```bash
python -m pytest -v
PYTHONPATH=. python scripts/generate_svgs.py --mode all --offline
```

To regenerate into a temporary directory without modifying tracked files:

```bash
PYTHONPATH=. python scripts/generate_svgs.py --mode all --offline --root /tmp/skillnest05-preview
```

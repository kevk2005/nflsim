# Putting nfl-sim on a rented server

The result: `https://your-domain` asks for a username and password, then shows the app. The server refreshes the data every morning and backs up your saved bets and odds history every day.

**What runs on the server** (Docker, two containers):
- **app:** the Streamlit app. Your `data/`, `reports/` and `.env` stay on the server's disk, outside the container, so updates never touch them.
- **caddy:** the only thing open to the internet. It handles HTTPS (free certificates, renewed automatically) and the password.

**Cost:** about $5–25 a month for the server, plus about $10 a year for a domain.

Commands marked **[PC]** run in PowerShell on your Windows PC; commands marked **[server]** run on the server after `ssh`.

---

## 1. Make an SSH key (once) [PC]
An SSH key lets you log in to the server without a password.
```powershell
ssh-keygen -t ed25519          # press Enter at every prompt
Get-Content $HOME\.ssh\id_ed25519.pub    # copy this line; the server provider asks for it
```

## 2. Rent the server
Any provider works: Hetzner (cheapest), DigitalOcean, Linode/Akamai or Vultr. Choose:
- **Ubuntu 24.04**
- **4 GB RAM**, 2 vCPU, 40 GB+ disk
- a location near you (US East is fine)
- your SSH key from step 1 (paste it when asked)

Write down the server's **IPv4 address**.

## 3. Domain name
1. Buy a domain (Cloudflare Registrar, Porkbun and Namecheap all cost about $10 a year). You can also use a subdomain of one you already own.
2. In its DNS settings, add an **A record**: name `nfl` (or `@` for the bare domain), value = the server's IPv4 address.
3. If the DNS is at Cloudflare, set the record to **DNS only** (grey cloud), so Caddy can get its certificate.

The app will be at `nfl.yourdomain.com`. DNS can take a few minutes to start working.

## 4. Set up the server [server]
```bash
ssh root@SERVER_IP                     # [PC] first login; answer "yes"

# firewall: only SSH and web traffic
ufw allow OpenSSH && ufw allow 80 && ufw allow 443 && ufw --force enable

# 2 GB swap: headroom for the data rebuild and simulations
fallocate -l 2G /swapfile && chmod 600 /swapfile && mkswap /swapfile && swapon /swapfile
echo '/swapfile none swap sw 0 0' >> /etc/fstab

# Docker
curl -fsSL https://get.docker.com | sh

# the code (public repo, no login needed)
git clone https://github.com/kevk2005/nflsim.git /root/nflsim
mkdir -p /root/nflsim/nfl-sim/reports /root/nflsim/nfl-sim/backups
```

## 5. Copy your data and API key up [PC]
The data folder and `.env` aren't in git, so copy them from your PC (about 200 MB):
```powershell
cd C:\Users\kevin\nflsim\nfl-sim
scp -r data root@SERVER_IP:/root/nflsim/nfl-sim/
scp .env root@SERVER_IP:/root/nflsim/nfl-sim/.env
```
Without `.env` the app still works. Only odds pulls need the key.

## 6. Set the password and domain [server]
```bash
cd /root/nflsim/nfl-sim
docker run --rm caddy:2 caddy hash-password --plaintext 'CHOOSE-A-PASSWORD'   # copy the output
cp deploy/Caddyfile.example deploy/Caddyfile
nano deploy/Caddyfile
```
In `deploy/Caddyfile`, replace three things:
- `nfl.example.com` → your domain;
- `kevin` → your login name;
- `<PASSWORD HASH>` → the hash you just copied.

Save with Ctrl+O, Enter, Ctrl+X. This file stays on the server only; it's in `.gitignore`.

## 7. Start it [server]
```bash
cd /root/nflsim/nfl-sim
docker compose -f deploy/docker-compose.yml up -d --build     # first build: ~3-5 min
docker compose -f deploy/docker-compose.yml ps                # both "running"; app turns "healthy" after ~2 min
```
Open `https://nfl.yourdomain.com`. The browser asks for the login, then the app loads. It shows the results saved by the
job in step 9 (nothing is simulated in the browser session).

## 8. Daily refresh and backups [server]
```bash
crontab -e            # choose nano if asked; paste the contents of deploy/crontab.example; save
```
This sets up:
- **Data refresh daily at 11:00 UTC:** injury reports and the rest of the nflverse data. The open app picks up the new data on its next rerun; no restart needed.
- **Backup daily at 12:00 UTC:** to `nfl-sim/backups/`, keeping the last 14.
- **Odds pulls:** written in the file but commented out, because they cost credits.

## 9. Website results job (as kevin) [server]
The site never simulates and never calls The Odds API. A job run by the `kevin` user
(`python -m nflsim.site_precompute`, settings in `config/site.toml`) simulates every game on the slate in both
Modes (10,000 sims, seed 0), prices the configured books' saved odds (DraftKings, FanDuel, BetMGM) on those
simulations, and writes `/home/kevin/site_results`. The app container reads it read-only
(`nfl-sim/site_results` -> `/home/kevin/site_results`, like `forward_results`).

- Cron (kevin): every 15 minutes, a few minutes after the odds pulls. It re-simulates both Modes after the
  11:00 UTC data refresh, re-simulates market_anchored for games whose line moved, and only re-prices
  (no simulation) when prices change. Games that have kicked off are never touched again.
- Guards: no simulation in the quiet windows of `config/site.toml` (10:45-11:30 daily; the forward jobs'
  Tue/Wed and Saturday windows allow repricing only), or when RAM + swap free is under `min_free_gb`.
- Log: `/home/kevin/site_results/runs.jsonl` (seconds, peak memory, what ran, what was deferred).
- Plan without changing anything: `.venv/bin/python -m nflsim.site_precompute --plan`.

To copy a backup to your PC now and then **[PC]**: `scp root@SERVER_IP:/root/nflsim/nfl-sim/backups/processed-*.tar.gz .`

---

## Everyday use
| Task | Command [server], from `/root/nflsim/nfl-sim` |
|---|---|
| Update to the latest code | `git pull && docker compose -f deploy/docker-compose.yml up -d --build` |
| Pull odds (credits!) | `docker compose -f deploy/docker-compose.yml exec app python -m nflsim.odds_feed pull-props --days 7 --dry-run` (then without `--dry-run`) |
| Refresh data now | `... exec app python -m nflsim.refresh` (the site re-simulates on the job's next run) |
| Re-simulate the slate now (kevin) | `cd ~/nflsim-site/nfl-sim && .venv/bin/python -m nflsim.site_precompute --force` |
| Build game reports | `... exec app python -m nflsim.gamereport build --days 7` |
| See app logs | `docker compose -f deploy/docker-compose.yml logs -f app` (Ctrl+C to stop) |
| Restart | `docker compose -f deploy/docker-compose.yml restart app` |
| Run the tests | `... exec app python -m pytest -q -W ignore` |
| Memory use | `docker stats --no-stream` |

`...` means `docker compose -f deploy/docker-compose.yml`.

## If something is wrong
- **Browser says the site can't be reached:**
  - check DNS points at the server (`ping nfl.yourdomain.com` should show the server IP);
  - check `docker compose ... ps`;
  - check the firewall (`ufw status` shows 80 and 443 allowed).
- **Certificate error:** see `docker compose ... logs caddy`. The usual cause is DNS not pointing at the server yet, or a Cloudflare proxy (orange cloud).
- **502 Bad Gateway:** the app is still starting or has crashed. See `docker compose ... logs app`.
- **Wrong password every time:** re-run the hash command, paste the new hash into `deploy/Caddyfile`, then run `docker compose ... restart caddy`.
- **Out of memory / very slow:** check `docker stats`. Lower `[sim] n_sims` in `config/site.toml`, or resize the server to 8 GB in the provider's panel. That's a reboot; everything comes back by itself.

## Security notes
- Only ports 22 (SSH), 80 and 443 are open. The app itself is reachable only through Caddy, behind the password.
- The Odds API key lives in `/root/nflsim/nfl-sim/.env` on the server only. It's never in the image or in git.
- The GitHub repo is public. Code is visible to anyone; data, the key and the password hash are not.
- Keep Ubuntu updated now and then: `apt update && apt upgrade -y`, then `reboot` if it asks.

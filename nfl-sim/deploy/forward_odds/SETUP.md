# Forward-test odds pulls on the VPS (user kevin)

Nothing here touches /root (the app deployment) or the frozen engine. Only
`nflsim.forward_odds` runs, from its own checkout in /home/kevin.

1. Checkout and venv (as kevin). The project runs on Python 3.15; the server's system Python is 3.14
   without `venv`/`ensurepip`, so the venv comes from uv, installed in kevin's home (no root, no
   system packages):

       git clone https://github.com/kevk2005/nflsim.git ~/nflsim && cd ~/nflsim && git checkout pbp-engine-stage2
       curl -LsSf https://astral.sh/uv/install.sh | sh        # installs ~/.local/bin/uv
       cd ~/nflsim/nfl-sim
       ~/.local/bin/uv python install 3.15
       ~/.local/bin/uv venv --python 3.15 .venv
       ~/.local/bin/uv pip install --python .venv/bin/python -r requirements.lock -e .

2. Secrets: `~/nflsim/nfl-sim/.env` (chmod 600, git-ignored), with only:

       ODDS_API_KEY=...            # server-only from now on: remove it from the PC's .env
       DISCORD_WEBHOOK_URL=...     # failure alerts
       HEALTHCHECK_URL=https://hc-ping.com/<uuid>   # check: period 15 min, grace 30 min
       ODDS_CAP_LINES=2000
       ODDS_CAP_PROPS=16000
       ODDS_RESERVE=2000

3. One ledger and one state: copy from the PC (they hold the week 13 early pull). One connection:

       tar -cf - data/raw/odds/ledger.jsonl data/raw/schedules/2026.parquet data/forward_odds/2026          | ssh nflvps 'cd ~/nflsim/nfl-sim && tar -xf -'

   ufw has `LIMIT` on port 22: more than 6 SSH connections in 30 s from one address are dropped for a
   while (it looks like a timeout). Batch commands into one ssh call.

4. Schedule: `.venv/bin/python -m nflsim.ingest --seasons 2026 --datasets schedules` (free). `--auto` re-downloads it once a day.

5. Check, no paid calls: `.venv/bin/python -m nflsim.forward_odds --auto --dry-run`

6. Cron (after the OK): install crontab.txt.

Grading runs on the PC: `scripts/fetch_forward_odds.sh` copies data/forward_odds/<season> from the VPS,
then `scripts/forward_grade.py --week NN` writes forward_test/<season>/graded/ (committed).

## Weekly sim (Tuesday 05:00 ET)

`python -m nflsim.forward_weekly`: skips with an alert if less than 1.5 GB of RAM is available, runs
`nflsim.refresh` in this clone, checks the memory again, then runs the frozen forward test for the coming
week. It posts the files' SHA-256 to Discord (a timestamped record before kickoff). With a write deploy key
and `FORWARD_GIT_PUSH=1` in .env it also commits and pushes them. Without it, fetch the files to the PC and
commit there. Needs data/raw and data/processed copied from the PC once (about 400 MB, without
data/raw/odds); the cache is rebuilt on the first run.

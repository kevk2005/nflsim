# Forward-test odds pulls on the VPS (user kevin)

Nothing here touches /root (the app deployment) or the frozen engine. Only
`nflsim.forward_odds` runs, from its own checkout in /home/kevin.

1. Checkout and venv (as kevin):

       git clone https://github.com/kevk2005/nflsim.git ~/nflsim && cd ~/nflsim && git checkout pbp-engine-stage2
       cd nfl-sim && python3 -m venv .venv && .venv/bin/pip install -r requirements.lock && .venv/bin/pip install -e .

2. Secrets: `~/nflsim/nfl-sim/.env` (chmod 600, git-ignored), with only:

       ODDS_API_KEY=...            # server-only from now on: remove it from the PC's .env
       DISCORD_WEBHOOK_URL=...     # failure alerts
       HEALTHCHECK_URL=https://hc-ping.com/<uuid>   # check: period 15 min, grace 30 min
       ODDS_CAP_LINES=2000
       ODDS_CAP_PROPS=16000
       ODDS_RESERVE=2000

3. One ledger and one state: copy from the PC (they hold the week 13 early pull):

       scp data/raw/odds/ledger.jsonl nflvps:nflsim/nfl-sim/data/raw/odds/
       scp -r data/forward_odds/2026 nflvps:nflsim/nfl-sim/data/forward_odds/

4. Schedule: `.venv/bin/python -m nflsim.ingest --seasons 2026 --datasets schedules` (free). `--auto` re-downloads it once a day.

5. Check, no paid calls: `.venv/bin/python -m nflsim.forward_odds --auto --dry-run`

6. Cron (after the OK): install crontab.txt.

Grading runs on the PC: `scripts/fetch_forward_odds.sh` copies data/forward_odds/<season> from the VPS,
then `scripts/forward_grade.py --week NN` writes forward_test/<season>/graded/ (committed).

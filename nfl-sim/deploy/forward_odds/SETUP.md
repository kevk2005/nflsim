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

## Weekly sim and grading (Tuesday 05:00 ET, retry Wednesday)

`python -m nflsim.forward_weekly`: skips with an alert if less than 1.5 GB of RAM (or 3.2 GB RAM + swap)
is available, runs `nflsim.refresh` in this clone, checks the memory again, then runs the frozen forward
test for the coming week and posts the files' SHA-256 to Discord (a timestamped record before kickoff).
Then it grades every predicted week that is final in nflverse and not graded yet (`nflsim.forward_grade`:
results only, no betting output) and posts a short summary. `--grade-only` (Wednesday cron) retries the
grading when Monday night's box scores were not in nflverse by Tuesday morning.

Needs data/raw and data/processed copied from the PC once (about 400 MB, without data/raw/odds); the cache
is rebuilt on the first run.

Results branch: predictions and grades are written to a worktree of the `forward-results` branch
(`FORWARD_OUT` in .env) and, with `FORWARD_GIT_PUSH=1`, committed and pushed there, never to any other
branch (the code checks the worktree's branch and pushes an explicit `HEAD:refs/heads/forward-results`).
The push uses a deploy key with write access (`~/.ssh/nflsim_results`) through the remote `results`:

    ssh-keygen -t ed25519 -N "" -C "nflsim VPS forward-results" -f ~/.ssh/nflsim_results
    # add ~/.ssh/nflsim_results.pub on GitHub: repo -> Settings -> Deploy keys, "Allow write access"
    cd ~/nflsim && git remote add results git@github.com:kevk2005/nflsim.git
    git config core.sshCommand "ssh -i ~/.ssh/nflsim_results -o IdentitiesOnly=yes"
    git fetch origin forward-results && git worktree add ~/forward_results forward-results
    # .env: FORWARD_OUT=/home/kevin/forward_results/nfl-sim/forward_test   FORWARD_GIT_PUSH=1

A write deploy key can push to any branch, so a ruleset on GitHub restricts updates on every branch
except `forward-results` (repository admins bypass).

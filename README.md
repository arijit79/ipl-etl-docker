# IPL ETL Pipeline — Dockerised (Python + PostgreSQL + Streamlit)

![Dashboard](dashboard.png)

By **Arijit Majumder** — fresher Data Analyst (MBA in Data Analytics, EIILM Kolkata). Learning portfolio project. Most fresher projects are a notebook that only runs on one laptop. I wanted one project that ships like a real data team ships: containers, a database, an ETL job and a dashboard, started with one command.

**Business problem:** Can I package a complete data pipeline — extract, load, store, visualise — so anyone can run it identically on any machine, and what does 1,100 IPL matches of data actually say?

**Tools:** Docker, Docker Compose, Python (pandas + SQLAlchemy), PostgreSQL, Streamlit, SQL.

## Architecture

```mermaid
flowchart LR
    CSV[data/ipl_matches.csv] --> ETL[ETL container<br/>Python + pandas]
    ETL --> DB[(PostgreSQL container<br/>matches, team_wins)]
    DB --> DASH[Dashboard container<br/>Streamlit :8501]
```

Three services in `docker-compose.yml`: `db` (PostgreSQL 16), `etl` (one-shot Python loader), `dashboard` (Streamlit on port 8501). A healthcheck makes the ETL wait until PostgreSQL is actually ready, and a named volume (`pgdata`) keeps data between restarts.

## Key insights at a glance

| Metric | Value | What it means |
|---|---|---|
| Matches analysed | 1,100 (2008–2025 structure) | Eighteen seasons of structure to analyse |
| Most wins | MI 127 and SRH 127 (tied) | No single runaway team in this data |
| Best win rate | MI 56.4% (127 wins / 225 appearances) | MI converts appearances to wins best; SRH 55.5%, GT 54.9% |
| Toss winner also won match | 50.6% | The toss is close to a coin flip here |
| Wins batting first (by runs) | 44.3% of matches | Chasing sides win slightly more often |
| Average winning margin batting first | 45.0 runs | When teams defend, they often defend comfortably |
| Average wickets in hand chasing | 4.8 wickets | Chases are usually controlled, not last-ball thrillers |
| Busiest venue | Chepauk, 199 matches | Then Wankhede 190, Arun Jaitley 188, Eden Gardens 187 |
| Weakest win rate | RR 42.3%, DC 44.3% | The bottom of the table is as clear as the top |

## Detailed findings

1. **MI and SRH are tied at the top on wins (127 each), MI ahead on win rate.** MI: 127 wins from 225 appearances (56.4%). SRH: 127 from 229 (55.5%). GT is third with 123 wins and a 54.9% rate. Recommendation for a fan-content or fantasy product: "most wins" and "best win rate" are different stories — show both, or the table misleads.
2. **The toss barely matters in this data.** Toss winner also won the match 50.6% of the time — statistically a coin flip. Recommendation: do not build predictions or content narratives on toss advantage alone; team strength and conditions carry the signal.
3. **Chasing is slightly favoured.** 44.3% of matches were won batting first (by runs), so the majority were won chasing or by other margins. Average chase finished with 4.8 wickets in hand — controlled chases. Recommendation: in close-match content, the chasing side's wickets-in-hand is the number to watch live.
4. **Defended totals are defended well.** Average margin when batting first wins: 45.0 runs. That is not a narrow escape; when the first-innings total is enough, it is usually more than enough. Recommendation: first-innings score thresholds per venue would be the next useful cut.
5. **Venue load is concentrated in six grounds.** Chepauk 199, Wankhede 190, Arun Jaitley 188, Eden Gardens 187, Rajiv Gandhi 169, Chinnaswamy 167 — together the whole dataset. Recommendation: venue-level analysis (avg first-innings score, chase success by ground) is feasible and meaningful at these sample sizes.
6. **The bottom is clear too.** RR 42.3% win rate (94/222) and DC 44.3% (98/221) trail the field, while CSK and RCB sit exactly at 50.0%. Recommendation: any "all-time table" should sort by win rate with appearances shown, because raw wins reward teams that simply played more.
7. **Season volume is stable.** Matches per season range 48–74 across 2008–2025 in this structure, so season-on-season comparisons are not distorted by one giant season.

## How I built this — step by step

### 1. Data source (honest note)
Clearly-labelled **realistic synthetic IPL match dataset modelled on Kaggle IPL datasets**: 1,100 matches with `match_id, season, venue, team1, team2, winner, toss_winner, win_by_runs, win_by_wickets, player_of_match, toss_match_win`. Not official IPL data. Every insight is computed from the included CSV.

### 2. Cleaning and checks
- 1,100 rows × 11 columns, no missing values, no duplicates.
- Checked winner/toss fields are consistent team codes (10 teams), and `toss_match_win` is a clean 0/1 flag (mean = 50.6%).
- Noted 268 matches have zero run/wicket margin recorded — I used margin averages only over matches with a positive margin, instead of letting zeros drag the average down. That choice is why "average margin 45.0 runs" is honest.

### 3. The Docker setup — exactly what each file does
- **`Dockerfile`** — starts from `python:3.12-slim` (small base image), sets `/app` as workdir, copies `requirements.txt` and installs dependencies **before** copying code, so Docker layer caching makes rebuilds fast when only code changes. Then copies `etl/`, `dashboard_app/` and `data/`, exposes 8501, and defaults to running the Streamlit dashboard.
- **`requirements.txt`** — pinned versions (pandas 2.2.2, SQLAlchemy 2.0.31, psycopg2-binary 2.9.9, streamlit 1.36.0) so the build is reproducible, not "whatever pip gives today".
- **`docker-compose.yml`** — three services:
  - `db`: `postgres:16-alpine`, database/user configured by environment variables, data in named volume `pgdata`, and a **healthcheck** (`pg_isready`, every 5s) so other services know when PostgreSQL truly accepts connections.
  - `etl`: builds from the Dockerfile, runs `python etl/etl.py`, and `depends_on: db: condition: service_healthy` — it does not start until the healthcheck passes. This is the detail that stops the classic "connection refused" first-run failure.
  - `dashboard`: builds from the same image, maps port `8501:8501`, depends on `etl` so summary tables exist before the dashboard reads them.
- **`.dockerignore`** — keeps `__pycache__`, `.git`, README and the screenshot out of the image. Smaller image, faster builds.
- Connection string is passed by `DATABASE_URL` environment variable, never hard-coded in code — the same image works locally and anywhere else.

### 4. ETL code (`etl/etl.py`)
- Retry loop (15 attempts, 2s apart) as a second line of defence if the database is slow, even with the healthcheck.
- Reads `/app/data/ipl_matches.csv` with pandas, loads it into PostgreSQL table `matches` via SQLAlchemy `to_sql(if_exists="replace")` so reruns are idempotent — running ETL twice gives the same state, not duplicates.
- Builds a summary table `team_wins` (winner counts) so the dashboard queries a small table, not 1,100 rows every refresh. Pre-aggregation is a habit from my internship dashboards.
- Prints a confirmation line with row count and top team, so logs tell you the load worked.

### 5. Dashboard (`dashboard_app/app.py`) and SQL (`sql_queries.sql`)
- Streamlit app reads `team_wins` for the wins bar chart and `matches` for KPI metrics (match count, toss-win %), connecting through the same `DATABASE_URL`.
- `sql_queries.sql` holds the three analysis queries against PostgreSQL: wins by team, toss-to-win percentage (`AVG(toss_match_win)`), matches by venue.

### 6. Validation — and an honest limitation
**Docker was not available in the environment where I built this**, so containers were **not run** there. What I did validate: `docker-compose.yml` parses as valid YAML with db/etl/dashboard services and healthcheck, all Python files pass syntax compilation, and every insight number was computed directly from the CSV (MI/SRH 127, toss 50.6%, margins 45.0 runs / 4.8 wickets, Chepauk 199). Run `docker compose up --build` on a machine with Docker to execute the full stack. I would rather state this plainly than claim a run that did not happen.

## Files in this repo

| File | What it is |
|---|---|
| `dashboard.png` | Dashboard screenshot above |
| `Dockerfile` | Image definition (Python 3.12 slim, layer-cached deps) |
| `docker-compose.yml` | db + etl + dashboard services, healthcheck, volume |
| `.dockerignore` | Keeps the image lean |
| `requirements.txt` | Pinned Python dependencies |
| `etl/etl.py` | CSV → PostgreSQL loader + summary table builder |
| `dashboard_app/app.py` | Streamlit dashboard reading from PostgreSQL |
| `sql_queries.sql` | Wins, toss %, venue queries |
| `data/ipl_matches.csv` | 1,100 matches behind every number |
| `README.md` | This file |

## How to run
```bash
docker compose up --build
# ETL loads 1,100 matches into PostgreSQL, then dashboard:
# http://localhost:8501
docker compose down -v   # stop and clear the database volume
```
No local Python or PostgreSQL install needed — that is the whole point of containerising it.

## Skills demonstrated
Docker image design with layer caching, Docker Compose multi-service orchestration, healthchecks and service dependencies, environment-based configuration, Python ETL with pandas/SQLAlchemy, idempotent loads, PostgreSQL summary tables, Streamlit dashboards, SQL aggregation.

## What I learned
Docker solves the "works on my laptop" problem by packaging code, dependencies and configuration together — one command runs the same pipeline anywhere. The two details that mattered most were the healthcheck (services must wait for readiness, not just start order) and pinned requirements (reproducibility is a feature). I also learned to pre-aggregate: the dashboard reading a 10-row summary table will always beat scanning raw matches.

## Limitations and next steps
- Synthetic match data; real IPL data would add ball-by-ball, player and auction dimensions.
- Containers validated by YAML/syntax checks, not executed in the build environment (stated above) — first local run may surface small fixes, which is normal.
- ETL is a full replace load; production would use incremental loads with match_id as primary key.
- Next steps: add a player-of-the-match leaderboard table, venue chase-success analysis, and a CI check that builds the image on every push.

## 60-second interview explanation
"Most fresher projects are a notebook that only runs on one laptop, so I packaged mine properly. A Python ETL container loads 1,100 IPL matches into a PostgreSQL container and builds a team-wins summary table; a Streamlit dashboard container reads it. Docker Compose orchestrates all three with a database healthcheck so the ETL waits until PostgreSQL is ready, dependencies are pinned, and the connection string comes from an environment variable. One docker compose up runs everything. The analysis itself: MI and SRH are tied on 127 wins, MI leads on win rate at 56.4%, and the toss winner wins only 50.6% of matches — basically a coin flip. I validated the compose file and code, and I am upfront that Docker was not available in my build environment, so the first full run happens locally."

## LinkedIn post draft (reach format)
One command runs my whole IPL data pipeline.

Python ETL → PostgreSQL → dashboard, all in Docker. 1,100 matches: MI leads with 127 wins, and the toss winner wins only 50.6% of matches.

Should every data analyst learn Docker early?

#DataAnalyst #Docker #Python

# IPL ETL Pipeline — Dockerised (Python + PostgreSQL + Streamlit)

By **Arijit Majumder** — fresher Data Analyst (MBA Data Analytics, EIILM Kolkata). Learning portfolio project.

**Tools:** Docker, Docker Compose, Python (pandas/SQLAlchemy), PostgreSQL, Streamlit, SQL

**Data source:** Clearly-labelled realistic synthetic IPL match dataset modelled on Kaggle IPL datasets (1,100 matches). Insights computed from included CSV. NOTE: Docker was not available in the build environment, so the stack was validated by YAML/syntax checks, not by running containers — run `docker compose up` locally to execute.

![Dashboard](dashboard.png)

## Key insights
- 1,100 IPL matches (2008-2025 structure); MI leads with 127 wins, then SRH (127).
- Toss winner also won the match 50.6% of the time — close to a coin flip, so toss advantage is small in this data.
- 44% of wins came batting first (by runs), average margin 45 runs.
- Chasing wins average 4.8 wickets in hand.
- Busiest venue: Chepauk with 199 matches.
- Architecture: CSV → Python ETL container → PostgreSQL container → Streamlit dashboard container, orchestrated by Docker Compose with a database healthcheck.

## Files
- `dashboard.png`
- `Dockerfile`
- `docker-compose.yml`
- `.dockerignore`
- `requirements.txt`
- `etl/etl.py`
- `dashboard_app/app.py`
- `sql_queries.sql`
- `data/ipl_matches.csv`

## 60-second interview explanation
Most fresher projects are a notebook that only runs on one laptop. I packaged mine: a Python ETL container loads IPL matches into a PostgreSQL container, builds summary tables, and a Streamlit dashboard container reads them — all started with one docker compose up, with a healthcheck so ETL waits for the database. That is how real data teams ship reproducible work.

## LinkedIn post draft (reach format)
One command runs my whole IPL data pipeline.

Python ETL → PostgreSQL → dashboard, all in Docker. 1,100 matches: MI leads with 127 wins, and the toss winner wins only 50.6% of matches.

Should every data analyst learn Docker early?

#DataAnalyst #Docker #Python

## Architecture
```mermaid
flowchart LR
    CSV[data/ipl_matches.csv] --> ETL[ETL container<br/>Python + pandas]
    ETL --> DB[(PostgreSQL container<br/>matches, team_wins)]
    DB --> DASH[Dashboard container<br/>Streamlit :8501]
```

## Run it
```bash
docker compose up --build
# dashboard: http://localhost:8501
docker compose down -v   # stop and clear database volume
```

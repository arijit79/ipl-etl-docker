"""ETL: load IPL matches CSV into PostgreSQL and build summary tables."""
import os, time
import pandas as pd
from sqlalchemy import create_engine, text

DB_URL = os.environ.get("DATABASE_URL", "postgresql+psycopg2://ipl:ipl@db:5432/ipl")

def main():
    for attempt in range(15):
        try:
            engine = create_engine(DB_URL)
            with engine.connect() as c:
                c.execute(text("SELECT 1"))
            break
        except Exception:
            print("waiting for database..."); time.sleep(2)
    df = pd.read_csv("/app/data/ipl_matches.csv")
    df.to_sql("matches", engine, if_exists="replace", index=False)
    wins = df["winner"].value_counts().rename_axis("team").reset_index(name="wins")
    wins.to_sql("team_wins", engine, if_exists="replace", index=False)
    print(f"loaded {len(df)} matches; top team {wins.iloc[0]['team']} ({wins.iloc[0]['wins']} wins)")

if __name__ == "__main__":
    main()

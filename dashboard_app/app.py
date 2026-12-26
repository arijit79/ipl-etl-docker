"""Streamlit dashboard reading summary tables from PostgreSQL."""
import os
import pandas as pd
import streamlit as st
from sqlalchemy import create_engine

engine = create_engine(os.environ.get("DATABASE_URL", "postgresql+psycopg2://ipl:ipl@db:5432/ipl"))
st.title("IPL Match Analysis")
wins = pd.read_sql("SELECT * FROM team_wins ORDER BY wins DESC", engine)
st.bar_chart(wins.set_index("team"))
matches = pd.read_sql("SELECT COUNT(*) AS n, AVG(toss_match_win) AS toss_win FROM matches", engine)
st.metric("Matches", int(matches.n[0]))
st.metric("Toss winner also won", f"{matches.toss_win[0]*100:.1f}%")

-- Run against PostgreSQL after ETL
SELECT winner, COUNT(*) AS wins FROM matches GROUP BY winner ORDER BY wins DESC;
SELECT ROUND(100.0*AVG(toss_match_win),1) AS toss_to_win_pct FROM matches;
SELECT venue, COUNT(*) AS matches FROM matches GROUP BY venue ORDER BY matches DESC;

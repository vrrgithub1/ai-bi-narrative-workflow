import duckdb
import pandas as pd

def setup_bi_data(db_path: str = ":memory:") -> duckdb.DuckDBPyConnection:
    con = duckdb.connect(database=db_path)
    con.execute("""
        CREATE OR REPLACE TABLE weekly_sales (
            week_num INT,
            week_start DATE,
            region VARCHAR,
            product VARCHAR,
            revenue DOUBLE
        );
        INSERT INTO weekly_sales VALUES
            -- Weeks 1-7: Steady baseline
            (1, '2026-11-02', 'East', 'Enterprise', 52000), (1, '2026-11-02', 'West', 'Enterprise', 48000),
            (2, '2026-11-09', 'East', 'Enterprise', 51500), (2, '2026-11-09', 'West', 'Enterprise', 49000),
            (3, '2026-11-16', 'East', 'Enterprise', 53000), (3, '2026-11-16', 'West', 'Enterprise', 47500),
            (4, '2026-11-23', 'East', 'Enterprise', 52500), (4, '2026-11-23', 'West', 'Enterprise', 48500),
            (5, '2026-11-30', 'East', 'Enterprise', 54000), (5, '2026-11-30', 'West', 'Enterprise', 49500),
            (6, '2026-12-07', 'East', 'Enterprise', 53500), (6, '2026-12-07', 'West', 'Enterprise', 50000),
            (7, '2026-12-14', 'East', 'Enterprise', 54500), (7, '2026-12-14', 'West', 'Enterprise', 49000),
            -- Week 8: Deliberate drop in West region!
            (8, '2026-12-21', 'East', 'Enterprise', 55000), (8, '2026-12-21', 'West', 'Enterprise', 21000);
    """)
    return con

def get_weekly_kpis_and_anomalies(con: duckdb.DuckDBPyConnection, z_threshold: float = 1.8) -> tuple[list[dict], list[dict]]:
    df = con.execute("""
        SELECT week_num, week_start, SUM(revenue) AS total_revenue
        FROM weekly_sales
        GROUP BY week_num, week_start
        ORDER BY week_num
    """).df()

    df["wow_pct"] = (df["total_revenue"].pct_change() * 100).round(2).fillna(0.0)
    mean_rev = df["total_revenue"].iloc[:-1].mean()
    std_rev = df["total_revenue"].iloc[:-1].std() or 1.0
    df["z_score"] = ((df["total_revenue"] - mean_rev) / std_rev).round(2)
    df["is_anomaly"] = df["z_score"].abs() >= z_threshold
    df["week_start"] = df["week_start"].astype(str)

    anomalies = df[df["is_anomaly"]].to_dict(orient="records")
    return df.to_dict(orient="records"), anomalies

def run_regional_drilldown(con: duckdb.DuckDBPyConnection, target_week: int) -> list[dict]:
    df = con.execute(f"""
        WITH prev AS (
            SELECT region, product, revenue AS prev_rev
            FROM weekly_sales WHERE week_num = {target_week - 1}
        ),
        curr AS (
            SELECT region, product, revenue AS curr_rev
            FROM weekly_sales WHERE week_num = {target_week}
        )
        SELECT c.region, c.product, p.prev_rev, c.curr_rev,
               (c.curr_rev - p.prev_rev) AS rev_change,
               ROUND((c.curr_rev - p.prev_rev) / p.prev_rev * 100, 2) AS pct_change
        FROM curr c
        JOIN prev p ON c.region = p.region AND c.product = p.product
        ORDER BY rev_change ASC
    """).df()
    return df.to_dict(orient="records")
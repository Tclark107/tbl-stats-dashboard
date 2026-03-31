import streamlit as st
import psycopg2
import pandas as pd

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(page_title="TBL Stats Dashboard", layout="wide")

st.title("🏆 Team Boxing League Stats Dashboard")

# -----------------------------
# DATABASE CONNECTION
# -----------------------------
@st.cache_data
def load_data():
    #conn = psycopg2.connect(
    #    dbname=st.secrets["tbl_stats"],
    #    user=st.secrets["postgres"],
    #    password=st.secrets["password123"],
    #    host=st.secrets["localhost"],
    #    port=st.secrets["5432"]
    #)
    conn = psycopg2.connect(st.secrets["DB_URL"])

    query = "SELECT * FROM player_stats"
    df = pd.read_sql(query, conn)

    conn.close()
    return df


df = load_data()

# -----------------------------
# FILTERS
# -----------------------------
st.sidebar.header("Filters")

teams = sorted(df["team_name"].unique())
selected_team = st.sidebar.selectbox("Team", ["All"] + teams)
team_df = df.copy()

if selected_team != "All":
    team_df = team_df[team_df["team_name"] == selected_team]


fighters = sorted(team_df["player_name"].unique())
selected_fighter = st.sidebar.selectbox("Fighter", ["All"] + fighters)

filtered_df = team_df.copy()

if selected_fighter != "All":
    filtered_df = filtered_df[filtered_df["player_name"] == selected_fighter]

# -----------------------------
# KPIs (TOP METRICS)
# -----------------------------
col1, col2, col3 = st.columns(3)

#col1.metric("Total Matches", len(filtered_df))
col2.metric("Total Points", int(filtered_df["points"].sum()))
col3.metric("Avg Points", round(filtered_df["points"].mean(), 2) if len(filtered_df) > 0 else 0)

st.divider()

# -----------------------------
# MAIN TABLE
# -----------------------------
st.subheader("Player Stats")
st.dataframe(filtered_df, use_container_width=True)

# -----------------------------
# TEAM LEADERBOARD
# -----------------------------
st.subheader("Team Leaderboard")

team_leaderboard = (
    filtered_df.groupby("team_name")["points"]
    .sum()
    .reset_index()
    .sort_values(by="points", ascending=False)
)

st.dataframe(team_leaderboard, use_container_width=True)

# -----------------------------
# PLAYER LEADERBOARD
# -----------------------------
st.subheader("Player Leaderboard")

player_leaderboard = (
    filtered_df.groupby("player_name")["points"]
    .sum()
    .reset_index()
    .sort_values(by="points", ascending=False)
)

st.dataframe(player_leaderboard, use_container_width=True)

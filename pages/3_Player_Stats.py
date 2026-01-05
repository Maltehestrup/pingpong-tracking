import streamlit as st
import pandas as pd
from helpers import read_data

st.set_page_config(page_title="Player Stats", layout="wide")

st.title("Player Statistics")

# Load data
df = read_data()

if df.empty:
    st.warning("No data to calculate stats from.")
else:
    # --- On-the-fly Calculation of Match Winner ---
    # This is the new required step, as 'match_winner' is no longer stored.
    match_winners_series = df.groupby('match_id')['game_winner'].agg(lambda x: x.value_counts().idxmax())
    
    # --- Most Match Wins ---
    st.subheader("🏆 Most Match Wins")
    match_wins = match_winners_series.value_counts().reset_index()
    match_wins.columns = ['Player', 'Matches Won']
    st.dataframe(match_wins, width=700)

    # --- Best Win Rate ---
    st.subheader("📈 Best Match Win Rate")
    
    # Total matches played by each player
    p1_matches = df[['player1', 'match_id']].rename(columns={'player1': 'Player'})
    p2_matches = df[['player2', 'match_id']].rename(columns={'player2': 'Player'})
    all_players = pd.concat([p1_matches, p2_matches]).drop_duplicates()
    total_matches_played = all_players.groupby('Player')['match_id'].nunique().reset_index()
    total_matches_played.columns = ['Player', 'Total Matches']

    # Merge wins and total matches
    stats_df = pd.merge(match_wins, total_matches_played, on='Player')
    
    # Calculate Win Rate, handling potential division by zero
    stats_df['Win Rate'] = (stats_df['Matches Won'] / stats_df['Total Matches']) * 100
    stats_df = stats_df.sort_values(by="Win Rate", ascending=False)
    stats_df['Win Rate'] = stats_df['Win Rate'].map('{:.2f}%'.format)

    st.dataframe(stats_df, width=700)


    # --- Most Points Scored ---
    st.subheader("🎯 Most Points Scored (All Time)")
    
    p1_points = df.groupby('player1')['p1_score'].sum().reset_index().rename(columns={'player1': 'Player', 'p1_score': 'Points'})
    p2_points = df.groupby('player2')['p2_score'].sum().reset_index().rename(columns={'player2': 'Player', 'p2_score': 'Points'})
    total_points = pd.concat([p1_points, p2_points]).groupby('Player').sum().reset_index()
    total_points = total_points.sort_values(by="Points", ascending=False)


    p1_points_against = df.groupby('player1')['p2_score'].sum().reset_index().rename(columns={'player1': 'Player', 'p2_score': 'Points'})
    p2_points_against = df.groupby('player2')['p1_score'].sum().reset_index().rename(columns={'player2': 'Player', 'p1_score': 'Points'})
    total_points_against = pd.concat([p1_points_against, p2_points_against]).groupby('Player').sum().reset_index()
    
    st.dataframe(total_points, width=700)

    player_points = total_points.merge(total_points_against, on='Player', suffixes=('_won', '_lost'))
    st.bar_chart(player_points.set_index('Player')[['Points_won', 'Points_lost']], stack=False, width='stretch')
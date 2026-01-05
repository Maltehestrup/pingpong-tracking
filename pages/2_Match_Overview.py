import streamlit as st
import pandas as pd
from helpers import read_data

st.set_page_config(page_title="Match Overview", layout="centered")

st.title("Match Overview")

st.write("Here you can see the history of all matches played. Use the filter below to select specific players.")

# Load data
df = read_data()

if df.empty:
    st.warning("No match data found. Input a new match to get started.")
else:
    # --- Player Filter ---
    all_players = sorted(pd.concat([df['player1'], df['player2']]).unique())
    selected_players = st.multiselect("Filter by Players", options=all_players)

    # --- Data Processing ---
    df['match_date'] = pd.to_datetime(df['match_date']).dt.date
    
    # Filter for matches involving selected players
    if selected_players:
        # Get the match_ids that are relevant to the selected players
        relevant_match_ids = df[df['player1'].isin(selected_players) | df['player2'].isin(selected_players)]['match_id'].unique()
        # Create a dataframe containing only the games from those matches
        filtered_df = df[df['match_id'].isin(relevant_match_ids)]
    else:
        filtered_df = df

    # Get the list of unique matches to iterate over from the filtered data
    unique_matches = filtered_df.drop_duplicates(subset='match_id').sort_values(by='match_date', ascending=False)

    if unique_matches.empty:
        st.info("No matches found for the selected players.")
    else:
        # --- Display Matches ---
        for index, match_info in unique_matches.iterrows():
            match_id = match_info['match_id']
            
            # Get all games for the current match_id from the filtered dataframe
            match_games_df = filtered_df[filtered_df['match_id'] == match_id]
            
            # On-the-fly calculations for this match
            p1 = match_info['player1']
            p2 = match_info['player2']
            game_type = match_info['game_type']
            match_date = match_info['match_date']
            overall_winner = match_games_df['game_winner'].mode()[0]
            p1_wins = match_games_df[match_games_df['game_winner'] == p1].shape[0]
            p2_wins = match_games_df[match_games_df['game_winner'] == p2].shape[0]

            with st.container(border=True):
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.subheader(f"{p1} vs {p2} 🏓")
                    st.write(f"**Winner:** {overall_winner} ({p1_wins} - {p2_wins})")
                with col2:
                    st.write(f"**Date:** {match_date}")
                    st.write(f"**Type:** {game_type}")

                with st.expander("Show Game Details"):
                    game_details = match_games_df[[
                        'game_number',
                        'player1',
                        'p1_score',
                        'p2_score',
                        'player2'
                    ]].rename(columns={
                        'game_number': 'Game',
                        'player1': 'Player 1',
                        'p1_score': 'P1 Score',
                        'p2_score': 'P2 Score',
                        'player2': 'Player 2'
                    }).set_index('Game')
                    
                    st.dataframe(game_details)
                st.write("") # Adds a little space



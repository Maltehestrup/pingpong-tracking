import streamlit as st
import pandas as pd
import uuid
from helpers import read_data, write_data

st.set_page_config(page_title="Input New Match", layout="centered")

st.title("Input New Match")

# --- Password Protection ---
password = st.text_input("Enter password to add a match:", type="password")

if password == st.secrets["app"]["password"]:
    st.success("Authenticated.")
    
    # --- Load Player Data ---
    data = read_data()
    if not data.empty:
        players = sorted(pd.concat([data['player1'], data['player2']]).unique())
    else:
        players = []

    # --- Single Form for Match Input ---
    with st.form("new_match_form", clear_on_submit=True):
        st.subheader("Match Details")
        
        col1, col2 = st.columns(2)
        with col1:
            st.write("**Player 1**")
            p1_from_list = st.selectbox("Select existing player", options=[""] + players, index=0, key="p1_select")
            p1_manual = st.text_input("Or enter new player name", key="p1_manual_name")
        with col2:
            st.write("**Player 2**")
            p2_from_list = st.selectbox("Select existing player", options=[""] + players, index=0, key="p2_select")
            p2_manual = st.text_input("Or enter new player name", key="p2_manual_name")

        st.divider()
        
        final_player1 = p1_manual.strip() if p1_manual.strip() else p1_from_list
        final_player2 = p2_manual.strip() if p2_manual.strip() else p2_from_list

        if final_player1 == "": final_player1 = None
        if final_player2 == "": final_player2 = None

        # --- Score Inputs ---
        num_games = 7
        games_data = []
        
        for i in range(num_games):
            st.markdown(f"**Game {i+1}**")
            score_col1, score_col2 = st.columns(2)
            with score_col1:
                p1_score = st.number_input(f"Score for Player 1", min_value=0, key=f"p1_g{i}", value=None, placeholder="Enter score...")
            with score_col2:
                p2_score = st.number_input(f"Score for Player 2", min_value=0, key=f"p2_g{i}", value=None, placeholder="Enter score...")
            
            games_data.append({'game': i + 1, 'p1_score': p1_score, 'p2_score': p2_score})

        # --- Submission ---
        submitted = st.form_submit_button("Submit Match")

        if submitted:
            if not final_player1 or not final_player2:
                st.warning("Please select or enter names for both players.")
            elif final_player1 == final_player2:
                st.warning("Players cannot play against themselves.")
            else:
                valid_games = [g for g in games_data if g['p1_score'] is not None and g['p2_score'] is not None]

                if not valid_games:
                    st.warning("Please enter scores for at least one game.")
                else:
                    p1_wins = sum(1 for game in valid_games if game['p1_score'] > game['p2_score'])
                    p2_wins = sum(1 for game in valid_games if game['p2_score'] > game['p1_score'])

                    if p1_wins == p2_wins:
                        st.error("The match is a draw based on the games played, which is not allowed. Please check the scores.")
                    else:
                        # --- Infer Game Type based on winner's score ---
                        winner_score = max(p1_wins, p2_wins)
                        if winner_score == 1:
                            game_type = "Best of 1"
                        elif winner_score == 2:
                            game_type = "Best of 3"
                        elif winner_score == 3:
                            game_type = "Best of 5"
                        elif winner_score >= 4: # If they played more, it's at least a best of 7
                            game_type = "Best of 7"
                        else:
                            game_type = "Unknown" # Fallback

                        # --- Data Preparation and Writing ---
                        match_id = str(uuid.uuid4())
                        match_date = pd.to_datetime('now', utc=True).date()

                        records_to_insert = []
                        for game in valid_games:
                            # Determine winner for each specific game
                            game_winner = final_player1 if game['p1_score'] > game['p2_score'] else final_player2
                            
                            records_to_insert.append({
                                'match_id': match_id,
                                'game_number': game['game'],
                                'game_type': game_type,
                                'player1': final_player1,
                                'player2': final_player2,
                                'p1_score': game['p1_score'],
                                'p2_score': game['p2_score'],
                                'match_date': match_date,
                                'game_winner': game_winner, # Store game winner
                            })
                        
                        df_to_write = pd.DataFrame(records_to_insert)
                        
                        if write_data(df_to_write):
                            st.balloons()
                            st.success(f"Match submitted successfully! Inferred as {game_type}.")

elif password:
    st.error("Incorrect password.")

import streamlit as st
import requests
from bs4 import BeautifulSoup
import random

# 🏀 Scrape NBA player stats
def get_player_stats():
    url = "https://www.basketball-reference.com/leagues/NBA_2025_per_game.html"
    res = requests.get(url)
    soup = BeautifulSoup(res.text, 'html.parser')
    table = soup.find('table', {'id': 'per_game_stats'})
    stats = {}
    if table:
        for row in table.tbody.find_all('tr'):
            if row.get('class') and 'thead' in row.get('class'):
                continue
            player_cell = row.find('td', {'data-stat': 'player'})
            if player_cell:
                player_name = player_cell.text.strip()
                ppg = row.find('td', {'data-stat': 'pts_per_g'}).text.strip()
                apg = row.find('td', {'data-stat': 'ast_per_g'}).text.strip()
                rpg = row.find('td', {'data-stat': 'trb_per_g'}).text.strip()
                stats[player_name] = {'PPG': ppg, 'APG': apg, 'RPG': rpg}
    return stats

# 🎮 Sidebar: Game Setup
st.sidebar.header("Game Setup")
num_rounds = st.sidebar.number_input("Number of Rounds", min_value=1, max_value=100, value=6)
num_players = st.sidebar.number_input("Number of Participants", min_value=2, max_value=10, value=4)

# 🧠 Store player names in session state
if 'player_names' not in st.session_state or len(st.session_state.player_names) != num_players:
    st.session_state.player_names = [f"Player {i+1}" for i in range(num_players)]

for i in range(num_players):
    st.session_state.player_names[i] = st.sidebar.text_input(f"Player {i+1} Name", st.session_state.player_names[i])

player_names = st.session_state.player_names

# 📊 Load NBA stats once
if 'player_stats' not in st.session_state:
    st.session_state['player_stats'] = get_player_stats()

# 🧠 Initialize game state safely
if 'game_state' not in st.session_state or set(st.session_state.game_state['budgets'].keys()) != set(player_names):
    st.session_state.game_state = {
        'round': 1,
        'current_bidder_index': 0,
        'budgets': {name: 1000 for name in player_names},
        'drafts': {name: [] for name in player_names},
        'drafted_players': [],
        'skipped_players': [],
        'available_players': list(st.session_state['player_stats'].keys())
    }

st.title("🏀 NBA Draft Bidding Game")

# 🚀 Start Draft Button
if 'draft_started' not in st.session_state:
    if st.button("🚀 Start Draft"):
        st.session_state.draft_started = True
        st.experimental_rerun()

# 🔁 Reset Game Button
if st.button("🔁 Reset Game"):
    for key in ['game_state', 'draft_started']:
        if key in st.session_state:
            del st.session_state[key]
    st.experimental_rerun()

# 🔄 Refresh NBA player pool
if st.button("🔄 Refresh NBA Player Pool"):
    st.session_state['player_stats'] = get_player_stats()
    st.session_state.game_state['available_players'] = list(st.session_state['player_stats'].keys())
    st.experimental_rerun()

# 🎯 Bidding Interface
if st.session_state.get('draft_started'):
    if st.session_state.game_state['round'] <= num_rounds:
        st.markdown(f"## 🔥 Round {st.session_state.game_state['round']}")

        available = [p for p in st.session_state.game_state['available_players']
                     if p not in st.session_state.game_state['drafted_players']
                     and p not in st.session_state.game_state['skipped_players']]

        if available:
            current_nba_player = random.choice(available)
            st.session_state.current_nba_player = current_nba_player  # store for rerun

            stats = st.session_state['player_stats'].get(current_nba_player, {})
            st.markdown(f"### 🏀 NBA Player: **{current_nba_player}**")
            st.write(f"**PPG:** {stats.get('PPG', 'N/A')} | **APG:** {stats.get('APG', 'N/A')} | **RPG:** {stats.get('RPG', 'N/A')}")

            final_bid = st.number_input("💸 Final Bid Amount", min_value=0, max_value=1000, step=10)
            winning_bidder = st.selectbox("🏆 Winning Bidder", player_names + ["Skip"])

            if st.button("✅ Submit Bid"):
                if winning_bidder != "Skip":
                    st.session_state.game_state['budgets'][winning_bidder] -= final_bid
                    st.session_state.game_state['drafts'][winning_bidder].append(current_nba_player)
                    st.session_state.game_state['drafted_players'].append(current_nba_player)
                else:
                    st.session_state.game_state['skipped_players'].append(current_nba_player)

                st.session_state.game_state['round'] += 1
                st.session_state.game_state['current_bidder_index'] = (
                    st.session_state.game_state['current_bidder_index'] + 1
                ) % num_players
                st.experimental_rerun()
        else:
            st.warning("No more available NBA players.")
    else:
        st.success("🏁 Draft Complete!")

# 📋 Live Draft Board
st.markdown("## 📊 Live Draft Board")

cols = st.columns(num_players)
for i, name in enumerate(player_names):
    with cols[i]:
        st.subheader(name)
        st.write(f"💰 Budget: ${st.session_state.game_state['budgets'][name]}")
        drafted = st.session_state.game_state['drafts'][name]
        if drafted:
            for player in drafted:
                stats = st.session_state['player_stats'].get(player, {})
                st.write(f"- {player} ({stats.get('PPG', 'N/A')} PPG, {stats.get('APG', 'N/A')} APG, {stats.get('RPG', 'N/A')} RPG)")
        else:
            st.write("No players drafted yet.")

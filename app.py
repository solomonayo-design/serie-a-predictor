import streamlit as st
import requests
import math
from datetime import datetime

st.set_page_config(page_title="Football Predictor", page_icon="⚽", layout="wide")

st.title("⚽ Football Predictor")
st.caption("AI-powered match predictions using Poisson model")

LEAGUES = {
    "Premier League": "PL",
    "Serie A": "SA",
    "La Liga": "PD",
    "Bundesliga": "BL1",
    "Ligue 1": "FL1",
}

league_name = st.sidebar.selectbox("Select League", list(LEAGUES.keys()))
league_code = LEAGUES[league_name]
season = st.sidebar.selectbox("Season", [2026, 2025, 2024])

API_KEY = st.secrets.get("FOOTBALL_DATA_API_KEY", "")
HEADERS = {"X-Auth-Token": API_KEY} if API_KEY else {}

@st.cache_data(ttl=3600)
def get_matches(code, season):
    if not API_KEY:
        return []
    url = f"https://api.football-data.org/v4/competitions/{code}/matches?season={season}"
    r = requests.get(url, headers=HEADERS, timeout=20)
    if r.status_code != 200:
        return []
    return r.json().get("matches", [])

@st.cache_data(ttl=3600)
def get_table(code, season):
    if not API_KEY:
        return []
    url = f"https://api.football-data.org/v4/competitions/{code}/standings?season={season}"
    r = requests.get(url, headers=HEADERS, timeout=20)
    if r.status_code != 200:
        return []
    data = r.json().get("standings", [])
    return data[0].get("table", []) if data else []

def poisson(k, lam):
    return math.exp(-lam) * lam**k / math.factorial(k)

def predict(home, away, table):
    stats = {row["team"]["name"]: row for row in table}

    def strength(team, home_team=True):
        row = stats.get(team)
        if not row or row["playedGames"] == 0:
            return 1.35 if home_team else 1.10
        gf = row["goalsFor"] / row["playedGames"]
        ga = row["goalsAgainst"] / row["playedGames"]
        return max(0.3, (gf + (1.6 - ga)) / 2)

    home_xg = strength(home, True) * 1.15
    away_xg = strength(away, False) * 0.95

    home_win = draw = away_win = over25 = btts = 0
    best_score, best_prob = (0, 0), 0

    for h in range(7):
        for a in range(7):
            p = poisson(h, home_xg) * poisson(a, away_xg)
            if h > a: home_win += p
            elif h == a: draw += p
            else: away_win += p
            if h + a > 2.5: over25 += p
            if h > 0 and a > 0: btts += p
            if p > best_prob:
                best_prob, best_score = p, (h, a)

    return {
        "score": best_score,
        "home_win": home_win * 100,
        "draw": draw * 100,
        "away_win": away_win * 100,
        "over25": over25 * 100,
        "btts": btts * 100,
        "home_xg": home_xg,
        "away_xg": away_xg,
    }

matches = get_matches(league_code, season)
table = get_table(league_code, season)

# Demo fixtures if API key no dey / API fail
if not matches:
    matches = [
        {"id": 1, "utcDate": "2026-12-29T20:00:00Z", "status": "TIMED",
         "homeTeam": {"name": "Hull City"}, "awayTeam": {"name": "Leeds United"}},
        {"id": 2, "utcDate": "2026-12-30T19:30:00Z", "status": "TIMED",
         "homeTeam": {"name": "Fulham"}, "awayTeam": {"name": "Arsenal"}},
        {"id": 3, "utcDate": "2026-12-30T20:15:00Z", "status": "TIMED",
         "homeTeam": {"name": "Aston Villa"}, "awayTeam": {"name": "Liverpool"}},
    ]

tab1, tab2 = st.tabs(["📅 Fixtures & Predict", "🏆 League Table"])

with tab1:
    st.subheader(f"{league_name} Fixtures")

    upcoming = [m for m in matches if m["status"] in ("SCHEDULED", "TIMED")]
    show = upcoming[:30] if upcoming else matches[:30]

    for match in show:
        home = match["homeTeam"]["name"]
        away = match["awayTeam"]["name"]
        date = match["utcDate"][:10]

        try:
            nice_date = datetime.strptime(date, "%Y-%m-%d").strftime("%a %d %b %Y")
        except:
            nice_date = date

        with st.container(border=True):
            col1, col2 = st.columns([4, 1])

            with col1:
                # NO SCORE HERE - only vs
                st.markdown(f"### {home} vs {away}")
                st.caption(f"📅 {nice_date} • {match['status']}")

            with col2:
                clicked = st.button("Predict Match", key=f"predict_{match['id']}")

            # Score shows ONLY after Predict is pressed
            if clicked:
                result = predict(home, away, table)
                h, a = result["score"]

                st.divider()
                st.markdown(f"## 🎯 Predicted Score: {home} {h} - {a} {away}")

                c1, c2, c3 = st.columns(3)
                c1.metric(f"{home} Win", f"{result['home_win']:.0f}%")
                c2.metric("Draw", f"{result['draw']:.0f}%")
                c3.metric(f"{away} Win", f"{result['away_win']:.0f}%")

                c4, c5, c6 = st.columns(3)
                c4.metric("Over 2.5 Goals", f"{result['over25']:.0f}%")
                c5.metric("BTTS", f"{result['btts']:.0f}%")
                c6.metric("Expected Goals", f"{result['home_xg']:.2f} - {result['away_xg']:.2f}")

with tab2:
    st.subheader(f"{league_name} Table")
    if table:
        for row in table:
            st.write(
                f"{row['position']}. {row['team']['name']} - "
                f"{row['points']} pts ({row['won']}W {row['draw']}D {row['lost']}L)"
            )
    else:
        st.info("League table no load. Check your API key for Streamlit Secrets.")

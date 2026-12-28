import streamlit as st
import math
import random

st.set_page_config(page_title="Serie A Predictor", page_icon="⚽")
st.title("⚽ Serie A Predictor")
st.write("Pick two teams, I go predict the score.")

teams = {
    "Inter": 92, "Napoli": 90, "Juventus": 88, "AC Milan": 87,
    "Atalanta": 86, "Roma": 85, "Lazio": 84, "Bologna": 83,
    "Fiorentina": 82, "Torino": 78, "Udinese": 77, "Genoa": 76,
    "Como": 76, "Cagliari": 74, "Parma": 74, "Verona": 73,
    "Lecce": 72, "Empoli": 71, "Venezia": 70, "Monza": 69,
}

home = st.selectbox("Home Team", list(teams.keys()))
away = st.selectbox("Away Team", list(teams.keys()), index=1)

def expected_goals(team, opponent, is_home):
    base = 1.35
    diff = (teams[team] - teams[opponent]) / 20
    home_bonus = 0.25 if is_home else 0
    return max(0.2, base + diff + home_bonus)

def poisson(lam, k):
    return (lam ** k * math.exp(-lam)) / math.factorial(k)

if st.button("Predict Match"):
    if home == away:
        st.warning("Pick two different teams abeg 😂")
    else:
        home_xg = expected_goals(home, away, True)
        away_xg = expected_goals(away, home, False)

        home_win = draw = away_win = 0
        best_score, best_prob = (0, 0), 0

        for h in range(7):
            for a in range(7):
                p = poisson(home_xg, h) * poisson(away_xg, a)
                if h > a: home_win += p
                elif h == a: draw += p
                else: away_win += p
                if p > best_prob:
                    best_prob, best_score = p, (h, a)

        st.subheader(f"Predicted Score: {home} {best_score[0]} - {best_score[1]} {away}")
        st.write(f"**{home} win:** {home_win*100:.1f}%")
        st.write(f"**Draw:** {draw*100:.1f}%")
        st.write(f"**{away} win:** {away_win*100:.1f}%")
        st.write(f"Expected goals: {home} {home_xg:.2f} vs {away} {away_xg:.2f}")

        if home_win > away_win and home_win > draw:
            st.success(f"Prediction: {home} to win ✅")
        elif away_win > home_win and away_win > draw:
            st.success(f"Prediction: {away} to win ✅")
        else:
            st.success("Prediction: Draw 🤝")

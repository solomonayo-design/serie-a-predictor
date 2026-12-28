import streamlit as st
import math

st.set_page_config(page_title="Serie A Predictor", page_icon="⚽", layout="centered")

st.markdown("""
<style>
.stApp { background: linear-gradient(135deg, #0f2027, #203a43, #2c5364); color: white; }
h1, h2, h3, p, label { color: white !important; text-align: center; }
.score-box {
    background: rgba(255,255,255,0.12);
    border: 1px solid rgba(255,255,255,0.3);
    border-radius: 20px;
    padding: 25px;
    text-align: center;
    margin: 20px 0;
}
.score { font-size: 52px; font-weight: bold; }
div.stButton > button {
    width: 100%; height: 55px; font-size: 20px; font-weight: bold;
    border-radius: 14px; background: #00c853; color: white; border: none;
}
</style>
""", unsafe_allow_html=True)

st.title("⚽ Serie A Predictor")
st.write("Select two teams and get an instant match prediction.")

teams = {
    "Inter": 92, "Napoli": 90, "Juventus": 88, "AC Milan": 87,
    "Atalanta": 86, "Roma": 85, "Lazio": 84, "Bologna": 83,
    "Fiorentina": 82, "Torino": 78, "Udinese": 77, "Genoa": 76,
    "Como": 76, "Cagliari": 74, "Parma": 74, "Verona": 73,
    "Lecce": 72, "Empoli": 71, "Venezia": 70, "Monza": 69,
}

col1, col2 = st.columns(2)
with col1:
    home = st.selectbox("🏠 Home Team", list(teams.keys()))
with col2:
    away = st.selectbox("✈️ Away Team", list(teams.keys()), index=1)

def expected_goals(team, opponent, is_home):
    diff = (teams[team] - teams[opponent]) / 20
    return max(0.2, 1.35 + diff + (0.25 if is_home else 0))

def poisson(lam, k):
    return (lam ** k * math.exp(-lam)) / math.factorial(k)

if st.button("🔮 Predict Match"):
    if home == away:
        st.warning("Please select two different teams.")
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

        st.markdown(f"""
        <div class="score-box">
            <div>{home} vs {away}</div>
            <div class="score">{best_score[0]} - {best_score[1]}</div>
            <div>Predicted Score</div>
        </div>
        """, unsafe_allow_html=True)

        c1, c2, c3 = st.columns(3)
        c1.metric(f"{home} Win", f"{home_win*100:.1f}%")
        c2.metric("Draw", f"{draw*100:.1f}%")
        c3.metric(f"{away} Win", f"{away_win*100:.1f}%")

        st.write(f"**{home}**")
        st.progress(home_win)
        st.write("**Draw**")
        st.progress(draw)
        st.write(f"**{away}**")
        st.progress(away_win)

        st.info(f"Expected goals: {home} {home_xg:.2f} vs {away} {away_xg:.2f}")

        if home_win > away_win and home_win > draw:
            st.success(f"✅ Prediction: {home} to win")
        elif away_win > home_win and away_win > draw:
            st.success(f"✅ Prediction: {away} to win")
        else:
            st.success("🤝 Prediction: Draw")

import streamlit as st
import math
import pandas as pd

st.set_page_config(page_title="Serie A Predictor", page_icon="⚽", layout="centered")

st.markdown("""
<style>
.stApp { background: linear-gradient(135deg, #0f2027, #203a43, #2c5364); }
h1, h2, h3, p, label { color: white !important; text-align: center; }
.score-box { background: rgba(255,255,255,0.12); border: 1px solid rgba(255,255,255,0.3);
    border-radius: 20px; padding: 25px; text-align: center; margin: 20px 0; color: white; }
.score { font-size: 52px; font-weight: bold; }
div.stButton > button { width: 100%; height: 55px; font-size: 20px; font-weight: bold;
    border-radius: 14px; background: #00c853; color: white; border: none; }
</style>
""", unsafe_allow_html=True)

st.title("⚽ Serie A Predictor")
st.write("Fixtures, exact scores, and Over/Under predictions.")

teams = {
    "Inter": 92, "Napoli": 90, "Juventus": 88, "AC Milan": 87,
    "Atalanta": 86, "Roma": 85, "Lazio": 84, "Bologna": 83,
    "Fiorentina": 82, "Torino": 78, "Udinese": 77, "Genoa": 76,
    "Como": 76, "Cagliari": 74, "Parma": 74, "Verona": 73,
    "Lecce": 72, "Empoli": 71, "Venezia": 70, "Monza": 69,
}

fixtures = [
    ("Inter", "Napoli"), ("Juventus", "AC Milan"), ("Atalanta", "Roma"),
    ("Lazio", "Bologna"), ("Fiorentina", "Torino"), ("Udinese", "Genoa"),
    ("Como", "Cagliari"), ("Parma", "Verona"), ("Lecce", "Empoli"),
    ("Venezia", "Monza"),
]

def expected_goals(team, opponent, is_home):
    diff = (teams[team] - teams[opponent]) / 20
    return max(0.2, 1.35 + diff + (0.25 if is_home else 0))

def poisson(lam, k):
    return (lam ** k * math.exp(-lam)) / math.factorial(k)

def predict(home, away):
    home_xg = expected_goals(home, away, True)
    away_xg = expected_goals(away, home, False)
    home_win = draw = away_win = btts = 0
    over = {1.5: 0, 2.5: 0, 3.5: 0}
    scores = []
    for h in range(8):
        for a in range(8):
            p = poisson(home_xg, h) * poisson(away_xg, a)
            scores.append((f"{h} - {a}", p))
            if h > a: home_win += p
            elif h == a: draw += p
            else: away_win += p
            if h > 0 and a > 0: btts += p
            for line in over:
                if h + a > line: over[line] += p
    scores.sort(key=lambda x: x[1], reverse=True)
    return home_xg, away_xg, home_win, draw, away_win, btts, over, scores[:5]

st.subheader("📅 Match Fixtures")
fixture_rows = []
for home, away in fixtures:
    _, _, hw, dr, aw, _, over, top = predict(home, away)
    fixture_rows.append({
        "Home": home, "Away": away, "Prediction": top[0][0],
        "Home Win %": round(hw*100, 1), "Draw %": round(dr*100, 1),
        "Away Win %": round(aw*100, 1), "Over 2.5 %": round(over[2.5]*100, 1),
    })
st.dataframe(pd.DataFrame(fixture_rows), use_container_width=True, hide_index=True)

st.subheader("🔮 Predict a Match")
col1, col2 = st.columns(2)
with col1:
    home = st.selectbox("🏠 Home Team", list(teams.keys()))
with col2:
    away = st.selectbox("✈️ Away Team", list(teams.keys()), index=1)

if st.button("Predict Match"):
    if home == away:
        st.warning("Please select two different teams.")
    else:
        home_xg, away_xg, hw, dr, aw, btts, over, top5 = predict(home, away)

        st.markdown(f"""
        <div class="score-box">
            <div>{home} vs {away}</div>
            <div class="score">{top5[0][0]}</div>
            <div>Most Likely Score</div>
        </div>
        """, unsafe_allow_html=True)

        c1, c2, c3 = st.columns(3)
        c1.metric(f"{home} Win", f"{hw*100:.1f}%")
        c2.metric("Draw", f"{dr*100:.1f}%")
        c3.metric(f"{away} Win", f"{aw*100:.1f}%")

        st.subheader("🎯 Top 5 Exact Scores")
        score_df = pd.DataFrame([
            {"Rank": i+1, "Exact Score": score, "Probability %": round(p*100, 2)}
            for i, (score, p) in enumerate(top5)
        ])
        st.dataframe(score_df, use_container_width=True, hide_index=True)

        st.subheader("📊 Over / Under")
        ou_rows = []
        for line in [1.5, 2.5, 3.5]:
            ou_rows.append({
                "Market": f"Goals {line}",
                "Over %": round(over[line]*100, 1),
                "Under %": round((1-over[line])*100, 1),
                "Tip": f"Over {line}" if over[line] > 0.5 else f"Under {line}",
            })
        st.dataframe(pd.DataFrame(ou_rows), use_container_width=True, hide_index=True)

        c1, c2 = st.columns(2)
        c1.metric("Both Teams To Score", f"{btts*100:.1f}%")
        c2.metric("Expected Goals", f"{home_xg:.2f} - {away_xg:.2f}")

        if hw > aw and hw > dr:
            st.success(f"✅ Main Prediction: {home} to win")
        elif aw > hw and aw > dr:
            st.success(f"✅ Main Prediction: {away} to win")
        else:
            st.success("🤝 Main Prediction: Draw")

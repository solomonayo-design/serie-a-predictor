import streamlit as st

st.title("⚽ Serie A Predictor")
st.write("Pick two teams make we predict the match")

teams = {
    "Inter": 90,
    "Napoli": 88,
    "Juventus": 87,
    "AC Milan": 86,
    "Atalanta": 85,
    "Roma": 84,
    "Lazio": 83,
    "Bologna": 82,
    "Fiorentina": 81,
    "Torino": 78,
}

home = st.selectbox("Home Team", list(teams.keys()))
away = st.selectbox("Away Team", list(teams.keys()), index=1)

if st.button("Predict"):
    if home == away:
        st.warning("Pick two different teams")
    else:
        home_power = teams[home] + 3
        away_power = teams[away]
        total = home_power + away_power

        st.success(f"{home} win chance: {home_power/total*100:.0f}%")
        st.info(f"Draw chance: 25%")
        st.error(f"{away} win chance: {away_power/total*100:.0f}%")

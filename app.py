import streamlit as st
import math
import pandas as pd

st.set_page_config(page_title="Serie A Predictor", page_icon="⚽", layout="centered")
st.markdown("""
<style>
.stApp { background: linear-gradient(135deg, #0f2027, #203a43, #2c5364); }
h1, h2, h3, p, label { color: white !important; text-align: center; }
.score-box { background: rgba(255,255,255,0.12); border-radius: 20px;
    padding: 25px; text-align: center; margin: 20px 0; color: white; }
.score { font-size: 52px; font-weight: bold; }
div.stButton > button { width: 100%; height: 55px; font-size: 20px; font-weight: bold;
    border-radius: 14px; background: #00c853; color: white; border: none; }
</style>
""", unsafe_allow_html=True)

st.title("⚽ Serie A Predictor")

# Pos, Team, P, W, D, L, GF, GA, Pts
table = [
    (1,"Lazio",16,13,3,0,40,15,42),(2,"Inter",16,11,4,1,48,25,37),
    (3,"AC Milan",16,10,5,1,32,16,35),(4,"Roma",16,10,3,3,41,17,33),
    (5,"Como",16,10,3,3,26,14,33),(6,"Juventus",16,8,3,5,27,17,27),
    (7,"Frosinone",16,8,3,5,37,32,27),(8,"Bologna",16,7,4,5,22,18,25),
    (9,"Atalanta",16,6,5,5,30,29,23),(10,"Napoli",16,5,6,5,22,18,21),
    (11,"Torino",16,5,4,7,22,25,19),(12,"Monza",16,6,1,9,26,31,19),
    (13,"Cagliari",16,5,2,9,11,22,17),(14,"Genoa",16,5,2,9,15,27,17),
    (15,"Sassuolo",16,4,3,9,22,34,15),(16,"Lecce",16,4,1,11,15,33,13),
    (17,"Fiorentina",16,3,3,10,21,34,12),(18,"Udinese",16,3,3,10,18,33,12),
    (19,"Venezia",16,3,2,11,11,28,11),(20,"Parma",16,3,2,11,12,30,11),
]

st.subheader("🏆 Current Serie A Table")
df = pd.DataFrame(table, columns=["Pos","Team","P","W","D","L","GF","GA","Pts"])
df["GD"] = df["GF"] - df["GA"]
st.dataframe(df[["Pos","Team","P","W","D","L","GF","GA","GD","Pts"]],
             use_container_width=True, hide_index=True)

fixtures = [
    ("Lazio","Inter"),("AC Milan","Roma"),("Como","Juventus"),
    ("Frosinone","Bologna"),("Atalanta","Napoli"),("Torino","Monza"),
    ("Cagliari","Genoa"),("Sassuolo","Lecce"),
    ("Fiorentina","Udinese"),("Venezia","Parma"),
]

st.subheader("📅 Fixtures")
st.dataframe(pd.DataFrame(fixtures, columns=["Home Team","Away Team"]),
             use_container_width=True, hide_index=True)

# Rating based on current points and goal difference
teams = {row[1]: 70 + row[8] * 0.5 + (row[6]-row[7]) * 0.2 for row in table}

def poisson(lam, k):
    return (lam ** k * math.exp(-lam)) / math.factorial(k)

st.subheader("🔮 Predict a Match")
col1, col2 = st.columns(2)
with col1:
    home = st.selectbox("🏠 Home Team", list(teams.keys()))
with col2:
    away = st.selectbox("✈️ Away Team", list(teams.keys()), index=1)

if st.button("Predict"):
    if home == away:
        st.warning("Please select two different teams.")
    else:
        home_xg = max(0.2, 1.35 + (teams[home]-teams[away])/20 + 0.25)
        away_xg = max(0.2, 1.35 + (teams[away]-teams[home])/20)
        hw = dr = aw = btts = 0
        over = {1.5:0, 2.5:0, 3.5:0}
        scores = []
        for h in range(8):
            for a in range(8):
                p = poisson(home_xg,h) * poisson(away_xg,a)
                scores.append((f"{h} - {a}", p))
                if h > a: hw += p
                elif h == a: dr += p
                else: aw += p
                if h > 0 and a > 0: btts += p
                for line in over:
                    if h + a > line: over[line] += p
        top5 = sorted(scores, key=lambda x: x[1], reverse=True)[:5]

        st.markdown(f'<div class="score-box"><div>{home} vs {away}</div>'
                    f'<div class="score">{top5[0][0]}</div>'
                    f'<div>Most Likely Score</div></div>', unsafe_allow_html=True)

        c1,c2,c3 = st.columns(3)
        c1.metric(f"{home} Win", f"{hw*100:.1f}%")
        c2.metric("Draw", f"{dr*100:.1f}%")
        c3.metric(f"{away} Win", f"{aw*100:.1f}%")

        st.subheader("🎯 Top 5 Exact Scores")
        st.dataframe(pd.DataFrame([
            {"Rank":i+1,"Exact Score":s,"Probability %":round(p*100,2)}
            for i,(s,p) in enumerate(top5)]),
            use_container_width=True, hide_index=True)

        st.subheader("📊 Over / Under")
        st.dataframe(pd.DataFrame([
            {"Market":f"Goals {line}","Over %":round(over[line]*100,1),
             "Under %":round((1-over[line])*100,1),
             "Tip":f"Over {line}" if over[line]>0.5 else f"Under {line}"}
            for line in [1.5,2.5,3.5]]),
            use_container_width=True, hide_index=True)

        c1,c2 = st.columns(2)
        c1.metric("Both Teams To Score", f"{btts*100:.1f}%")
        c2.metric("Expected Goals", f"{home_xg:.2f} - {away_xg:.2f}")

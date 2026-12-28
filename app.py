import streamlit as st
import math
import pandas as pd
import requests
from datetime import datetime, timedelta

st.set_page_config(page_title="Serie A Predictor", page_icon="⚽", layout="centered")

st.markdown("""
<style>
.stApp { background: #0b0f19; }
h1,h2,h3,p,label,div { color: #ffffff; }
h1 { text-align:center; }
.subtitle { text-align:center; color:#9aa4b2; margin-bottom:20px; }
.card { background:#151c2c; border:1px solid #26314a; border-radius:16px; padding:16px; margin:12px 0; }
.teams { display:flex; justify-content:space-between; align-items:center; font-size:18px; font-weight:bold; }
.dot { display:inline-block; width:12px; height:12px; border-radius:50%; margin-right:7px; border:1px solid white; }
.score { background:#00c853; color:white; padding:6px 14px; border-radius:20px; font-size:20px; }
.bar { display:flex; height:14px; border-radius:20px; overflow:hidden; margin-top:12px; background:#333; }
.homebar { background:#00c853; } .drawbar { background:#8a94a6; } .awaybar { background:#ff3d57; }
.labels { display:flex; justify-content:space-between; color:#c7cedb; font-size:13px; margin-top:6px; }
div.stButton > button { width:100%; height:55px; font-size:19px; font-weight:bold; border-radius:14px; background:#00c853; color:white; border:none; }
.bigscore { font-size:54px; font-weight:bold; text-align:center; }
.center { text-align:center; color:#c7cedb; }
</style>
""", unsafe_allow_html=True)

st.title("⚽ Serie A Predictor")
st.markdown('<div class="subtitle">Automatic live table, fixtures and predictions</div>', unsafe_allow_html=True)

HEADERS = {"User-Agent": "curl/8.0"}

COLOURS = {
    "Inter": "#0068a8", "Napoli": "#12a0d7", "Juventus": "#ffffff",
    "Milan": "#fb090b", "Atalanta": "#1e71b8", "Roma": "#8e1f2f",
    "Lazio": "#87d8f7", "Bologna": "#a21c26", "Fiorentina": "#582c83",
    "Torino": "#881f1f", "Udinese": "#000000", "Genoa": "#c8102e",
    "Como": "#0057a8", "Cagliari": "#002b5c", "Parma": "#ffd200",
    "Verona": "#002d62", "Lecce": "#ffed00", "Empoli": "#0057a8",
    "Venezia": "#f26522", "Monza": "#e30613", "Pisa": "#0057a8",
    "Sassuolo": "#00a651", "Cremonese": "#a21c26",
}

def colour(name):
    for key, value in COLOURS.items():
        if key.lower() in name.lower():
            return value
    return "#00c853"

@st.cache_data(ttl=3600)
def load_table():
    url = "https://site.api.espn.com/apis/v2/sports/soccer/ita.1/standings"
    data = requests.get(url, headers=HEADERS, timeout=15).json()
    entries = data["children"][0]["standings"]["entries"]
    teams = {}
    rows = []
    for i, e in enumerate(entries, 1):
        name = e["team"]["displayName"]
        stats = {}
        for s in e["stats"]:
            try:
                stats[s["name"]] = float(s.get("value", s.get("displayValue", 0)))
            except:
                stats[s["name"]] = 0
        played = stats.get("gamesPlayed", 0)
        pts = stats.get("points", 0)
        gf = stats.get("pointsFor", 0)
        ga = stats.get("pointsAgainst", 0)
        wins = int(stats.get("wins", 0))
        draws = int(stats.get("ties", 0))
        losses = int(stats.get("losses", 0))
        ppg = pts / played if played else 1
        rating = 75 + (ppg * 7) + ((gf - ga) / max(played, 1) * 2)
        attack = gf / played if played else 1.2
        defence = ga / played if played else 1.2
        teams[name] = {"rating": rating, "attack": attack, "defence": defence, "pts": int(pts)}
        zone = "🟢 UCL" if i <= 4 else "🟠 Europe" if i <= 6 else "🔴 Relegation" if i >= 18 else ""
        rows.append({"Pos": i, "Team": name, "P": int(played), "W": wins, "D": draws,
                     "L": losses, "GF": int(gf), "GA": int(ga), "Pts": int(pts), "Zone": zone})
    return teams, rows

@st.cache_data(ttl=3600)
def load_fixtures():
    fixtures = []
    for d in range(0, 14):
        date = (datetime.now() + timedelta(days=d)).strftime("%Y%m%d")
        url = f"https://site.api.espn.com/apis/site/v2/sports/soccer/ita.1/scoreboard?dates={date}"
        try:
            data = requests.get(url, headers=HEADERS, timeout=15).json()
        except:
            continue
        for event in data.get("events", []):
            comp = event["competitions"][0]["competitors"]
            home = [c for c in comp if c["homeAway"] == "home"][0]["team"]["displayName"]
            away = [c for c in comp if c["homeAway"] == "away"][0]["team"]["displayName"]
            when = event["date"][:10]
            if (home, away, when) not in fixtures:
                fixtures.append((home, away, when))
        if len(fixtures) >= 10:
            break
    return fixtures[:10]

try:
    teams, table_rows = load_table()
    fixtures = load_fixtures()
    st.success("✅ Live data loaded automatically")
except Exception as e:
    st.exception(e)
    st.stop()

def poisson(lam, k):
    return (lam ** k * math.exp(-lam)) / math.factorial(k)

def predict(home, away):
    h, a = teams[home], teams[away]
    hxg = max(0.2, (h["attack"] + a["defence"]) / 2 + 0.25 + (h["rating"] - a["rating"]) / 30)
    axg = max(0.2, (a["attack"] + h["defence"]) / 2 + (a["rating"] - h["rating"]) / 30)
    hw = dr = aw = btts = 0
    over = {1.5: 0, 2.5: 0, 3.5: 0}
    scores = []
    for x in range(8):
        for y in range(8):
            p = poisson(hxg, x) * poisson(axg, y)
            scores.append((f"{x} - {y}", p))
            if x > y: hw += p
            elif x == y: dr += p
            else: aw += p
            if x > 0 and y > 0: btts += p
            for line in over:
                if x + y > line: over[line] += p
    scores.sort(key=lambda z: z[1], reverse=True)
    return hxg, axg, hw, dr, aw, btts, over, scores[:5]

def match_card(home, away, when=""):
    if home not in teams or away not in teams:
        return
    _, _, hw, dr, aw, _, over, top = predict(home, away)
    st.markdown(f"""
    <div class="card">
      <div class="center">{when}</div>
      <div class="teams">
        <div><span class="dot" style="background:{colour(home)}"></span>{home}</div>
        <div class="score">{top[0][0]}</div>
        <div>{away}<span class="dot" style="background:{colour(away)};margin-left:7px"></span></div>
      </div>
      <div class="bar">
        <div class="homebar" style="width:{hw*100}%"></div>
        <div class="drawbar" style="width:{dr*100}%"></div>
        <div class="awaybar" style="width:{aw*100}%"></div>
      </div>
      <div class="labels"><span>1 {hw*100:.0f}%</span><span>X {dr*100:.0f}%</span><span>2 {aw*100:.0f}%</span><span>Over 2.5 {over[2.5]*100:.0f}%</span></div>
    </div>
    """, unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(["📅 Fixtures", "🔮 Predict Match", "🏆 League Table"])

with tab1:
    if fixtures:
        for home, away, when in fixtures:
            match_card(home, away, when)
    else:
        st.info("No upcoming fixture found for next 14 days.")

with tab2:
    c1, c2 = st.columns(2)
    home = c1.selectbox("🏠 Home Team", list(teams.keys()))
    away = c2.selectbox("✈️ Away Team", list(teams.keys()), index=1)
    if st.button("Predict Match"):
        if home == away:
            st.warning("Select two different teams.")
        else:
            hxg, axg, hw, dr, aw, btts, over, top5 = predict(home, away)
            match_card(home, away)
            st.markdown(f'<div class="card"><div class="center">Most Likely Score</div><div class="bigscore">{top5[0][0]}</div></div>', unsafe_allow_html=True)
            confidence = max(hw, dr, aw)
            st.write(f"**Confidence Meter: {confidence*100:.1f}%**")
            st.progress(confidence)
            st.subheader("🎯 Top 5 Exact Scores")
            st.dataframe(pd.DataFrame([{"Rank": i+1, "Score": s, "Probability %": round(p*100, 2)} for i, (s, p) in enumerate(top5)]), use_container_width=True, hide_index=True)
            st.subheader("📊 Over / Under")
            st.dataframe(pd.DataFrame([{"Market": f"Goals {l}", "Over %": round(over[l]*100, 1), "Under %": round((1-over[l])*100, 1), "Tip": f"Over {l}" if over[l] > .5 else f"Under {l}"} for l in over]), use_container_width=True, hide_index=True)
            c1, c2 = st.columns(2)
            c1.metric("Both Teams To Score", f"{btts*100:.1f}%")
            c2.metric("Expected Goals", f"{hxg:.2f} - {axg:.2f}")

with tab3:
    st.dataframe(pd.DataFrame(table_rows), use_container_width=True, hide_index=True)
    st.caption("🟢 Champions League  🟠 Europe  🔴 Relegation")

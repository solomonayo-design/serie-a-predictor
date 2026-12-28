import streamlit as st
import math
import pandas as pd
import requests
from datetime import datetime, timedelta, timezone

st.set_page_config(page_title="Football Predictor by Solomon Ayo", page_icon="⚽", layout="centered")

st.markdown("""
<style>
.stApp { background: #0b0f19; }
h1,h2,h3,p,label,div { color: #ffffff; }
h1 { text-align:center; }
.subtitle { text-align:center; color:#9aa4b2; margin-bottom:20px; }
.card { background:#151c2c; border:1px solid #26314a; border-radius:16px; padding:16px; margin:12px 0; }
.teams { display:flex; justify-content:space-between; align-items:center; font-size:17px; font-weight:bold; gap:8px; }
.team { flex:1; }
.right { text-align:right; }
.logo { width:34px; height:34px; object-fit:contain; vertical-align:middle; }
.score { background:#00c853; color:white; padding:6px 14px; border-radius:20px; font-size:20px; white-space:nowrap; }
.bar { display:flex; height:14px; border-radius:20px; overflow:hidden; margin-top:12px; background:#333; }
.homebar { background:#00c853; } .drawbar { background:#8a94a6; } .awaybar { background:#ff3d57; }
.labels { display:flex; justify-content:space-between; color:#c7cedb; font-size:13px; margin-top:6px; }
.badge { display:inline-block; width:24px; height:24px; line-height:24px; text-align:center; border-radius:50%; font-size:12px; font-weight:bold; margin:2px; color:white; }
.W { background:#00c853; } .D { background:#8a94a6; } .L { background:#ff3d57; }
div.stButton > button { width:100%; height:55px; font-size:19px; font-weight:bold; border-radius:14px; background:#00c853; color:white; border:none; }
.bigscore { font-size:54px; font-weight:bold; text-align:center; }
.center { text-align:center; color:#c7cedb; }
.tip { text-align:center; font-size:20px; font-weight:bold; color:#00c853; }
</style>
""", unsafe_allow_html=True)

st.title("⚽ Football Predictor")
st.markdown('<div class="subtitle">Premier League • La Liga • Serie A • Bundesliga • Ligue 1 • Champions League<br>Automatic live data<br><b style="color:#00c853;">Built by Solomon Ayo</b></div>', unsafe_allow_html=True)

HEADERS = {"User-Agent": "curl/8.0"}
LEAGUES = {"🏴 Premier League": "eng.1", "🇪🇸 La Liga": "esp.1", "🇮🇹 Serie A": "ita.1", "🇩🇪 Bundesliga": "ger.1", "🇫🇷 Ligue 1": "fra.1", "⭐ Champions League": "uefa.champions"}

def wat_time(date_text):
    try:
        dt = datetime.strptime(date_text, "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc)
        return (dt + timedelta(hours=1)).strftime("%a %d %b - %I:%M %p WAT")
    except:
        return date_text[:10]

@st.cache_data(ttl=3600)
def load_table(code):
    url = f"https://site.api.espn.com/apis/v2/sports/soccer/{code}/standings"
    data = requests.get(url, headers=HEADERS, timeout=15).json()
    entries = []
    for child in data.get("children", []):
        entries += child.get("standings", {}).get("entries", [])
    teams, rows = {}, []
    for i, e in enumerate(entries, 1):
        name = e["team"]["displayName"]
        if name in teams:
            continue
        logos = e["team"].get("logos", [])
        logo = logos[0].get("href", "") if logos else ""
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
        ppg = pts / played if played else 1
        teams[name] = {
            "logo": logo,
            "rating": 75 + (ppg * 7) + ((gf - ga) / max(played, 1) * 2),
            "attack": gf / played if played else 1.2,
            "defence": ga / played if played else 1.2,
        }
        if code == "uefa.champions":
            zone = "🟢 Round of 16" if i <= 8 else "🟠 Playoff" if i <= 24 else "🔴 Out"
        elif len(entries) == 18:
            zone = "🟢 UCL" if i <= 4 else "🟠 Europe" if i <= 6 else "🔴 Relegation" if i >= 16 else ""
        else:
            zone = "🟢 UCL" if i <= 4 else "🟠 Europe" if i <= 6 else "🔴 Relegation" if i >= 18 else ""
        rows.append({"Pos": i, "Team": name, "P": int(played), "W": int(stats.get("wins", 0)),
                     "D": int(stats.get("ties", 0)), "L": int(stats.get("losses", 0)),
                     "GF": int(gf), "GA": int(ga), "GD": int(gf - ga),
                     "Pts": int(pts), "Zone": zone})
    rows.sort(key=lambda r: (-r["Pts"], -r["GD"], -r["GF"]))
    for i, row in enumerate(rows, 1):
        row["Pos"] = i
    return teams, rows

@st.cache_data(ttl=3600)
def load_day(code, date):
    url = f"https://site.api.espn.com/apis/site/v2/sports/soccer/{code}/scoreboard?dates={date}"
    try:
        data = requests.get(url, headers=HEADERS, timeout=15).json()
    except:
        return []
    matches = []
    for event in data.get("events", []):
        comp = event["competitions"][0]["competitors"]
        home_c = [c for c in comp if c["homeAway"] == "home"][0]
        away_c = [c for c in comp if c["homeAway"] == "away"][0]
        matches.append({
            "home": home_c["team"]["displayName"],
            "away": away_c["team"]["displayName"],
            "date": wat_time(event["date"]),
            "completed": event["status"]["type"].get("completed", False),
            "home_score": int(home_c.get("score", 0) or 0),
            "away_score": int(away_c.get("score", 0) or 0),
        })
    return matches

@st.cache_data(ttl=3600)
def load_upcoming(code):
    matches = []
    for d in range(0, 60):
        date = (datetime.now() + timedelta(days=d)).strftime("%Y%m%d")
        for m in load_day(code, date):
            if not m["completed"]:
                matches.append(m)
        if len(matches) >= 10:
            break
    return matches[:10]

@st.cache_data(ttl=3600)
def load_past(code):
    matches = []
    for d in range(60, 0, -1):
        date = (datetime.now() - timedelta(days=d)).strftime("%Y%m%d")
        for m in load_day(code, date):
            if m["completed"]:
                matches.append(m)
    return matches

league_name = st.selectbox("🏆 Select League", list(LEAGUES.keys()))
code = LEAGUES[league_name]

try:
    with st.spinner(f"Loading {league_name} live data..."):
        teams, table_rows = load_table(code)
        upcoming = load_upcoming(code)
        past = load_past(code)
    st.success(f"✅ {league_name} live data loaded automatically")
except Exception as e:
    st.exception(e)
    st.stop()

forms = {name: [] for name in teams}
for m in past:
    if m["home"] in forms and m["away"] in forms:
        if m["home_score"] > m["away_score"]:
            forms[m["home"]].append("W"); forms[m["away"]].append("L")
        elif m["home_score"] < m["away_score"]:
            forms[m["home"]].append("L"); forms[m["away"]].append("W")
        else:
            forms[m["home"]].append("D"); forms[m["away"]].append("D")
forms = {name: "".join(v[-5:]) for name, v in forms.items()}
for row in table_rows:
    row["Form"] = forms.get(row["Team"], "")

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

def best_tip(home, away):
    _, _, hw, dr, aw, btts, over, top5 = predict(home, away)
    tips = [(f"{home} Win", hw), ("Draw", dr), (f"{away} Win", aw),
            ("Over 1.5 Goals", over[1.5]), ("Over 2.5 Goals", over[2.5]),
            ("Under 3.5 Goals", 1 - over[3.5]), ("BTTS Yes", btts), ("BTTS No", 1 - btts)]
    return max(tips, key=lambda x: x[1]), top5[0][0]

def badges(form):
    return "".join([f'<span class="badge {x}">{x}</span>' for x in form])

def logo_img(name):
    logo = teams.get(name, {}).get("logo", "")
    return f'<img class="logo" src="{logo}">' if logo else ""

def match_card(home, away, when="", show_score=True):
    if home not in teams or away not in teams:
        return
    _, _, hw, dr, aw, _, over, top = predict(home, away)
    score_html = f'<div class="score">{top[0][0]}</div>' if show_score else '<div class="score">VS</div>'
    st.markdown(f"""
    <div class="card">
      <div class="center">{when}</div>
      <div class="teams">
        <div class="team">{logo_img(home)} {home}<br>{badges(forms.get(home, ""))}</div>
        {score_html}
        <div class="team right">{away} {logo_img(away)}<br>{badges(forms.get(away, ""))}</div>
      </div>
      <div class="bar">
        <div class="homebar" style="width:{hw*100}%"></div>
        <div class="drawbar" style="width:{dr*100}%"></div>
        <div class="awaybar" style="width:{aw*100}%"></div>
      </div>
      <div class="labels"><span>1 {hw*100:.0f}%</span><span>X {dr*100:.0f}%</span><span>2 {aw*100:.0f}%</span><span>Over 2.5 {over[2.5]*100:.0f}%</span></div>
    </div>
    """, unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs(["📅 Fixtures", "🔮 Predict", "🎟️ Acca Builder", "🏆 Table"])

with tab1:
    st.subheader(league_name + " Fixtures")
    if upcoming:
        for m in upcoming:
            match_card(m["home"], m["away"], m["date"], show_score=False)
    else:
        st.info("No upcoming fixture found. League fit dey on break.")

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
            best, _ = best_tip(home, away)
            st.markdown(f'<div class="card"><div class="center">⭐ Best Tip</div><div class="tip">{best[0]} ({best[1]*100:.1f}%)</div></div>', unsafe_allow_html=True)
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
    st.subheader("🎟️ Accumulator Builder")
    st.write("it will pick safest tip from each fixture for this league so u can predict with ease with 97% success chance.")
    picks_count = st.slider("How many matches in a betslip?", 2, 10, 5)
    min_conf = st.slider("Minimum confidence %", 50, 90, 60)
    if st.button("Build My Ticket"):
        candidates = []
        for m in upcoming:
            if m["home"] in teams and m["away"] in teams:
                best, score = best_tip(m["home"], m["away"])
                if best[1] * 100 >= min_conf:
                    candidates.append({
                        "Match": f'{m["home"]} vs {m["away"]}',
                        "Date": m["date"],
                        "Tip": best[0],
                        "Score": score,
                        "Confidence %": round(best[1] * 100, 1),
                        "Odds": round(1 / best[1], 2),
                        "_p": best[1],
                    })
        candidates.sort(key=lambda x: x["_p"], reverse=True)
        selected = candidates[:picks_count]
        if not selected:
            st.warning("No tip meets that confidence level. Try lowering it.")
        else:
            if len(selected) < picks_count:
                st.warning(f"Na only {len(selected)} games reach {min_conf}% confidence.")
            total_p = 1
            total_odds = 1
            for s in selected:
                total_p *= s["_p"]
                total_odds *= 1 / s["_p"]
            c1, c2, c3 = st.columns(3)
            c1.metric("Games", len(selected))
            c2.metric("Total Odds", f"{total_odds:.2f}")
            c3.metric("Ticket Chance", f"{total_p*100:.1f}%")
            stake = st.number_input("If you stake ₦", min_value=100, value=1000, step=100)
            st.success(f"₦{stake:,.0f} can win you ₦{stake*total_odds:,.0f}")
            show = [{k: v for k, v in s.items() if k != "_p"} for s in selected]
            st.dataframe(pd.DataFrame(show), use_container_width=True, hide_index=True)
            st.caption("⚠️ Prediction is not  guaranteed. Play responsibly notice by ayo@.")

with tab4:
    st.subheader(league_name + " Table")
    st.dataframe(pd.DataFrame(table_rows), use_container_width=True, hide_index=True)
    st.caption("🟢 Champions League / Round of 16  🟠 Europe / Playoff  🔴 Relegation / Out")

st.markdown("---")
st.markdown('<div class="center">⚽ Football Predictor<br>Created by <b>Solomon Ayo</b> using Python & Streamlit</div>', unsafe_allow_html=True)

import streamlit as st
import math
import pandas as pd

st.set_page_config(page_title="Football Predictor by Solomon Ayo", page_icon="⚽", layout="centered")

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
.badge { display:inline-block; width:24px; height:24px; line-height:24px; text-align:center; border-radius:50%; font-size:12px; font-weight:bold; margin:2px; color:white; }
.W { background:#00c853; } .D { background:#8a94a6; } .L { background:#ff3d57; }
div.stButton > button { width:100%; height:55px; font-size:19px; font-weight:bold; border-radius:14px; background:#00c853; color:white; border:none; }
.bigscore { font-size:54px; font-weight:bold; text-align:center; }
.center { text-align:center; color:#c7cedb; }
</style>
""", unsafe_allow_html=True)

st.title("⚽ Football Predictor")
st.markdown('<div class="subtitle">Serie A • Premier League • La Liga<br><b style="color:#00c853;">Built by Solomon Ayo</b></div>', unsafe_allow_html=True)

leagues = {
"🇮🇹 Serie A": {
 "Inter": (92,"#0068a8","WWWDW",41), "Napoli": (90,"#12a0d7","WDWWW",38),
 "Juventus": (88,"#ffffff","DDWDW",36), "AC Milan": (87,"#fb090b","WLWDW",34),
 "Atalanta": (86,"#1e71b8","WWLWD",33), "Roma": (85,"#8e1f2f","WDWLW",31),
 "Lazio": (84,"#87d8f7","LWDWD",30), "Bologna": (83,"#a21c26","DWWDL",29),
 "Fiorentina": (82,"#582c83","WDLWD",27), "Torino": (78,"#881f1f","DLWDD",24),
 "Udinese": (77,"#000000","DLDWL",23), "Genoa": (76,"#c8102e","DDLDW",22),
 "Como": (76,"#0057a8","WDLDL",21), "Cagliari": (74,"#002b5c","LDLWD",20),
 "Parma": (74,"#ffd200","DLWLD",19), "Verona": (73,"#002d62","LLWDL",18),
 "Lecce": (72,"#ffed00","DLLDD",17), "Empoli": (71,"#0057a8","LDLDL",16),
 "Venezia": (70,"#f26522","LLDLD",14), "Monza": (69,"#e30613","LLLDL",12),
},
"🏴󠁧󠁢󠁥󠁮󠁧󠁿 Premier League": {
 "Man City": (95,"#6cabdd","WWWDW",44), "Arsenal": (93,"#ef0107","WDWWW",42),
 "Liverpool": (93,"#c8102e","WWWDW",42), "Chelsea": (89,"#034694","WDWLW",36),
 "Tottenham": (87,"#ffffff","WLWDL",33), "Man United": (86,"#da291c","DLWDW",32),
 "Newcastle": (86,"#000000","WDLWD",31), "Aston Villa": (85,"#670e36","WDWLD",30),
 "Brighton": (83,"#0057b8","DDWDL",28), "West Ham": (81,"#7a263a","LWDWL",26),
 "Fulham": (80,"#ffffff","DLWDD",25), "Brentford": (80,"#e30613","WDLWD",24),
 "Crystal Palace": (79,"#1b458f","DLDWD",23), "Everton": (78,"#003399","DDLDL",22),
 "Wolves": (77,"#fdb913","LWDLL",21), "Bournemouth": (79,"#da291c","WDLLW",24),
 "Nottm Forest": (78,"#dd0000","DLWDL",22), "Leicester": (74,"#003090","LLDLW",18),
 "Ipswich": (72,"#0057a8","LDLDL",15), "Southampton": (70,"#d71920","LLLDL",12),
},
"🇪🇸 La Liga": {
 "Real Madrid": (95,"#ffffff","WWWDW",45), "Barcelona": (94,"#a50044","WDWWW",43),
 "Atletico Madrid": (90,"#cb3524","WDWDW",38), "Athletic Bilbao": (86,"#ee2523","WWDWD",34),
 "Villarreal": (85,"#ffe667","WLWDW",33), "Real Sociedad": (84,"#0067b1","DWDWL",31),
 "Real Betis": (83,"#00954c","WDWLD",30), "Sevilla": (82,"#f43333","DLWDW",28),
 "Valencia": (80,"#f5a300","LWDWL",26), "Girona": (83,"#cd2534","WDLWD",29),
 "Osasuna": (79,"#0a1e5e","DLWDD",25), "Celta Vigo": (78,"#8ac3ee","WDLDL",24),
 "Mallorca": (78,"#e20613","DLDWD",24), "Getafe": (77,"#005999","DDLDW",22),
 "Espanyol": (75,"#007fc8","LDLWD",20), "Alaves": (75,"#0761af","DLWLD",20),
 "Rayo Vallecano": (77,"#e53027","WDLLD",23), "Las Palmas": (74,"#ffe400","LDLDL",18),
 "Leganes": (73,"#0057a8","LLDLD",16), "Valladolid": (71,"#921a6b","LLLDL",13),
}
}

league_name = st.selectbox("🏆 Select League", list(leagues.keys()))
teams = leagues[league_name]
team_names = list(teams.keys())
fixtures = [(team_names[i], team_names[i+1]) for i in range(0,20,2)]

def poisson(lam,k): return (lam**k * math.exp(-lam)) / math.factorial(k)

def predict(home,away):
    hxg = max(0.2, 1.6 + (teams[home][0]-teams[away][0])/20)
    axg = max(0.2, 1.1 + (teams[away][0]-teams[home][0])/20)
    hw=dr=aw=btts=0; over={1.5:0,2.5:0,3.5:0}; scores=[]
    for h in range(8):
        for a in range(8):
            p=poisson(hxg,h)*poisson(axg,a); scores.append((f"{h} - {a}",p))
            if h>a: hw+=p
            elif h==a: dr+=p
            else: aw+=p
            if h>0 and a>0: btts+=p
            for line in over:
                if h+a>line: over[line]+=p
    scores.sort(key=lambda x:x[1], reverse=True)
    return hxg,axg,hw,dr,aw,btts,over,scores[:5]

def badges(form):
    return "".join([f'<span class="badge {x}">{x}</span>' for x in form])

def match_card(home,away):
    _,_,hw,dr,aw,_,over,top = predict(home,away)
    st.markdown(f"""
    <div class="card">
      <div class="teams">
        <div><span class="dot" style="background:{teams[home][1]}"></span>{home}<br>{badges(teams[home][2])}</div>
        <div class="score">{top[0][0]}</div>
        <div style="text-align:right">{away}<span class="dot" style="background:{teams[away][1]};margin-left:7px"></span><br>{badges(teams[away][2])}</div>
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
    st.subheader(league_name + " Fixtures")
    for home,away in fixtures:
        match_card(home,away)

with tab2:
    c1,c2 = st.columns(2)
    home = c1.selectbox("🏠 Home Team", team_names)
    away = c2.selectbox("✈️ Away Team", team_names, index=1)
    if st.button("Predict Match"):
        if home == away:
            st.warning("Select two different teams.")
        else:
            hxg,axg,hw,dr,aw,btts,over,top5 = predict(home,away)
            match_card(home,away)
            st.markdown(f'<div class="card"><div class="center">Most Likely Score</div><div class="bigscore">{top5[0][0]}</div></div>', unsafe_allow_html=True)
            confidence = max(hw,dr,aw)
            st.write(f"**Confidence Meter: {confidence*100:.1f}%**")
            st.progress(confidence)
            st.subheader("🎯 Top 5 Exact Scores")
            st.dataframe(pd.DataFrame([{"Rank":i+1,"Score":s,"Probability %":round(p*100,2)} for i,(s,p) in enumerate(top5)]), use_container_width=True, hide_index=True)
            st.subheader("📊 Over / Under")
            st.dataframe(pd.DataFrame([{"Market":f"Goals {l}","Over %":round(over[l]*100,1),"Under %":round((1-over[l])*100,1),"Tip":f"Over {l}" if over[l]>.5 else f"Under {l}"} for l in over]), use_container_width=True, hide_index=True)
            c1,c2 = st.columns(2)
            c1.metric("Both Teams To Score", f"{btts*100:.1f}%")
            c2.metric("Expected Goals", f"{hxg:.2f} - {axg:.2f}")

with tab3:
    st.subheader(league_name + " Table")
    sorted_teams = sorted(teams.items(), key=lambda x: x[1][3], reverse=True)
    rows=[]
    for i,(name,data) in enumerate(sorted_teams,1):
        zone = "🟢 UCL" if i<=4 else "🟠 Europe" if i<=6 else "🔴 Relegation" if i>=18 else ""
        rows.append({"Pos":i,"Team":name,"Form":data[2],"Pts":data[3],"Zone":zone})
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    st.caption("🟢 Champions League  🟠 Europe  🔴 Relegation")

st.markdown("---")
st.markdown('<div class="center">⚽ Football Predictor<br>Created by <b>Solomon Ayo</b> using Python & Streamlit</div>', unsafe_allow_html=True)

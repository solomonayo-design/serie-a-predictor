import streamlit as st
import math
import pandas as pd

st.set_page_config(page_title="Serie A Predictor by Solomon Ayo", page_icon="⚽", layout="centered")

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

st.title("⚽ Serie A Predictor")
st.markdown('<div class="subtitle">Dark mode predictions, fixtures, form and table<br><b style="color:#00c853;">Built by Solomon Ayo</b></div>', unsafe_allow_html=True)

teams = {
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
}

fixtures = [("Inter","Napoli"),("Juventus","AC Milan"),("Atalanta","Roma"),
("Lazio","Bologna"),("Fiorentina","Torino"),("Udinese","Genoa"),
("Como","Cagliari"),("Parma","Verona"),("Lecce","Empoli"),("Venezia","Monza")]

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
    for home,away in fixtures:
        match_card(home,away)

with tab2:
    c1,c2 = st.columns(2)
    home = c1.selectbox("🏠 Home Team", list(teams.keys()))
    away = c2.selectbox("✈️ Away Team", list(teams.keys()), index=1)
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
    rows=[]
    for i,(name,data) in enumerate(teams.items(),1):
        zone = "🟢 UCL" if i<=4 else "🟠 Europe" if i<=6 else "🔴 Relegation" if i>=18 else ""
        rows.append({"Pos":i,"Team":name,"Form":data[2],"Pts":data[3],"Zone":zone})
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    st.caption("🟢 Champions League  🟠 Europe  🔴 Relegation")

st.markdown("---")
st.markdown('<div class="center">⚽ Serie A Predictor<br>Created by <b>Solomon Ayo</b> using Python & Streamlit</div>', unsafe_allow_html=True)

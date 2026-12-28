import streamlit as st
import math
import pandas as pd

st.set_page_config(page_title="Football Predictor by Solomon Ayo", page_icon="⚽", layout="centered")
st.markdown("""
<style>
.stApp{background:#0b0f19} h1,h2,h3,p,label,div{color:#fff} h1{text-align:center}
.subtitle{text-align:center;color:#9aa4b2;margin-bottom:20px}
.card{background:#151c2c;border:1px solid #26314a;border-radius:16px;padding:16px;margin:12px 0}
.teams{display:flex;justify-content:space-between;align-items:center;font-size:18px;font-weight:bold}
.dot{display:inline-block;width:12px;height:12px;border-radius:50%;margin-right:7px;border:1px solid white}
.score{background:#00c853;padding:6px 14px;border-radius:20px;font-size:20px}
.bar{display:flex;height:14px;border-radius:20px;overflow:hidden;margin-top:12px;background:#333}
.homebar{background:#00c853}.drawbar{background:#8a94a6}.awaybar{background:#ff3d57}
.labels{display:flex;justify-content:space-between;color:#c7cedb;font-size:13px;margin-top:6px}
.badge{display:inline-block;width:24px;height:24px;line-height:24px;text-align:center;border-radius:50%;font-size:12px;font-weight:bold;margin:2px}
.W{background:#00c853}.D{background:#8a94a6}.L{background:#ff3d57}
div.stButton>button{width:100%;height:55px;font-size:19px;font-weight:bold;border-radius:14px;background:#00c853;color:white;border:none}
.bigscore{font-size:54px;font-weight:bold;text-align:center}.center{text-align:center;color:#c7cedb}
</style>""", unsafe_allow_html=True)

st.title("⚽ Football Predictor")
st.markdown('<div class="subtitle">Serie A • Premier League • La Liga<br><b style="color:#00c853;">Built by Solomon Ayo</b></div>', unsafe_allow_html=True)

leagues={
"🇮🇹 Serie A":{
"Lazio":(92,"#87d8f7","WWDWW",42),"Inter":(91,"#0068a8","DWDDW",37),"AC Milan":(90,"#fb090b","WWWDD",35),
"Roma":(88,"#8e1f2f","WWLLL",33),"Como":(88,"#0057a8","WWLWD",33),"Juventus":(86,"#ffffff","WLWLW",27),
"Frosinone":(85,"#ffe600","LWDWL",27),"Bologna":(84,"#a21c26","DDWLW",25),"Atalanta":(84,"#1e71b8","WDWDW",24),
"Napoli":(83,"#12a0d7","WDLDD",21),"Torino":(80,"#881f1f","LLDDW",19),"Monza":(80,"#e30613","WLWWW",19),
"Cagliari":(78,"#002b5c","LLLDL",17),"Genoa":(78,"#c8102e","WLDLL",17),"Sassuolo":(77,"#00a651","LDLWW",15),
"Lecce":(75,"#ffed00","LLWLL",13),"Fiorentina":(75,"#582c83","DLWLL",12),"Udinese":(74,"#000000","DWLLW",12),
"Venezia":(73,"#f26522","LDWDL",11),"Parma":(73,"#ffd200","LLLWL",11)},
"🏴 Premier League":{
"Arsenal":(94,"#ef0107","DWWDD",38),"Man City":(93,"#6cabdd","WWDDW",34),"Brighton":(92,"#0057b8","WWWDD",33),
"Liverpool":(90,"#c8102e","DWDLW",30),"Aston Villa":(89,"#670e36","WWWDW",28),"Leeds United":(88,"#ffffff","LWDWL",27),
"Brentford":(87,"#e30613","DDWLD",26),"Chelsea":(87,"#034694","WWDLW",26),"Hull City":(86,"#f5a300","DWDWD",25),
"Newcastle":(86,"#000000","WWLWL",25),"Tottenham":(84,"#ffffff","DLDWW",23),"Bournemouth":(84,"#da291c","DLLDL",23),
"Nottm Forest":(80,"#dd0000","LWDLD",18),"Everton":(80,"#003399","LLLDL",18),"Sunderland":(79,"#eb172b","WDDWL",17),
"Coventry City":(78,"#59cbe8","WLLDL",16),"Man United":(77,"#da291c","LLLDW",14),"Fulham":(76,"#ffffff","DDLLL",13),
"Crystal Palace":(76,"#1b458f","LDWDD",13),"Ipswich Town":(75,"#0057a8","DLLLL",13)},
"🇪🇸 La Liga":{
"Barcelona":(97,"#a50044","WWWWW",51),"Real Madrid":(94,"#ffffff","WWDWL",43),"Atletico Madrid":(91,"#cb3524","WDLLW",38),
"Real Betis":(88,"#00954c","LDWLD",31),"Sevilla":(87,"#f43333","WDWWD",29),"Athletic Club":(86,"#ee2523","WDWDW",27),
"Villarreal":(86,"#ffe667","LWWWW",27),"Real Sociedad":(84,"#0067b1","LWLLL",25),"Alaves":(83,"#0761af","WWDDW",24),
"Espanyol":(81,"#007fc8","WDDDW",21),"Rayo Vallecano":(81,"#e53027","WLWWL",21),"Racing Santander":(81,"#00954c","WWLDL",21),
"Deportivo La Coruna":(79,"#0057a8","LLWDL",19),"Osasuna":(79,"#0a1e5e","LLWDW",19),"Valencia":(78,"#f5a300","LDWDW",17),
"Getafe":(77,"#005999","LDLLW",16),"Celta Vigo":(76,"#8ac3ee","LLLDL",14),"Levante":(75,"#0057a8","DDLLD",13),
"Elche":(74,"#00954c","DLLDL",12),"Malaga":(68,"#59cbe8","LLLLL",5)}
}

all_fixtures={
"🇮🇹 Serie A":[
("Cagliari","Genoa","Sat 2 Jan - 12:30 PM"),("Fiorentina","Lazio","Sat 2 Jan - 3:00 PM"),
("Torino","Venezia","Sat 2 Jan - 3:00 PM"),("Roma","Frosinone","Sat 2 Jan - 6:00 PM"),
("Monza","AC Milan","Sat 2 Jan - 8:45 PM"),("Inter","Sassuolo","Sun 3 Jan - 12:30 PM"),
("Como","Lecce","Sun 3 Jan - 3:00 PM"),("Udinese","Atalanta","Sun 3 Jan - 3:00 PM"),
("Parma","Napoli","Sun 3 Jan - 6:00 PM"),("Bologna","Juventus","Sun 3 Jan - 8:45 PM")],
"🏴 Premier League":[
("Hull City","Leeds United","Tue 29 Dec - 8:30 PM"),("Tottenham","Brighton","Tue 29 Dec - 8:30 PM"),
("Everton","Man City","Tue 29 Dec - 9:15 PM"),("Coventry City","Brentford","Wed 30 Dec - 8:30 PM"),
("Crystal Palace","Bournemouth","Wed 30 Dec - 8:30 PM"),("Fulham","Arsenal","Wed 30 Dec - 8:30 PM"),
("Man United","Sunderland","Wed 30 Dec - 8:30 PM"),("Newcastle","Nottm Forest","Wed 30 Dec - 8:30 PM"),
("Aston Villa","Liverpool","Wed 30 Dec - 9:15 PM"),("Ipswich Town","Chelsea","Wed 30 Dec - 9:15 PM")],
"🇪🇸 La Liga":[
("Rayo Vallecano","Atletico Madrid","Sat 2 Jan - 2:00 PM"),("Levante","Valencia","Sat 2 Jan - 4:15 PM"),
("Real Sociedad","Osasuna","Sat 2 Jan - 6:30 PM"),("Espanyol","Barcelona","Sat 2 Jan - 9:00 PM"),
("Villarreal","Sevilla","Sun 3 Jan - 2:00 PM"),("Real Madrid","Getafe","Sun 3 Jan - 4:15 PM"),
("Malaga","Elche","Sun 3 Jan - 6:30 PM"),("Racing Santander","Athletic Club","Sun 3 Jan - 6:30 PM"),
("Celta Vigo","Deportivo La Coruna","Sun 3 Jan - 9:00 PM"),("Real Betis","Alaves","Mon 4 Jan - 9:00 PM")]
}

league_name=st.selectbox("🏆 Select League",list(leagues.keys()))
teams=leagues[league_name]
team_names=list(teams.keys())
fixtures=all_fixtures[league_name]

def poisson(lam,k):
    return (lam**k*math.exp(-lam))/math.factorial(k)

def predict(home,away):
    hxg=max(0.2,1.6+(teams[home][0]-teams[away][0])/20)
    axg=max(0.2,1.1+(teams[away][0]-teams[home][0])/20)
    hw=dr=aw=btts=0
    over={1.5:0,2.5:0,3.5:0}
    scores=[]
    for h in range(8):
        for a in range(8):
            p=poisson(hxg,h)*poisson(axg,a)
            scores.append((f"{h} - {a}",p))
            if h>a: hw+=p
            elif h==a: dr+=p
            else: aw+=p
            if h>0 and a>0: btts+=p
            for line in over:
                if h+a>line: over[line]+=p
    scores.sort(key=lambda x:x[1],reverse=True)
    return hxg,axg,hw,dr,aw,btts,over,scores[:5]

def badges(form):
    return "".join([f'<span class="badge {x}">{x}</span>' for x in form])

def match_card(home,away,show_score=True):
    _,_,hw,dr,aw,_,over,top=predict(home,away)
    score_html=f'<div class="score">{top[0][0]}</div>' if show_score else '<div class="score">VS</div>'
    st.markdown(f"""<div class="card"><div class="teams">
    <div><span class="dot" style="background:{teams[home][1]}"></span>{home}<br>{badges(teams[home][2])}</div>
    {score_html}
    <div style="text-align:right">{away}<span class="dot" style="background:{teams[away][1]};margin-left:7px"></span><br>{badges(teams[away][2])}</div></div>
    <div class="bar"><div class="homebar" style="width:{hw*100}%"></div><div class="drawbar" style="width:{dr*100}%"></div><div class="awaybar" style="width:{aw*100}%"></div></div>
    <div class="labels"><span>1 {hw*100:.0f}%</span><span>X {dr*100:.0f}%</span><span>2 {aw*100:.0f}%</span><span>Over 2.5 {over[2.5]*100:.0f}%</span></div></div>""",unsafe_allow_html=True)

tab1,tab2,tab3=st.tabs(["📅 Fixtures","🔮 Predict Match","🏆 League Table"])

with tab1:
    st.subheader(league_name+" Fixtures")
    for home,away,date in fixtures:
        st.caption("🗓️ "+date+" WAT")
        match_card(home,away,show_score=False)

with tab2:
    c1,c2=st.columns(2)
    home=c1.selectbox("🏠 Home Team",team_names)
    away=c2.selectbox("✈️ Away Team",team_names,index=1)
    if st.button("Predict Match"):
        if home==away:
            st.warning("Select two different teams.")
        else:
            hxg,axg,hw,dr,aw,btts,over,top5=predict(home,away)
            match_card(home,away)
            st.markdown(f'<div class="card"><div class="center">Most Likely Score</div><div class="bigscore">{top5[0][0]}</div></div>',unsafe_allow_html=True)
            confidence=max(hw,dr,aw)
            st.write(f"**Confidence Meter: {confidence*100:.1f}%**")
            st.progress(confidence)
            st.subheader("🎯 Top 5 Exact Scores")
            st.dataframe(pd.DataFrame([{"Rank":i+1,"Score":s,"Probability %":round(p*100,2)} for i,(s,p) in enumerate(top5)]),use_container_width=True,hide_index=True)
            st.subheader("📊 Over / Under")
            st.dataframe(pd.DataFrame([{"Market":f"Goals {l}","Over %":round(over[l]*100,1),"Under %":round((1-over[l])*100,1),"Tip":f"Over {l}" if over[l]>.5 else f"Under {l}"} for l in over]),use_container_width=True,hide_index=True)
            c1,c2=st.columns(2)
            c1.metric("Both Teams To Score",f"{btts*100:.1f}%")
            c2.metric("Expected Goals",f"{hxg:.2f} - {axg:.2f}")

with tab3:
    st.subheader(league_name+" Table")
    rows=[]
    for i,(name,data) in enumerate(teams.items(),1):
        zone="🟢 UCL" if i<=4 else "🟠 Europe" if i<=6 else "🔴 Relegation" if i>=18 else ""
        rows.append({"Pos":i,"Team":name,"Form":data[2],"Pts":data[3],"Zone":zone})
    st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)
    st.caption("🟢 Champions League  🟠 Europe  🔴 Relegation")

st.markdown("---")
st.markdown('<div class="center">⚽ Football Predictor<br>Created by <b>Solomon Ayo</b> using Python & Streamlit</div>',unsafe_allow_html=True)

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

st.set_page_config(page_title="AquaBio Lab", page_icon="💧", layout="wide")

# Educational prototype: heuristic scores are illustrative, not validated predictions.
MATERIALS = {
    "ZnO": {"fit":["Dye","Pharmaceutical"],"mechanism":"Photocatalysis: light-generated reactive species may degrade selected organic pollutants.","base":72,"ph":7.0,"time":55,"green":3.5,"reuse":3,"cost":4,"caution":"Depends on light source, catalyst loading, water matrix and pollutant chemistry."},
    "TiO₂": {"fit":["Dye","Pharmaceutical"],"mechanism":"Photocatalysis under suitable UV or modified visible-light conditions.","base":76,"ph":7.0,"time":60,"green":4.0,"reuse":4,"cost":3,"caution":"Many formulations require UV; reactor and illumination strongly affect performance."},
    "Fe₃O₄": {"fit":["Heavy metal ion","Dye"],"mechanism":"Adsorption and magnetic separation; surface modification changes selectivity.","base":68,"ph":6.5,"time":45,"green":3.5,"reuse":4,"cost":3,"caution":"Uptake depends on ion identity, surface chemistry, competing ions and pH."},
    "Biochar composite": {"fit":["Heavy metal ion","Dye","Pharmaceutical"],"mechanism":"Adsorption through porous structure and surface functional groups.","base":70,"ph":6.5,"time":50,"green":4.5,"reuse":3,"cost":4,"caution":"Properties vary with feedstock and production conditions; spent adsorbent needs safe handling."}
}
_DEFAULT = {
    "Parameter": [
        "pH", "EC", "TDS", "Calcium", "Magnesium", "Total Hardness", "Total Alkalinity",
        "Chloride", "Sulphate", "Iron", "Fluoride", "Nitrate", "Nitrite", "Sodium", "Potassium",
    ],
    "Sample 1": [7.2, 358, 203, 36, 6.08, 115, 29, 93, 14, 0.02, 0.622, 1.29, 0.03, 31.55, np.nan],
    "Sample 2": [np.nan, np.nan, np.nan, 61.9, 27.1, 265, 236, np.nan, 27, np.nan, np.nan, 7.1, np.nan, 112.65, 7.020],
    "Sample 3": [np.nan, np.nan, np.nan, 56.62, 19.99, 189, 115, np.nan, 22, np.nan, np.nan, 0.12, 47, 5.790, 0.518],
    "Sample 4": [np.nan, np.nan, np.nan, 112, 54.4, 330, 289, np.nan, 110, np.nan, np.nan, 1.212, 112, 81.75, 3.598],
    "Sample 5": [np.nan, np.nan, np.nan, 89, 32, 202, 153, np.nan, 47, np.nan, np.nan, 0.63, 63, 16.46, 2.076],
}

DEFAULT_LABELS = {
    "Sample 1": "Sample 1",
    "Sample 2": "Administrative/Emergency",
    "Sample 3": "Private",
    "Sample 4": "Government",
    "Sample 5": "Rural Community",
}


SARGODHA = pd.DataFrame(_DEFAULT).set_index("Parameter")
SARGODHA.columns = [DEFAULT_LABELS[c] for c in SARGODHA.columns]
# Upper reference values as used in the EcoNano AI app (WHO and Pakistan NSDWQ)
LIMITS = {"Nitrate":50,"Nitrite":3,"Sulphate":250,"Sodium":200,"Total Hardness":500}

POLLUTANTS = ["Dye", "Heavy metal ion", "Pharmaceutical"]

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;600;700;800&display=swap');
.stApp {background:linear-gradient(135deg,#f1fff7,#eff8ff 55%,#f7f1ff);font-family:'DM Sans',sans-serif;color:#173b36}
.block-container{max-width:1400px;padding-top:1.6rem}
h1,h2,h3{color:#124b3e!important}
p,li,label{color:#243f3a}
.hero{padding:2rem;border-radius:24px;background:linear-gradient(120deg,#d5f8e7,#d9efff 65%,#eee4ff);border:1px solid #c5eadb}
.hero h1{font-size:3rem;margin:0}
.hero p{font-size:1.08rem;color:#315f57}
.dark-card{background:linear-gradient(145deg,#123d3b,#174f63);border:1px solid #286b6a;border-radius:18px;padding:1.1rem;min-height:145px;color:white!important}
.dark-card h3,.dark-card p,.dark-card span{color:white!important}
.note{background:#fff8df;border-left:4px solid #e5b93d;border-radius:10px;padding:.8rem 1rem;color:#624d16}
div[data-testid="stMetric"]{background:white;border:1px solid #d7eae1;border-radius:15px;padding:14px}
div[data-testid="stMetric"] label{color:#56716a!important}
div[data-testid="stMetricValue"]{color:#075b46!important}
.stButton>button,.stDownloadButton>button{background:linear-gradient(90deg,#07875f,#087fa8);color:white;border:0;border-radius:12px;font-weight:700}
section[data-testid="stSidebar"]{background:linear-gradient(180deg,#e1f8ec,#e5f2ff)}
section[data-testid="stSidebar"] *{color:#173b36}
</style>
""", unsafe_allow_html=True)

def score(material, pollutant, concentration, ph, minutes):
    d=MATERIALS[material]
    compatibility=1.0 if pollutant in d["fit"] else 0.82
    ph_factor=max(0.55,1-abs(ph-d["ph"])*0.055)
    time_factor=1-np.exp(-max(minutes,1)/d["time"])
    concentration_factor=1/(1+0.12*max(concentration,0))
    return float(np.clip(d["base"]*compatibility*ph_factor*(0.35+0.75*time_factor)*concentration_factor,5,95))

def compare(pollutant, concentration, ph, minutes):
    rows=[]
    for name,d in MATERIALS.items():
        rows.append({"Material":name,"Illustrative score (%)":round(score(name,pollutant,concentration,ph,minutes),1),
                     "Pollutant fit":"Good research fit" if pollutant in d["fit"] else "Needs validation",
                     "Green profile (1–5)":d["green"],"Reusability (1–5)":d["reuse"],"Relative cost score (1–5)":d["cost"]})
    return pd.DataFrame(rows).sort_values("Illustrative score (%)",ascending=False)

def report_html(inputs, ranked):
    rows="".join(f"<tr><td>{r['Material']}</td><td>{r['Illustrative score (%)']}</td><td>{r['Pollutant fit']}</td></tr>" for _,r in ranked.iterrows())
    return f"""<html><meta charset="utf-8"><title>AquaBio Lab report</title><body style="font-family:Arial;margin:40px;color:#173b36">
    <h1>AquaBio Lab — Scenario Report</h1><p>Generated: {datetime.now():%Y-%m-%d %H:%M}</p>
    <h2>Inputs</h2><p>Pollutant: {inputs['pollutant']} | Concentration: {inputs['concentration']} mg/L | pH: {inputs['ph']} | Contact time: {inputs['minutes']} min</p>
    <h2>Comparison</h2><table border="1" cellpadding="8" cellspacing="0"><tr><th>Material</th><th>Illustrative score</th><th>Fit</th></tr>{rows}</table>
    <p style="background:#fff4d6;padding:14px"><b>Limitation:</b> Scores come from a demonstration heuristic, not experimental data or a validated AI model. They do not establish actual removal efficiency or drinking-water safety.</p></body></html>""".encode()

st.sidebar.title("💧 AquaBio Lab")
st.sidebar.caption("Water quality and human biology")
page=st.sidebar.radio("Navigate",["Home","Biodiversity Lab","Bloom Simulator","Sargodha Data","Water Analyzer","What-if Simulator","Material Explorer","Body Effects","Biology Quiz","Sustainability","Research Library","About & Limitations"])
st.sidebar.caption("Computational educational prototype")

def flow(title, steps, colors):
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 170" font-family="Arial">',
         f'<rect width="960" height="170" rx="16" fill="#08313f"/><text x="24" y="34" fill="#fff" font-size="20" font-weight="bold">{title}</text>']
    for n,((head,sub),color) in enumerate(zip(steps,colors)):
        x=24+n*236
        out.append(f'<rect x="{x}" y="58" width="196" height="88" rx="12" fill="{color}"/>'
                   f'<text x="{x+98}" y="96" text-anchor="middle" font-size="19" font-weight="bold" fill="#062a33">{head}</text>'
                   f'<text x="{x+98}" y="124" text-anchor="middle" font-size="14" fill="#062a33">{sub}</text>')
        if n<3: out.append(f'<path d="M{x+202} 102h24m-9-9l9 9-9 9" stroke="#fff" stroke-width="3" fill="none"/>')
    return "".join(out)+"</svg>"

def pond(healthy):
    water = "#1b8fb0" if healthy else "#6f8f2a"
    fish = 6 if healthy else 1
    o=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 360" font-family="Arial">',
       f'<rect width="960" height="360" rx="18" fill="#cdeefa"/><circle cx="860" cy="60" r="34" fill="#ffd45c"/><rect y="120" width="960" height="240" fill="{water}"/><path d="M0 320Q240 290 480 325T960 315V360H0Z" fill="#8a6a45"/>']
    for x in range(40,960,90 if healthy else 240):
        o.append(f'<path d="M{x} 325q-20-50 4-95q18 50 4 95M{x+16} 325q28-35 20-70q-30 30-20 70" fill="#3fbf6f"/>')
    for n in range(fish):
        x,y=110+n*135,180+(n%3)*35
        o.append(f'<ellipse cx="{x}" cy="{y}" rx="30" ry="14" fill="#ff9f43"/><path d="M{x-28} {y}l-22-14v28Z" fill="#ff9f43"/><circle cx="{x+16}" cy="{y-3}" r="3" fill="#000"/>')
    if not healthy:
        o+=[f'<ellipse cx="{x}" cy="122" rx="75" ry="11" fill="#a8c23a"/>' for x in range(60,960,120)]
    label="Diverse pond: many habitats and species" if healthy else "Algal bloom: less light and oxygen, fewer species"
    o.append(f'<text x="24" y="50" font-size="26" font-weight="bold" fill="#08313f">{label}</text></svg>')
    return "".join(o)

if page=="Home":
    st.title("AquaBio Lab")
    st.subheader("Water quality, biodiversity and human health")
    st.image(pond(st.toggle("Show a healthy pond",value=True)),use_container_width=True)
    st.write("Follow water from the source to the human body, then explore materials studied for treating it.")
    st.image(flow("How nitrate can affect the blood",
        [("Water","contains nitrate"),("Gut bacteria","form nitrite"),("Haemoglobin","is oxidised"),("Less oxygen","reaches tissues")],
        ["#8fd8f2","#b9e6a1","#ffd27a","#ff9d8a"]),use_container_width=True)
    st.image(flow("How a treatment idea is tested",
        [("Water sample","measure levels"),("Nanomaterial","add in the lab"),("Recovery","remove material"),("Retest","check safety")],
        ["#8fd8f2","#c9c2ff","#b9e6a1","#ffd27a"]),use_container_width=True)
    a,b,c=st.columns(3)
    a.metric("Sargodha samples",SARGODHA.shape[1]); b.metric("Parameters recorded",len(SARGODHA)); c.metric("Materials to explore",len(MATERIALS))
    left,right=st.columns(2)
    ref=pd.DataFrame({"Parameter":["Nitrate","Nitrite","Fluoride","Arsenic"],"mg/L":[50,3,1.5,0.01]})
    fig=px.bar(ref,x="Parameter",y="mg/L",text="mg/L",log_y=True,title="WHO guideline values (log scale)",color="Parameter",
               color_discrete_sequence=["#0b7fab","#2a9d6f","#d08b12","#c4533f"])
    fig.update_layout(showlegend=False); left.plotly_chart(fig,use_container_width=True)
    m=pd.DataFrame({"Material":list(MATERIALS),"Green":[d["green"] for d in MATERIALS.values()],"Reuse":[d["reuse"] for d in MATERIALS.values()]})
    fig=px.bar(m,x="Material",y=["Green","Reuse"],barmode="group",title="Indicative material ratings (out of 5)",
               color_discrete_sequence=["#2a9d6f","#0b7fab"])
    right.plotly_chart(fig,use_container_width=True)
    st.caption("Diagrams are simplified. Material ratings are illustrative and are not measurements.")

elif page=="Biodiversity Lab":
    st.title("Biodiversity Lab")
    st.write("Compare two sites. The starting counts are invented examples, not Sargodha observations. Replace them with your own.")
    start=pd.DataFrame({"Organism":["Mayfly larvae","Dragonfly nymphs","Snails","Water fleas","Midge larvae","Aquatic worms"],
                        "Site A":[18,12,15,20,14,9],"Site B":[0,1,6,4,48,31]})
    data=st.data_editor(start,num_rows="dynamic",use_container_width=True)
    cols=st.columns(2)
    for col,site in zip(cols,["Site A","Site B"]):
        n=pd.to_numeric(data[site],errors="coerce").fillna(0)
        n=n[n>0]
        with col:
            st.subheader(site)
            if n.empty:
                st.info("Enter at least one count.")
                continue
            q=n/n.sum(); h=float(-(q*np.log(q)).sum())
            st.metric("Species or groups found",len(n))
            st.metric("Shannon index (H)",f"{h:.2f}")
            st.metric("Simpson diversity (1 - D)",f"{1-float((q**2).sum()):.2f}")
            st.metric("Evenness",f"{h/np.log(len(n)):.2f}" if len(n)>1 else "Not defined")
    st.plotly_chart(px.bar(data,x="Organism",y=["Site A","Site B"],barmode="group",title="Who lives at each site?"),use_container_width=True)
    st.caption("Compare sites only when they were sampled with the same method and effort. An index alone does not show the cause of a difference.")

elif page=="Bloom Simulator":
    st.title("Algal bloom simulator")
    st.write("A simplified model of a surface pond. It is not a prediction, and it does not describe the groundwater samples.")
    nutrient=st.slider("Nutrient supply (relative)",0,100,30)
    light=st.slider("Light (relative)",0,100,70)
    days=np.arange(0,31)
    rate=0.5*nutrient/(nutrient+30)*light/(light+30)
    algae=100/(1+19*np.exp(-rate*days))
    oxygen=8-5*(algae/100)**2
    a,b=st.columns(2)
    a.plotly_chart(px.line(x=days,y=algae,labels={"x":"Day","y":"Algae cover (%)"},title="Algae"),use_container_width=True)
    b.plotly_chart(px.line(x=days,y=oxygen,labels={"x":"Day","y":"Oxygen (mg/L, assumed)"},title="Night-time oxygen"),use_container_width=True)
    st.image(pond(algae[-1]<50),use_container_width=True)
    st.info("Conservation actions: limit fertiliser runoff, treat wastewater before release and keep plant buffers along banks.")

elif page=="Sargodha Data":
    st.title("Sargodha groundwater samples")
    st.write("Laboratory results for five samples. A dash or blank means no value is recorded.")
    st.dataframe(SARGODHA,use_container_width=True)
    name=st.selectbox("Parameter to chart",list(LIMITS))
    values=SARGODHA.loc[name].dropna()
    fig=px.bar(x=values.index,y=values.values,text=values.values,labels={"x":"Sample","y":"mg/L"},title=name)
    fig.add_hline(y=LIMITS[name],line_dash="dash",annotation_text=f"Reference {LIMITS[name]} mg/L")
    st.plotly_chart(fig,use_container_width=True)
    if name=="Nitrite" and (values>LIMITS[name]).any():
        st.warning("These high nitrite values need to be confirmed against the lab sheet and retested before any health conclusion.")
    st.caption("Total hardness is in mg/L as CaCO3. Five samples cannot describe all of Sargodha.")
    st.download_button("Download the data (CSV)",SARGODHA.to_csv().encode(),"sargodha_groundwater.csv","text/csv")

elif page=="Water Analyzer":
    st.title("🧪 Water Analyzer")
    st.write("Enter hypothetical treatment conditions.")
    with st.form("analysis"):
        a,b=st.columns(2)
        pollutant=a.selectbox("Pollutant category",POLLUTANTS)
        concentration=a.slider("Initial concentration (mg/L)",1,200,50)
        ph=b.slider("Water pH",2.0,12.0,7.0,0.1)
        minutes=b.slider("Contact time (minutes)",5,240,60,5)
        run=st.form_submit_button("Analyze scenario",use_container_width=True)
    if run:
        ranked=compare(pollutant,concentration,ph,minutes)
        st.session_state.analysis={"pollutant":pollutant,"concentration":concentration,"ph":ph,"minutes":minutes,"ranked":ranked}
    if "analysis" in st.session_state:
        d=st.session_state.analysis; ranked=d["ranked"]; best=ranked.iloc[0]
        x,y,z=st.columns(3); x.metric("Top candidate",best["Material"]); y.metric("Illustrative score",f"{best['Illustrative score (%)']}%"); z.metric("Scenario pH",d["ph"])
        fig=px.bar(ranked,x="Material",y="Illustrative score (%)",color="Material",text="Illustrative score (%)",title="Illustrative screening scores — not measured removal")
        fig.update_layout(showlegend=False,yaxis_range=[0,100]); st.plotly_chart(fig,use_container_width=True)
        st.dataframe(ranked,use_container_width=True,hide_index=True)
        st.markdown('<div class="note">A higher score reflects this app’s assumptions only. It does not prove real-world removal efficiency or drinking-water safety.</div>',unsafe_allow_html=True)
        st.download_button("⬇️ Download scenario report (HTML)",report_html(d,ranked),"aquabio_scenario_report.html","text/html",use_container_width=True)

elif page=="What-if Simulator":
    st.title("⚙️ What-if Treatment Simulator")
    a,b,c=st.columns(3)
    material=a.selectbox("Nanomaterial",list(MATERIALS))
    pollutant=a.selectbox("Pollutant",POLLUTANTS)
    concentration=b.slider("Concentration (mg/L)",1,200,50)
    ph=b.slider("pH",2.0,12.0,7.0,0.1)
    minutes=c.slider("Contact time (min)",5,240,60,5)
    st.metric("Illustrative screening score",f"{score(material,pollutant,concentration,ph,minutes):.1f}%")
    ts=np.arange(5,241,5)
    fig=go.Figure(go.Scatter(x=ts,y=[score(material,pollutant,concentration,ph,t) for t in ts],mode="lines",line=dict(width=4)))
    fig.add_vline(x=minutes,line_dash="dash",annotation_text="Selected time")
    fig.update_layout(title="Illustrative score versus contact time",xaxis_title="Minutes",yaxis_title="Illustrative score (%)",yaxis_range=[0,100])
    st.plotly_chart(fig,use_container_width=True)
    ps=np.round(np.arange(2,12.1,.2),1)
    fig2=px.line(x=ps,y=[score(material,pollutant,concentration,p,minutes) for p in ps],labels={"x":"pH","y":"Illustrative score (%)"},title="Illustrative score versus pH")
    fig2.update_layout(yaxis_range=[0,100]); st.plotly_chart(fig2,use_container_width=True)
    st.caption("These curves are produced by a demonstration heuristic, not fitted adsorption or kinetic data.")

elif page=="Material Explorer":
    st.title("🔬 Nanomaterial Explorer")
    name=st.selectbox("Choose a material",list(MATERIALS))
    d=MATERIALS[name]
    st.markdown(f'<div class="dark-card"><h3>{name}</h3><p>Research fit: {", ".join(d["fit"])}</p></div>',unsafe_allow_html=True)
    st.subheader("Potential mechanism"); st.write(d["mechanism"])
    x,y,z=st.columns(3); x.metric("Indicative green profile",f"{d['green']}/5"); y.metric("Indicative reusability",f"{d['reuse']}/5"); z.metric("Relative cost score",f"{d['cost']}/5")
    st.warning(d["caution"])
    st.subheader("Material comparison")
    st.dataframe(pd.DataFrame([{"Material":n,"Potential fit":", ".join(v["fit"]),"Green profile":v["green"],"Reusability":v["reuse"],"Relative cost":v["cost"]} for n,v in MATERIALS.items()]),use_container_width=True,hide_index=True)

elif page=="Body Effects":
    st.title("🫀 Water and the Body")
    st.write("Enter a laboratory result to compare it with a WHO guideline value. This is education, not diagnosis.")
    facts={"Nitrate (as NO3)":(50.0,"Bacteria can turn nitrate into nitrite. Bottle-fed infants are the main concern."),
           "Nitrite (as NO2)":(3.0,"Nitrite can stop haemoglobin from carrying oxygen. Infants are especially sensitive."),
           "Fluoride":(1.5,"Long-term high intake can damage teeth and bones."),
           "Arsenic":(0.01,"Long-term exposure is linked to skin changes and cancer.")}
    name=st.selectbox("Parameter",list(facts))
    limit,note=facts[name]
    value=st.number_input("Measured value (mg/L)",min_value=0.0,value=0.0,format="%.3f",key=name)
    st.metric("WHO guideline value",f"{limit:g} mg/L")
    st.write(note)
    if value>limit: st.warning("Above the guideline value. Confirm the result and seek advice from the local water or health authority.")
    elif value>0: st.info("Not above this guideline value. This alone does not show the water is safe.")
    st.caption("Source: WHO Guidelines for Drinking-water Quality, 4th edition with addenda (2022).")

elif page=="Biology Quiz":
    st.title("🧠 Biology Quiz")
    quiz=[("Which molecule carries oxygen in blood?",["Haemoglobin","Insulin","Keratin"],"Haemoglobin"),
          ("Which group is most sensitive to nitrite?",["Infants","Teenagers","Adults"],"Infants"),
          ("Can clear water contain harmful microbes?",["Yes","No"],"Yes")]
    with st.form("quiz"):
        answers=[st.radio(q,o,index=None) for q,o,_ in quiz]
        done=st.form_submit_button("Check answers")
    if done: st.success(f"Score: {sum(a==c for a,(_,_,c) in zip(answers,quiz))}/{len(quiz)}")

elif page=="Sustainability":
    st.title("🌱 Sustainability Dashboard")
    st.write("Indicative discussion scores only; these are not life-cycle assessment results.")
    df=pd.DataFrame([{"Material":n,"Green profile":d["green"],"Reusability":d["reuse"],"Relative cost":d["cost"]} for n,d in MATERIALS.items()])
    fig=px.bar(df.melt(id_vars="Material",var_name="Dimension",value_name="Indicative score"),x="Material",y="Indicative score",color="Dimension",barmode="group",title="Indicative comparison (1–5)")
    fig.update_layout(yaxis_range=[0,5]); st.plotly_chart(fig,use_container_width=True)
    st.subheader("Questions for a real sustainability assessment")
    st.markdown("- Energy needed for synthesis and treatment\n- Hazard and scarcity of precursors\n- Recovery and reuse without performance loss\n- Nanoparticle leaching and ecotoxicity\n- Regeneration and disposal of spent material\n- Full life-cycle impacts")
    st.info("A material described as green is not automatically safe.")

elif page=="Research Library":
    st.title("📚 Research Library")
    topics={
      "Photocatalysis":"ZnO and TiO₂ are studied for light-assisted degradation of selected organic pollutants. Consider wavelength, intensity, catalyst loading, pH and water composition.",
      "Adsorption":"Biochar and functionalized magnetic materials are studied for uptake of contaminants. Surface area, pore structure, functional groups and competing ions matter.",
      "Magnetic separation":"Fe₃O₄ composites may offer magnetic recovery; recovery efficiency and nanoparticle leaching need testing.",
      "Green synthesis":"Biological routes are researched as alternatives for nanoparticle synthesis. Extract composition, reproducibility, purification and waste generation matter.",
      "Environmental safety":"Assess residual nanoparticles, transformation products, regeneration waste and ecotoxicity, not just pollutant removal."
    }
    for title,body in topics.items():
        with st.expander(title): st.write(body)
    st.warning("Add verified primary papers and DOI links before treating this as a formal bibliography. The app’s scores are not published experimental findings.")

else:
    st.title("ℹ️ About AquaBio Lab")
    st.write("AquaBio Lab is a computational educational prototype exploring nanomaterial-assisted water remediation.")
    st.caption("Adapted from the author's earlier EcoNano AI prototype.")
    st.subheader("Current capabilities")
    st.markdown("- Hypothetical pollutant and treatment-condition inputs\n- Illustrative candidate-material scoring\n- Parameter sensitivity visualizations\n- Material comparison and educational notes\n- Downloadable HTML scenario report\n- Body effects checker and biology quiz")
    st.subheader("Limitations")
    st.markdown("- Compares single entered values only; it is not a full water analysis\n- Does not contain a trained or validated ML model\n- Does not predict certified removal efficiency\n- Does not determine drinking-water safety\n- Does not replace laboratory testing or regulatory guidance")
    st.subheader("Scoring transparency")
    st.write("The heuristic combines a material-specific base value, pollutant-category compatibility, hypothetical pH response, contact-time response and concentration penalty. Coefficients are demonstration assumptions, not fitted experimental parameters.")
    st.error("Never use this prototype as the sole basis for real water-treatment decisions.")

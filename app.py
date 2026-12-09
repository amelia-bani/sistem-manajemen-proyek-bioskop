import copy
import io
import json
from datetime import date, timedelta
from html import escape
from pathlib import Path
from urllib.parse import quote

import networkx as nx
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

from engine import COLS, contoh, validasi, cpm, pert, bandingkan

st.set_page_config(page_title='Manajemen Proyek Bioskop',page_icon='🎬',layout='wide')

st.markdown("""
<style>

/* =================================
   TEMA MAHAGONI - PROYEK BIOSKOP
   ================================= */

:root {
    --mahogany: #351919;
    --mahogany-dark: #281313;
    --mahogany-medium: #512B2B;
    --mahogany-light: #754343;
    --cream: #FFF4E8;
    --gold: #E7BD83;
    --gold-dark: #B88956;
    --border: #9B6B5D;
}

/* BACKGROUND */
.stApp {
    background: linear-gradient(
        135deg,
        #351919,
        #4A2525,
        #603737
    ) !important;
    color: var(--cream) !important;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1400px;
}

/* HEADER */
header[data-testid="stHeader"] {
    background: #351919 !important;
}

/* SIDEBAR */
section[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #281313,
        #512B2B
    ) !important;
    border-right: 1px solid var(--border);
}

section[data-testid="stSidebar"] * {
    color: var(--cream) !important;
}

/* JUDUL */
h1, h2, h3, h4 {
    color: var(--gold) !important;
    font-weight: 800 !important;
}

/* TEKS UMUM */
.stApp p,
.stApp label,
.stApp li,
.stApp .stMarkdown {
    color: var(--cream);
}

/* CAPTION */
.stCaption,
div[data-testid="stCaptionContainer"] {
    color: #E8CFC0 !important;
}

/* KARTU STATISTIK */
div[data-testid="stMetric"] {
    background: linear-gradient(
        145deg,
        #512B2B,
        #754343
    ) !important;
    padding: 22px;
    border-radius: 16px;
    border: 1px solid var(--border);
    box-shadow: 0 5px 18px rgba(0,0,0,0.25);
}

div[data-testid="stMetricLabel"] {
    color: var(--cream) !important;
}

div[data-testid="stMetricValue"] {
    color: var(--gold) !important;
    font-weight: 800 !important;
}

/* KOTAK INFORMASI DAN ALERT */
div[data-testid="stAlert"] {
    background: #512B2B !important;
    border: 1px solid var(--gold-dark) !important;
    border-radius: 12px;
}

div[data-testid="stAlert"] * {
    color: var(--cream) !important;
}

/* INPUT TEKS */
.stTextInput input,
.stTextArea textarea,
.stNumberInput input,
.stDateInput input,
.stTimeInput input {
    background: var(--cream) !important;
    color: var(--mahogany) !important;
    border: 1px solid var(--gold-dark) !important;
    border-radius: 8px !important;
}

.stTextInput input::placeholder,
.stTextArea textarea::placeholder {
    color: #806B60 !important;
}

/* SELECTBOX */
div[data-baseweb="select"] > div {
    background: var(--cream) !important;
    border: 1px solid var(--gold-dark) !important;
    color: var(--mahogany) !important;
}

div[data-baseweb="select"] input,
div[data-baseweb="select"] span {
    color: var(--mahogany) !important;
}

/* MENU DROPDOWN */
div[data-baseweb="popover"],
div[data-baseweb="menu"] {
    background: var(--cream) !important;
}

div[data-baseweb="popover"] * {
    color: var(--mahogany) !important;
}

/* LABEL FORM */
.stTextInput label,
.stTextArea label,
.stNumberInput label,
.stSelectbox label,
.stDateInput label,
.stTimeInput label {
    color: var(--cream) !important;
}

/* CHECKBOX DAN RADIO */
.stCheckbox label,
.stRadio label,
.stMultiSelect label {
    color: var(--cream) !important;
}

/* TOMBOL */
.stButton > button,
.stDownloadButton > button {
    background: linear-gradient(
        90deg,
        #B88956,
        #E7BD83
    ) !important;
    color: #351919 !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 10px 22px;
    font-weight: bold !important;
    transition: 0.3s;
}

.stButton > button *,
.stDownloadButton > button * {
    color: #351919 !important;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: #F2D5A8 !important;
    transform: translateY(-2px);
}

/* TABEL */
div[data-testid="stDataFrame"],
div[data-testid="stTable"] {
    border: 1px solid var(--border);
    border-radius: 12px;
    overflow: hidden;
}

/* EXPANDER */
div[data-testid="stExpander"] {
    background: #512B2B !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px;
}

div[data-testid="stExpander"] summary,
div[data-testid="stExpander"] summary p {
    color: var(--cream) !important;
}

/* TAB MENU */
.stTabs [data-baseweb="tab-list"] {
    background: #512B2B;
    border-radius: 10px;
    gap: 5px;
}

.stTabs [data-baseweb="tab"] {
    color: var(--cream) !important;
}

.stTabs [aria-selected="true"] {
    color: var(--gold) !important;
    border-bottom-color: var(--gold) !important;
}

/* PROGRESS BAR */
.stProgress > div > div > div {
    background: var(--gold) !important;
}

/* PEMBATAS */
hr {
    border-color: var(--border) !important;
}

/* LINK */
a {
    color: var(--gold) !important;
}

/* SCROLLBAR */
::-webkit-scrollbar {
    width: 8px;
}

::-webkit-scrollbar-thumb {
    background: #A77B68;
    border-radius: 10px;
}

::-webkit-scrollbar-track {
    background: #351919;
}

/* FOOTER */
footer {
    visibility: hidden;
}

/* FOKUS INPUT */
input:focus,
textarea:focus {
    border-color: var(--gold) !important;
}

</style>
""", unsafe_allow_html=True)

# =====================================================
# SIDEBAR GAYA RUMAHPLAN (warna tetap mahoni)
# =====================================================
ICONS = {
    'Dashboard': '<rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/>',
    'Manajemen Proyek': '<path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/>',
    'Data Aktivitas': '<line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/><line x1="8" y1="18" x2="21" y2="18"/><line x1="3" y1="6" x2="3.01" y2="6"/><line x1="3" y1="12" x2="3.01" y2="12"/><line x1="3" y1="18" x2="3.01" y2="18"/>',
    'Jaringan Proyek': '<circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><line x1="8.59" y1="13.51" x2="15.42" y2="17.49"/><line x1="15.41" y1="6.51" x2="8.59" y2="10.49"/>',
    'Analisis CPM': '<polygon points="12 2 22 12 12 22 2 12"/>',
    'Analisis PERT': '<polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/>',
    'Gantt Chart': '<line x1="17" y1="10" x2="3" y2="10"/><line x1="21" y1="6" x2="3" y2="6"/><line x1="21" y1="14" x2="3" y2="14"/><line x1="17" y1="18" x2="3" y2="18"/>',
    'Simulasi': '<polyline points="23 4 23 10 17 10"/><polyline points="1 20 1 14 7 14"/><path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"/>',
    'Laporan': '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/>',
}

def icon_url(body):
    svg=('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
         f'stroke="black" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{body}</svg>')
    return 'url("data:image/svg+xml;utf8,'+quote(svg)+'")'

def sidebar_css(menus):
    icon_rules=''
    for i,name in enumerate(menus,1):
        body=ICONS.get(name)
        if not body:
            continue
        url=icon_url(body)
        icon_rules+=(f'section[data-testid="stSidebar"] div[role="radiogroup"] > label:nth-child({i})::before'
                     f'{{-webkit-mask-image:{url};mask-image:{url};}}\n')
    return f"""
<style>
.brand {{display:flex;align-items:center;gap:14px;padding:6px 4px 22px 4px;}}
.brand-icon {{
    width:46px;height:46px;border-radius:14px;flex:none;
    display:flex;align-items:center;justify-content:center;font-size:24px;
    background:linear-gradient(135deg,#B88956,#E7BD83);
    box-shadow:0 6px 16px rgba(0,0,0,.35);
}}
.brand-name {{font-size:1.25rem;font-weight:800;line-height:1.1;color:#FFF4E8 !important;}}
.brand-sub  {{font-size:.8rem;margin-top:2px;opacity:.7;color:#FFF4E8 !important;}}
.side-label {{
    font-size:.72rem;font-weight:700;letter-spacing:.16em;text-transform:uppercase;
    opacity:.55;margin:6px 4px 10px 4px;color:#FFF4E8 !important;
}}
section[data-testid="stSidebar"] div[role="radiogroup"] {{gap:4px;}}
section[data-testid="stSidebar"] div[role="radiogroup"] > label {{
    display:flex;align-items:center;gap:14px;width:100%;
    padding:11px 14px;border-radius:14px;cursor:pointer;transition:background .2s;
}}
section[data-testid="stSidebar"] div[role="radiogroup"] > label > div:first-child {{display:none !important;}}
section[data-testid="stSidebar"] div[role="radiogroup"] > label::before {{
    content:"";flex:none;width:20px;height:20px;
    background-color:currentColor;opacity:.75;
    -webkit-mask-repeat:no-repeat;mask-repeat:no-repeat;
    -webkit-mask-position:center;mask-position:center;
    -webkit-mask-size:contain;mask-size:contain;
}}
section[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {{background:rgba(255,244,232,.07);}}
section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {{
    background:linear-gradient(90deg,rgba(231,189,131,.22),rgba(231,189,131,.08));
    box-shadow:inset 0 0 0 1px rgba(231,189,131,.35);
}}
section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked)::before {{
    background-color:#E7BD83;opacity:1;
}}
section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) p {{
    color:#FFF4E8 !important;font-weight:700;
}}
section[data-testid="stSidebar"] div[role="radiogroup"] > label p {{font-size:.98rem;}}
{icon_rules}
section[data-testid="stSidebar"] div[data-baseweb="select"] > div {{background:#FFF4E8 !important;}}
section[data-testid="stSidebar"] div[data-baseweb="select"] *,
section[data-testid="stSidebar"] div[data-baseweb="select"] input {{
    color:#351919 !important;-webkit-text-fill-color:#351919 !important;opacity:1 !important;}}
section[data-testid="stSidebar"] div[data-baseweb="select"] svg {{fill:#351919 !important;}}
.proj-card {{
    display:flex;align-items:center;gap:12px;margin-top:10px;
    padding:12px 14px;border-radius:14px;
    background:rgba(255,244,232,.06);border:1px solid rgba(155,107,93,.6);
}}
.proj-card-icon {{
    width:34px;height:34px;border-radius:10px;flex:none;
    display:flex;align-items:center;justify-content:center;
    background:rgba(231,189,131,.18);font-size:17px;
}}
.proj-card-name {{font-weight:700;font-size:.92rem;line-height:1.2;color:#FFF4E8 !important;}}
.proj-card-sub  {{font-size:.75rem;opacity:.65;margin-top:2px;color:#FFF4E8 !important;}}
</style>
"""

def render_sidebar(db,menus,title='Proyek Bioskop',subtitle='Project Management'):
    st.markdown(sidebar_css(menus),unsafe_allow_html=True)
    sb=st.sidebar
    sb.markdown(f'<div class="brand"><div class="brand-icon">🎬</div>'
                f'<div><div class="brand-name">{escape(title)}</div>'
                f'<div class="brand-sub">{escape(subtitle)}</div></div></div>',unsafe_allow_html=True)
    sb.markdown('<div class="side-label">Menu utama</div>',unsafe_allow_html=True)
    menu=sb.radio('Menu',menus,label_visibility='collapsed')
    ids=list(db['proyek'])
    sb.markdown('<div class="side-label" style="margin-top:26px">Proyek aktif</div>',unsafe_allow_html=True)
    pid=None
    if ids:
        pid=sb.selectbox('Proyek aktif',ids,label_visibility='collapsed',
                         format_func=lambda k:f"{k} — {db['proyek'][k]['nama']}")
        p=db['proyek'][pid]
        sb.markdown(f'<div class="proj-card"><div class="proj-card-icon">🎞️</div>'
                    f'<div><div class="proj-card-name">{escape(p["nama"])}</div>'
                    f'<div class="proj-card-sub">{escape(p["mulai"])} s/d {escape(p["target"])}</div></div></div>',
                    unsafe_allow_html=True)
    else:
        sb.caption('Belum ada proyek. Buat di Manajemen Proyek.')
    return menu,pid

ROOT=Path(__file__).resolve().parent
DB=ROOT/'data'/'proyek.json'

def load():
    if not DB.exists():
        return {'proyek':{}}
    try:
        result=json.loads(DB.read_text(encoding='utf-8'))
        if not isinstance(result.get('proyek'),dict):
            raise ValueError('Struktur penyimpanan tidak valid.')
        return result
    except (ValueError,OSError) as err:
        st.error(f'Gagal membaca data tersimpan: {err}. Pulihkan cadangan sebelum melanjutkan.')
        st.stop()

def save(db):
    DB.parent.mkdir(parents=True,exist_ok=True)
    temp=DB.with_suffix('.tmp')
    temp.write_text(json.dumps(db,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
    temp.replace(DB)

# =====================================================
# GANTT CHART (gaya Sijadwal UMKM)
# =====================================================
SATUAN='hari'
GANTT_KRITIS='#F59E0B'
GANTT_KRITIS_LINE='#D97706'
GANTT_NON='#14B8A6'
GANTT_NON_LINE='#0D9488'
GANTT_TARGET='#DC2626'

def _preds(v):
    if v is None or (isinstance(v,float) and pd.isna(v)):
        return []
    return [x.strip() for x in str(v).split(',') if x.strip()]

def gantt(table,title,target=None,panah=False,tampil_slack=False,xmax=None):
    """Batang oranye (kritis) dan tosca (nonkritis), durasi di dalam batang,
    garis target merah putus-putus, panah ketergantungan dan slack opsional."""
    table=table.sort_values(['ES','ID']).reset_index(drop=True)
    pendek=lambda s,n=38:s if len(s)<=n else s[:n-1]+'…'
    labels=table.ID.astype(str)+' · '+table.Aktivitas.astype(str).map(pendek)
    penuh=table.ID.astype(str)+' · '+table.Aktivitas.astype(str)
    durasi=table.EF-table.ES
    fig=go.Figure()

    for critical,name,color,line in [(True,'Aktivitas kritis',GANTT_KRITIS,GANTT_KRITIS_LINE),
                                     (False,'Nonkritis',GANTT_NON,GANTT_NON_LINE)]:
        mask=(table.Kritis==critical).to_numpy()
        if not mask.any():
            continue
        d=table[mask]
        fig.add_trace(go.Bar(
            name=name,y=labels[mask],x=durasi[mask],base=d.ES,orientation='h',width=0.75,
            marker=dict(color=color,line=dict(color=line,width=1)),
            text=[f'{v:g}' for v in durasi[mask]],textposition='inside',insidetextanchor='middle',
            textfont=dict(size=11,color='#1F2937'),
            customdata=pd.concat([penuh[mask],d[['ES','EF','Slack']]],axis=1).values,
            hovertemplate=('<b>%{customdata[0]}</b><br>Mulai: '+SATUAN+' %{customdata[1]:g}'
                           '<br>Selesai: '+SATUAN+' %{customdata[2]:g}<br>Durasi: %{x:g} '+SATUAN
                           +'<br>Slack: %{customdata[3]:g}<extra></extra>')))

    if tampil_slack:
        sm=(table.Slack>0).to_numpy()
        if sm.any():
            s=table[sm]
            fig.add_trace(go.Bar(
                name='Slack',y=labels[sm],x=s.Slack,base=s.EF,orientation='h',width=0.75,
                marker=dict(color='rgba(20,184,166,0.15)',line=dict(color=GANTT_NON,width=1)),
                hovertemplate='Slack: %{x:g} '+SATUAN+'<extra></extra>'))

    if panah and 'Predecessor' in table.columns:
        idx=table.set_index('ID')
        lab=dict(zip(table.ID,labels))
        for r in table.itertuples():
            for p in _preds(r.Predecessor):
                if p in idx.index:
                    fig.add_annotation(x=r.ES,y=lab[r.ID],ax=idx.loc[p,'EF'],ay=lab[p],
                        xref='x',yref='y',axref='x',ayref='y',showarrow=True,
                        arrowhead=2,arrowsize=1,arrowwidth=1,arrowcolor='rgba(60,60,60,0.55)')

    akhir=max(float(table.EF.max()),float(target or 0),float(xmax or 0))
    if target:
        fig.add_vline(x=target,line_dash='dash',line_color=GANTT_TARGET,line_width=1.5,
                      annotation_text=f'Target {target}',annotation_position='top right',
                      annotation_font=dict(color=GANTT_TARGET,size=11))

    fig.update_layout(
        title=dict(text=f'<b>{title}</b>',x=0.0,xanchor='left',y=0.97,yanchor='top',
                   font=dict(size=14,color='#1F2937')),
        barmode='overlay',height=max(420,31*len(table)+160),
        margin=dict(l=10,r=30,t=95,b=55),
        plot_bgcolor='white',paper_bgcolor='white',
        font=dict(size=11,color='#4B5563'),
        legend=dict(orientation='h',x=0.0,y=1.02,yanchor='bottom',font=dict(size=11,color='#4B5563')),
        xaxis=dict(title=f'Waktu ({SATUAN})',range=[0,akhir+1],dtick=5 if SATUAN=='hari' else 1,showgrid=True,
                   gridcolor='rgba(0,0,0,0.07)',zeroline=False),
        yaxis=dict(title=None,autorange='reversed',automargin=True,showgrid=False,
                   categoryorder='array',categoryarray=list(labels)))
    return fig

def _pred_list(v):
    if v is None or (isinstance(v,float) and pd.isna(v)):
        return []
    if isinstance(v,(list,tuple)):
        return [str(x).strip() for x in v if str(x).strip()]
    return [x.strip() for x in str(v).split(',') if x.strip()]

def jadwal_tunda(raw,aktivitas,tunda):
    # Hitung ulang CPM bila waktu MULAI satu aktivitas ditunda; durasi semua aktivitas tetap.
    ids=[str(i) for i in raw['ID']]
    dur={i:float(d) for i,d in zip(ids,raw['Durasi'])}
    nama=dict(zip(ids,raw['Aktivitas']))
    pred={i:[x for x in _pred_list(p) if x in dur] for i,p in zip(ids,raw['Predecessor'])}
    G=nx.DiGraph();G.add_nodes_from(ids)
    for i,ps in pred.items():
        for x in ps:
            G.add_edge(x,i)
    order=list(nx.topological_sort(G))
    ES,EF,LS,LF={},{},{},{}
    for i in order:
        ES[i]=max([EF[x] for x in pred[i]],default=0.0)+(float(tunda) if i==str(aktivitas) else 0.0)
        EF[i]=ES[i]+dur[i]
    T=max(EF.values()) if EF else 0.0
    for i in reversed(order):
        LF[i]=min([LS[x] for x in G.successors(i)],default=T)
        LS[i]=LF[i]-dur[i]
    rows=[]
    for i in ids:
        sl=LS[i]-ES[i]
        rows.append({'ID':i,'Aktivitas':nama[i],'Durasi':dur[i],'ES':ES[i],'EF':EF[i],
                     'LS':LS[i],'LF':LF[i],'Slack':sl,'Kritis':abs(sl)<1e-9})
    return pd.DataFrame(rows),T

def network(table,graph):
    """Diagram AON: tiap simpul dibagi empat (atas=ES, kanan=EF, kiri=LS, bawah=LF)."""
    import math
    R,XS,YS,PAD=44,175,180,56
    CRIT,EDGE='#e45756','#94a3b8'
    C_ES,C_EF,C_LF,C_LS='#8FCDEE','#F2B72E','#7FCBA6','#E8907C'
    gens=[list(n) for n in nx.topological_generations(graph)]
    rows=max(len(n) for n in gens) if gens else 1
    W=2*(PAD+R)+max(len(gens)-1,0)*XS
    H=2*(PAD+R)+(rows-1)*YS+26
    cy0=PAD+R+(rows-1)*YS/2
    pos={}
    for lvl,nodes in enumerate(gens):
        for j,node in enumerate(nodes):
            pos[node]=(PAD+R+lvl*XS,cy0+(j-(len(nodes)-1)/2)*YS)
    m=table.set_index('ID')
    fmt=lambda v:f'{float(v):g}'
    def pt(cx,cy,r,deg):
        a=math.radians(deg)
        return cx+r*math.cos(a),cy+r*math.sin(a)
    def wedge(cx,cy,a0,a1,color):
        x0,y0=pt(cx,cy,R,a0);x1,y1=pt(cx,cy,R,a1)
        return f'<path d="M{cx:.1f},{cy:.1f} L{x0:.1f},{y0:.1f} A{R},{R} 0 0 1 {x1:.1f},{y1:.1f} Z" fill="{color}" stroke="#ffffff" stroke-width="2"/>'
    parts=[]
    # Panah: nonkritis dulu, kritis terakhir agar di atas.
    edges=[]
    for u,v in graph.edges:
        iscrit=bool(m.loc[u,'Kritis'] and m.loc[v,'Kritis'] and abs(m.loc[u,'EF']-m.loc[v,'ES'])<1e-8)
        edges.append((iscrit,u,v))
    for iscrit,u,v in sorted(edges,key=lambda e:e[0]):
        (x1,y1),(x2,y2)=pos[u],pos[v]
        d=math.hypot(x2-x1,y2-y1) or 1
        ux,uy=(x2-x1)/d,(y2-y1)/d
        sx,sy=x1+ux*(R+4),y1+uy*(R+4)
        ex,ey=x2-ux*(R+4),y2-uy*(R+4)
        col,wd,mk=(CRIT,3.5,'arrC') if iscrit else (EDGE,2.2,'arrN')
        parts.append(f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{col}" stroke-width="{wd}" marker-end="url(#{mk})"/>')
    for i in graph.nodes:
        cx,cy=pos[i]
        es,ef,slack,dur=m.loc[i,'ES'],m.loc[i,'EF'],m.loc[i,'Slack'],m.loc[i,'Durasi']
        ls,lf=es+slack,ef+slack
        crit=bool(m.loc[i,'Kritis'])
        ring=CRIT if crit else EDGE
        tip=escape(f"{i} - {m.loc[i,'Aktivitas']} | Durasi {fmt(dur)} {SATUAN} | ES {fmt(es)}, EF {fmt(ef)}, LS {fmt(ls)}, LF {fmt(lf)} | Slack {fmt(slack)}")
        g=[f'<g><title>{tip}</title>']
        g+= [wedge(cx,cy,-135,-45,C_ES),wedge(cx,cy,-45,45,C_EF),wedge(cx,cy,45,135,C_LF),wedge(cx,cy,135,225,C_LS)]
        g.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R}" fill="none" stroke="{ring}" stroke-width="5"/>')
        g.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R*0.46:.1f}" fill="#F4F4F4"/>')
        for deg,val in [(-90,es),(0,ef),(90,lf),(180,ls)]:
            tx,ty=pt(cx,cy,R*0.74,deg)
            g.append(f'<text x="{tx:.1f}" y="{ty+5:.1f}" text-anchor="middle" font-size="14" font-weight="700" fill="#1f2d3a">{fmt(val)}</text>')
        g.append(f'<text x="{cx:.1f}" y="{cy-1:.1f}" text-anchor="middle" font-size="15" font-weight="800" fill="#1f2d3a">{escape(str(i))}</text>')
        g.append(f'<text x="{cx:.1f}" y="{cy+13:.1f}" text-anchor="middle" font-size="12" font-weight="600" fill="#1f2d3a">{fmt(dur)}</text>')
        g.append(f'<text x="{cx:.1f}" y="{cy+R+22:.1f}" text-anchor="middle" font-size="13" font-weight="700" fill="#FFF4E8">Slack = {fmt(slack)}</text>')
        g.append('</g>')
        parts.append(''.join(g))
    svg=(f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" '
         f'style="width:100%;min-width:{int(W*0.7)}px;height:auto;display:block" '
         'font-family="Source Sans 3, Segoe UI, Arial, sans-serif">'
         '<defs>'
         f'<marker id="arrC" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="13" markerHeight="13" orient="auto" markerUnits="userSpaceOnUse"><path d="M0,0 L12,6 L0,12 z" fill="{CRIT}"/></marker>'
         f'<marker id="arrN" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="11" markerHeight="11" orient="auto" markerUnits="userSpaceOnUse"><path d="M0,0 L12,6 L0,12 z" fill="{EDGE}"/></marker>'
         '</defs>'+''.join(parts)+'</svg>')
    chip=lambda c:f'<span style="display:inline-block;width:12px;height:12px;border-radius:50%;border:3px solid {c};margin-right:6px;vertical-align:-2px"></span>'
    legend=('<div style="display:flex;flex-wrap:wrap;gap:8px 22px;padding:2px 4px 12px 4px;font-size:13px;color:#FFF4E8">'
            f'<span>{chip(CRIT)}Aktivitas kritis</span><span>{chip(EDGE)}Aktivitas nonkritis</span>'
            '<span>Atas = ES</span><span>Kanan = EF</span><span>Kiri = LS</span><span>Bawah = LF</span>'
            f'<span>Tengah = ID dan durasi ({SATUAN})</span></div>')
    html=('<div style="background:#2B1616;border:1px solid #9B6B5D;border-radius:16px;padding:18px 18px 10px 18px;overflow-x:auto">'
          +legend+svg+'</div>')
    height=int(H*min(1,1250/W))+120
    return html,height

def download_csv(label,df,name):
    st.download_button(label,df.to_csv(index=False).encode('utf-8-sig'),file_name=name,mime='text/csv')

def paths_text(paths):
    return '; '.join(' → '.join(p) for p in paths)

def paths_df(paths,tbl):
    dur=dict(zip(tbl.ID.astype(str),tbl.Durasi.astype(float)))
    return pd.DataFrame([{'Jalur':' → '.join(map(str,p)),'Jumlah_aktivitas':len(p),
                          'Durasi':sum(dur.get(str(i),0.0) for i in p)} for p in paths])

def tampil_jalur(paths,tbl,total_durasi):
    dfp=paths_df(paths,tbl)
    st.dataframe(dfp,hide_index=True)
    ok=(not dfp.empty) and bool(((dfp.Durasi-float(total_durasi)).abs()<1e-6).all())
    if ok:
        st.caption(f'✔ Durasi setiap jalur kritis sama dengan durasi proyek ({float(total_durasi):g} {SATUAN}).')
    else:
        st.warning('Durasi jalur kritis tidak sama dengan durasi proyek. Periksa data predecessor dan durasi.')

def analisis_skenario(raw,project,baseline,total):
    # Ringkasan semua skenario (ubah durasi dan tunda waktu mulai) terhadap baseline.
    info=baseline.copy();info['ID']=info.ID.astype(str);info['Kritis']=info.Kritis.astype(bool);info=info.set_index('ID')
    dur0={str(i):float(d) for i,d in zip(raw['ID'],raw['Durasi'])}
    rows=[]
    for nama,records in project.get('skenario',{}).items():
        rec=pd.DataFrame(records);rec['ID']=rec['ID'].astype(str)
        tt,dd,pp,_=cpm(pd.DataFrame(records))
        ubah=[(i,dur0[i],float(d)) for i,d in zip(rec['ID'],rec['Durasi']) if i in dur0 and abs(float(d)-dur0[i])>1e-9]
        if ubah:
            perub='; '.join(f'{i}: {a:g} → {b:g}' for i,a,b in ubah)
            status=', '.join(f"{i} ({'kritis' if info.loc[i,'Kritis'] else 'nonkritis, slack '+format(float(info.loc[i,'Slack']),'g')})" for i,_,_ in ubah)
            i0,a0,b0=ubah[0]
            kategori=('Perpanjang' if b0>a0 else 'Percepat')+(' aktivitas kritis' if info.loc[i0,'Kritis'] else ' aktivitas nonkritis')
            akt=', '.join(i for i,_,_ in ubah)
        else:
            perub,status,kategori,akt='(tidak ada perubahan durasi)','-','-','-'
        rows.append({'Skenario':nama,'Tipe':'Ubah durasi','Kategori':kategori,'Aktivitas':akt,'Perubahan':perub,
                     'Status_awal':status,'Durasi_proyek':dd,'Selisih_vs_baseline':dd-total,
                     'Jalur_kritis':paths_text(pp)})
    for nama,cfg in project.get('tunda',{}).items():
        a=str(cfg['aktivitas']);d=float(cfg['tunda'])
        if a not in info.index:
            continue
        _,T=jadwal_tunda(raw,a,d)
        sl=float(info.loc[a,'Slack'])
        if info.loc[a,'Kritis']:
            kategori='Tunda aktivitas kritis';status='kritis'
        elif d<=sl+1e-9:
            kategori='Tunda nonkritis, dalam slack';status=f'nonkritis, slack {sl:g}'
        else:
            kategori='Tunda nonkritis, melebihi slack';status=f'nonkritis, slack {sl:g}'
        rows.append({'Skenario':nama,'Tipe':'Tunda waktu mulai','Kategori':kategori,'Aktivitas':a,
                     'Perubahan':f'mulai ditunda {d:g}','Status_awal':f'{a} ({status})',
                     'Durasi_proyek':T,'Selisih_vs_baseline':T-total,'Jalur_kritis':'-'})
    return pd.DataFrame(rows)

def rekomendasi(table,duration,critical_paths,target,satuan,analisis,summary,pert_paths):
    out=[]
    sel=float(duration)-float(target)
    if sel>1e-9:
        out.append(f'Durasi proyek {duration:g} {satuan} melebihi target {target:g} {satuan} sebesar {sel:g} {satuan}. Percepat aktivitas kritis (misalnya menambah sumber daya) atau tinjau ulang target penyelesaian.')
    elif sel<-1e-9:
        out.append(f'Durasi proyek {duration:g} {satuan} lebih cepat {-sel:g} {satuan} dari target {target:g} {satuan}. Cadangan waktu ini dapat dipakai sebagai penyangga risiko keterlambatan.')
    else:
        out.append(f'Durasi proyek tepat sama dengan target ({target:g} {satuan}) tanpa cadangan waktu. Keterlambatan sekecil apa pun pada aktivitas kritis akan membuat proyek melewati target.')
    kr=table[table.Kritis.astype(bool)]
    out.append(f"Fokuskan pengawasan pada {len(kr)} aktivitas kritis ({', '.join(kr.ID.astype(str))}) karena slack = 0; keterlambatan di aktivitas ini langsung memundurkan proyek.")
    nk=table[~table.Kritis.astype(bool)]
    if not nk.empty:
        top=nk.sort_values('Slack',ascending=False).iloc[0]
        out.append(f'Aktivitas {top.ID} ({top.Aktivitas}) memiliki slack terbesar ({float(top.Slack):g} {satuan}). Sumber daya dapat dialihkan dari aktivitas ini ke aktivitas kritis selama penundaannya tidak melebihi slack.')
    if analisis is not None and not analisis.empty:
        a=analisis.sort_values('Selisih_vs_baseline')
        buruk=a.iloc[-1];baik=a.iloc[0]
        sb=float(buruk['Selisih_vs_baseline']);sk=float(baik['Selisih_vs_baseline'])
        if sb>1e-9:
            out.append(f"Skenario paling berisiko adalah \"{buruk['Skenario']}\" ({buruk['Perubahan']}), yang memundurkan proyek {sb:g} {satuan}. Aktivitas {buruk['Aktivitas']} paling berpengaruh pada jadwal dan perlu dijaga ketat.")
        if sk<-1e-9:
            out.append(f"Skenario paling efektif mempercepat proyek adalah \"{baik['Skenario']}\" ({baik['Perubahan']}) dengan penghematan {-sk:g} {satuan}. Prioritaskan percepatan pada aktivitas {baik['Aktivitas']}.")
        aman=a[a['Selisih_vs_baseline'].abs()<1e-9]
        if not aman.empty:
            out.append('Skenario berikut tidak mengubah durasi proyek karena perubahannya tertampung slack: '+'; '.join(aman['Skenario'])+'. Perubahan semacam ini relatif aman dilakukan.')
        if a['Kategori'].astype(str).str.startswith('Percepat').any():
            out.append('Perhatikan kemungkinan perpindahan jalur kritis pada skenario percepatan: setelah durasi aktivitas kritis dipangkas, jalur lain dapat menjadi kritis sehingga penghematan waktu tidak sebesar pengurangan durasinya.')
    else:
        out.append('Belum ada skenario simulasi. Buat skenario perubahan durasi atau tunda waktu mulai untuk menilai dampaknya sebelum mengambil keputusan.')
    if summary is not None and len(summary)==1 and 'Probabilitas' in summary.columns:
        pr=float(summary.Probabilitas.iloc[0])
        if pr<0.5:
            out.append(f'Peluang selesai sesuai target menurut pendekatan PERT hanya {pr:.2%} (rendah). Siapkan rencana mitigasi risiko atau pertimbangkan memperpanjang target.')
        elif pr<0.8:
            out.append(f'Peluang selesai sesuai target menurut pendekatan PERT {pr:.2%} (sedang). Pantau aktivitas dengan rentang estimasi a-b yang lebar.')
        else:
            out.append(f'Peluang selesai sesuai target menurut pendekatan PERT {pr:.2%} (tinggi), tetapi tetap bergantung pada asumsi distribusi normal dan independensi durasi.')
    elif summary is not None and len(summary)>1:
        out.append('Terdapat beberapa jalur kritis PERT; pantau semuanya karena probabilitas per jalur bukan peluang gabungan proyek.')
    if {tuple(x) for x in pert_paths}!={tuple(x) for x in critical_paths}:
        out.append('Jalur kritis PERT berbeda dari CPM. Pantau jalur dari kedua metode karena ketidakpastian durasi dapat memindahkan jalur kritis.')
    return out

db=load()
menus=['Dashboard','Manajemen Proyek','Data Aktivitas','Jaringan Proyek','Analisis CPM','Analisis PERT','Gantt Chart','Simulasi','Laporan']
menu,pid=render_sidebar(db,menus)
st.title(menu)
st.caption('Aplikasi penjadwalan proyek pengembangan website tiket bioskop, bukan website penjualan tiket.')

if menu=='Manajemen Proyek':
    mode=st.radio('Tindakan',['Buat proyek baru','Ubah proyek aktif'],horizontal=True)
    editing=mode=='Ubah proyek aktif'
    if editing and pid is None:
        st.info('Buat proyek terlebih dahulu.');st.stop()
    old=db['proyek'][pid] if editing else {}
    with st.form('project_form'):
        project_id=st.text_input('ID proyek',value=pid if editing else '',disabled=editing).strip()
        nama=st.text_input('Nama proyek',value=old.get('nama','Pengembangan Sistem Pembelian Tiket Bioskop'))
        deskripsi=st.text_area('Deskripsi',value=old.get('deskripsi','Pemesanan kursi, simulasi pembayaran, dan e-ticket.'))
        mulai=st.date_input('Tanggal mulai',value=date.fromisoformat(old['mulai']) if editing else date.today())
        target=st.date_input('Target selesai',value=date.fromisoformat(old['target']) if editing else date.today()+timedelta(days=27))
        satuan_in=st.selectbox('Satuan waktu',['hari','minggu'],index=1 if 'minggu' in str(old.get('satuan','')).lower() else 0)
        st.caption('Durasi aktivitas diisi dalam satuan ini (ubah satuan tidak mengonversi durasi yang sudah ada). Target dihitung dari selisih tanggal lalu dikonversi (1 minggu = 7 hari). Awal proyek = 0.')
        submitted=st.form_submit_button('Simpan proyek')
    if submitted:
        if not project_id or not nama.strip():
            st.error('ID dan nama wajib diisi.')
        elif not editing and project_id in db['proyek']:
            st.error('ID proyek sudah digunakan.')
        elif target<mulai:
            st.error('Target selesai tidak boleh sebelum tanggal mulai.')
        else:
            db['proyek'][project_id]={**old,'nama':nama.strip(),'deskripsi':deskripsi,
                'mulai':mulai.isoformat(),'target':target.isoformat(),'satuan':satuan_in,
                'aktivitas':old.get('aktivitas',[]),'skenario':old.get('skenario',{})}
            save(db);st.success('Tersimpan. Pilih proyek di sidebar bila membuat proyek baru.');st.rerun()
    st.stop()

if pid is None:
    st.info('Mulai dari menu Manajemen Proyek → Buat proyek baru.');st.stop()
project=db['proyek'][pid]
raw=pd.DataFrame(project['aktivitas'],columns=COLS)
satuan='minggu' if 'minggu' in str(project.get('satuan','hari')).lower() else 'hari'
SATUAN=satuan
faktor=7 if satuan=='minggu' else 1
_hari_target=(date.fromisoformat(project['target'])-date.fromisoformat(project['mulai'])).days
target=_hari_target if faktor==1 else round(_hari_target/faktor,2)

if menu=='Data Aktivitas':
    st.info('Gunakan predecessor dipisahkan koma, misalnya D,E. Kosong berarti aktivitas awal. Klik dua kali sel untuk mengubah; baris baru tersedia di bagian bawah.')
    if st.button('Isi / reset dengan 12 aktivitas contoh'):
        project['aktivitas']=contoh().to_dict('records');project['skenario']={};project['tunda']={}
        save(db);st.rerun()
    st.caption('Peringatan: menyimpan perubahan baseline menghapus skenario lama agar tidak tercampur dengan dataset baru.')
    edited=st.data_editor(raw,num_rows='dynamic',hide_index=True,key=f'editor_{pid}')
    if st.button('Validasi dan simpan aktivitas',type='primary'):
        try:
            clean,_=validasi(edited)
            project['aktivitas']=clean.to_dict('records');project['skenario']={};project['tunda']={};save(db)
            st.success('Data valid dan tersimpan. CPM, PERT, jaringan, serta Gantt menggunakan data baru.')
        except ValueError as err:
            st.error(str(err))
    if not raw.empty:
        download_csv('Unduh data aktivitas CSV',raw,'data_aktivitas.csv')
    st.stop()

try:
    baseline,total,paths,graph=cpm(raw)
    ptable,psummary,ppaths=pert(raw,target)
except ValueError as err:
    st.warning(str(err));st.info('Buka Data Aktivitas untuk mengisi atau memperbaiki data.');st.stop()

scenarios=project.get('skenario',{})
if menu=='Simulasi':
    st.subheader('Buat skenario dari baseline')
    st.caption('Setiap skenario dimulai dari baseline. Nilai a, m, b hanya berubah bila opsi PERT diaktifkan.')
    if st.button('Buat tiga skenario contoh'):
        expected=contoh()
        same=(raw[COLS].fillna('').astype(str).reset_index(drop=True).equals(expected[COLS].fillna('').astype(str)))
        # Perbandingan numerik terpisah agar 2 dan 2.0 tidak dianggap berbeda.
        try:
            clean,_=validasi(raw);ex,_=validasi(expected)
            same=clean[['ID','Aktivitas','Predecessor']].equals(ex[['ID','Aktivitas','Predecessor']]) and all((clean[c].to_numpy()==ex[c].to_numpy()).all() for c in ['Durasi','a','m','b'])
        except (ValueError,TypeError):
            same=False
        if not same:
            st.error('Fitur contoh hanya untuk baseline 12 aktivitas asli. Gunakan formulir di bawah untuk data lainnya.')
        else:
            for name,act,dur in [('S1 - E menjadi 7 hari','E',7),('S2 - G menjadi 6 hari','G',6),('S3 - D menjadi 2 hari','D',2)]:
                temp=raw.copy();temp.loc[temp.ID==act,'Durasi']=dur
                project['skenario'][name]=temp.to_dict('records')
            save(db);st.rerun()
    with st.form('simulation'):
        name=st.text_input('Nama skenario')
        act=st.selectbox('Aktivitas',list(raw.ID))
        new_dur=st.number_input(f'Durasi CPM baru ({satuan})',min_value=.01,value=4.,step=.5)
        change_pert=st.checkbox('Ubah juga estimasi PERT aktivitas ini')
        a=st.number_input('a baru',min_value=0.,value=1.)
        m=st.number_input('m baru',min_value=0.,value=2.)
        b=st.number_input('b baru',min_value=0.,value=4.)
        submit=st.form_submit_button('Hitung dan simpan skenario')
    if submit:
        if not name.strip() or name.strip()=='Baseline':
            st.error('Isi nama skenario selain Baseline.')
        elif name.strip() in scenarios:
            st.error('Nama skenario sudah ada. Gunakan nama lain.')
        else:
            trial=raw.copy();trial.loc[trial.ID==act,'Durasi']=new_dur
            if change_pert:
                trial.loc[trial.ID==act,['a','m','b']]=[a,m,b]
            try:
                clean,_=validasi(trial)
                project.setdefault('skenario',{})[name.strip()]=clean.to_dict('records')
                save(db);st.rerun()
            except ValueError as err:
                st.error(str(err))

options=['Baseline']+list(project.get('skenario',{}))
selected=st.selectbox('Dataset hasil yang ditampilkan',options,key=f'view_{pid}_{menu}')
active=raw if selected=='Baseline' else pd.DataFrame(project['skenario'][selected])
table,duration,critical_paths,g=cpm(active)
pt,summary,pert_paths=pert(active,target)
comparison=bandingkan(baseline,table)
st.caption(f'Proyek: {project["nama"]} | Dataset: {selected} | Target: {target:g} {satuan}')

if menu=='Dashboard':
    cols=st.columns(4)
    for col,title,value in zip(cols,['Jumlah aktivitas',f'Durasi CPM ({satuan})','Aktivitas kritis',f'Target ({satuan})'],
                               [len(table),f'{duration:g}',int(table.Kritis.sum()),target]):
        col.metric(title,value)
    st.subheader('Jalur kritis CPM');tampil_jalur(critical_paths,table,duration)
    st.metric(f'Expected duration PERT ({satuan})',f'{summary.TE_proyek.iloc[0]:.4f}')
    if len(summary)==1:
        st.metric('Pendekatan probabilitas PERT',f'{summary.Probabilitas.iloc[0]:.2%}')
    else:
        st.warning('Beberapa jalur kritis PERT. Probabilitas per jalur bukan probabilitas gabungan proyek.')
    st.dataframe(summary,hide_index=True)
    st.plotly_chart(gantt(table,'Ringkasan jadwal',target=target),width='stretch')
elif menu=='Analisis CPM':
    st.metric(f'Durasi proyek ({satuan})',f'{duration:g}')
    st.write('Jalur kritis dan durasinya:')
    tampil_jalur(critical_paths,table,duration)
    st.dataframe(table,hide_index=True)
    download_csv('Unduh hasil CPM',table,'hasil_cpm.csv')
    st.latex(r'EF_i=ES_i+D_i,\quad LS_i=LF_i-D_i,\quad Slack_i=LS_i-ES_i')
elif menu=='Analisis PERT':
    st.dataframe(pt,hide_index=True);st.dataframe(summary,hide_index=True)
    st.write('Jalur kritis PERT: '+paths_text(pert_paths))
    st.info('Pendekatan normal per jalur dengan asumsi independensi durasi. Tidak menjamin peluang proyek yang tepat; perpindahan jalur dan keterbatasan sumber daya belum dimodelkan.')
    if len(pert_paths)>1:
        st.warning('Jangan menjumlahkan varians seluruh aktivitas kritis atau menganggap salah satu probabilitas jalur sebagai peluang gabungan proyek.')
    if {tuple(x) for x in pert_paths}!={tuple(x) for x in critical_paths}:
        st.warning('Jalur kritis PERT berbeda dari CPM karena TE berbeda dari durasi tetap.')
    st.latex(r'TE=(a+4m+b)/6,\quad Var=((b-a)/6)^2,\quad Z=(T-TE_p)/\sigma_p')
    download_csv('Unduh tabel PERT',pt,'hasil_pert.csv')
elif menu=='Jaringan Proyek':
    st.write('AON: simpul = aktivitas; panah = ketergantungan. Merah = kritis. Durasi pada simpul memakai CPM.')
    net_html,net_h=network(table,g)
    components.html(net_html,height=net_h,scrolling=True)
    st.write('Jalur kritis dan durasinya:')
    tampil_jalur(critical_paths,table,duration)
elif menu=='Gantt Chart':
    st.markdown(
        '<div style="display:flex;gap:12px;align-items:stretch;margin:4px 0 14px 0">'
        '<div style="width:4px;border-radius:4px;background:linear-gradient(180deg,#14B8A6,#F59E0B)"></div>'
        '<div><div style="font-size:1.15rem;font-weight:700;color:#FFF4E8">Jadwal pelaksanaan proyek</div>'
        '<div style="font-size:.85rem;opacity:.8;color:#FFF4E8">'
        'Batang oranye = aktivitas kritis. Batang tosca = nonkritis. Garis putus-putus = target penyelesaian.</div></div>'
        '</div>',unsafe_allow_html=True)
    c1,c2=st.columns(2)
    panah=c1.checkbox('Tampilkan panah ketergantungan')
    tslack=c2.checkbox('Tampilkan slack aktivitas nonkritis')
    fig=gantt(table,'Gantt Chart Pelaksanaan Proyek — '+selected,target=target,panah=panah,tampil_slack=tslack)
    st.plotly_chart(fig,width='stretch')
    st.download_button('⬇️ Download Gantt Chart HTML',fig.to_html(include_plotlyjs='cdn'),
                       file_name='gantt_chart.html',mime='text/html')
    dates=table[['ID','Aktivitas','Durasi','ES','EF','Slack','Kritis']].copy()
    dates['Tanggal_mulai']=pd.Timestamp(project['mulai'])+pd.to_timedelta(dates.ES*faktor,unit='D')
    dates['Tanggal_selesai']=pd.Timestamp(project['mulai'])+pd.to_timedelta(dates.EF*faktor,unit='D')
    st.dataframe(dates,hide_index=True)
    st.caption('Gunakan ikon kamera pada toolbar diagram untuk ekspor PNG. Jadwal selalu dihitung dari ES/EF.')
    download_csv('Unduh jadwal Gantt CSV',dates,'jadwal_gantt.csv')
elif menu=='Simulasi':
    st.subheader('Perbandingan dengan baseline')
    st.metric(f'Durasi skenario ({satuan})',f'{duration:g}',delta=f'{duration-total:+g} {satuan}',delta_color='inverse')
    st.write('Jalur baseline: '+paths_text(paths))
    st.write('Jalur aktif: '+paths_text(critical_paths))
    st.write(f'Aktivitas kritis: {int(baseline.Kritis.sum())} → {int(table.Kritis.sum())}')
    st.dataframe(table,hide_index=True)
    st.dataframe(comparison,hide_index=True)
    st.plotly_chart(gantt(baseline,'Baseline',target=target),width='stretch',key='gantt_baseline')
    st.plotly_chart(gantt(table,selected,target=target),width='stretch',key='gantt_simulasi')
    st.subheader('PERT dataset aktif')
    st.dataframe(summary,hide_index=True)
    st.caption('Jika a/m/b tidak diubah, analisis PERT tetap sama seperti baseline.')

    # ---------- SIMULASI TUNDA WAKTU MULAI ----------
    st.divider()
    st.subheader('Simulasi tunda waktu mulai aktivitas')
    st.caption('Durasi aktivitas tetap. Yang diubah hanya waktu mulainya (ditunda), lalu jadwal dihitung ulang dari baseline.')
    tunda_db=project.setdefault('tunda',{})
    bl=baseline.copy();bl['ID']=bl.ID.astype(str);bl['Kritis']=bl.Kritis.astype(bool)

    if st.button('Buat tiga skenario tunda contoh'):
        kr=bl[bl.Kritis & (bl.ES>0)].sort_values(['ES','ID'])
        nk=bl[(~bl.Kritis) & (bl.Slack>1e-9)].sort_values(['ES','ID'])
        dibuat=[]
        if not kr.empty:
            a=str(kr.iloc[0].ID)
            dibuat.append((f'T1 - {a} (kritis) ditunda 1 {satuan}',a,1.0))
        if not nk.empty:
            a=str(nk.iloc[0].ID);sl=float(nk.iloc[0].Slack)
            dibuat.append((f'T2 - {a} (nonkritis) ditunda {sl:g} {satuan}, sesuai slack',a,sl))
            dibuat.append((f'T3 - {a} (nonkritis) ditunda {sl+2:g} {satuan}, melebihi slack',a,sl+2))
        if not dibuat:
            st.warning('Tidak ditemukan aktivitas kritis/nonkritis yang cocok untuk contoh. Gunakan formulir di bawah.')
        else:
            for n,a,d in dibuat:
                tunda_db[n]={'aktivitas':a,'tunda':d}
            save(db);st.rerun()

    with st.form('form_tunda'):
        act_t=st.selectbox('Aktivitas yang ditunda',[str(i) for i in raw.ID])
        d_t=st.number_input(f'Lama penundaan waktu mulai ({satuan})',min_value=1.0,value=1.0,step=1.0)
        nama_t=st.text_input('Nama skenario (opsional, kosongkan untuk nama otomatis)')
        ok_t=st.form_submit_button('Hitung dan simpan skenario tunda')
    if ok_t:
        brow=bl[bl.ID==act_t].iloc[0]
        if bool(brow.Kritis):
            jenis='kritis'
        elif d_t<=float(brow.Slack)+1e-9:
            jenis='nonkritis, dalam slack'
        else:
            jenis='nonkritis, melebihi slack'
        nm=nama_t.strip() or f'Tunda {act_t} {d_t:g} {satuan} ({jenis})'
        if nm=='Baseline' or nm in tunda_db:
            st.error('Nama skenario sudah ada atau tidak boleh Baseline. Gunakan nama lain.')
        else:
            tunda_db[nm]={'aktivitas':act_t,'tunda':float(d_t)}
            save(db);st.rerun()

    if tunda_db:
        pilih=st.selectbox('Skenario tunda yang ditampilkan',list(tunda_db),key=f'tunda_{pid}')
        cfg=tunda_db[pilih];a=str(cfg['aktivitas']);d=float(cfg['tunda'])
        if a not in set(bl.ID):
            st.error('Aktivitas pada skenario ini sudah tidak ada. Hapus skenario ini.')
        else:
            after,T_after=jadwal_tunda(raw,a,d)
            brow=bl[bl.ID==a].iloc[0];arow=after[after.ID==a].iloc[0]
            slack_awal=float(brow.Slack);delta=T_after-total
            if bool(brow.Kritis):
                kategori='Aktivitas kritis ditunda'
            elif d<=slack_awal+1e-9:
                kategori='Aktivitas nonkritis, tunda dalam slack'
            else:
                kategori='Aktivitas nonkritis, tunda melebihi slack'
            st.write(f'**{kategori}** — aktivitas {a} ({brow.Aktivitas}), slack awal {slack_awal:g} {satuan}, ditunda {d:g} {satuan}.')
            m1,m2,m3=st.columns(3)
            m1.metric(f'Durasi proyek baseline ({satuan})',f'{total:g}')
            m2.metric(f'Durasi proyek setelah tunda ({satuan})',f'{T_after:g}',delta=f'{delta:+g} {satuan}',delta_color='inverse')
            m3.metric(f'Mulai aktivitas {a} ({satuan} ke-)',f'{float(arow.ES):g}',delta=f'dari {float(brow.ES):g}',delta_color='off')
            if abs(delta)<1e-9:
                st.success(f'Waktu selesai proyek tidak berubah ({T_after:g} {satuan}). Penundaan masih tertampung oleh slack; sisa slack aktivitas {a} sekarang {float(arow.Slack):g} {satuan}.')
            else:
                st.warning(f'Waktu selesai proyek mundur {delta:g} {satuan} menjadi {T_after:g} {satuan}.'
                           +(' Melebihi target.' if T_after>target else ' Masih dalam target.'))
            cmp=bl[['ID','Aktivitas','ES','EF','Slack','Kritis']].merge(
                after[['ID','ES','EF','Slack','Kritis']],on='ID',suffixes=('_sebelum','_sesudah'))
            berubah=cmp[((cmp.ES_sebelum-cmp.ES_sesudah).abs()>1e-9)|((cmp.Slack_sebelum-cmp.Slack_sesudah).abs()>1e-9)
                        |(cmp.Kritis_sebelum!=cmp.Kritis_sesudah)]
            st.write('Aktivitas yang jadwalnya berubah:')
            st.dataframe(berubah,hide_index=True)
            xm=max(total,T_after)
            st.plotly_chart(gantt(bl,'Gantt Chart sebelum simulasi (Baseline)',target=target,xmax=xm),
                            width='stretch',key='gantt_tunda_sebelum')
            st.plotly_chart(gantt(after,f'Gantt Chart setelah simulasi — {pilih}',target=target,xmax=xm),
                            width='stretch',key='gantt_tunda_sesudah')
        if st.button('Hapus skenario tunda ini'):
            del tunda_db[pilih];save(db);st.rerun()
    else:
        st.info('Belum ada skenario tunda. Klik tombol contoh atau isi formulir di atas.')
elif menu=='Laporan':
    st.subheader('Pratinjau laporan — '+selected)
    st.json({k:v for k,v in project.items() if k not in ['aktivitas','skenario','tunda']})
    st.write('Jalur kritis CPM dan durasinya:')
    tampil_jalur(critical_paths,table,duration)
    st.dataframe(table,hide_index=True)
    st.dataframe(summary,hide_index=True)
    st.plotly_chart(gantt(table,'Gantt laporan',target=target),width='stretch')
    st.dataframe(comparison,hide_index=True)
    rows=[{'Dataset':'Baseline','Durasi':total,'Jalur_kritis':paths_text(paths),'Jumlah_kritis':int(baseline.Kritis.sum())}]
    for name,records in project.get('skenario',{}).items():
        tt,dd,pp,_=cpm(pd.DataFrame(records))
        rows.append({'Dataset':name,'Durasi':dd,'Jalur_kritis':paths_text(pp),'Jumlah_kritis':int(tt.Kritis.sum())})
    st.dataframe(pd.DataFrame(rows),hide_index=True)
    analisis=analisis_skenario(raw,project,baseline,total)
    st.subheader('Analisis skenario simulasi (terhadap baseline)')
    if analisis.empty:
        st.info('Belum ada skenario simulasi.')
    else:
        st.dataframe(analisis,hide_index=True)
    recs=rekomendasi(table,duration,critical_paths,target,satuan,analisis,summary,pert_paths)
    st.subheader('Rekomendasi')
    for r in recs:
        st.markdown('- '+r)
    notes=pd.DataFrame({'Catatan':[
        f'Dataset aktif: {selected}. Baseline tersimpan terpisah.',
        f'Data contoh bersifat ilustratif. Satuan waktu: {satuan}; awal = 0.',
        'Ketergantungan finish-to-start tanpa lag; sumber daya dianggap cukup.',
        'PERT: pendekatan normal per jalur dan independensi durasi. Probabilitas jalur bukan peluang gabungan bila beberapa jalur kritis.',
        'Ekspor Excel berisi tabel. Gambar Gantt diekspor terpisah melalui ikon kamera.',
        'Kesimpulan: '+('Jadwal aktif melebihi target.' if duration>target else 'Jadwal CPM aktif tidak melebihi target.')
    ]})
    output=io.BytesIO()
    with pd.ExcelWriter(output,engine='openpyxl') as writer:
        pd.DataFrame([{k:v for k,v in project.items() if k not in ['aktivitas','skenario','tunda']}]).to_excel(writer,sheet_name='Proyek',index=False)
        active.to_excel(writer,sheet_name='Aktivitas_aktif',index=False)
        table.to_excel(writer,sheet_name='CPM_aktif',index=False)
        pt.to_excel(writer,sheet_name='PERT_aktif',index=False)
        summary.to_excel(writer,sheet_name='Ringkasan_PERT',index=False)
        comparison.to_excel(writer,sheet_name='Perbandingan_aktif',index=False)
        pd.DataFrame(rows).to_excel(writer,sheet_name='Ringkasan_skenario',index=False)
        table[['ID','Aktivitas','Durasi','ES','EF','Slack','Kritis']].to_excel(writer,sheet_name='Jadwal_Gantt',index=False)
        notes.to_excel(writer,sheet_name='Catatan',index=False)
        paths_df(critical_paths,table).to_excel(writer,sheet_name='Jalur_kritis',index=False)
        analisis.to_excel(writer,sheet_name='Analisis_skenario',index=False)
        pd.DataFrame({'Rekomendasi':recs}).to_excel(writer,sheet_name='Rekomendasi',index=False)
        for idx,(name,cfg) in enumerate(project.get('tunda',{}).items(),1):
            a_t=str(cfg['aktivitas'])
            if a_t not in set(baseline.ID.astype(str)):
                continue
            aft,_=jadwal_tunda(raw,a_t,float(cfg['tunda']))
            bef=baseline[['ID','Aktivitas','ES','EF','Slack','Kritis']].copy();bef['ID']=bef.ID.astype(str)
            cmpt=bef.merge(aft[['ID','ES','EF','Slack','Kritis']],on='ID',suffixes=('_sebelum','_sesudah'))
            cmpt.insert(0,'Skenario',name)
            cmpt.to_excel(writer,sheet_name=f'T{idx}_Jadwal',index=False)
        for idx,(name,records) in enumerate(project.get('skenario',{}).items(),1):
            trial=pd.DataFrame(records);tt,_,_,_=cpm(trial);ppt,pps,_=pert(trial,target)
            tt.to_excel(writer,sheet_name=f'S{idx}_CPM',index=False)
            bandingkan(baseline,tt).to_excel(writer,sheet_name=f'S{idx}_Banding',index=False)
            ppt.to_excel(writer,sheet_name=f'S{idx}_PERT',index=False)
            pps.to_excel(writer,sheet_name=f'S{idx}_Probabilitas',index=False)
    st.download_button('Unduh laporan Excel',output.getvalue(),file_name='laporan_proyek.xlsx',
                       mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    st.download_button('Cadangkan seluruh data proyek (JSON)',json.dumps(db,ensure_ascii=False,indent=2),
                       file_name='cadangan_proyek.json',mime='application/json')
    st.caption('Versi lokal satu pengguna. Untuk pemakaian bersama/hosting, tambahkan autentikasi dan penyimpanan persisten yang sesuai.')
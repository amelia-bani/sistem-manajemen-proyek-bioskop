import copy
import io
import json
from datetime import date, timedelta
from pathlib import Path

import networkx as nx
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from engine import COLS, contoh, validasi, cpm, pert, bandingkan

st.set_page_config(page_title='Manajemen Proyek Bioskop',page_icon='🎬',layout='wide')
st.set_page_config(
    page_title='Manajemen Proyek Bioskop',
    page_icon='🎬',
    layout='wide'
)

st.markdown("""
<style>

.stApp {
    background: linear-gradient(
        135deg,
        #0f172a 0%,
        #172554 50%,
        #1e293b 100%
    );
    color: #f8fafc;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1400px;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #111827,
        #1e293b
    );
    border-right: 1px solid #334155;
}

section[data-testid="stSidebar"] * {
    color: #f8fafc;
}

h1, h2, h3 {
    color: #facc15 !important;
    font-weight: 800 !important;
}

p, label {
    color: #e2e8f0;
}

div[data-testid="stMetric"] {
    background: linear-gradient(
        145deg,
        #1e293b,
        #334155
    );
    padding: 22px;
    border-radius: 16px;
    border: 1px solid #475569;
    box-shadow: 0 5px 18px rgba(0,0,0,0.25);
}

div[data-testid="stMetricLabel"] {
    color: #cbd5e1 !important;
}

div[data-testid="stMetricValue"] {
    color: #facc15 !important;
    font-weight: 800;
}

div[data-baseweb="select"] > div {
    background-color: #1e293b;
    border: 1px solid #64748b;
    border-radius: 10px;
    color: white;
}

.stButton > button {
    background: linear-gradient(
        90deg,
        #d4a017,
        #facc15
    );
    color: #111827;
    border: none;
    border-radius: 10px;
    padding: 10px 22px;
    font-weight: bold;
    transition: 0.3s;
}

.stButton > button:hover {
    background: #fde68a;
    color: #111827;
    transform: translateY(-2px);
}

div[data-testid="stDataFrame"] {
    border: 1px solid #475569;
    border-radius: 12px;
    overflow: hidden;
}

hr {
    border-color: #475569;
}

div[data-testid="stAlert"] {
    border-radius: 12px;
}

a {
    color: #facc15 !important;
}

::-webkit-scrollbar {
    width: 8px;
}

::-webkit-scrollbar-thumb {
    background: #64748b;
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)

ROOT=Path(__file__).resolve().parent
DB=ROOT/'data'/'proyek.json'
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

def gantt(table,title):
    fig=go.Figure()
    for critical,label,color in [(True,'Kritis','#e45756'),(False,'Nonkritis','#3b82f6')]:
        d=table[table.Kritis==critical]
        fig.add_trace(go.Bar(name=label,y=d.ID+' — '+d.Aktivitas,x=d.EF-d.ES,base=d.ES,
            orientation='h',marker_color=color,
            customdata=d[['ES','EF','Slack']].values,
            hovertemplate='%{y}<br>Mulai: %{customdata[0]}<br>Selesai: %{customdata[1]}<br>Durasi: %{x}<br>Slack: %{customdata[2]}<extra></extra>'))
    fig.update_layout(title=title,barmode='overlay',height=max(450,len(table)*40),
        xaxis_title='Hari kalender sejak awal proyek (awal = 0)',yaxis_title='Aktivitas')
    fig.update_yaxes(categoryorder='array',categoryarray=list(table.ID+' — '+table.Aktivitas),autorange='reversed')
    return fig

def network(table,graph):
    pos={}
    for level,nodes in enumerate(nx.topological_generations(graph)):
        nodes=list(nodes)
        for j,node in enumerate(nodes):
            pos[node]=(level,-j+(len(nodes)-1)/2)
    mapping=table.set_index('ID')
    fig=go.Figure()
    for u,v in graph.edges:
        iscrit=bool(mapping.loc[u,'Kritis'] and mapping.loc[v,'Kritis'] and abs(mapping.loc[u,'EF']-mapping.loc[v,'ES'])<1e-8)
        color='#e45756' if iscrit else '#94a3b8'
        fig.add_annotation(x=pos[v][0],y=pos[v][1],ax=pos[u][0],ay=pos[u][1],
                           xref='x',yref='y',axref='x',ayref='y',showarrow=True,
                           arrowhead=3,arrowsize=1.5,arrowwidth=2,arrowcolor=color,standoff=22,startstandoff=22)
    ids=list(graph.nodes)
    fig.add_trace(go.Scatter(x=[pos[i][0] for i in ids],y=[pos[i][1] for i in ids],
        mode='markers+text',text=[f'{i}<br>{mapping.loc[i,"Durasi"]:g} hari' for i in ids],
        textposition='top center',marker={'size':32,'color':['#e45756' if mapping.loc[i,'Kritis'] else '#3b82f6' for i in ids]},
        hovertext=[mapping.loc[i,'Aktivitas'] for i in ids],hoverinfo='text'))
    fig.update_layout(height=500,showlegend=False,xaxis={'visible':False},yaxis={'visible':False},
                      margin={'l':50,'r':50,'t':60,'b':40})
    return fig

def download_csv(label,df,name):
    st.download_button(label,df.to_csv(index=False).encode('utf-8-sig'),file_name=name,mime='text/csv')

def paths_text(paths):
    return '; '.join(' → '.join(p) for p in paths)

db=load()
menus=['Dashboard','Manajemen Proyek','Data Aktivitas','Analisis CPM','Analisis PERT','Jaringan Proyek','Gantt Chart','Simulasi','Laporan']
st.sidebar.title('🎬 Proyek Bioskop')
menu=st.sidebar.radio('Menu',menus)
ids=list(db['proyek'])
pid=st.sidebar.selectbox('Proyek aktif',ids,format_func=lambda k:f"{k} — {db['proyek'][k]['nama']}") if ids else None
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
        st.caption('Satuan: hari kalender. Target relatif dihitung sebagai selisih tanggal; awal = hari ke-0.')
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
                'mulai':mulai.isoformat(),'target':target.isoformat(),'satuan':'hari kalender',
                'aktivitas':old.get('aktivitas',[]),'skenario':old.get('skenario',{})}
            save(db);st.success('Tersimpan. Pilih proyek di sidebar bila membuat proyek baru.');st.rerun()
    st.stop()

if pid is None:
    st.info('Mulai dari menu Manajemen Proyek → Buat proyek baru.');st.stop()
project=db['proyek'][pid]
raw=pd.DataFrame(project['aktivitas'],columns=COLS)
target=(date.fromisoformat(project['target'])-date.fromisoformat(project['mulai'])).days

if menu=='Data Aktivitas':
    st.info('Gunakan predecessor dipisahkan koma, misalnya D,E. Kosong berarti aktivitas awal. Klik dua kali sel untuk mengubah; baris baru tersedia di bagian bawah.')
    if st.button('Isi / reset dengan 12 aktivitas contoh'):
        project['aktivitas']=contoh().to_dict('records');project['skenario']={}
        save(db);st.rerun()
    st.caption('Peringatan: menyimpan perubahan baseline menghapus skenario lama agar tidak tercampur dengan dataset baru.')
    edited=st.data_editor(raw,num_rows='dynamic',hide_index=True,key=f'editor_{pid}')
    if st.button('Validasi dan simpan aktivitas',type='primary'):
        try:
            clean,_=validasi(edited)
            project['aktivitas']=clean.to_dict('records');project['skenario']={};save(db)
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
        new_dur=st.number_input('Durasi CPM baru (hari)',min_value=.01,value=4.,step=.5)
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
st.caption(f'Proyek: {project["nama"]} | Dataset: {selected} | Target: {target} hari')

if menu=='Dashboard':
    cols=st.columns(4)
    for col,title,value in zip(cols,['Jumlah aktivitas','Durasi CPM (hari)','Aktivitas kritis','Target (hari)'],
                               [len(table),f'{duration:g}',int(table.Kritis.sum()),target]):
        col.metric(title,value)
    st.subheader('Jalur kritis CPM');st.write(paths_text(critical_paths))
    st.metric('Expected duration PERT (hari)',f'{summary.TE_proyek.iloc[0]:.4f}')
    if len(summary)==1:
        st.metric('Pendekatan probabilitas PERT',f'{summary.Probabilitas.iloc[0]:.2%}')
    else:
        st.warning('Beberapa jalur kritis PERT. Probabilitas per jalur bukan probabilitas gabungan proyek.')
    st.dataframe(summary,hide_index=True)
    st.plotly_chart(gantt(table,'Ringkasan jadwal'),width='stretch')
elif menu=='Analisis CPM':
    st.metric('Durasi proyek (hari)',f'{duration:g}')
    st.write('Jalur kritis: '+paths_text(critical_paths))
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
    st.plotly_chart(network(table,g),width='stretch')
    st.write('Jalur kritis: '+paths_text(critical_paths))
elif menu=='Gantt Chart':
    fig=gantt(table,'Gantt Chart — '+selected)
    st.plotly_chart(fig,width='stretch')
    dates=table[['ID','Aktivitas','Durasi','ES','EF','Slack','Kritis']].copy()
    dates['Tanggal_mulai']=pd.Timestamp(project['mulai'])+pd.to_timedelta(dates.ES,unit='D')
    dates['Tanggal_selesai']=pd.Timestamp(project['mulai'])+pd.to_timedelta(dates.EF,unit='D')
    st.dataframe(dates,hide_index=True)
    st.caption('Gunakan ikon kamera pada toolbar diagram untuk ekspor PNG. Jadwal selalu dihitung dari ES/EF.')
    download_csv('Unduh jadwal Gantt CSV',dates,'jadwal_gantt.csv')
elif menu=='Simulasi':
    st.subheader('Perbandingan dengan baseline')
    st.metric('Durasi skenario (hari)',f'{duration:g}',delta=f'{duration-total:+g} hari',delta_color='inverse')
    st.write('Jalur baseline: '+paths_text(paths))
    st.write('Jalur aktif: '+paths_text(critical_paths))
    st.write(f'Aktivitas kritis: {int(baseline.Kritis.sum())} → {int(table.Kritis.sum())}')
    st.dataframe(table,hide_index=True)
    st.dataframe(comparison,hide_index=True)
    st.plotly_chart(gantt(baseline,'Baseline'),width='stretch',key='gantt_baseline')
    st.plotly_chart(gantt(table,selected),width='stretch',key='gantt_simulasi')
    st.subheader('PERT dataset aktif')
    st.dataframe(summary,hide_index=True)
    st.caption('Jika a/m/b tidak diubah, analisis PERT tetap sama seperti baseline.')
elif menu=='Laporan':
    st.subheader('Pratinjau laporan — '+selected)
    st.json({k:v for k,v in project.items() if k not in ['aktivitas','skenario']})
    st.write('Jalur kritis CPM: '+paths_text(critical_paths))
    st.dataframe(table,hide_index=True)
    st.dataframe(summary,hide_index=True)
    st.plotly_chart(gantt(table,'Gantt laporan'),width='stretch')
    st.dataframe(comparison,hide_index=True)
    rows=[{'Dataset':'Baseline','Durasi':total,'Jalur_kritis':paths_text(paths),'Jumlah_kritis':int(baseline.Kritis.sum())}]
    for name,records in project.get('skenario',{}).items():
        tt,dd,pp,_=cpm(pd.DataFrame(records))
        rows.append({'Dataset':name,'Durasi':dd,'Jalur_kritis':paths_text(pp),'Jumlah_kritis':int(tt.Kritis.sum())})
    st.dataframe(pd.DataFrame(rows),hide_index=True)
    notes=pd.DataFrame({'Catatan':[
        f'Dataset aktif: {selected}. Baseline tersimpan terpisah.',
        'Data contoh bersifat ilustratif. Kalender: hari kalender, awal = 0.',
        'Ketergantungan finish-to-start tanpa lag; sumber daya dianggap cukup.',
        'PERT: pendekatan normal per jalur dan independensi durasi. Probabilitas jalur bukan peluang gabungan bila beberapa jalur kritis.',
        'Ekspor Excel berisi tabel. Gambar Gantt diekspor terpisah melalui ikon kamera.',
        'Kesimpulan: '+('Jadwal aktif melebihi target.' if duration>target else 'Jadwal CPM aktif tidak melebihi target.')
    ]})
    output=io.BytesIO()
    with pd.ExcelWriter(output,engine='openpyxl') as writer:
        pd.DataFrame([{k:v for k,v in project.items() if k not in ['aktivitas','skenario']}]).to_excel(writer,sheet_name='Proyek',index=False)
        active.to_excel(writer,sheet_name='Aktivitas_aktif',index=False)
        table.to_excel(writer,sheet_name='CPM_aktif',index=False)
        pt.to_excel(writer,sheet_name='PERT_aktif',index=False)
        summary.to_excel(writer,sheet_name='Ringkasan_PERT',index=False)
        comparison.to_excel(writer,sheet_name='Perbandingan_aktif',index=False)
        pd.DataFrame(rows).to_excel(writer,sheet_name='Ringkasan_skenario',index=False)
        table[['ID','Aktivitas','Durasi','ES','EF','Slack','Kritis']].to_excel(writer,sheet_name='Jadwal_Gantt',index=False)
        notes.to_excel(writer,sheet_name='Catatan',index=False)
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

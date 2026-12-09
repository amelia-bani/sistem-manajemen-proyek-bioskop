"""Mesin CPM dan PERT. Satuan hari kalender, FS tanpa lag."""
import math
import networkx as nx
import pandas as pd

COLS = ['ID', 'Aktivitas', 'Predecessor', 'Durasi', 'a', 'm', 'b']
PRESISI = 10  # pembulatan ES/EF/LS/LF agar tidak muncul sisa desimal (mis. 3.55e-15)

def contoh():
    rows = [
        ('A','Analisis kebutuhan','',2),
        ('B','Desain UI/UX','A',3),
        ('C','Desain basis data','A',2),
        ('D','Frontend katalog dan pemilihan kursi','B',4),
        ('E','Backend film dan jadwal','C',4),
        ('F','Backend akun pengguna','C',5),
        ('G','Pemesanan dan penguncian kursi','D,E',4),
        ('H','Integrasi simulasi pembayaran','F,G',3),
        ('I','Pembuatan e-ticket','H',2),
        ('J','Pengujian integrasi sistem','I',3),
        ('K','Perbaikan dan uji penerimaan','J',2),
        ('L','Deployment dan dokumentasi','K',1),
    ]
    return pd.DataFrame([
        [i,n,p,d,d-1 if i!='L' else .5,d,d+2 if i!='L' else 2]
        for i,n,p,d in rows
    ],columns=COLS)

def validasi(df):
    if df.empty:
        raise ValueError('Masukkan minimal satu aktivitas.')
    if not set(COLS).issubset(df.columns):
        raise ValueError('Kolom data tidak lengkap: '+', '.join(COLS))
    df = df[COLS].copy()
    for col in ['ID','Aktivitas','Predecessor']:
        df[col] = df[col].fillna('').astype(str).str.strip()
    df['ID'] = df.ID.str.upper()
    if (df.ID=='').any() or (df.Aktivitas=='').any():
        raise ValueError('ID dan nama aktivitas wajib diisi.')
    if df.ID.str.contains(',').any():
        raise ValueError('ID aktivitas tidak boleh mengandung koma.')
    if df.ID.duplicated().any():
        raise ValueError('ID aktivitas duplikat.')
    for col in ['Durasi','a','m','b']:
        df[col] = pd.to_numeric(df[col],errors='coerce')
        if not df[col].map(lambda x: pd.notna(x) and math.isfinite(float(x))).all():
            raise ValueError(f'{col} wajib berupa angka berhingga.')
    if (df.Durasi<=0).any():
        raise ValueError('Versi ini memakai aktivitas berdurasi positif; durasi harus > 0.')
    if ((df.a<0)|(df.a>df.m)|(df.m>df.b)|(df.b<=0)).any():
        raise ValueError('Estimasi wajib memenuhi 0 <= a <= m <= b dan b > 0.')
    graph = nx.DiGraph()
    graph.add_nodes_from(df.ID)
    for idx,row in df.iterrows():
        ps = [] if row.Predecessor in ('','-') else [p.strip().upper() for p in row.Predecessor.split(',')]
        if any(not p for p in ps):
            raise ValueError(f'Format predecessor {row.ID} tidak valid.')
        ps = list(dict.fromkeys(ps))
        for pred in ps:
            if pred not in graph:
                raise ValueError(f'Predecessor {pred} pada {row.ID} tidak ditemukan.')
            if pred==row.ID:
                raise ValueError(f'{row.ID} tidak boleh bergantung pada dirinya sendiri.')
            graph.add_edge(pred,row.ID)
        df.at[idx,'Predecessor'] = ','.join(ps)
    if not nx.is_directed_acyclic_graph(graph):
        raise ValueError('Hubungan membentuk siklus. Perbaiki predecessor.')
    return df.reset_index(drop=True),graph

def cpm(df,kolom='Durasi'):
    df,graph = validasi(df)
    if kolom=='TE':
        df['TE']=(df.a+4*df.m+df.b)/6
    dur = df.set_index('ID')[kolom].to_dict()
    order = list(nx.topological_sort(graph))
    values={}
    for node in order:
        es=round(max((values[p]['EF'] for p in graph.predecessors(node)),default=0.),PRESISI)
        values[node]={'ES':es,'EF':round(es+dur[node],PRESISI)}
    total=max(r['EF'] for r in values.values())
    for node in reversed(order):
        lf=round(min((values[s]['LS'] for s in graph.successors(node)),default=total),PRESISI)
        ls=round(lf-dur[node],PRESISI)
        slack=round(ls-values[node]['ES'],PRESISI)
        values[node].update(LS=ls,LF=lf,Slack=0. if abs(slack)<1e-8 else slack)
    critical={i for i in order if abs(values[i]['Slack'])<1e-8}
    # Hanya jalur kritis yang tersambung dan memenuhi EF pendahulu = ES penerus.
    cg=nx.DiGraph()
    cg.add_nodes_from(critical)
    cg.add_edges_from((u,v) for u,v in graph.edges if u in critical and v in critical
                      and abs(values[u]['EF']-values[v]['ES'])<1e-8)
    paths=[]
    starts=[i for i in order if graph.in_degree(i)==0 and i in critical]
    ends={i for i in order if graph.out_degree(i)==0 and i in critical}
    def visit(path):
        node=path[-1]
        if node in ends:
            if abs(sum(dur[i] for i in path)-total)<1e-7:
                paths.append(path)
            return
        for nxt in cg.successors(node):
            visit(path+[nxt])
    for start in starts:
        visit([start])
    out=df.set_index('ID').loc[order].join(pd.DataFrame(values).T)
    out['Kritis']=out.Slack.abs()<1e-8
    return out.reset_index(),total,paths,graph

def pert(df,target):
    table,total,paths,graph=cpm(df,'TE')
    table['Varians']=((table.b-table.a)/6)**2
    table['SD']=(table.b-table.a)/6
    varmap=table.set_index('ID').Varians.to_dict()
    summaries=[]
    for path in paths:
        variance=sum(varmap[i] for i in path)
        sd=math.sqrt(variance)
        z=(target-total)/sd if sd else None
        probability=(.5*(1+math.erf(z/math.sqrt(2))) if sd else float(target>=total))
        summaries.append({'Jalur':' → '.join(path),'TE_proyek':total,'Varians_proyek':variance,
                          'SD_proyek':sd,'Target':target,'Z':z,'Probabilitas':probability})
    return table,pd.DataFrame(summaries),paths

def bandingkan(awal,baru):
    cols=['ID','Durasi','ES','EF','LS','LF','Slack','Kritis']
    out=awal[cols].merge(baru[cols],on='ID',suffixes=('_Awal','_Simulasi'))
    for col in ['Durasi','ES','EF','LS','LF','Slack']:
        out['Delta_'+col]=out[col+'_Simulasi']-out[col+'_Awal']
    return out
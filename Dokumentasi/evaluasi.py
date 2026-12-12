from pathlib import Path
import json, csv, statistics, time, sys, platform
import matplotlib.pyplot as plt
import networkx as nx
root=Path(sys.argv[1]).resolve(); out=Path(__file__).resolve().parent
nb=json.loads((root/'otomatisPenjadwalan.ipynb').read_text()); cells=[c for c in nb['cells'] if c['cell_type']=='code']; exec(''.join(cells[1]['source']))
data=next(root.rglob('scenario_mudah.json')).parent
names=['mudah','padat','konflik_tinggi','tanpa_solusi']; labels=['Mudah','Padat','Konflik tinggi','Tanpa solusi']; rows=[]; schedules={}; scenarios={}
for name in names:
 s=json.loads((data/f'scenario_{name}.json').read_text()); scenarios[name]=s
 for m in [False,True]:
  solve_backtracking(s,m); ts=[]
  for _ in range(20):
   t=time.perf_counter(); sched,stats=solve_backtracking(s,m); ts.append((time.perf_counter()-t)*1000)
  v=validate_schedule(sched,s) if sched is not None else None
  assert (sched is not None)==s['expected_solvable'] and (v is None or v['valid'])
  rows.append(dict(skenario=name,strategi='MRV' if m else 'Tetap',**stats,solusi=sched is not None,pelanggaran=v['violation_count'] if v else None,median_ms=statistics.median(ts),q1_ms=statistics.quantiles(ts,n=4)[0],q3_ms=statistics.quantiles(ts,n=4)[2],samples_ms=ts)); schedules[name,m]=sched
(out/'hasil.json').write_text(json.dumps(rows,indent=2)); (out/'lingkungan.txt').write_text(platform.platform()+'\nPython '+sys.version)
with (out/'hasil.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=[k for k in rows[0] if k!='samples_ms']);w.writeheader();w.writerows({k:v for k,v in r.items() if k!='samples_ms'} for r in rows)
for metric,title,log in [('assignments','Jumlah penugasan legal',True),('median_ms','Median waktu eksekusi (ms)',True)]:
 fig,ax=plt.subplots(figsize=(8,3.7),layout='constrained');
 for j in range(2):
  rr=rows[j::2]; x=[i+(j-.5)*.34 for i in range(4)]; y=[r[metric] for r in rr]; err=[[r[metric]-r['q1_ms'] for r in rr],[r['q3_ms']-r[metric] for r in rr]] if metric=='median_ms' else None
  bars=ax.bar(x,y,.32,label=['Urutan tetap','MRV'][j],yerr=err,capsize=3); ax.bar_label(bars,labels=[f'{v:.3f}' if metric=='median_ms' else str(v) for v in y],padding=4,fontsize=8)
 ax.set_xticks(range(4),labels);ax.set_yscale('log');ax.set_ylabel(title+' (skala log)');ax.legend();ax.grid(axis='y',alpha=.2);ax.set_ylim(top=max(r[metric] for r in rows)*5);fig.savefig(out/f'{metric}.svg');plt.close(fig)
fig,axs=plt.subplots(2,2,figsize=(8,6),layout='constrained')
for ax,name,label in zip(axs.flat,names,labels):
 s=scenarios[name];g=nx.Graph();g.add_nodes_from(c['course_id'] for c in s['courses']);g.add_edges_from((c['course_a'],c['course_b']) for c in s['conflicts']);nx.draw_networkx(g,nx.circular_layout(g),ax=ax,node_color='#dce8f5',edge_color='#64748b',node_size=850,font_size=9);ax.set_title(f'{label} | {g.number_of_edges()} sisi');ax.axis('off')
fig.savefig(out/'graf_konflik.svg');plt.close(fig)
fig,axs=plt.subplots(2,3,figsize=(10,5),layout='constrained')
for j,m in enumerate([False,True]):
 for i,name in enumerate(names[:3]):
  ax=axs[j,i];s=scenarios[name];sched=schedules[name,m]; en={c['course_id']:c['enrollment'] for c in s['courses']}; grid=[['—']*3 for _ in range(5)]
  for c,(r,t) in sched.items():grid[int(t[1:])-1][int(r[1:])-1]=f'{c}\n({en[c]})'
  tab=ax.table(cellText=grid,rowLabels=[f'T{k}' for k in range(1,6)],colLabels=['R1 / 30','R2 / 50','R3 / 80'],cellLoc='center',loc='center');tab.auto_set_font_size(False);tab.set_fontsize(8);tab.scale(1,1.65)
  for (a,b),cell in tab.get_celld().items():
   if a>0 and b>=0 and grid[a-1][b]!='—':cell.set_facecolor('#dce8f5')
  ax.set_title(labels[i]+' — '+('MRV' if m else 'Tetap'),fontsize=10);ax.axis('off')
fig.savefig(out/'jadwal.svg');plt.close(fig)
print([(r['skenario'],r['strategi'],r['assignments'],round(r['median_ms'],3)) for r in rows])

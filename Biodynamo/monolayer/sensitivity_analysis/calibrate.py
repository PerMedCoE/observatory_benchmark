#!/usr/bin/env python3
"""Calibrate relative interaction shell, newborn diameter and contact inhibition.

The density limit is 2900*(20/diameter)**2, evaluated on days 14–27.
"""
import shutil, argparse, concurrent.futures as cf, hashlib, json, math, os, pathlib, re, subprocess, time
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

T = np.array([336,386,408,481,506,646], dtype=float)/24
Y = np.array([1140,1400,1590,2040,2250,3040], dtype=float)
def density_limit(d):
    return 2900. * (20. / d)**2

TRAPEZOID = np.trapezoid if hasattr(np, "trapezoid") else np.trapz

def read_series(path):
    data=json.loads(path.read_text())['data_']
    out={}
    for entry in data:
        s=entry['second']; x=np.asarray(s['x_values'],float); y=np.asarray(s['y_values'],float)
        if len(x)!=len(y) or not len(x) or not np.isfinite(x).all() or not np.isfinite(y).all(): raise ValueError('Invalid series '+entry['first'])
        order=np.argsort(x,kind='stable'); x,y=x[order],y[order]
        keep=np.r_[np.diff(x)>1e-9,True]; out[entry['first']]=(x[keep],y[keep])
    return out

def metrics(path, diameter):
    limit = density_limit(diameter)
    d=read_series(path); x,y=d['tumor_diameter']; u,v=d['cell_density_mm2']
    for a in (x,u):
        if a[0]>14+1e-8 or a[-1]<T[-1]-1e-8: raise ValueError('Incomplete experimental time window')
    pred=np.interp(T,x,y); dens=np.interp(T,u,v)
    # Maximum over observed samples and interpolated endpoints, not early single-cell stage.
    if u[-1]<27-1e-8: raise ValueError('Density series does not reach day 27')
    z=np.r_[np.interp([14,27],u,v),v[(u>=14)&(u<=27)]]
    sse=float(np.sum((pred-Y)**2)); peak=float(z.max())
    return dict(sse=sse,rmse=math.sqrt(sse/len(T)),peak_density=peak,mean_density=float(TRAPEZOID(np.interp(np.linspace(14,27,313),u,v),np.linspace(14,27,313))/13), density_limit=limit,density_ratio=peak/limit, feasible=bool(peak<limit), **{f'diameter_{i+1}':float(p) for i,p in enumerate(pred)}, **{f'density_{i+1}':float(p) for i,p in enumerate(dens)})

def metadata(path):
    raw=path.read_text(); raw=re.sub(r'\x1b\[[0-9;]*m','',raw)
    pos=raw.index('{',raw.index('Parameters')); return json.JSONDecoder().raw_decode(raw[pos:])[0]

def run_one(p,seed,stage,a):
    n,d,iof=p; params={'neighbours_threshold':int(n),'repulsion_coeff':2.0,'attraction_coeff':1.0,'ts_freq':a.freq,'total_time':648,'t0':0.0,'cell_diam':float(d),'iof_coefficient':float(iof)}
    common={'random_seed':seed,'simulation_max_displacement':a.cap,'simulation_time_step':0.1,'output_dir':'output','statistics':True,'use_progress_bar':False,'compute_target':'cpu','export_visualization':False}
    config={'bdm::SimParam':params,'bdm::Param':common}
    identity=json.dumps(['relative-iof-native-search-v2',config,a.exe_hash,a.threads,os.environ.get('OMP_WAIT_POLICY'),os.environ.get('KMP_BLOCKTIME')],sort_keys=True); key=hashlib.sha256(identity.encode()).hexdigest()[:16]
    folder=a.out/'runs'/key; folder.mkdir(parents=True,exist_ok=True); cache=folder/'record.json'
    if cache.exists():
        old=json.loads(cache.read_text())
        if old['status']=='ok' and pathlib.Path(old['path']).is_file(): return dict(old,stage=stage)
    row=dict(n=n,cell_diam=d,iof_coefficient=iof,density_limit=density_limit(d),seed=seed,stage=stage,run=key,status='failed')
    cfg=folder/'config.json'; cfg.write_text(json.dumps(config,indent=2)); env=os.environ.copy(); env.update(OMP_NUM_THREADS=str(a.threads),OMP_DYNAMIC='FALSE')
    start=time.monotonic()
    try:
        if (folder/"output").exists(): shutil.rmtree(folder/"output")
        cmd=[str(a.exe),'--config',str(cfg)]
        # Linux virtual-memory guard per process; optional, not a physical-RAM guarantee.
        if a.memory_gb: cmd=['prlimit',f'--as={int(a.memory_gb*1024**3)}','--']+cmd
        with (folder/'stdout.log').open('w') as log:
            subprocess.run(cmd,cwd=folder,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=a.timeout,check=True)
        files=list((folder/'output').rglob('monolayer_growth.json'))
        if len(files)!=1: raise ValueError(f'Expected one output JSON, found {len(files)}')
        path=files[0]; actual=metadata(path.parent/'metadata')
        for group, fields in config.items():
            for name,value in fields.items():
                # progress bar can be hardcoded by constructor; immaterial to calibration
                if name=='use_progress_bar': continue
                if actual[group].get(name)!=value: raise ValueError(f'Override mismatch {group}.{name}: {actual[group].get(name)} != {value}')
        row.update(metrics(path,d),status='ok',path=str(path))
    except Exception as e: row['error']=str(e)
    row['seconds']=time.monotonic()-start; cache.write_text(json.dumps(row,indent=2)); return row

def rank(r):
    if r['status'] != 'ok': return (2, math.inf, math.inf)
    return ((0, r['sse'], 0) if r['feasible'] else (1, r['density_ratio']-1, r['sse'])) + (r['n'], r['cell_diam'], r['iof_coefficient'])


def report(rows, a):
    df = pd.DataFrame(rows)
    df.to_csv(a.out/'all_runs.csv', index=False)
    screen = df[df.stage == 'grid'].copy()
    screen.to_csv(a.out/'grid_results.csv', index=False)
    good = [r for r in rows if r['stage']=='grid' and r['status']=='ok']
    if not good:
        print('No completed relative-shell runs yet.'); return
    ranked = sorted(good, key=rank)
    pd.DataFrame(ranked).to_csv(a.out/'screening_ranked.csv', index=False)
    ok = pd.DataFrame(good)
    # Separate heatmaps for each diameter; failed/unrun combinations remain blank.
    fig, axes = plt.subplots(len(a.diameters), 2, figsize=(12, 4*len(a.diameters)), squeeze=False)
    for i,d in enumerate(a.diameters):
        for j,(metric,label) in enumerate([('rmse','Diameter RMSE (µm)'),('density_ratio','Peak density / limit')]):
            ax=axes[i,j]
            m=ok[ok.cell_diam==d].pivot(index='n',columns='iof_coefficient',values=metric).reindex(index=a.thresholds,columns=a.iof).to_numpy()
            values=ok[metric]; im=ax.imshow(m,aspect='auto',origin='lower',vmin=0,vmax=max(float(values.max()),1e-9),cmap='viridis_r')
            for y,n in enumerate(a.thresholds):
                for x,c in enumerate(a.iof):
                    v=m[y,x]; ax.text(x,y,(f'{v:.2f}' if j else f'{v:.0f}') if np.isfinite(v) else '—',ha='center',va='center',fontsize=8,bbox=dict(facecolor='white',alpha=.7,edgecolor='none',pad=1))
            ax.set_xticks(range(len(a.iof)),[f'{c:g}' for c in a.iof]); ax.set_yticks(range(len(a.thresholds)),a.thresholds)
            ax.set(xlabel='Relative IOF coefficient',ylabel='Neighbour threshold',title=f'd={d:g} µm: {label}')
            fig.colorbar(im,ax=ax)
    fig.tight_layout(); fig.savefig(a.out/'grid_heatmaps.png',dpi=160); plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,5))
    for d,g in ok.groupby('cell_diam'):
        ax.scatter(g.density_ratio,g.rmse,label=f'{d:g} µm',c=g.iof_coefficient,cmap='viridis',vmin=min(a.iof),vmax=max(max(a.iof),min(a.iof)+1e-9),marker=['o','s','^','D','P','X'][list(a.diameters).index(d)%6],edgecolors='black',linewidths=.3)
    ax.axvline(1,ls='--',color='black'); ax.set(xlabel='Peak density / diameter-specific limit',ylabel='Diameter RMSE (µm)'); ax.legend(title='Birth diameter'); fig.colorbar(ax.collections[0],ax=ax,label='IOF coefficient'); fig.tight_layout(); fig.savefig(a.out/'tradeoff.png',dpi=160); plt.close(fig)
    best=ranked[0]; curves=[best]; label='Best screening run'; val=df[df.stage=='validation']; summaries=[]
    if not val.empty:
        for (n,d,c),g in val.groupby(['n','cell_diam','iof_coefficient']):
            v=g[g.status=='ok']; complete=len(v)==a.reps
            summaries.append(dict(n=n,cell_diam=d,iof_coefficient=c,completed=len(v),requested=a.reps,complete=complete,robust_feasible=bool(complete and v.feasible.all()),mean_sse=v.sse.mean(),mean_rmse=v.rmse.mean(),sd_rmse=v.rmse.std(),worst_density_ratio=v.density_ratio.max(),feasible_fraction=v.feasible.sum()/a.reps))
        summary=pd.DataFrame(summaries); summary['violation']=(summary.worst_density_ratio-1).clip(lower=0); summary=summary.sort_values(['complete','robust_feasible','violation','mean_sse'],ascending=[False,False,True,True]); summary.to_csv(a.out/'validated_ranked.csv',index=False)
        if (summary.completed>0).any():
            b=summary[summary.completed>0].iloc[0]; curves=[r for r in rows if r['stage']=='validation' and r['status']=='ok' and (r['n'],r['cell_diam'],r['iof_coefficient'])==(b.n,b.cell_diam,b.iof_coefficient)]; best=curves[0]; label=f'Validation ({len(curves)}/{a.reps}); robust feasible={b.robust_feasible}'
    fig,axes=plt.subplots(1,2,figsize=(12,5))
    for ax,key in zip(axes,['tumor_diameter','cell_density_mm2']):
        for r in curves:
            x,y=read_series(pathlib.Path(r['path']))[key]; ax.plot(x,y,color='tab:blue',alpha=.65)
        ax.axvspan(14,27,alpha=.06); ax.set_xlabel('Day')
    axes[0].scatter(T,Y,c='black',label='Experiment'); axes[0].set_ylabel('Diameter (µm)'); axes[0].legend(); axes[1].axhline(best['density_limit'],ls='--',color='black',label='Density limit'); axes[1].set_ylabel('Cells/mm²'); axes[1].legend(); fig.suptitle(f"{label}: d={best['cell_diam']:g}, n={best['n']}, IOF={best['iof_coefficient']:g}; screening feasibility={ranked[0]['feasible']}"); fig.tight_layout(); fig.savefig(a.out/'best_fit.png',dpi=160); plt.close(fig)
    print(pd.DataFrame(ranked)[['n','cell_diam','iof_coefficient','rmse','peak_density','density_ratio','feasible']].head(10).to_string(index=False),flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--exe',type=pathlib.Path,required=True); p.add_argument('--out',type=pathlib.Path,default=pathlib.Path('calibration_radius'))
    p.add_argument('--jobs',type=int,default=2); p.add_argument('--threads',type=int,default=5); p.add_argument('--freq',type=int,default=20); p.add_argument('--timeout',type=int,default=900); p.add_argument('--memory-gb',type=float,default=0)
    p.add_argument('--diameters',type=float,nargs='+',default=[20.,22.5]); p.add_argument('--thresholds',type=int,nargs='+',default=[3,4,5]); p.add_argument('--iof',type=float,nargs='+',default=[0.,.05,.10,.15,.20,.25]); p.add_argument('--finalists',type=int,default=0); p.add_argument('--reps',type=int,default=5)
    a=p.parse_args(); a.cap=3.; a.exe=a.exe.resolve(); a.out=a.out.resolve(); a.out.mkdir(parents=True,exist_ok=True)
    if not a.exe.is_file(): p.error('Executable not found')
    if min(a.jobs,a.threads,a.freq,a.reps,a.timeout)<=0 or a.finalists<0 or a.memory_gb<0: p.error('Invalid counts')
    if any(not 5<=d<=25 for d in a.diameters) or any(not 0<=c<=.5 for c in a.iof) or any(n<0 for n in a.thresholds): p.error('Invalid diameter, threshold or IOF range')
    for name in ('diameters','thresholds','iof'): setattr(a,name,sorted(set(getattr(a,name))))
    a.exe_hash=hashlib.sha256(a.exe.read_bytes()).hexdigest(); lib=a.exe.parent/'libsphere.so'
    if lib.exists(): a.exe_hash+=hashlib.sha256(lib.read_bytes()).hexdigest()
    rows=[]
    def batch(points,stage,seed=4357):
        with cf.ThreadPoolExecutor(max_workers=a.jobs) as pool:
            futures=[pool.submit(run_one,point,seed,stage,a) for point in points]
            for f in cf.as_completed(futures):
                r=f.result(); rows.append(r); pd.DataFrame(rows).to_csv(a.out/'all_runs.csv',index=False)
                print(f"{stage}: n={r['n']} d={r['cell_diam']:g} iof={r['iof_coefficient']:g} seed={seed} {r['status']} RMSE={r.get('rmse',math.nan):.2f} density={r.get('peak_density',math.nan):.1f}/{r['density_limit']:.1f} {r.get('error','')}",flush=True)
    # One relative-shell preflight before scheduling the whole grid. It is also a grid point.
    anchor=(min(a.thresholds,key=lambda n:abs(n-4)),min(a.diameters,key=lambda d:abs(d-20)),min(a.iof,key=lambda c:abs(c-.15)))
    batch([anchor],'grid')
    if rows[-1]['status']!='ok' and 'Override mismatch' in rows[-1].get('error',''): raise SystemExit('Runtime override mismatch: check that model was rebuilt.')
    batch([(n,d,c) for n in a.thresholds for d in a.diameters for c in a.iof if (n,d,c)!=anchor],'grid')
    report(rows,a)
    finalists=sorted([r for r in rows if r['stage']=='grid' and r['status']=='ok' and r['feasible']],key=rank)[:a.finalists]
    for i in range(a.reps):
        if finalists: batch([(r['n'],r['cell_diam'],r['iof_coefficient']) for r in finalists],'validation',7001+i)
    if finalists: report(rows,a)

if __name__=='__main__': main()

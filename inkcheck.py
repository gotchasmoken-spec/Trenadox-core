"""Compare registered ink maps within an explicit annotation mask."""
import argparse,base64,csv,html,io
from pathlib import Path
import numpy as np
from PIL import Image
from sklearn.metrics import roc_auc_score

def compare(mask,truth,baseline,candidate,cut=.45):
    if mask.ndim!=2 or mask.dtype!=bool or not 0<=cut<=1:
        raise ValueError('Expected 2D boolean mask and cutoff in [0,1]')
    def select(x):
        if x.shape==mask.shape: x=x[mask]
        if x.shape!=(mask.sum(),) or not np.isfinite(x).all() or x.min(initial=0)<0 or x.max(initial=0)>1:
            raise ValueError('Invalid shape or values outside [0,1]')
        return x
    t,a,b=map(select,(truth,baseline,candidate))
    if not np.array_equal(np.unique(t),[0,1]):
        raise ValueError('Both binary labels required')
    t=t.astype(bool)
    ref=a>=cut
    budget=int((ref&~t).sum())
    negatives=b[~t]
    # Strictly exclude the first disallowed negative, including its ties.
    h=0. if budget==len(negatives) else np.nextafter(float(np.partition(negatives,-budget-1)[-budget-1]),np.inf)
    rows=[];maps=[]
    for name,q,c,p in [('Baseline',a,cut,ref),('Candidate',b,cut,b>=cut),('FP cap',b,h,b.astype(float)>=h)]:
        tp=int((p&t).sum());fp=int((p&~t).sum())
        recall=tp/t.sum()
        rows.append(dict(method=name,cutoff=c,balanced=(recall+1-fp/(~t).sum())/2,
            precision=tp/(tp+fp) if tp+fp else None,recall=recall,auc=roc_auc_score(t,q),
            TP=tp,FP=fp,FN=int(t.sum()-tp),TN=int((~t).sum()-fp),
            recovered=int((p&~ref&t).sum()),lost=int((ref&~p&t).sum()),
            added_FP=int((p&~ref&~t).sum()),removed_FP=int((ref&~p&~t).sum())))
        maps.append(p)
    return rows,[*maps,t]

def panel(mask,maps):
    y,x=np.where(mask)
    y=y-y.min();x=x-x.min()
    for j,(label,p) in enumerate(zip(['Baseline','Candidate','FP cap','Labels','Cap changes'],maps+[maps[2]])):
        img=np.full((y.max()+1,x.max()+1,3),68,'uint8')
        img[y,x]=np.where(p[:,None],245,12)
        if j==4:
            img[y,x]=np.where((p!=maps[0])[:,None],np.where((p==maps[3])[:,None],[58,236,180],[255,126,49]),12)
        buf=io.BytesIO();Image.fromarray(img).save(buf,'PNG')
        yield f'<div>{label}<img alt="{label}" src="data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}"></div>'

def report(items,out,cut=.45):
    out=Path(out);out.mkdir(exist_ok=True,parents=True)
    rows=[];parts=[]
    for name,m,t,a,b in items:
        stats,maps=compare(m,t,a,b,cut)
        rows.extend(dict(region=name,**r) for r in stats)
        parts.append(f'<h2>{html.escape(name)} · {m.sum():,} pixels</h2>'+table(stats)+'<section>'+''.join(panel(m,maps))+'</section>')
    with (out/'metrics.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    summary=[]
    for k in range(3):
        group=rows[k::3]
        summary.append(dict(method=group[0]['method'],balanced=np.mean([r['balanced'] for r in group]),
            **{key:sum(r[key] for r in group) for key in ['TP','FP']}))
    (out/'InkCheck.html').write_text("""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>InkCheck</title>
<style>body{max-width:1100px;margin:5% auto;padding:0 3%;background:#10212b;color:#eef6fa;font:16px system-ui}h1,h2{color:#6feac8}h2{margin-top:44px}table{width:100%;text-align:right;font-size:clamp(11px,2vw,16px)}td,th{padding:8px 2px;border-bottom:1px solid #416071}td:first-child,th:first-child{text-align:left}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(154px,1fr));gap:8px;margin-top:20px}img{width:100%;display:block;margin-top:8px}p{line-height:1.5}</style>
TRENADOX &nbsp; / &nbsp; INKCHECK 1.0<h1>Ink detection audit</h1>
<p>Balanced accuracy averages regions equally. Counts are pooled. The FP cap uses reference labels to limit false positives in each region. This is a retrospective diagnostic, not a production threshold.</p>"""+table(summary)+
    f'<p>Baseline and candidate cutoff {cut}. White indicates ink. Gray marks excluded areas. On the change map, mint marks corrections and orange marks new errors relative to the baseline. Labels are annotations, not verified readings.</p>'+''.join(parts),encoding='utf8')
    print(summary)

def table(rows):
    return '<table><tr><th>Method<th>Balanced accuracy<th>True ink<th>False marks</tr>'+''.join(
        f"<tr><td>{r['method']}<td>{r['balanced']:.2%}<td>{r['TP']:,}<td>{r['FP']:,}</tr>" for r in rows)+'</table>'

def load(path):
    with np.load(path,allow_pickle=False) as d:
        return (Path(path).stem,*(d[k] for k in ['mask','truth','baseline','candidate']))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('files',nargs='+');parser.add_argument('--out',default='report');parser.add_argument('--cut',type=float,default=.45)
    args=parser.parse_args()
    report(map(load,args.files),args.out,args.cut)

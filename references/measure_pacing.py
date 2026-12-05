import json,glob,statistics as st,os
for j in sorted(glob.glob('audio/*.json')):
    id=os.path.basename(j)[:2]
    d=json.load(open(j))['transcription']
    w=[(x['offsets']['from']/1000,x['offsets']['to']/1000,x['text'].strip()) for x in d if x['text'].strip() and not x['text'].strip().startswith('[')]
    dur=w[-1][1]
    cuts=[float(l) for l in open(f'cuts/{id}.txt') if l.strip()]
    sh=[b-a for a,b in zip([0]+cuts,cuts+[dur])]
    gaps=[w[i+1][0]-w[i][1] for i in range(len(w)-1)]
    open(f'audio/{id}.txt','w').write(' '.join(t for _,_,t in w))
    print(id,f"words={len(w)} wpm={len(w)/dur*60:.0f} shots={len(sh)} mean={st.mean(sh):.2f} med={st.median(sh):.2f} min={min(sh):.2f} max={max(sh):.2f} longgaps>0.6={sum(g>0.6 for g in gaps)} first_cut={cuts[0] if cuts else 0:.2f}")

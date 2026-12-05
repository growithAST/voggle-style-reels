import json, glob, os
from PIL import Image
W,H=1080,1920
words=json.load(open('words.json')); ch=json.load(open('chunks.json'))
SZ={os.path.basename(p)[:-4]:Image.open(p).size for p in glob.glob('chars/*.png')}
import numpy as np
FACES=json.load(open('chars/faces.json'))
BB={}
for _p in glob.glob('chars/*.png'):
    _n=os.path.basename(_p)[:-4]; _a=np.array(Image.open(_p).convert('RGBA'))[:,:,3]; _ys,_xs=np.where(_a>40)
    BB[_n]=(int(_xs.min()),int(_xs.max()),int(_ys.min()))
def _fx(n):
    f=FACES.get(n)
    return (f['le'][0]+f['re'][0])/2 if f else (BB[n][0]+BB[n][1])/2
def fit(n,h,wf=.93):   # his rule: the whole character must fit the frame width (never cropped at the sides)
    ww,hh=SZ[n]; bw=BB[n][1]-BB[n][0]
    return round(min(h,wf*W*hh/(bw*H)),3)
def clampx(n,x,hh_frac):   # move the character sideways just enough that its whole width stays inside the frame
    ww,hh=SZ[n]; s=hh_frac*H/hh; fx=_fx(n); x0,x1,_=BB[n]
    lo=(0.035*W+(fx-x0)*s)/W; hi=(0.965*W-(x1-fx)*s)/W
    return round(min(max(x,lo),hi),3) if lo<=hi else round((lo+hi)/2,3)
def P(n,x=.5,fy=.22,h=1.15,en='pop',**k):
    hh=fit(n,h); f=FACES.get(n); ww,hc=SZ[n]
    if f:   # keep the whole head inside the frame: push the face down just enough
        fyc=(f['le'][1]+f['re'][1])/2; fy=max(fy,(0.035*H+(fyc-BB[n][2])*hh*H/hc)/H)
    return dict(pose=n,x=clampx(n,x,hh),face_y=round(fy,3),height=hh,enter=en,**k)
def PR(n,hf,x=.5,fy=.5,en='pop',**k):
    hh=fit(n,hf); return dict(pose=n,x=clampx(n,x,hh),face_y=fy,height=hh,enter=en,anchor='center',eyes=False,**k)
def PAIR(a,b,xa=.34,xb=.66,**kb):
    """his rule: show the first character alone; then it blurs while the second pops on top of it"""
    A1=P(a,.5,**kb.pop('ka',{}))
    A2=P(a,xa,en='none',blur=6,blur_ramp=.3,**kb.pop('ka2',{}))
    B=P(b,xb,delay=.12,**kb)
    return [A1],[A2,B]
TEL=("TO ADMIRAL MAY\nHMS DREADNOUGHT\n\nROYAL DELEGATION FROM\nABYSSINIA ARRIVING\nWEYMOUTH TODAY STOP\nPLEASE SHOW THEM\nTHE FLEET STOP\n\nFOREIGN OFFICE")
def pair(bg,a,b,**k):
    p1,p2=PAIR(a,b,**k); return [(bg,p1),(bg,p2)]
A={
1:[("B02",[P("ADM-A")])],
2:[("B02",[]),("B01",[])],
3:[("B03",[]),("B02",[P("VIR-A")])],
4:[("B02",[P("DG-R")])],
5:[("B03",[])],6:[("B05",[])],7:[("B04",[])],8:[("B05",[])],9:[("B05",[])],10:[("B01",[])],
11:[("B01",[])],
12:[("B07",[P("COLE-A")])],13:[("B06",[P("COLE-A")])],14:[("B06",[P("COLE-C",en='slide_r')])],
15:pair("B06","COLE-C","MAYOR-A"),
16:[("B07",[P("COLE-A")])],
17:[("B07",[P("COLE-A")]),("B07",[])],
18:[("B07",[P("ADR-N",en='slide_l')])],
19:[("B07",[P("GUY-N",en='slide_r')]),("B07",[P("ANT-N",en='slide_l')])],
20:[("B07",[P("DG-N",en='slide_r')])],
21:[("B07",[P("VIR-N",en='slide_l')])],22:[("B07",[P("VIR-N",en='none')])],
23:[("B08",[P("COLE-A")])],24:[("B08",[P("X-costumier")])],
25:[("B08",[PR("P-beards",.95,.5,.5,'drop')])],
26:[("B08",[P("VIR-A")]),("B09",[P("COLE-F")])],
27:[("B09",[PR("P-telegram",.62,.5,.5,'slide_r',label_full=TEL,label_dur=2.6,label_delay=0.2)])],
28:[("B09",[PR("P-telegram",.62,.5,.5,'none',label_full=TEL,label_delay=-99)])],
29:[("B04",[P("ADM-A")])],
30:[("B10",[PR("P-clock",.85,.5,.5,'drop',clock_dur=2.6)])],
31:[("B04",[P("ADM-A")]),("B10",[])],
32:pair("B10","COLE-C","VIR-A"),
33:[("B10",[P("CAPT-A")])],
34:[("B10",[P("VIR-A")])],35:[("B10",[P("DG-R")])],
36:[("B04",[P("VIR-A",talk=True)])],
37:pair("B04","VIR-B","COLE-C",ka={'talk':True},ka2={'talk':True},talk=True),
38:pair("B04","ADM-A","DG-R"),
39:[("B04",[P("COLE-C")])],
40:[("B04",[P("VIR-B")])],
41:[("B11",[P("DG-R")]),("B12",[P("X-officers",.5,.2,.9)])],
42:[("B12",[P("P-medals")])],
43:[("B04",[P("COMM-A")])],
44:pair("B04","COMM-A","VIR-A"),
45:[("B04",[P("COMM-A",en='none')])],
46:pair("B04","COMM-B","VIR-B"),
47:[("B10",[P("COLE-F",en='slide_r')])],
48:[("B13",[P("COLE-F",.3),PR("P-photo",.5,.75,.6,'pop',delay=.5)])],
49:[("B13",[P("P-newspaper")]),("B13",[P("P-newspaper",en='slide_r',flip=True)])],
50:[("B13",[P("X-sailors-cheer",.5,.18,.85,talk=True)])],
51:[("B13",[P("X-sailors-cheer",.5,.18,.85,'none',talk=True)]),("B14",[P("ADM-C",talk=True)])],
52:[("B14",[P("ADM-C",en='none',talk=True)])],
53:[("B14",[P("COLE-A")])],
54:[("B06",[P("CAPT-A")])],
55:pair("B06","CAPT-A","COMM-B"),
56:[("B06",[PR("P-cane",.8,.15,.55,'drop'),P("VIR-N",.62)])],
57:[("B15",[])],58:[("B05",[])],
59:[("B09",[PR("P-telegram",.5,.3,.45,'drop',label_full=TEL,label_delay=-99),PR("P-beards",.6,.72,.62,'drop',delay=.4)])],
60:[("B15",[P("COLE-C")])],
}
EXPR_MAP={
1:("proud","deadpan"),2:("joy","joy"),3:("shock","neutral",("woman","shock")),4:("proud","neutral"),
11:("proud","deadpan"),12:("smug","neutral"),13:("smug","neutral"),14:("proud","neutral"),15:("proud","joy"),16:("smug","neutral"),
17:("joy","joy"),18:("proud","neutral"),19:("smug","neutral"),20:("joy","neutral"),21:("proud","neutral"),22:("smug","neutral"),
23:("smug","neutral"),24:("joy","neutral"),26:("deadpan","deadpan"),27:("smug","neutral"),28:("smug","neutral"),
29:("proud","neutral"),31:("proud","neutral"),32:("deadpan","deadpan"),33:("proud","deadpan"),34:("panic","panic"),35:("panic","panic"),
36:("panic","neutral"),37:("shock","shock"),38:("proud","deadpan"),39:("proud","deadpan"),40:("shock","shock"),41:("deadpan","joy"),
42:("joy","joy"),43:("joy","neutral"),44:("joy","deadpan"),45:("joy","neutral"),46:("puzzled","panic"),47:("smug","deadpan"),
48:("smug","neutral"),49:("joy","joy"),50:("joy","joy"),51:("joy","neutral"),52:("angry","neutral"),53:("smug","smug"),
54:("angry","angry"),55:("angry","angry"),56:("smug","neutral"),60:("proud","deadpan"),
}
shots=[];sid=1
for c in ch:
    ws=[w for w in words if c['t0']-.01<=w['s']<=c['t1']+.01]
    parts=A[c['id']]; dur=c['t1']-c['t0']
    n=2 if (len(parts)==2 or dur>2.5) else 1
    if len(ws)<4: n=1
    if n==1: segs=[ws]; plist=[parts[0]]
    else:
        m=len(ws)//2; segs=[ws[:m],ws[m:]]; plist=parts if len(parts)==2 else [parts[0],parts[0]]
    for k,(sg,(bg,chars)) in enumerate(zip(segs,plist)):
        cue=' '.join(x['w'] for x in sg[:3]); cs=[]
        for ch_ in chars:
            d=dict(ch_)
            if k==1 and len(parts)==1:
                d['enter']='none'; d.pop('delay',None)
                if 'label_full' in d: d['label_delay']=-99
            em=EXPR_MAP.get(c['id'])
            if em and not d['pose'].startswith('P-') or d['pose'] in ('P-medals','P-newspaper'):
                front = not d.get('blur')
                d['expr']=em[0] if front else em[1]; d['expr_extra']=em[1]
                if len(em)>2 and k==0 and front: d['expr_swap']=[[em[2][0],em[2][1]]]
                if d['pose'] in ('ADM-C','X-jun-officers'): d['expr']='angry'
            cs.append(d)
        z=[1.0,1.04] if (sid%2==0) else [1.04,1.0]
        sh=dict(id=sid,cue=cue,bg=bg,zoom=z,chars=cs)
        if k==0 and c['id'] in (6,12,23,30,43): sh['whip']=True
        if c['id'] in (5,37,52,60) and k==1: sh['punch']=True
        shots.append(sh); sid+=1
json.dump(dict(shots=shots),open('shots2.json','w'),indent=1)
print(len(shots),'shots')

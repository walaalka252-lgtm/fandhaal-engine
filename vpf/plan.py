"""The director. `auto` reads the words and drafts the whole film: the world, the parts, a scene for every sentence.
It is a first storyboard: the one who edits rewrites the beats so that every scene shows what is really said."""
import re, json, hashlib
from .words import norm,STOP,weight
from . import pace,shapes as Z
LEX='''lacag=coins,lacag doolar=coin,lacag shilin=coin,lacag ganacsi=building-store,lacag suuq=shopping-cart,lacag iib=tag,lacag qiim=tag,lacag faa'iid=trending-up,kor macaash=trending-up,kor khasaar=trending-down,hoos bangi=building-bank,lacag deyn=receipt,lacag shaqo=briefcase,shaqo shirkad=building,shaqo mushahar=cash,lacag
maskax=brain,maskax fikir=bulb,maskax fikrad=bulb,maskax maan=brain,maskax naf=head,maskax qalbi=heart,gudaha qalb=heart,gudaha laab=heart,gudaha jacayl=heart,gudaha farxad=mood-smile,gudaha murug=mood-sad,gudaha cabsi=ghost,maskax walaac=mood-sad,maskax walbahaar=mood-sad,maskax diiqad=mood-sad,maskax hurdo=bed,habeen riyo=cloud,habeen xasuus=photo,maskax xusuus=photo,maskax sir=lock,su'aal fure=key,albaab
guri=home,goob gur=home,goob qoys=users,dad reer=users,dad hooyo=qof:naag,dad aabo=qof:taagan,dad waalid=users,dad carruur=qof:carruur,dad ilmo=qof:ilmo,nolol wiil=qof:arday,dad gabadh=qof:naag,dad nin=qof:taagan,dad naag=qof:naag,dad haween=qof:naag,dad oday=qof:oday,dad arday=qof:arday,dad saaxiib=users,dad bulsho=users,dad dad=users,dad ummad=users,dad shacab=users,dad qof=user,dad
dugsi=school,goob iskuul=school,goob jaamacad=building-arch,goob macallin=chalkboard,dad buug=book,shay akhri=book,shay qor=pencil,shay qalin=pencil,shay warqad=file-text,shay aqoon=school,maskax cilmi=book,maskax barasho=book,shay bar=book,shay imtixaan=clipboard-text,shay
waqti=clock,waqti saacad=clock,waqti daqiiqo=clock,waqti ilbiriqsi=stopwatch,waqti maalin=sun,maalin maanta=sun,maalin berri=sunrise,maalin shalay=history,maalin habeen=moon,habeen caawa=moon,habeen subax=sunrise,maalin sanad=calendar,sanad sano=calendar,sanad bil=calendar,sanad toddobaad=calendar,sanad dib=player-track-prev,hoos daah=hourglass,waqti sug=hourglass,waqti deg=bolt,waqti
safar=road,jid jid=road,jid waddo=road,jid wado=road,jid tallaabo=shoe,jid hadaf=target,yool yool=mountain,yool guul=trophy,yool gaar=flag,yool riy=cloud,yool himilo=flag,yool qorshe=clipboard-list,shay bilow=flag,albaab bilaw=flag,albaab fursad=door,albaab albaab=door,albaab cusub=star,albaab dhammaad=flag,yool xal=puzzle,shay dhibaato=alert-triangle,shay mushkilad=alert-triangle,shay khatar=alert-triangle,shay halis=alert-triangle,shay
markab=ship,bad bad=ship,bad doon=sailboat,bad diyaarad=plane,dunida gaari=car,jid baabuur=car,jid baas=bus,jid tareen=train,jid mooto=motorbike,jid baaskiil=bike,jid dayax=moon,habeen xiddig=star,habeen cir=cloud,goob roob=cloud-rain,goob daruur=cloud,goob dabayl=wind,goob qorrax=sun,maalin dhul=world,dunida dunid=world,dunida adduun=world,dunida caalam=world,dunida dal=map,dunida waddan=map,dunida magaalo=buildings,magaalo tuulo=home,goob buur=mountain,buuro ciid=sun,ciid lama-degaan=cactus,ciid geel=paw,ciid lo'=paw,miyi ari=paw,miyi beer=plant,miyi geed=tree,miyi ubax=flower,miyi biyo=droplet,shay webi=wave-sine,bad dab=flame,shay baraf=snowflake,shay
cunto=soup,shay cun=soup,shay cab=cup,shay shaah=mug,shay bun=coffee,shay bariis=bowl,shay rooti=bread,shay hilib=meat,shay kalluun=fish,shay miro=apple,shay sonkor=candy,shay caafimaad=heartbeat,shay dhakhtar=stethoscope,shay cudur=virus,shay xanuun=bandage,shay daawo=pill,shay cusbitaal=building-hospital,goob jir=body-scan,shay jimicsi=barbell,shay ordo=run,shay kubad=ball-football,shay ciyaar=ball-football,shay
telefoon=device-mobile,shay teleefan=device-mobile,shay mobil=device-mobile,shay kombiyuutar=device-laptop,shay internet=world-www,shay barnaamij=apps,shay app=apps,shay tiknoolaji=cpu,shay ai=robot,shay robot=robot,shay kamarad=camera,muuqaal muuqaal=video,muuqaal fiidiyow=video,muuqaal tiktok=video,muuqaal youtube=player-play,muuqaal sawir=photo,shay cod=microphone,cod hadal=message,cod weedh=quote,cod eray=quote,cod war=news,shay fariin=message,fariin qoraal=message,fariin idaacad=radio,cod
ilaah=sparkles,xus allaah=,xus alle=,xus rabbi=,xus quraan=book-2,xus salaad=,xus masjid=mosque,goob diin=book-2,xus duco=,xus nabi=,xus ramadaan=moon-stars,habeen soon=moon,habeen xajj=,xus
sharci=gavel,shay xeer=gavel,shay xuquuq=scale,laba caddaalad=scale,laba dowlad=building-bank,goob dawlad=building-bank,goob madaxweyn=flag,dad aqoonsi=id,kaar baasaboor=e-passport,kaar kaar=id,kaar shahaado=certificate,kaar nabad=peace,shay dagaal=shield,shay ilaal=shield,shay difaac=shield,shay dhimasho=,xus nolol=plant-2,nolol dhal=plant-2,nolol
aamus=volume,shay dhegays=ear,shay arag=eye,shay il=eye,shay gacan=hand-finger,shay lug=shoe,shay hub=check,shay sax=check,shay khalad=x,shay been=mask,shay run=check,shay sabir=hourglass,waqti adkays=anchor,shay dadaal=flame,shay awood=bolt,shay xoog=bolt,shay hogaamiye=crown,dad hoggaan=crown,dad boqor=crown,dad hadiyad=gift,shay dhis=wall,dhis guryo=home,dhis aasaas=wall,dhis nidaam=settings,shay'''
WORDS={}
for q in LEX.split():
    m=re.match(r"([^=]+)=([^,]*),(.+)",q)
    if m: WORDS[m.group(1).replace("'",'')]=(m.group(2) or None,m.group(3))
_K=sorted(WORDS,key=len,reverse=True)
def look_up(w):
    """(drawing, idea) of a word, by its stem"""
    n=norm(w); 
    for k in _K:
        if n==k or (len(k)>=4 and n.startswith(k)) or (len(k)<4 and n.startswith(k) and n[len(k):] in END): return WORDS[k]
    return None
END={'ka','ga','ha','ta','da','sha','ki','ku','gu','tu','du','kii','gii','tii','dii','keeda','keena','kayga','gayga','taada','kaaga','gaaga','o','yo','yada','yaal'}
HELLO={'asalaamu','asalaamucalaykum','assalaamu','calaykum','caleykum','waraxmatullaahi','waraxmatullahi','wabarakaatuh','wabarakatuh','walaalayaal','asxaabtayda','dhammaantiin','soodhawaada'}
ASK=('maxay','maxaa','sidee','sideed','yaa','xagee','goorma','miyaa','ma')
PLACES=set(Z and ['soomaaliya','muqdisho','hargeysa','jabuuti','itoobiya','keenya','sacuudi','makka','madiina','dubai','turkiga','masar','london','landhan','mareykanka','maraykanka','kanada','jarmalka','shiinaha','jabaan','hindiya','yaman'])
def beats(W,a,b,keys,seed,used,me,cnt):
    """the sentences of a part, a scene for each"""
    ws=[w for w in W if a-.2<=w['a']<b]; L=[]; cur=[]
    for i,w in enumerate(ws):
        cur.append(w); nx=ws[i+1] if i+1<len(ws) else None; d=w['b']-cur[0]['a']
        if nx is None or (d>=2.3 and (re.search(r'[.!?,;]$',w['w']) or nx['a']-w['b']>.30)) or d>=4.6: L.append(cur); cur=[]
    if len(L)>1 and L[-1][-1]['b']-L[-1][0]['a']<1.7: x=L.pop(); L[-1]=L[-1]+x
    o=[]
    for n,ws in enumerate(L): o.append(dict(at=round(ws[0]['a'],2) if n else round(a,2),**scene(ws,seed+n,used,me,cnt),said=' '.join(w['w'] for w in ws)))
    return o
def scene(ws,seed,used,me,cnt):
    tx=[w['w'].strip('.,!?;:"“”') for w in ws]; T=' '.join(tx); hits=[(w,look_up(w)) for w in tx]; hits=[(w,h) for w,h in hits if h]; best=sorted([w for w in tx if weight(w,cnt)>0],key=lambda w:-weight(w,cnt)); key=best[0] if best else tx[0]; i=tx.index(key); short=lambda s,e:' '.join(tx[max(0,s):e]); C=[]; add=lambda sc,k,d:C.append((sc+(-3.5*used.get(k,0)),k,d)); say=lambda n=3:short(i,i+n) if i+n<=len(tx) else short(len(tx)-n,len(tx)); ideas={h[1]:(w,h[0]) for w,h in hits}; pic=next((h[0] for w,h in hits if h[0]),None); around=lambda w,n=2:' '.join(x for x in tx[tx.index(w)+1:tx.index(w)+1+n] if x)
    for w in tx:
        m=re.match(r'^(\d[\d.,]*)(.*)$',w)
        if m:
            v=float(m.group(1).replace(',','').rstrip('.') or 0); u=around(w,1)
            if 1500<v<2100 and v==int(v): add(7.5,'waqti',{'as':'sanad','big':w})
            else: add(8,'tiro',{'n':m.group(1),'unit':u,'small':short(tx.index(w)-3,tx.index(w))})
    pl=[w for w in tx if norm(w) in PLACES]
    if pl: add(7,'dunida',{'points':[{'name':w} for w in pl[:3]],'big':pl[0]})
    q=T.lower().split()
    if '?' in ' '.join(w['w'] for w in ws) or (q and q[0] in ASK[:7]): add(5,'qof',{'who':'fadhi','big':key,'small':T if len(T)<44 else say(4)})
    for k,(w,ic) in ideas.items():
        if k=='lacag': add(5,'eray',{'big':w,'small':around(w,4),'thing':ic})
        elif k=='maskax': add(5.5,'maskax',{'heads':[{'state':('duufaan','lulasho','nuur')[seed%3]}],'big':w,'small':around(w,4)})
        elif k=='gudaha': add(5.5,'gudaha',{'big':w,'small':around(w,4)})
        elif k=='dad': add(4.8,'dad',{'big':w,'small':around(w,4)})
        elif k in('waqti',): add(5,'waqti',{'as':'saacad','big':w,'small':around(w,4)})
        elif k=='maalin': add(4.6,'waqti',{'as':'qorrax','big':w,'small':around(w,4)})
        elif k=='sanad': add(4.6,'waqti',{'as':'jadwal','big':w,'small':around(w,4)})
        elif k=='habeen': add(4.8,'goob',{'place':'ciid','sky':'dayax','big':w,'small':around(w,4)})
        elif k=='yool': add(5.2,'goob',{'place':'buuro','thing':'flag','big':w,'small':around(w,4)})
        elif k in('buuro','ciid','miyi','magaalo','bad'): add(5.2,'goob',{'place':k,'thing':ic,'big':w,'small':around(w,4)})
        elif k=='goob': add(4.4,'eray',{'big':w,'small':around(w,4),'thing':ic})
        elif k=='jid': st=[x for x in best[:3]]; add(4.8,'jid',{'stops':[x for x in tx if x in st],'big':w})
        elif k=='albaab': add(5.2,'albaab',{'big':w,'small':around(w,4)})
        elif k=='kor': add(5,'koboc',{'dir':'up','big':w,'small':around(w,4)})
        elif k=='hoos': add(5,'koboc',{'dir':'down','big':w,'small':around(w,4)})
        elif k=='cod': add(4.5,'cod',{'big':w})
        elif k=='muuqaal' and me=='dhex': add(9,'muuqaallo',{})
        elif k=='fariin': add(4.8,'kaar',{'as':'fariin','items':[T]})
        elif k=='laba': add(4.6,'eray',{'big':w,'small':around(w,4),'thing':ic})
        elif k in('shay','shaqo','kaar','dunida','nolol','dhis') and ic: add(4.5,'eray',{'big':w,'small':around(w,4),'thing':ic})
        elif k=='xus': add(6,'weedh',{'text':T})
    li=re.split(r'\s+(?:iyo|ama|and|or)\s+|,\s*',' '.join(w['w'] for w in ws).strip('. ')); it=[x.strip(' .,') for x in li if 0<len(x.split())<=3]
    if len(it)>=3 and len(it)==len(li): add(6.5,'liis',{'items':[{'label':x,**({'thing':look_up(x.split()[0])[0]} if look_up(x.split()[0]) and look_up(x.split()[0])[0] else {})} for x in it[:5]]})
    add(3.4,'weedh',{'text':T}) if len(tx)<=12 else None
    add(3.6,'eray',{'big':say(2) if len(key)<8 else key,'small':'',**({'thing':pic} if pic else {})}); add(2.6,'cod',{'big':key}); C.sort(key=lambda c:-c[0]); k,d=C[0][1],C[0][2]; used[k]=used.get(k,0)+1; return {'scene':k,**{a:v for a,v in d.items() if v not in('',None,[])}}
def auto(D,world=None,seed=None):
    """a first storyboard"""
    W=D['words']; dur=D['dur']; cnt={}
    for w in W: cnt[norm(w['w'])]=cnt.get(norm(w['w']),0)+1
    h=int(hashlib.sha1((' '.join(w['w'] for w in W)+'%.1f'%dur).encode()).hexdigest()[:8],16); seed=h%997 if seed is None else int(seed); D['seed']=seed; from .worlds import ALL; from .look import Pal; mode=Pal(D['look'],None if D.get('colours','footage')=='footage' else D['colours'],D.get('mode')).mode; ok=[k for k,w in ALL.items() if mode in w.modes]; D['world']=world or ok[seed%len(ok)]; D['type']=(seed//7)%3; tall=D['size'][1]>D['size'][0]
    top=sorted({norm(w['w']):weight(w['w'],cnt) for w in W if norm(w['w']) not in HELLO}.items(),key=lambda q:-q[1])[:max(4,int(dur/7))]; D['key']=[k for k,v in top if v>0]; ps=D['pauses']; cues=D['cues']
    if D.get('faceless'):
        st=[0.]+[p[1] for p in ps if p[2] and p[1]>4]+[dur]; cut=[0.]
        for x in st[1:-1]:
            if x-cut[-1]>9 and dur-x>4: cut.append(x)
        pr=list(zip(cut,cut[1:]+[dur]))
    else:
        pr=[]
        for a,b in pace.draft_parts(dur,ps,cues,(5.5,11.)):
            p=pace.before(ps,a); q=pace.after(ps,b); pr.append((round(max(0,(p[0]+.05) if p and a-p[0]<1.0 else a-.3),2),round(min(dur-.2,(q[0]+.06) if q else b+.1),2)))
    cyc={True:[None,'hoos',None,'kor',None,'yar'],False:[None,'midig',None,'bidix',None,'weyn']}[tall]; used={}; D['parts']=[]; k=seed%2
    for i,(a,b) in enumerate(pr):
        me=None if D.get('faceless') else cyc[(i+k+(seed//3)%3*2)%6]; T=' '.join(w['w'] for w in W if a<=w['a']<b).lower()
        if re.search(r'muuqaal|fiidiyow|tiktok|youtube',T) and not D.get('faceless') and b-a<9: me='dhex'; D['parts'].append(dict([('from',a),('to',b),('me',me),('beats',[dict(at=a,scene='muuqaallo',said=T)])])); continue
        D['parts'].append(dict([('from',a),('to',b),('me',me),('beats',beats(W,a,b,D['key'],seed+i,used,me,cnt))]))
    return D
def check(D,film=None):
    """what is wrong or weak in a plan"""
    from .scenes import SCENES,norm as nm; P=[]; ps=[(p['from'],p['to']) for p in D['parts']]; W=D['words']; sp={nm(w['w']) for w in W}; I=Z.icons()
    if not D.get('faceless'): J=[]; [J.append([a,b]) if not J or a-J[-1][1]>=1.2 else J[-1].__setitem__(1,b) for a,b in ps]; P+=[x for x in pace.check(D['dur'],[(a+.35,b) for a,b in J],D['pauses'],D['cues'])]
    last=None; n={}; tot=0
    for i,p in enumerate(D['parts']):
        if p['to']-p['from']<4: P.append('part %d (%.1f s) lasts under 4 s: too short, the changes in and out take 2.2 s'%(i+1,p['from']))
        bs=p.get('beats',[])
        if not bs and p.get('me')!='weyn': P.append('part %d has no beats'%(i+1))
        me=p.get('me')
        if me and me==last: P.append('part %d: he is shown the same way (%s) twice in a row'%(i+1,me))
        last=me or last
        for j,b in enumerate(bs):
            t='part %d beat %d'%(i+1,j+1); s=b.get('scene'); tot+=1; n[s]=n.get(s,0)+1
            if s not in SCENES: P.append('%s: no scene "%s" (python3 run.py scenes)'%(t,s)); continue
            def walk(v,k=''):
                if isinstance(v,dict): [walk(x,y) for y,x in v.items()]
                elif isinstance(v,list): [walk(x,k) for x in v]
                elif k in('thing','state') and isinstance(v,str) and v not in I and not v.startswith('qof:') and v not in Z.PEOPLE and v not in('head','bust','madax','duufaan','lulasho','degan','nuur','buuq','madhan'): P.append('%s: no drawing "%s"; near: %s'%(t,v,', '.join(Z.find(v,6)) or 'none (search in English: run.py find …)'))
                elif k in('big','title') and isinstance(v,str) and len(v.split())>5: P.append('%s: "%s" is long for a big line (1–3 words read best)'%(t,v))
            walk(b)
            if s=='muuqaallo' and me!='dhex': P.append('%s: muuqaallo needs "me": "dhex"'%t)
            if b.get('said') and not any(k in b for k in('big','text','items','title','label','heads','n','stops','points','left')) and s not in('muuqaallo','cod'): P.append('%s: nothing is named'%t)
    for k,v in n.items():
        if v>max(2,tot*.34) and tot>3: P.append('the scene "%s" is used %d times: give some of those sentences another picture'%(k,v))
    if n.get('weedh',0)>max(1,tot*.25): P.append('%d scenes are only text (weedh): show the thing that is said instead'%n['weedh'])
    return P

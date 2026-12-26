import json,sys
S=json.load(open('stories.json'))
SH={
'shabari':[
 ('forest',[['sky'],['orb',820,700,60],['rays',820,700,.08],['hills'],['trees',12],['hut',380,1420,120,'#140a10',True],['person',600,1430,150,'#0d070b',{'bend':.15,'stick':True}],['sparks',30]]),
 ('dawn',[['sky'],['orb',540,780,80],['rays',540,780,.12],['hills'],['omText',540,560,220],['person',540,1450,190,'#0d070b',{'halo':True}],['sparks',50]]),
 ('dawn',[['sky'],['orb',200,820,55],['hills'],['trees',10],['person',700,1460,170,'#0d070b',{'bend':.35}],['petals',50]]),
 ('forest',[['sky'],['orb',860,640,50],['hills'],['trees',8],['berries',540,1330,190],['person',820,1460,160,'#0d070b',{'bend':.2}],['sparks',30,'#ffb0a0']]),
 ('divine',[['sky'],['orb',540,700,90],['rays',540,700,.18],['hills'],['person',430,1460,190,'#0b0610',{'bow':True,'crown':True,'halo':True}],['person',650,1470,175,'#0b0610',{'bow':True,'halo':True}],['sparks',70]]),
 ('divine',[['sky'],['orb',540,640,70],['rays',540,640,.12],['hills'],['person',300,1460,180,'#0b0610',{'crown':True,'halo':True}],['person',800,1460,150,'#0b0610',{'bend':.4}],['berries',550,1440,160],['petals',40]]),
 ('divine',[['sky'],['orb',540,620,100],['rays',540,620,.2],['hills'],['person',540,1480,220,'#0b0610',{'crown':True,'bow':True,'halo':True}],['berries',540,1560,140],['petals',60],['sparks',60]]),
 ('dawn',[['sky'],['orb',540,760,110],['rays',540,760,.22],['hills'],['omText',540,640,300],['petals',70],['sparks',80]])],
'dhruv':[
 ('palace',[['sky'],['orb',800,650,60],['hills'],['palace',540,1330,170,'#140604'],['person',420,1480,200,'#0a0403',{'crown':True}],['person',560,1490,110,'#0a0403'],['sparks',30]]),
 ('palace',[['sky'],['hills'],['palace',540,1300,170,'#140604'],['person',360,1480,200,'#0a0403',{'crown':True}],['person',680,1480,190,'#0a0403'],['person',520,1500,100,'#0a0403',{'bend':-.4}]]),
 ('dawn',[['sky'],['orb',540,800,60],['hills'],['person',460,1480,190,'#0d070b',{'halo':True}],['person',600,1490,105,'#0d070b',{'bend':.2}],['sparks',40]]),
 ('night',[['sky'],['stars',160],['orb',800,560,40],['hills'],['trees',14],['person',540,1480,120,'#04050f',{'halo':True}],['omText',540,700,200]]),
 ('night',[['sky'],['stars',200],['hills'],['trees',16],['person',540,1480,120,'#04050f',{'halo':True}],['sparks',90,'#cfe0ff'],['rays',540,1260,.06]]),
 ('divine',[['sky'],['orb',540,640,110],['rays',540,640,.22],['hills'],['person',540,1040,260,'#2a0f30',{'crown':True,'halo':True}],['person',540,1500,115,'#0b0610'],['sparks',90]]),
 ('night',[['sky'],['stars',220],['bigstar',540,520,26],['hills'],['trees',10],['sparks',40,'#cfe0ff']]),
 ('night',[['sky'],['stars',240],['bigstar',540,560,34],['rays',540,560,.1],['hills'],['omText',540,1000,240]])]}
sid=sys.argv[1];d=json.load(open(f'{sid}/durs.json'));st=S[sid]
shots=[];t=0;TITLE=2.4;GAP=.55
shots.append({'t0':0,'t1':TITLE,'pal':SH[sid][0][0],'els':SH[sid][0][1],'title':st['title']});t=TITLE;starts=[]
for i,(pal,els) in enumerate(SH[sid]):
  dur=d[i]+GAP;starts.append(t);shots.append({'t0':t,'t1':t+dur,'pal':pal,'els':els,'cap':st['lines'][i],'vo':d[i],'pan':(-6 if i%2 else 6)});t+=dur
shots.append({'t0':t,'t1':t+3,'pal':SH[sid][-1][0],'els':SH[sid][-1][1],'end':True});t+=3
json.dump({'shots':shots,'dur':round(t,2),'starts':starts},open(f'{sid}/plan.json','w'),ensure_ascii=False);print(round(t,2),starts)

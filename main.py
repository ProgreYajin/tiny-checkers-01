# Tiny checkers engine (MIT): bitboards, PVS alpha-beta, capture quiescence,
# TT, killers+history; fixed node budget, no clock or random.
import json,os,urllib.request as U
E=os.environ['MAKEFUN_ENV_URL']
def post(p,b):
 with U.urlopen(U.Request(E+p,json.dumps(b).encode(),{'content-type':'application/json'}))as f:return json.load(f)
def sq(r,c):return r*4+c//2 if 0<=r<8 and 0<=c<8 else-1
# bit i: i-th square of the position. Per square: man steps/jumps by side (0
# black, up), king steps/jumps; DD: jumpers per direction, for a shift test.
MS=[[],[]];MJ=[[],[]];KS=[];KJ=[];RW=[];CL=[];DD={};WM=[];WK=[]
for i in range(32):
 r=i>>2;c=i%4*2+r%2;m=[[],[]];j=[[],[]];RW+=r,;CL+=c,;e=min(r,7-r,c,7-c,2)
 WM+=(12,0,2,4,7,11,16,0)[r]+4*(1<e and r%7>1),;WK+=4*e,
 for s,a,b in(0,1,-1),(0,1,1),(1,-1,-1),(1,-1,1):
  x=sq(r+a,c+b);y=sq(r+2*a,c+2*b)
  if x>=0:m[s]+=(1<<x,x),
  if y>=0:j[s]+=(1<<x,1<<y,y),;z=DD.setdefault((s,b,r%2),[s,0,x-i,y-i]);z[1]|=1<<i
 MS[0]+=m[0],;MS[1]+=m[1],;MJ[0]+=j[0],;MJ[1]+=j[1],;KS+=m[0]+m[1],;KJ+=j[0]+j[1],
CR=0xF0000000,0xF;C=int.bit_count
def bs(x):return[i for i in range(32)if x>>i&1]
# piece-square weights as bit-planes
def pl(w):return[(sum(1<<i for i in bs(-1)if w[i]>>n&1),n)for n in range(5)]
PM=pl(WM),pl(WM[::-1]);PK=pl(WK)
def sc(x,k,s):
 m=x&~k;g=x&k
 return 100*C(m)+130*C(g)+sum(C(m&b)<<n for b,n in PM[s])+sum(C(g&b)<<n for b,n in PK)
def ev(p,q,k,s):
 a=C(p)+C(p&k)*.3;b=C(q)+C(q&k)*.3;n=C(p|q)
 v=sc(p,k,s)-sc(q,k,1-s)+(a-b)*(24-n)*4
 if n<10 and a!=b and q:
  # side ahead: kings close in
  x,y=(p,q)if a>b else(q,p)
  v-=(a>b or-1)*3*sum(min(max(abs(RW[i]-RW[j]),abs(CL[i]-CL[j]))for j in bs(y))for i in bs(x&k))
 return int(v)
def hc(p,q,k,s):
 e=~(p|q)
 for t,a,n,j in DD.values():
  x=a&(p if t==s else p&k)
  if x and(x&q>>n&e>>j if n>0 else x&q<<-n&e<<-j):return 1
def jp(i,p,q,k,g,s,pa,o):
 f=0
 for m,t,j in KJ[i]if g else MJ[s][i]:
  if q&m and not(p|q)&t:
   f=1;b=1<<i;P=p^b|t;Q=q^m;K=k&~m
   if g:jp(j,P,Q,K^b|t,1,s,pa+[j],o)
   elif t&CR[s]:o+=(pa+[j],P,Q,K|t),
   else:jp(j,P,Q,K,0,s,pa+[j],o)
 if not f and pa[1:]:o+=(pa,p,q,k),
def gen(p,q,k,s,c):
 o=[];e=~(p|q);x=p
 while x:
  b=x&-x;x^=b;i=b.bit_length()-1;g=k&b
  if c:jp(i,p,q,k,g,s,[i],o)
  else:
   for m,a in KS[i]if g else MS[s][i]:
    if e&m:o+=([i,a],p^b|m,q,k^b|m if g else k|m&CR[s]),
 return o
M=99999
def S(p,q,k,s,h,d,a,z,y):
 global N,RB
 N+=1
 if h>=40:return 0
 c=hc(p,q,k,s)
 if d<1 and not c:return ev(p,q,k,s)if p else y-M
 o=gen(p,q,k,s,c)
 if not o:return y-M
 if N>B:raise StopIteration
 key=p,q,k,s,max(h-30,0);e=T.get(key);tm=0
 if e:
  ed,v,f,tm=e
  if y and ed>=d and(f==0 or f>0 and v>=z or f<0 and v<=a):return v
 kl=KL.get(y,())
 o.sort(key=lambda m:(m[0]==tm,len(m[0]),m[0]in kl,H.get(m[0][0]*32+m[0][-1],0)),reverse=True)
 bv=-M;a0=a;bm=o[0][0];h=0 if c else h+1
 for pa,P,Q,K in o:
  if bv>-M:
   v=-S(Q,P,K,1-s,h,d-1,-a-1,-a,y+1)
   if a<v<z:v=-S(Q,P,K,1-s,h,d-1,-z,-a,y+1)
  else:v=-S(Q,P,K,1-s,h,d-1,-z,-a,y+1)
  if v>bv:
   bv=v;bm=pa
   if y<1:RB=pa
   if v>a:
    a=v
    if v>=z:
     if not c:t=pa[0]*32+pa[-1];H[t]=H.get(t,0)+d*d;KL[y]=[pa]+KL.get(y,[])[:1]
     break
 T[key]=d,bv,(1 if bv>=z else-1 if bv<=a0 else 0),bm
 return bv
def think(p,q,k,s,h):
 global N,T,KL,H,RB
 N=0;T={};KL={};H={}
 o=gen(p,q,k,s,hc(p,q,k,s));RB=o[0][0]
 if o[1:]:
  try:
   for d in range(1,60):S(p,q,k,s,h,d,-M,M,0)
  except StopIteration:pass
 return RB
def nm(i):r=i>>2;return'abcdefgh'[i%4*2+r%2]+str(r+1)
def choose(pos,legal):
 b,t,h=pos.split();s='bw'.index(t);p=q=k=0
 for i,ch in enumerate(b):
  if ch!='.':
   if ch<'a':k|=1<<i
   if ch.lower()==t:p|=1<<i
   else:q|=1<<i
 mv=''.join(map(nm,think(p,q,k,s,int(h))))
 return mv if mv in legal else legal[0]
# node budget: TB for the trial, spread over the games left
TB=10**7;UN=0
while 1:
 g=post('/game',{})
 if g['status']=='done':break
 while g['status']=='your_move':
  B=max(3000,min(40000,(TB-UN)//(55*(g['games']-g['game']+1))))
  g=post('/move',{'game':g['game'],'move':choose(g['position'],g['legal_moves'])});UN+=N

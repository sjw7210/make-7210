import json,os,sys,urllib.request,urllib.error
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit(1);F="abcdefgh"
def post(p,b):
 r=urllib.request.Request(U+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"})
 try:
  with urllib.request.urlopen(r) as x:return json.load(x)
 except urllib.error.HTTPError as e:sys.exit(str(e.code))
def idx(s):return (int(s[1])-1)*4+F.index(s[0])//2
def parse(pos):
 b=['.']*32
 for i,c in enumerate(pos.split()[0]):
  if c!='.':b[i]=c
 return b,pos.split()[1].upper()=='B'
def own(c,b):return c in 'bB' if b else c in 'wW'
def kng(c):return c in 'BW'
def jmp(bd,i,s):
 r=i//4;f=i%4*2+i//4%2;o=[]
 for dr in ((-1,1) if kng(bd[i]) else ([1] if s else [-1])):
  for dc in (-1,1):
   r2=r+2*dr;f2=f+2*dc
   if 0<=r2<8 and 0<=f2<8 and f2%2==r2%2:
    mr=r+dr;mf=f+dc
    if 0<=mr<8 and 0<=mf<8:
     j=mr*4+mf//2;k=r2*4+f2//2
     if bd[j]!='.' and not own(bd[j],s) and bd[k]=='.':o.append((i,j,k))
 return o
def chain(bd,i,s):
 r=i//4;f=i%4*2+i//4%2;o=[]
 for dr in ((-1,1) if kng(bd[i]) else ([1] if s else [-1])):
  for dc in (-1,1):
   r2=r+2*dr;f2=f+2*dc
   if not(0<=r2<8 and 0<=f2<8 and f2%2==r2%2):continue
   mr=r+dr;mf=f+dc
   if not(0<=mr<8 and 0<=mf<8):continue
   j=mr*4+mf//2;k=r2*4+f2//2
   if bd[j]!='.' and not own(bd[j],s) and bd[k]=='.':
    nb=bd[:];nb[i]='.';nb[j]='.';nb[k]=bd[i]
    if not kng(bd[i]) and k//4==(7 if s else 0):nb[k]=bd[i].upper()
    o+=[(k,)+e for e in chain(nb,k,s)]
 return o or [(i,)]
def gen(bd,s):
 jp=[];st=[]
 for i,c in enumerate(bd):
  if c=='.' or not own(c,s):continue
  js=jmp(bd,i,s)
  if js:
   for m in js:
    nb=bd[:];nb[i]='.';nb[m[1]]='.';nb[m[2]]=c
    if not kng(c) and m[2]//4==(7 if s else 0):nb[m[2]]=c.upper()
    for e in chain(nb,m[2],s):jp.append((m[0],)+e)
  else:
   r=i//4;f=i%4*2+i//4%2
   for dr in ((-1,1) if kng(c) else ([1] if s else [-1])):
    for dc in (-1,1):
     r2=r+dr;f2=f+dc
     if 0<=r2<8 and 0<=f2<8 and f2%2==r2%2:
      j=r2*4+f2//2
      if bd[j]=='.':st.append((i,j))
 return jp or st
def apply(bd,m):
 nb=bd[:];pc=nb[m[0]];nb[m[0]]='.'
 for k in m[1:-1]:nb[k]='.'
 j=m[-1];nb[j]=pc.upper() if (pc.islower() and j//4==(7 if pc=='b' else 0)) else pc
 return nb
P={}
for c in 'bBwW':
 t=[0]*32
 for i in range(32):
  r=i//4;f=i%4*2+i//4%2
  w=c in 'wW';a=r if not w else 7-r
  if c in 'BW':v=175+(2 if 1<f<6 else -2 if f in (0,7) else 0)
  else:v=100+4*a+a*a//2+(2 if 1<f<6 else 0)+(6 if a==0 else 0)
  t[i]=-v if w else v
 P[c]=t
def ev(bd):
 s=0
 for i,c in enumerate(bd):
  if c!='.':s+=P[c][i]
 return s
TT={}
def ab(bd,s,d,a,z,p=0):
 if d<=0:return ev(bd)
 key=(''.join(bd),s,d)
 t=TT.get(key)
 if t:
  v,fl=t
  if fl==0 or (fl==1 and v>=z) or (fl==2 and v<=a):return v
 ms=gen(bd,s)
 if not ms:return -100000 if s else 100000
 ms.sort(key=lambda m:-len(m))
 best=-100000 if s else 100000
 fl=0
 for m in ms:
  v=ab(apply(bd,m),not s,d-1,a,z,p+1)
  if (s and v>best) or (not s and v<best):best=v
  if s:
   if best>a:a=best
  elif best<z:z=best
  if a>=z:fl=1 if s else 2;break
 TT[key]=(best,fl)
 return best
def choose(pos,legal):
 bd,s=parse(pos);bm=legal[0];bv=-100000 if s else 100000
 for mv in legal:
  m=tuple(idx(mv[i:i+2]) for i in range(0,len(mv),2))
  v=ab(apply(bd,m),not s,8,-100000,100000)
  if (s and v>bv) or (not s and v<bv):bv,bm=v,mv
 TT.clear()
 return bm
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  g=post("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"])})

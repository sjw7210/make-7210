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
def ev(bd):
 s=0
 for i,c in enumerate(bd):
  if c=='.':continue
  r=i//4;v=300 if c in 'BW' else 100
  v+= (r*3) if c in 'bB' else ((7-r)*3)
  s+=v if c in 'bB' else -v
 return s
TT={}
def ab(bd,s,d,a,z,p=0):
 if d<=0:return ev(bd)
 key=(''.join(bd),s,d)
 v0=TT.get(key)
 if v0 is not None:return v0
 ms=gen(bd,s)
 if not ms:return -100000 if s else 100000
 ms.sort(key=lambda m:-len(m))
 best=-100000 if s else 100000
 for m in ms:
  v=ab(apply(bd,m),not s,d-1,a,z,p+1)
  if s:
   if v>best:best=v
   if best>a:a=best
  else:
   if v<best:best=v
   if best<z:z=best
  if a>=z:break
 TT[key]=best
 return best
def choose(pos,legal):
 bd,s=parse(pos);bm=legal[0];bv=-100000 if s else 100000
 for mv in legal:
  m=tuple(idx(mv[i:i+2]) for i in range(0,len(mv),2))
  v=ab(apply(bd,m),not s,7,-100000,100000)
  if (s and v>bv) or (not s and v<bv):bv,bm=v,mv
 TT.clear()
 return bm
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  g=post("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"])})

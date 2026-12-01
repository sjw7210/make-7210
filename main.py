import json,os,sys,urllib.request,urllib.error
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit(1);F="abcdefgh"
def post(p,b):
 r=urllib.request.Request(U+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"})
 try:
  with urllib.request.urlopen(r) as x:return json.load(x)
 except urllib.error.HTTPError as e:sys.exit(str(e.code))
def idx(s):return (int(s[1])-1)*4+F.index(s[0])//2
def parse(pos):
 a=pos.split()[0];bd=['.']*32
 for i,c in enumerate(a):
  if c!='.':bd[i]=c
 return bd,pos.split()[1].upper()=='B'
def own(c,b):return c in 'bB' if b else c in 'wW'
def king(c):return c in 'BW'
def steps(bd,i,b):
 r=i//4;f=i%4*2+i//4%2;o=[]
 for dr in ((-1,1) if king(bd[i]) else ([1] if b else [-1])):
  for dc in (-1,1):
   r2=r+dr;f2=f+dc
   j=r2*4+f2//2
   if 0<=r2<8 and 0<=f2<8 and f2%2==r2%2 and bd[j]=='.':o.append((i,j))
 return o
def jump(bd,i,b):
 r=i//4;f=i%4*2+i//4%2;o=[]
 for dr in ((-1,1) if king(bd[i]) else ([1] if b else [-1])):
  for dc in (-1,1):
   r2=r+2*dr;f2=f+2*dc
   if not(0<=r2<8 and 0<=f2<8 and f2%2==r2%2):continue
   m=r+dr;n=f+dc
   if m<0 or m>7 or n<0 or n>7:continue
   j=m*4+n//2;k=r2*4+f2//2
   if bd[j]!='.' and not own(bd[j],b) and bd[k]=='.':o.append((i,j,k))
 return o
def gen(bd,b):
 jp=[];st=[]
 for i,c in enumerate(bd):
  if c=='.' or not own(c,b):continue
  js=jump(bd,i,b)
  if js:
   for m in js:
    nb=bd[:];nb[m[0]]='.';nb[m[1]]='.';nb[m[2]]=c
    if not king(c) and m[2]//4==(7 if b else 0):nb[m[2]]=c.upper()
    for e in chain(nb,m[2],b):jp.append((m[0],)+e)
  else:st+=steps(bd,i,b)
 return jp or st
def chain(bd,i,b):
 r=i//4;f=i%4*2+i//4%2;o=[]
 for dr in ((-1,1) if king(bd[i]) else ([1] if b else [-1])):
  for dc in (-1,1):
   r2=r+2*dr;f2=f+2*dc
   if not(0<=r2<8 and 0<=f2<8 and f2%2==r2%2):continue
   m=r+dr;n=f+dc
   if m<0 or m>7 or n<0 or n>7:continue
   j=m*4+n//2;k=r2*4+f2//2
   if bd[j]!='.' and not own(bd[j],b) and bd[k]=='.':
    nb=bd[:];nb[i]='.';nb[j]='.';nb[k]=bd[i]
    if not king(bd[i]) and k//4==(7 if b else 0):nb[k]=bd[i].upper()
    o+=[(k,)+e for e in chain(nb,k,b)]
 return o or [(i,)]
def apply(bd,m):
 nb=bd[:];pc=nb[m[0]];nb[m[0]]='.'
 for k in m[1:-1]:nb[k]='.'
 j=m[-1];nb[j]=pc.upper() if (pc.islower() and j//4==(7 if pc=='b' else 0)) else pc
 return nb
def ev(bd):
 s=0
 for i,c in enumerate(bd):
  if c=='.':continue
  r=i//4;v=100 if c in 'bB' else -100
  if c=='B':v+=175
  if c=='W':v-=175
  v+= (r*3) if c in 'bB' else -((7-r)*3)
  s+=v
 return s
TT={}
def ab(bd,b,d,a,z,p=0):
 if d<=0:return ev(bd)
 key=(''.join(bd),b,d)
 if key in TT:return TT[key]
 ms=gen(bd,b)
 if not ms:return -99999 if b else 99999
 ms.sort(key=lambda m:-len(m))
 best=-99999 if b else 99999
 for m in ms:
  v=ab(apply(bd,m),not b,d-1,a,z,p+1)
  if b:
   if v>best:best=v
   if best>a:a=best
  else:
   if v<best:best=v
   if best<z:z=best
  if a>=z:break
 TT[key]=best
 return best
def choose(pos,legal):
 bd,b=parse(pos);bm=legal[0];bv=-99999 if b else 99999
 for mv in legal:
  m=tuple(idx(mv[i:i+2]) for i in range(0,len(mv),2))
  v=ab(apply(bd,m),not b,5,-99999,99999)
  if (b and v>bv) or (not b and v<bv):bv,bm=v,mv
 TT.clear()
 return bm
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  g=post("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"])})

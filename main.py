import json,os,sys,urllib.request,urllib.error
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("no url")
F="abcdefgh"
def post(p,b):
 r=urllib.request.Request(U+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"})
 try:
  with urllib.request.urlopen(r) as x:return json.load(x)
 except urllib.error.HTTPError as e:sys.exit(str(e.code))
def board(s):
 o={}
 for i,c in enumerate(s.split()[0]):
  if c==".":continue
  r=i//4;f=(i%4)*2+r%2;o[f*10+r+1]=c
 return o
def gen(b,me):
 jumps=[];steps=[]
 for p,c in b.items():
  if c.isupper()!=me:continue
  king=c.islower();f,r=divmod(p,10)
  ds=[(1,1),(1,-1),(-1,1),(-1,-1)] if king else ([(1,1),(1,-1)] if me else [(-1,1),(-1,-1)])
  for df,dr in ds:
   nf,nr=f+df,r+dr
   if not(0<=nf<8 and 1<=nr<=8):continue
   q=nf*10+nr
   if q not in b:
    if not king or True:
     if not jumps:steps.append((p,q,c))
   elif b[q].isupper()!=me:
    jf,jr=nf+df,nr+dr;j=jf*10+jr
    if 0<=jf<8 and 1<=jr<=8 and j not in b:
     nb=dict(b);del nb[p];del nb[q];nb[j]=c
     if not king and jr==(1 if me else 8):nb[j]=c.lower()
     for end in jump_end(nb,j,me):jumps.append((p,)+end)
 if jumps:return [(a,)+t for a,*t in jumps]
 return steps
def jump_end(b,p,me):
 king=b[p].islower();f,r=divmod(p,10)
 ds=[(1,1),(1,-1),(-1,1),(-1,-1)] if king else ([(1,1),(1,-1)] if me else [(-1,1),(-1,-1)])
 out=[]
 for df,dr in ds:
  nf,nr=f+df,r+dr
  if not(0<=nf<8 and 1<=nr<=8):continue
  q=nf*10+nr;jf,jr=nf+df,nr+dr;j=jf*10+jr
  if q in b and b[q].isupper()!=me and 0<=jf<8 and 1<=jr<=8 and j not in b:
   nb=dict(b);del nb[p];del nb[q];nb[j]=b[p]
   if not king and jr==(1 if me else 8):nb[j]=b[p].lower()
   out+=[(j,)+e for e in jump_end(nb,j,me)]
 return out or [(p,)]
def apply(b,m):
 nb=dict(b);pc=nb.pop(m[0],'?');pj=m[-1]
 for k in m[1:-1]:nb.pop(k,None)
 nb[pj]=pc.lower() if (pc.isupper() and pj%10==(1 if pc.isupper() else 8)) else pc
 return nb
def ev(b):
 s=0
 for p,c in b.items():
  r=p%10;v=100 if c.isupper() else 300
  v+= (r-1) if c.isupper() else (8-r)
  s+= v if c.isupper() else -v
 return s
def ab(b,me,d,a,z):
 if d==0:return ev(b)
 best=-1e9 if me else 1e9
 for m in gen(b,me):
  v=ab(apply(b,m),not me,d-1,a,z)
  if me:
   if v>best:best=v
   a=max(a,best)
  else:
   if v<best:best=v
   z=min(z,best)
  if a>=z:break
 return best
def choose(pos,legal):
 b=board(pos);me=pos.split()[1].upper()=="B"
 bm=legal[0];bv=-1e9 if me else 1e9
 for m in legal:
  sq=[int(m[i:i+2]) for i in range(0,len(m),2)]
  v=ab(apply(b,tuple(sq)),not me,4,-1e9,1e9)
  if (me and v>bv) or (not me and v<bv):bv,bm=v,m
 return bm
while 1:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  g=post("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"])})

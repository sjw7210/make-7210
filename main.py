import json,os,sys,urllib.request,urllib.error
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit(1)
F="abcdefgh"
def post(p,b):
 r=urllib.request.Request(U+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"})
 try:
  with urllib.request.urlopen(r) as x:return json.load(x)
 except urllib.error.HTTPError as e:sys.exit(str(e.code))
def idx(s):return (int(s[1])-1)*4+F.index(s[0])//2
def name(i):return F[(i%4)*2+i//4%2]+str(i//4+1)
def parse(pos):
 a=pos.split()[0];bd=['.']*32
 for i,c in enumerate(a):
  if c!='.':bd[i]=c
 return bd,pos.split()[1].upper()=='B'
def dest(i,j):return j in (i+5,i+3,i-3,i-5) and abs(j//4-i//4)==1
def gen(bd,blk):
 jump=[];step=[]
 own=lambda c: c in 'bB' if blk else c in 'wW'
 kings=lambda c:c in 'BW'
 for i,c in enumerate(bd):
  if not own(c):continue
  rows=[r for r in (-1,1)] if kings(c) else ([1] if blk else [-1])
  for dr in rows:
   for dc in (-1,1):
    r=i//4+dr;f=i%4*2+i//4%2+dc
    if not(0<=r<8 and 0<=f<8 and f%2==r%2):continue
    j=r*4+f//2
    if bd[j]=='.':
     if not jump:step.append((i,j))
    elif not own(bd[j]):
     r2=i//4+2*dr;f2=i%4*2+i//4%2+2*dc
     if 0<=r2<8 and 0<=f2<8 and f2%2==r2%2:
      k=r2*4+f2//2
      if bd[k]=='.':
       nb=bd[:];nb[i]='.';nb[j]='.';nb[k]=c
       if not kings(c) and r2==(7 if blk else 0):nb[k]=c.upper()
       for end in ch(nb,k,blk):jump.append((i,)+end)
 return jump or step
def ch(bd,i,blk):
 own=lambda c: c in 'bB' if blk else c in 'wW';kings=lambda c:c in 'BW'
 r=i//4;f=i%4*2+i//4%2;out=[]
 for dr in ((-1,1) if kings(bd[i]) else ([1] if blk else [-1])):
  for dc in (-1,1):
   r2=r+dr;f2=f+dc
   if not(0<=r2<8 and 0<=f2<8 and f2%2==r2%2):continue
   j=r2*4+f2//2
   if bd[j] in 'bBwW' and not own(bd[j]):
    r3=r+2*dr;f3=f+2*dc
    if 0<=r3<8 and 0<=f3<8 and f3%2==r3%2:
     k=r3*4+f3//2
     if bd[k]=='.':
      nb=bd[:];nb[i]='.';nb[j]='.';nb[k]=bd[i]
      if not kings(bd[i]) and r3==(7 if blk else 0):nb[k]=bd[i].upper()
      out+=[(k,)+e for e in ch(nb,k,blk)]
 return out or [(i,)]
def apply(bd,m):
 nb=bd[:];pc=nb[m[0]];nb[m[0]]='.'
 for k in m[1:-1]:nb[k]='.'
 j=m[-1]
 nb[j]=pc.upper() if (pc.islower() and j//4==(7 if pc=='b' else 0)) else pc
 return nb
def ev(bd):
 s=0
 for i,c in enumerate(bd):
  if c=='.':continue
  r=i//4;v=100 if c in 'bB' else -100
  if c=='B':v+=150
  if c=='W':v-=150
  v+= r if c in 'bB' else -(7-r)
  s+=v
 return s
def ab(bd,blk,d,a,z):
 if d==0:return ev(bd)
 ms=gen(bd,blk)
 if not ms:return -99999 if blk else 99999
 best=-99999 if blk else 99999
 for m in ms:
  v=ab(apply(bd,m),not blk,d-1,a,z)
  if blk:
   if v>best:best=v
   if best>a:a=best
  else:
   if v<best:best=v
   if best<z:z=best
  if a>=z:break
 return best
def choose(pos,legal):
 bd,blk=parse(pos);bm=legal[0];bv=-99999 if blk else 99999
 for mv in legal:
  m=tuple(idx(mv[i:i+2]) for i in range(0,len(mv),2))
  v=ab(apply(bd,m),not blk,4,-99999,99999)
  if (blk and v>bv) or (not blk and v<bv):bv,bm=v,mv
 return bm
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  g=post("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"])})

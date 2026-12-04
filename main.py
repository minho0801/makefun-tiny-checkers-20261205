import os,json,http.client as H
from urllib.parse import urlsplit
P={'.':0,'b':1,'B':2,'w':-1,'W':-2}
X=[2*(i%4)+i//4%2 for i in range(32)]
S={chr(97+x)+str(i//4+1):i for i,x in enumerate(X)}
G={};V={}
for p in (1,-1,2,-2):
 G[p]=[];V[p]=[]
 for i,x in enumerate(X):
  y=i//4;r=y if p>0 else 7-y;c=7-abs(2*x-7)-abs(2*y-7)
  V[p].append(100+3*r+2*c+5*(r==0) if abs(p)==1 else 174+3*c)
  G[p].append([(4*(y+d)+(x+e)//2,4*(y+2*d)+(x+2*e)//2 if 0<=x+2*e<8 and 0<=y+2*d<8 else -1) for d in (-1,1) for e in (-1,1) if (abs(p)==2 or d*p>0) and 0<=y+d<8 and 0<=x+e<8])
def crown(p,i):return 2*p if abs(p)==1 and i//4==(7 if p>0 else 0) else p

def jump(b,i,p,a,j,v,out):
 q=b[a];k=crown(p,j);b[i]=b[a]=0;b[j]=k
 z=v+abs(q)*3+(k!=p);done=True
 if k==p:
  for u,w in G[p][j]:
   if w>=0 and not b[w] and b[u]*p<0:
    jump(b,j,p,u,w,z,out);done=False
 if done:out.append((z,tuple(b)))
 b[j]=0;b[a]=q;b[i]=p

def gen(b,s):
 caps=[];steps=[];a=list(b)
 for i,p in enumerate(b):
  if s*p>0:
   for j,k in G[p][i]:
    if not b[j]:steps.append((i,j,p))
    elif k>=0 and not b[k] and b[j]*s<0:jump(a,i,p,j,k,0,caps)
 return caps,steps

def apply(b,m):
 a=list(b);path=[S[m[i:i+2]] for i in range(0,len(m),2)];p=a[path[0]];a[path[0]]=0
 for i,j in zip(path,path[1:]):
  if abs(i//4-j//4)==2:a[4*((i//4+j//4)//2)+(X[i]+X[j])//4]=0
 a[path[-1]]=crown(p,path[-1]);return tuple(a)

def value(b):
 v=sum(V[p][i]*(1 if p>0 else -1) for i,p in enumerate(b) if p)
 e=b.count(0);score=v+v*e//96
 if e>=26 and v*sum(b)>0:
  s=1 if v>0 else -1
  k=[i for i,p in enumerate(b) if p==2*s]
  f=[i for i,p in enumerate(b) if p*s<0]
  if k and f:
   d=min(max(abs(X[i]-X[j]),abs(i//4-j//4)) for i in k for j in f)
   m=sum(not b[j] for i in f for j,_ in G[b[i]][i])
   score+=s*max(0,22-2*d-min(10,m))
 return score

def choose(g,left):
 legal=sorted(g['legal_moves']);raw,side,n=g['position'].split();s=1 if side=='b' else -1
 b=tuple(map(P.get,raw));h=g['plies'];n=int(n)
 roots=[(m,apply(b,m),0 if abs(int(m[1])-int(m[3]))==2 else n+1) for m in legal]
 if len(roots)==1:return legal[0],left
 roots.sort(key=lambda x:s*value(x[1]),reverse=True)
 best=roots[0][0];lim=min(24000,left//max(19,(116-h)//2));fuel=lim;tt={}
 def ab(b,s,n,h,d,a,z):
  nonlocal fuel
  if not fuel:raise StopIteration
  fuel-=1
  if n>=40:return 0
  key=b,s,n,h;t=tt.get(key);lo=a
  if t and t[0]>=d:
   v=t[1];f=t[2]
   if not f or f==1 and v>=z or f==-1 and v<=a:return v
  caps,steps=gen(b,s)
  if not (caps or steps):return h-10000
  if h>=400:return 0
  if not d and not caps:return s*value(b)+min(12,len(steps))
  if not caps:
   for i,j,p in steps:
    k=crown(p,j);c=list(b);c[i]=0;c[j]=k
    caps.append((V[k][j]-V[p][i],tuple(c)))
  else:n=-1
  caps.sort(key=lambda x:(bool(t and t[3]==x[1]),x[0]),reverse=True)
  v=-20000;nd=max(0,d-1)
  for _,c in caps:
   r=-ab(c,-s,n+1,h+1,nd,-z,-a)
   if r>v:v=r;pv=c
   if r>a:a=r
   if a>=z:break
  tt[key]=d,v,1 if v>=z else -1 if v<=lo else 0,pv
  return v
 if lim>=24:
  for d in range(1,18):
   a=-20000
   try:
    for m,c,k in roots:
     r=-ab(c,-s,k,h+1,d-1,-20000,-a)
     if r>a:a=r;top=m
   except StopIteration:break
   best=top;roots.sort(key=lambda x:x[0]==best,reverse=True)
   if abs(a)>9000:break
 return best,left-lim+fuel

def run():
 u=urlsplit(os.environ['MAKEFUN_ENV_URL']);c=(H.HTTPSConnection if u.scheme=='https' else H.HTTPConnection)(u.netloc,timeout=120)
 def post(route,data):
  c.request('POST',u.path.rstrip('/')+route,json.dumps(data),{'Content-Type':'application/json'})
  r=c.getresponse();data=r.read()
  if r.status!=200:raise RuntimeError((route,r.status))
  return json.loads(data)
 while True:
  g=post('/game',{})
  if g['status']=='done':break
  left=540000
  while g['status']=='your_move':
   m,left=choose(g,left);g=post('/move',dict(game=g['game'],move=m))
if __name__=='__main__':run()

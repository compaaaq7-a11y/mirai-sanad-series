import subprocess,sys,numpy as np
def load(f,sr=11025):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','0','-i',f,'-ac','1','-ar',str(sr),'-f','s16le','-'],capture_output=True).stdout,np.int16).astype(float)
def lpc(x,p):
    r=np.correlate(x,x,'full')[len(x)-1:len(x)+p];a=np.zeros(p+1);a[0]=1;e=r[0]
    for i in range(1,p+1):
        k=-(r[i]+a[1:i]@r[i-1:0:-1])/e;a[1:i+1]=a[1:i+1]+k*np.r_[a[i-1:0:-1],1];e*=1-k*k
    return a
def F(fr,sr=11025):
    fr=np.append(fr[0],fr[1:]-0.63*fr[:-1])*np.hamming(len(fr))
    if not np.isfinite(fr).all() or (fr**2).sum()==0: return []
    rts=[r for r in np.roots(lpc(fr,12)) if np.imag(r)>=0]
    return sorted([f for f in (np.angle(r)*sr/2/np.pi for r in rts if abs(r)>0.88) if f>200])
def words(f,maxw=None,gap=.12,thr=.06):
    x=load(f);sr=11025;N=int(.025*sr);H=int(.01*sr)
    ens=np.array([np.sqrt((x[i:i+N]**2).mean()) for i in range(0,len(x)-N,H)]);mx=ens.max()
    v=ens>mx*thr; out=[];i=0
    while i<len(v):
        if v[i]:
            j=i
            while j<len(v) and (v[j] or (j+int(gap*100)<len(v) and v[j:j+int(gap*100)].any())): j+=1
            out.append((i,j)); i=j
        else: i+=1
    return x,ens,mx,out
def describe(x,ens,mx,a,b,sr=11025,H=110,N=275):
    seg=ens[a:b]; lo=[i for i in range(len(seg)) if seg[i]<mx*.12]
    # internal dip = lowest point in middle 30-80%
    m0,m1=int(len(seg)*.3),int(len(seg)*.85); d=m0+int(np.argmin(seg[m0:m1]))
    f2a=[F(x[(a+j)*H:(a+j)*H+N]) for j in range(0,d) if seg[j]>mx*.2]
    f2a=[f[1] for f in f2a if len(f)>=2 and f[0]>400]
    return dict(total=(b-a)/100,alla=d/100,humma=(b-a-d)/100,dipdepth=round(seg[d]/seg.max(),2),F2_alla=int(np.median(f2a)) if f2a else None)
if __name__=='__main__':
    f=sys.argv[1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 1
    x,ens,mx,ws=words(f)
    for a,b in ws[:n]: print(f.split('/')[-1],describe(x,ens,mx,a,b))

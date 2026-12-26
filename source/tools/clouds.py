"""画起飞时的三朵云 c1、c2、c3：几十个受光的小绒球由远到近叠起来，边缘用噪声打散。

    pip install numpy opencv-python pillow
    python3 source/tools/clouds.py
"""
import numpy as np,cv2,os
from PIL import Image
import _data
H=_data.ROOT
def noise(r,h,w,s):
    o=np.zeros((h,w),np.float32);a=1
    for k in range(6):
        g=r.standard_normal((max(2,int(h/s)+3),max(2,int(w/s)+3))).astype(np.float32);o+=a*cv2.resize(g,(w,h),interpolation=cv2.INTER_CUBIC);a*=.58;s=max(1.5,s/2)
    return o/o.std()
def cloud(w,h,n,seed,f):
    r=np.random.default_rng(seed);Y,X=np.mgrid[0:h,0:w].astype(np.float32);N=noise(r,h,w,h*.16);M=noise(r,h,w,h*.3);C=np.zeros((h,w,3),np.float32);A=np.zeros((h,w),np.float32);base=h*.8
    lo=np.array([146,174,224],np.float32);mi=np.array([214,226,246],np.float32);hi=np.array([255,254,251],np.float32);P=[]
    for i in range(n):
        t=r.beta(1.5,1.5);env=np.sin(np.pi*(.06+.88*t))**.75*(.82+.18*np.sin(t*17+seed));v=r.random()**.8;R=h*r.uniform(.09,.2)*(.55+.55*env);cx=w*(.12+.76*t);cy=base-R*.5-(h*.62*env-R*.6)*v;P.append((cy+r.uniform(-.02,.05)*h,cx,cy,R))
    P.sort()
    for k,(_,cx,cy,R) in enumerate(P):
        d=np.sqrt((X-cx)**2+((Y-cy)*1.08)**2)/R+.085*N+.05*M;m=np.clip((1.02-d)/.42,0,1);m=m*m*(3-2*m)
        u=np.clip(.5+.5*((cy-Y)/R*.92+(X-cx)/R*.36)+.05*N,0,1);dep=.72+.28*k/len(P);g=np.clip((base-Y)/(h*.62),0,1);u=np.clip(u*.72+g*.34,0,1)*dep
        col=np.where(u[...,None]<.5,lo+(mi-lo)*(u[...,None]*2),mi+(hi-mi)*(u[...,None]*2-1));m*=np.clip((base+R*.12-Y)/(h*.1),0,1)
        C=C*(1-m[...,None])+col*m[...,None];A=A+m*(1-A)
    A*=np.clip(np.minimum(np.minimum(X,w-1-X)/(w*.05),np.minimum(Y,h-1-Y)/(h*.05)),0,1);C=C/np.maximum(A,1e-3)[...,None]
    C=np.where(A[...,None]>.02,C,235);im=Image.fromarray(np.dstack([np.clip(C,0,255),A*255]).astype(np.uint8));im.save(f'{H}/{f}.webp',quality=72,method=6,alpha_quality=80);print(f,os.path.getsize(f'{H}/{f}.webp')//1024,'KB');return im
I=[cloud(760,330,60,4,'c1'),cloud(560,250,44,9,'c2'),cloud(960,300,84,21,'c3')]

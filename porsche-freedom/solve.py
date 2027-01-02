# Kameras und Flugzeug-Lagen aus gemessenen Bildpunkten (1080er Pixel)
import numpy as np, json
from scipy.optimize import least_squares
K=1080/1022.; K2=1080/800.
# Auto: Nase +X, rechte Seite -Y. modell(x,y,z)->welt(-y,x,z)
RW=(-1.29,-.94,.305); FW=(1.17,-.94,.305); ROOF=(-.15,0,1.29); WING=(-2.22,-.93,1.27); NOSE=(2.12,-.55,.36)
cars={ # px: hinterrad, vorderrad, dach, horizont-y
 'A':([(239,1267),(688,1241),(395,1068),(40,1072),(806,1225)],1038,K),
 'B':([(135,1275),(610,1260),(308,1078),None,(761,1250)],1045,K),
 'C':([(829,1110),(984,1092),(858,1000),(607,1003),None],981,K),
 'D':([(156,1272),(640,1257),(368,1070),None,(790,1245)],1040,K),
 'F':([(105,1008),(502,997),(253,848),None,(622,995)],818,K2),
 'E':([(634,810),(686,805),(620,766),(534,767),None],752,K2)}
F=1324.
def proj(P,c):
    x,y,z,yaw,pit,rol,f=c; d=np.array(P,float)-[x,y,z]
    cy,sy=np.cos(yaw),np.sin(yaw); fw=np.array([-sy*np.cos(pit),cy*np.cos(pit),np.sin(pit)]); rt=np.array([cy,sy,0]); up=np.cross(rt,fw)
    cr,sr=np.cos(rol),np.sin(rol); r2=rt*cr+up*sr; u2=up*cr-rt*sr
    w=d@fw; return np.array([540+f*(d@r2)/w, 960-f*(d@u2)/w])
cam={}
def fit(F,k):
    p,h,s=cars[k]; PT=[(a,np.array(q)*s) for a,q in zip([RW,FW,ROOF,(WING if k=="A" else (-2.22,.93,1.27)),NOSE],p) if q]; H=h*s
    def res(v):
        c=(*v[:6],F); r=np.concatenate([(proj(a,c)-b) for a,b in PT]); ya=v[3]
        far=(v[0]-1e5*np.sin(ya),v[1]+1e5*np.cos(ya),v[2]); return np.append(r,[(proj(far,c)[1]-H)*.7,v[5]*300])
    return min((least_squares(res,[x0,-7*F/1324,1.4,y0,.1,0]) for x0 in(-6,0) for y0 in(0,-.5)),key=lambda r:r.cost)
fs=range(1100,3000,150); cs=[sum(fit(f,k).cost for k in cars) for f in fs]; print([(f,round(c)) for f,c in zip(fs,cs)]); F=2000.; print('F',F)
for k in cars:
    b_=fit(F,k); cam[k]=[*map(float,b_.x),F]; print(k,np.round(b_.x,3),'cost',round(b_.cost,1))
# Cessna: Skala 3, Nase +X ; modellpunkte -> lokal
S=3.0
def M(x,y,z): return np.array([-y*S,x*S,z*S])
pts=dict(sp=M(0,-1.35,.41),fin=M(0,1.33,.89),tip=M(-1.84,-.40,.70),rw=M(-.43,-.42,.065),nw=M(0,-1.0,.06),lw=M(.43,-.42,.065))
pl={'A':dict(sp=(586,785),fin=(140,733),tip=(539,650),rw=(429,866),nw=(533,848),lw=(456,841)),
 'B':dict(sp=(256,538),tip=(83,372),rw=(121,615),nw=(199,596),lw=(101,578)),
 'C':dict(sp=(525,906),fin=(165,836),tip=(620,855),rw=(450,966),nw=(482,961),lw=(377,964)),
 'D':dict(sp=(473,645),fin=(56,574),tip=(334,504),rw=(331,716),nw=(416,703),lw=(321,690)),
 'F':dict(sp=(189,428),tip=(47,286),rw=(83,486),nw=(144,471),lw=(66,457)),
 'E':dict(sp=(361,715),fin=(180,671),tip=(446,691),rw=(334,746),nw=(330,748),lw=(274,746))}
def rot(y,p,b):
    cz,sz=np.cos(y),np.sin(y);Rz=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
    c,s=np.cos(-p),np.sin(-p);Ry=np.array([[c,0,s],[0,1,0],[-s,0,c]])
    c,s=np.cos(b),np.sin(b);Rx=np.array([[1,0,0],[0,c,-s],[0,s,c]]);return Rz@Ry@Rx
plane={}
for k,d in pl.items():
    s=cars[k][2]
    def res(v): 
        R=rot(*v[3:]);r=[proj(R@pts[n]+v[:3],cam[k])-np.array(q)*s for n,q in d.items()]
        return np.append(np.concatenate(r),v[3:]*[20,20,20])
    best=min((least_squares(res,[x0,y0,3,0,0,0],loss='soft_l1',f_scale=8) for x0 in(-8,0) for y0 in(8,20)),key=lambda r:r.cost)
    plane[k]=[*map(float,best.x)]; print(k,np.round(best.x,2),'cost',round(best.cost,1))
json.dump(dict(cam=cam,plane=plane),open('work/pose.json','w'))

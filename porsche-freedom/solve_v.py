# Durchgehende Kamerafahrt, Cessna- und Jet-Bahn fuer Sekunde 5 bis 9 aus gemessenen Bildpunkten
import numpy as np, json
from scipy.optimize import least_squares
from scipy.interpolate import BSpline, PchipInterpolator
K=1080/1022.; a_=1080/1050.; b_=1080/970.
s1=lambda p:np.array([p[0]*a_,p[1]*a_+620]); s2=lambda p:np.array([p[0]*b_,p[1]*b_+440]); k=lambda p:np.array(p)*K
RW=(-1.29,-.94,.305); FW=(1.17,-.94,.305); ROOF=(-.15,0,1.29); WF=(-2.22,.93,1.27)
car={5.0:(s1,(563,643),(908,613),(625,467),(300,472),438),5.5:(s1,(409,683),(823,661),(515,487),(169,486),456),5.8:(s1,(326,704),(773,684),(465,506),(114,501),462),
 6.2:(k,(239,1267),(688,1241),(395,1068),None,1038),6.6:(s1,(202,698),(664,680),(375,506),None,461),7.0:(s2,(153,822),(580,804),(310,641),None,610),7.5:(s2,(134,803),(566,795),(310,628),None,592),
 8.0:(s2,(143,824),(586,812),(320,640),None,603),8.5:(s2,(134,822),(580,806),(320,637),None,600),9.0:(k,(135,1275),(610,1260),(308,1078),None,1045)}
M=lambda x,y,z:np.array([-y*3.,x*3.,z*3.])
P=dict(sp=M(0,-1.35,.41),fin=M(0,1.33,.89),tip=M(-1.84,-.40,.70),rw=M(-.43,-.42,.065),nw=M(0,-1.0,.06),lw=M(.43,-.42,.065))
pl={5.0:((583,296),(135,228),(590,200),(418,371),(532,361),(473,360)),5.5:((577,266),(122,199),(562,155),(412,343),(525,331),(457,327)),5.8:((590,248),(133,177),(547,127),(427,326),(538,312),(465,308)),
 6.2:((586,785),(140,733),(539,650),(429,866),(533,848),(456,841)),6.6:((598,163),(146,110),(503,40),(441,246),(543,229),(460,225)),7.0:((510,276),(97,228),(398,146),(369,353),(460,336),(380,326)),
 7.5:((449,214),(41,153),(323,57),(311,289),(399,270),(316,252)),8.0:((367,185),None,(228,32),(235,260),(317,241),(231,226)),8.5:((285,149),None,(114,5),(156,224),(233,204),(143,189)),9.0:((256,538),None,(83,372),(121,615),(199,596),(101,578))}
jet={5.5:((180,101),(-325,145)),5.8:((462,132),(20,170)),6.6:((852,145),(440,315)),7.0:((830,317),(445,480)),7.5:((851,309),(458,455)),8.0:((860,314),(475,468)),8.5:((835,307),(455,448)),9.0:((869,741),(483,895))}
F=2000.; ts=sorted(car)
def proj(Q,c):
    x,y,z,yaw,pit,rol=c; d=np.array(Q,float)-[x,y,z]; cy,sy=np.cos(yaw),np.sin(yaw); fw=np.array([-sy*np.cos(pit),cy*np.cos(pit),np.sin(pit)]); rt=np.array([cy,sy,0]); up=np.cross(rt,fw)
    cr,sr=np.cos(rol),np.sin(rol); r2=rt*cr+up*sr; u2=up*cr-rt*sr; w=d@fw; return np.array([540+F*(d@r2)/w,960-F*(d@u2)/w])
def basis(n,lo=4.8,hi=9.3):
    kn=np.r_[[lo]*3,np.linspace(lo,hi,n-2),[hi]*3]; return lambda t:np.nan_to_num(BSpline.design_matrix(np.atleast_1d(np.clip(t,lo,hi-1e-6)).astype(float),kn,3).toarray())
def solve(n,res,x0,smooth):
    B=basis(n); m=len(x0)
    def r(v):
        C=v.reshape(n,m); X=B(ts)@C; return np.concatenate([res(t,x) for t,x in zip(ts,X)]+[(np.diff(C,2,axis=0)*smooth).ravel()])
    s=least_squares(r,np.tile(x0,(n,1)).ravel(),loss='soft_l1',f_scale=8,max_nfev=300); return lambda t:B(t)@s.x.reshape(n,m),s
def rc(t,c):
    f,a,b,d,w,h=car[t]; out=[proj(Q,c)-f(q) for Q,q in zip((RW,FW,ROOF,WF),(a,b,d,w)) if q]
    far=(c[0]-1e5*np.sin(c[3]),c[1]+1e5*np.cos(c[3]),c[2]); return np.append(np.concatenate(out),[(proj(far,c)[1]-f((0,h))[1])*.7,c[5]*300])
cam,s=solve(8,rc,[-5.,-10.5,1.42,-.42,.06,0],np.array([3,3,20,60,60,60.]))
e=[np.abs(rc(t,cam(t)[0])[:6]).max() for t in ts]; print('Kamera: groesster Fehler je Zeit px',np.round(e,1))
def rot(y,p,b):
    cz,sz=np.cos(y),np.sin(y);Rz=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]]); c,s=np.cos(-p),np.sin(-p);Ry=np.array([[c,0,s],[0,1,0],[-s,0,c]]); c,s=np.cos(b),np.sin(b);return Rz@Ry@np.array([[1,0,0],[0,c,-s],[0,s,c]])
def rp(t,v):
    f=car[t][0]; R=rot(*v[3:]); c=cam(t)[0]; return np.append(np.concatenate([proj(R@Q+v[:3],c)-f(q) for Q,q in zip(P.values(),pl[t]) if q]),v[3:]*10)
plane,s=solve(8,rp,[3.,20.,6.,0,.05,0],np.array([2,1.5,3,40,40,40.]))
print('Cessna: groesster Fehler px',np.round([np.abs(rp(t,plane(t)[0])[:-3]).max() for t in ts],1))
for t in ts: print(t,np.round(cam(t)[0],3),np.round(plane(t)[0],2))
# Jet: Nase und Heck im Bild, dann Tiefe aus der Laenge
J={t:np.r_[car[t][0](a),car[t][0](b)] for t,(a,b) in jet.items()}; n62=k((688,716)); g=np.radians(11.7); J[6.2]=np.r_[n62,n62-455*np.array([np.cos(g),-np.sin(g)])]
v0=(J[5.8]-J[5.5])/.3; J[5.0]=J[5.5]-v0*.5*1.1; J[4.8]=J[5.0]-v0*.2*1.1; J[9.3]=J[9.0]
tj=sorted(J); jp=PchipInterpolator(tj,np.array([J[t] for t in tj])); ro=PchipInterpolator([4.8,5.5,6.2,7.0,7.5,8.0,8.5,9.0,9.3],[.05,.02,-.06,-.02,.32,.05,.85,.05,0])
fps=30; out=dict(fps=fps,t0=5.0,n=120,cam=[],plane=[],jet=[])
for i in range(-3,124):
    t=5+i/fps; c=cam(t)[0]; yw,pt=c[3],c[4]; q=jp(t); a,b=q[:2],q[2:]; mid=(a+b)/2; L=np.linalg.norm(a-b); ang=np.arctan2(-(a-b)[1],(a-b)[0]); dep=F*17.9*.97/L
    fw=np.array([-np.sin(yw)*np.cos(pt),np.cos(yw)*np.cos(pt),np.sin(pt)]); rt=np.array([np.cos(yw),np.sin(yw),0]); up=np.cross(rt,fw)
    w=c[:3]+fw*dep+rt*((mid[0]-540)/F*dep)-up*((mid[1]-960)/F*dep)
    out['cam'].append([*map(float,c)]); out['plane'].append([*map(float,plane(t)[0])]); out['jet'].append([*map(float,w),float(yw-.05),float(-ang),float(ro(t))])
C=np.array(out['cam']); D=np.diff(C,axis=0)*30; print('Kamera-Tempo max m/s',np.abs(D[:,:3]).max(0).round(2),'rad/s',np.abs(D[:,3:]).max(0).round(3)); W=np.array(out['jet']); print('Jet-Tempo m/s',np.linalg.norm(np.diff(W[:,:3],axis=0)*30,axis=1)[::12].round(0)); print('Jet',W[::20].round(2))
json.dump(out,open('work/pose_v.json','w'))

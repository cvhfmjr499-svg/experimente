import numpy as np,urllib.request,io,math,concurrent.futures as cf
from PIL import Image
LAT,LON=40.86,-119.13; Z=12; n=2**Z
tx=lambda lon:(lon+180)/360*n
ty=lambda lat:(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
x0,y0=int(tx(LON))-7,int(ty(LAT))-7
def get(i,j):
    for _ in range(4):
        try: return i,j,np.asarray(Image.open(io.BytesIO(urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x0+i}/{y0+j}.png',timeout=20).read())).convert('RGB')).astype(float)
        except Exception as e: err=e
    raise err
H=np.zeros((14*256,14*256))
with cf.ThreadPoolExecutor(24) as ex:
    for i,j,a in ex.map(lambda q:get(*q),[(i,j) for i in range(14) for j in range(14)]): H[j*256:j*256+256,i*256:i*256+256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
mpp=156543.03*math.cos(math.radians(LAT))/n; cx,cy=(tx(LON)-x0)*256,(ty(LAT)-y0)*256
from scipy.ndimage import map_coordinates
h0=map_coordinates(H,[[cy],[cx]],order=1)[0]; print('m/px',round(mpp,1),'hoehe',h0)
np.savez('work/dem.npz',H=H.astype(np.float32),mpp=mpp,cx=cx,cy=cy,h0=h0)
for view in (245,255,276,290):
    out=[]
    for d in (-15,-8,0,8,15):
        a=math.radians(view+d); r=np.arange(3000,48000,60); h=map_coordinates(H,[cy-r*np.cos(a)/mpp,cx+r*np.sin(a)/mpp],order=1)
        e=np.degrees(np.arctan((h-h0-r*r/(2*7.4e6))/r)); k=e.argmax(); out.append(f'{e[k]:.1f}@{r[k]/1000:.0f}km')
    print(view,out)

from PIL import Image,ImageDraw,ImageFont
import numpy as np,json,math
_c=json.load(open('work/pose.json'))['cam']['C']; F,PT=_c[6],_c[4]
f=ImageFont.truetype('font/YujiBoku-Regular.ttf',900); im=Image.new('L',(1024,1024)); d=ImageDraw.Draw(im); b=d.textbbox((0,0),'あ',font=f)
s=900*900/max(b[2]-b[0],b[3]-b[1]); f=ImageFont.truetype('font/YujiBoku-Regular.ttf',int(s)); b=d.textbbox((0,0),'あ',font=f)
d.text((512-(b[0]+b[2])/2,512-(b[1]+b[3])/2),'あ',font=f,fill=255); im.save('work/a.png')
a=np.asarray(Image.open('ref/f_0.1.png').convert('RGB')).astype(float)/255; a=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
ys=[5,150,300,450,560,650,720,780,830,880,920,950,975]; out=[]
for y in ys:
    c=a[max(0,y-6):y+7,15:110].mean((0,1)); el=math.atan((960-y)/F)+PT; out.append((el,[float(v) for v in c]))
out=out[::-1]; out.append((1.5,[v*.8 for v in out[-1][1]])); out.insert(1,out.pop(0)) if False else None
json.dump(out,open('work/sky.json','w')); print([(round(e,3),[round(v,3) for v in c]) for e,c in out])

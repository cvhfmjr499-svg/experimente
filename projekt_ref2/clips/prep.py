from PIL import Image
import numpy as np
boxes={'bild1':(43,0,528),'bild2':(16,0,743),'bild3':(0,149,480),'bild4':(58,76,933),'bild5':(86,74,894)}
W,H=768,576
def grade(g):
    g=np.clip(g,0,1)**1.35          # darker mids, low-key
    g=(g-0.02)/(0.97-0.02)           # crush black, set white
    return np.clip(g,0,1)*0.93       # highlights ~237
for n,(x0,y0,w) in boxes.items():
    im=Image.open(f'cut/{n}.png').convert('RGBA'); a=np.asarray(im).astype(float)/255
    g=(0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2])*a[...,3]
    h=w*3//4; P=1500
    c=np.zeros((im.height+2*P,im.width+2*P)); c[P:P+im.height,P:P+im.width]=g
    crop=c[P+y0:P+y0+h,P+x0:P+x0+w]
    out=Image.fromarray((grade(crop)*255).astype(np.uint8)).resize((W*2,H*2),Image.LANCZOS)
    out.save(f'prep/{n}.png')
ims=[Image.open(f'prep/bild{i}.png').resize((384,288)) for i in range(1,6)]
s=Image.new('L',(384*5,288));[s.paste(im,(i*384,0)) for i,im in enumerate(ims)];s.save('prep/_check.png')

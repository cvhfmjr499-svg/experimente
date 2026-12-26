"""Aus einem Foto wird eine bewegte Einstellung: Tiefenkarte + Kamerafahrt (2.5D), dazu Handwackeln, Wasser und Wind"""
import cv2,numpy as np,os
from fx import W,H,sm
def fahrt(pfad,n,z,cx,cy,push,fl,par=(0.,0.),art='',f0=0):
    im=cv2.imread(pfad); st=os.path.splitext(pfad)[0]
    if os.path.exists(st+'_tiefe.png'): D=cv2.imread(st+'_tiefe.png',0)/255.
    elif os.path.exists(st+'.npy'): D=np.load(st+'.npy')
    else:
        try:
            from tiefe import tiefe
            D=cv2.resize(tiefe(im),None,fx=.5,fy=.5); np.save(st+'.npy',D.astype(np.float16))
        except Exception: D=np.zeros((64,96)); par=(0,0)   # ohne Tiefenmodell: einfache Kamerafahrt
    if im.shape[1]<W*1.1: im=cv2.resize(im,None,fx=W*1.1/im.shape[1],fy=W*1.1/im.shape[1],interpolation=cv2.INTER_CUBIC)
    D=D.astype(np.float32)
    if fl: im=im[:,::-1].copy()
    D=D[:,::-1].copy() if fl else D; ph,pw=im.shape[:2]; D=cv2.GaussianBlur(cv2.resize(cv2.dilate(D,np.ones((7,7))),(pw,ph)),(0,0),4); d0=float(np.median(D)); im=im.astype(np.float32)/255
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); g=np.random.default_rng(f0); p=g.random(6)*6; out=[]; DD=[]
    for i in range(n):
        t=i+2.6*(1-np.exp(-i/2.6)); q=(f0+i)/20; w=pw/(z*(1+push*t)*1.03); h=w*H/W
        sx=(np.sin(q*2.1+p[0])+.5*np.sin(q*5.3+p[1]))*4.5; sy=(np.sin(q*2.7+p[2])+.5*np.sin(q*6.1+p[3]))*4.0
        x0=np.clip(cx*pw-w/2+sx,0,pw-w); y0=np.clip(cy*ph-h/2+sy,0,ph-h); X=x0+xx*w/W; Y=y0+yy*h/H; a=(t-n/2)*pw/3200
        U,V=X,Y
        # Tiefe schichtweise von vorn nach hinten abtasten: Vordergrund bleibt heil, dahinter wird aufgefuellt
        Xs,Ys=X[::3,::3].astype(np.float32),Y[::3,::3].astype(np.float32); hit=np.full(Xs.shape,-1.,np.float32)
        for zz in np.linspace(1,0,26):
            q_=zz-d0; k=1-push*t*.9*q_; u=(Xs-cx*pw)*k+cx*pw-q_*a*par[0]; v=(Ys-cy*ph)*k+cy*ph-q_*a*par[1]
            d=cv2.remap(D,u.astype(np.float32),v.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); hit=np.where((hit<0)&(d>=zz-1e-3),zz,hit)
        d=cv2.resize(cv2.GaussianBlur(np.maximum(hit,0),(0,0),.8),(W,H),interpolation=cv2.INTER_LINEAR)-d0; DD.append((np.clip(cv2.resize(d+d0,(W//2,H//2)),0,1)*255).astype(np.uint8)); k=1-push*t*.9*d
        U=(X-cx*pw)*k+cx*pw-d*a*par[0]; V=(Y-cy*ph)*k+cy*ph-d*a*par[1]
        if 'wasser' in art:
            y1=float(art.split(':')[1])*ph; m=sm(V,y1,y1+ph*.05); s=pw/3200; pp=np.clip((V-y1)/(ph*.3),0,1); U=U+m*np.sin(V/(9*s+16*s*pp)-q*7+np.sin(U/(150*s))*1.4)*s*(2+7*pp); V=V+m*np.sin(U/(60*s)+V/(14*s)-q*5)*s*(1+4*pp)
        if 'wind' in art: s=pw/3200; m=sm(d,.12,.5); U=U+m*(np.sin(q*5+V/(190*s))*7+np.sin(q*9+U/(110*s))*3)*s; V=V+m*np.sin(q*7+U/(140*s))*5*s
        out.append(np.clip(cv2.remap(im,U.astype(np.float32),V.astype(np.float32),cv2.INTER_AREA if w<W else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101),0,1).astype(np.float16))
    return out,DD

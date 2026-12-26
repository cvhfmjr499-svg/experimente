"""Tiefenkarte (wie Depth Scanner in After Effects): nah=1, fern=0"""
import onnxruntime as ort,cv2,numpy as np,os
_s=None
def tiefe(i):
    global _s
    if _s is None:
        o=ort.SessionOptions(); o.intra_op_num_threads=2; _s=ort.InferenceSession(os.path.join(os.path.dirname(os.path.abspath(__file__)),'modell.onnx'),o,providers=['CPUExecutionProvider'])
    h,w=i.shape[:2]; H=518; W=int(round(518*w/h/14))*14; x=cv2.resize(i,(W,H),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32); x=x/255 if i.dtype==np.uint8 else x
    x=((x-[.485,.456,.406])/[.229,.224,.225]).astype(np.float32).transpose(2,0,1)[None]; d=_s.run(None,{_s.get_inputs()[0].name:x})[0].squeeze()
    a,b=np.percentile(d,[.5,99.5]); return cv2.resize(np.clip((d-a)/(b-a),0,1).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC).clip(0,1)

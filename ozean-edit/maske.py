import cv2,numpy as np,onnxruntime as ort,sys
s=ort.SessionOptions(); s.intra_op_num_threads=1; S=ort.InferenceSession('mod/isnet.onnx',s,providers=['CPUExecutionProvider']); n=S.get_inputs()[0].name; C=cv2.VideoCapture('cl_/FM.mp4')
for f in map(int,sys.argv[1:]):
    C.set(1,f); _,i=C.read(); x=cv2.resize(i,(1024,1024),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32)/255-.5; o=S.run(None,{n:x.transpose(2,0,1)[None]})[0].squeeze(); o=(o-o.min())/(o.max()-o.min()+1e-6); cv2.imwrite(f'ma/{f:04d}.png',cv2.resize((o*255).astype(np.uint8),(960,540),interpolation=cv2.INTER_AREA))

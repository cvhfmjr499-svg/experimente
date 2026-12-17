import cv2, numpy as np, glob, os, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
M='/tmp/claude-0/s/933217711266/scratchpad/models/selfie_multiclass.tflite'
seg=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=M),output_confidence_masks=True))
os.makedirs('clips/mask',exist_ok=True)
for f in sorted(glob.glob('clips/src/*')):
    img=cv2.imread(f,cv2.IMREAD_COLOR)
    rgb=cv2.cvtColor(img,cv2.COLOR_BGR2RGB)
    r=seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(rgb)))
    bgc=r.confidence_masks[0].numpy_view()
    person=1-bgc
    g=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)
    # Rand-Helligkeit: ist der Hintergrund schon dunkel?
    edge=np.concatenate([g[:8].ravel(),g[:,:8].ravel(),g[:,-8:].ravel()])
    print(os.path.basename(f), img.shape[1],img.shape[0],'rand',int(np.median(edge)),'person%',round(float(person.mean())*100,1))
    cv2.imwrite('clips/mask/'+os.path.basename(f).split('.')[0]+'.png',(person*255).astype(np.uint8))

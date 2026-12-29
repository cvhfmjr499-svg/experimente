"""The F-35 cut out of its photo on plain red, for the drop: jet in the lower two thirds, title above."""
import sys, cv2, numpy as np
from PIL import Image
from rembg import remove, new_session
im = Image.open("assets/src/f35air.jpg").convert("RGB"); k = im.width / 900
im = im.crop((int(150 * k), int(200 * k), int(770 * k), int(395 * k)))
al = np.asarray(remove(im, session=new_session(sys.argv[1])))[..., 3].astype(np.float32) / 255
_, lab, st, _ = cv2.connectedComponentsWithStats((al > .4).astype(np.uint8)); al *= lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
al = np.clip((al - .35) / .4, 0, 1); s = 1560 / im.width; T = np.float32([[s, 0, 180], [0, s, 430]])
g = cv2.warpAffine(np.asarray(im.convert("L")).astype(np.float32) / 255, T, (1920, 1080), flags=cv2.INTER_CUBIC); a = cv2.warpAffine(al, T, (1920, 1080), flags=cv2.INTER_CUBIC)
g = np.clip(g / np.percentile(g[a > .9], 97), 0, 1) ** 1.5; red = np.array([233, 0, 28], np.float32)
e = cv2.GaussianBlur(cv2.dilate(a, np.ones((9, 9))), (0, 0), 1.2)[..., None]; a = cv2.GaussianBlur(a, (0, 0), .8)[..., None]
o = red * (1 - e) + np.array([10, 0, 4]) * e; o = o * (1 - a) + np.dstack([18 + 205 * g, 100 * g, 130 * g]) * a
Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).save("hf/assets/broll/f35cut_hi.jpg", quality=92)

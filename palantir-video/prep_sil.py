"""Black side-profile silhouette (references r01 F155-F164, F294-F312: a pure black head-and-shoulders profile on
the red stage). Cut from assets/src/karp_side.jpg (Davos 2026, public domain); only the outline is used.
Writes hf/assets/people/karp_sil_lit.png and karp_sil_dark.png (both black: the silhouette does not flicker)."""
import cv2, numpy as np
from PIL import Image
from rembg import remove, new_session

W, H = 1920, 1080
src = Image.open("assets/src/karp_side.jpg").convert("RGB")
crop = src.crop((560, 170, 1060, 1000))           # Karp alone: head and shoulders, turned to the right
a = np.array(remove(crop, session=new_session("u2net_human_seg"))).astype(np.float32)[..., 3] / 255
n, lab, st, _ = cv2.connectedComponentsWithStats((a > 0.3).astype(np.uint8))
a *= (lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]))
a = cv2.GaussianBlur(np.clip((a - 0.4) / 0.3, 0, 1), (0, 0), 1.2)
ys, xs = np.where(a > 0.5)
top, x0, x1 = ys.min(), xs.min(), xs.max()
# measured on r01 F155: head top ~0.13 H, profile spans the left ~45 % of the frame, shoulders reach the bottom
s = 1.6 * H / (a.shape[0] - top)
A = cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)
out = np.zeros((H, W), np.float32)
oy, ox = int(0.13 * H - top * s), int(0.24 * W - (x0 + x1) / 2 * s)
ys0, xs0 = max(0, -oy), max(0, -ox)
h = min(A.shape[0] - ys0, H - max(0, oy)); w = min(A.shape[1] - xs0, W - max(0, ox))
out[max(0, oy):max(0, oy) + h, max(0, ox):max(0, ox) + w] = A[ys0:ys0 + h, xs0:xs0 + w]
for tag in ("lit", "dark"):
    Image.fromarray(np.dstack([np.zeros((H, W, 3)), 255 * out]).astype(np.uint8), "RGBA").save(f"hf/assets/people/karp_sil_{tag}.png", optimize=True)
print("silhouette scale", round(s, 2))

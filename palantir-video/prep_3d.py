"""3D-looking person shots (reference: rendered busts in red light, a rim light, the head turning a little).

From one photo: rembg cut-out + Depth Anything V2 (small, ONNX) depth map -> surface normals -> relit with a
red key light from the side and a hard rim light, and the head turned slowly by depth parallax.
Writes hf/assets/p3d/{name}.webm (1920x1080, 24 fps, red stage baked in) and a still {name}.jpg.

usage: python3 prep_3d.py /path/to/depth-anything-v2-small/model.onnx
"""
import os, sys, subprocess, tempfile
import cv2, numpy as np, onnxruntime as ort
from PIL import Image
from rembg import remove, new_session

MODEL = sys.argv[1]
FPS, SECS = 24, float(os.environ.get("SECS", 9.0))
W, H = 1920, 1080
PEOPLE = {  # crop (fractions of the photo), body centre x in the frame, light from the left (+1) or right (-1)
    "thiel": ((0.0, 0.0, 1.0, 0.62), 700, 1),
    "karp": ((0.0, 0.0, 1.0, 0.75), 700, -1),
}
TOP = 215
OUT = "hf/assets/p3d"
os.makedirs(OUT, exist_ok=True)
depth_sess = ort.InferenceSession(MODEL, providers=["CPUExecutionProvider"])
seg = new_session("u2net_human_seg")


def stage():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    t = np.sqrt(((x - 0.5 * W) / (0.8 * W)) ** 2 + ((y - 0.4 * H) / (0.75 * H)) ** 2)
    stops = [(0, (0xec, 0x0a, 0x2b)), (0.55, (0xdc, 0x00, 0x22)), (1.0, (0xb2, 0x00, 0x19))]
    out = np.zeros((H, W, 3), np.float32)
    for c in range(3):
        out[..., c] = np.interp(np.clip(t, 0, 1), [s[0] for s in stops], [s[1][c] for s in stops])
    return out


def depth_of(rgb):
    h, w = rgb.shape[:2]
    s = 518 / max(h, w)
    ih, iw = int(round(h * s / 14)) * 14, int(round(w * s / 14)) * 14
    x = cv2.resize(rgb, (iw, ih), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
    x = (x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
    d = depth_sess.run(None, {"pixel_values": x.transpose(2, 0, 1)[None].astype(np.float32)})[0][0]
    return cv2.resize(d, (w, h), interpolation=cv2.INTER_CUBIC)


BG = stage()
for name, ((x0, y0, x1, y1), CX, side) in PEOPLE.items():
    src = Image.open(f"assets/src/{name}.jpg").convert("RGB")
    sw, sh = src.size
    im = src.crop((int(x0 * sw), int(y0 * sh), int(x1 * sw), int(y1 * sh)))
    cut = np.array(remove(im, session=seg)).astype(np.float32)
    a = cut[..., 3] / 255
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > 0.15).astype(np.uint8))
    a *= cv2.dilate((lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8), np.ones((9, 9), np.uint8))
    a = cv2.erode(a, np.ones((5, 5), np.uint8))                 # no light fringe from the photo background
    a = cv2.GaussianBlur(a, (0, 0), 1.2)
    rgb = np.asarray(im)
    d = depth_of(rgb)
    m = a > 0.5
    d = (d - d[m].min()) / (d[m].max() - d[m].min() + 1e-6)
    d = np.where(a > 0.05, d, 0)
    # scale into the frame: head top at TOP, bottom of the crop at the frame bottom
    ys, xs = np.where(a > 0.15)
    yb0, xb0, xb1 = ys.min(), xs.min(), xs.max()
    s = (H - TOP) / (a.shape[0] - yb0)
    def fit(arr, interp=cv2.INTER_LINEAR):
        arr = arr[yb0:, xb0:xb1 + 1]
        return cv2.resize(arr, (max(1, round(arr.shape[1] * s)), H - TOP), interpolation=interp)
    A, D, RGB = fit(a), fit(d), fit(rgb.astype(np.float32), cv2.INTER_AREA)
    ph, pw = A.shape
    ox = CX - pw // 2
    canvas = lambda arr, fill=0: (lambda c: (c.__setitem__((slice(TOP, H), slice(max(0, ox), min(W, ox + pw))), arr[:, max(0, -ox):max(0, -ox) + min(W, ox + pw) - max(0, ox)]), c)[1])(np.full((H, W) + arr.shape[2:], fill, np.float32))
    A, D, RGB = canvas(A), canvas(D), canvas(RGB)
    lum = (0.299 * RGB[..., 0] + 0.587 * RGB[..., 1] + 0.114 * RGB[..., 2]) / 255
    # normals from the smoothed depth (depth: 1 = near)
    Ds = cv2.GaussianBlur(D, (0, 0), 6)
    gx = cv2.Sobel(Ds, cv2.CV_32F, 1, 0, ksize=5) / 32
    gy = cv2.Sobel(Ds, cv2.CV_32F, 0, 1, ksize=5) / 32
    k = 260.0
    nx, ny, nz = -gx * k, -gy * k, np.ones_like(D)
    nl = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
    nx, ny, nz = nx / nl, ny / nl, nz / nl
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    frames = tempfile.mkdtemp()
    N = int(SECS * FPS)
    for f in range(N):
        t = f / (N - 1)
        yaw = np.sin((t - 0.5) * np.pi) * 22 * side            # head turn by parallax, px at the nearest point
        lx = 0.82 * side + 0.12 * np.sin(t * np.pi)              # key light slowly swinging
        L = np.array([lx, -0.30, 0.22]); L /= np.linalg.norm(L)   # key from the side and a little behind
        mapx = (xx - (D - 0.45) * yaw).astype(np.float32)
        def warp(arr):
            return cv2.remap(arr, mapx, yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        a_, nx_, ny_, nz_, lum_ = warp(A), warp(nx), warp(ny), warp(nz), warp(lum)
        lam = np.clip(nx_ * L[0] + ny_ * L[1] + nz_ * L[2], 0, 1)
        rim = (1 - np.clip(nz_, 0, 1)) ** 2.5 * np.clip(nx_ * side, 0, 1)
        alb = 0.25 + 0.9 * lum_
        v = alb * (0.025 + 0.85 * lam ** 2.2) + 0.55 * rim
        v = np.clip(v, 0, 1.0)
        col = np.dstack([235 * v, 235 * v * 0.13, 235 * v * 0.18])
        out = BG * (1 - a_[..., None]) + col * a_[..., None]
        cv2.imwrite(f"{frames}/{f:04d}.png", cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
        if f == N // 2:
            Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(f"{OUT}/{name}.jpg", quality=90)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", f"{frames}/%04d.png",
                    "-c:v", "libvpx-vp9", "-crf", "24", "-b:v", "0", "-pix_fmt", "yuv420p", "-row-mt", "1",
                    f"{OUT}/{name}.webm"], check=True)
    print(name, "ok", N, "frames")

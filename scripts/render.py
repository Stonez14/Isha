"""Isha Patisserie – outdoor board loop renderer (Christmas 2026 look).

Usage (from the repo root):
  python3 scripts/render.py stills            # one preview still per scene -> build/still_N.jpg
  python3 scripts/render.py scene N [ALT]     # render scene N (0-4) -> build/vN.mp4 (ALT: tiramisu | sieve)
  bash scripts/build_loop.sh                  # render every scene and join them -> build/isha-winter-loop.mp4

Needs: python3, ffmpeg, pillow, numpy, scipy, opencv-python, and the fonts Crimson Text + Montserrat.
Scene text, timings and framing all live in SCENES / ALT below.
"""
import sys, os, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
PANEL = (122, 20, 52)
ACCENT = (240, 150, 175)
CREAM = (252, 244, 236)
FD = "/usr/share/fonts/truetype/google-fonts"
SERIF = f"{FD}/ofl/crimsontext/CrimsonText-SemiBold.ttf"
SERIF_I = f"{FD}/ofl/crimsontext/CrimsonText-Italic.ttf"
SANS = f"{FD}/ofl/montserrat/Montserrat[wght].ttf"
R = os.environ.get("ISHA_ROOT", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(R, "build")

SCENES = [
    dict(video="assets/video/source/latte-art-reel-2024-09-13.mp4", start=1.0, speed=1.0, dur=8.0, stab=True,
         kicker="PREMIUM BRAZILIAN BEANS", head=["Your Winter", "Coffee Fix"],
         sub="Smooth & nutty, with notes of chocolate"),
    dict(video="assets/video/source/macchiato-reel-2024-04-14.mp4", start=0.0, speed=0.66, dur=8.0,
         kicker="RICH & VELVETY", head=["Espresso,", "Perfected"], sub="Try our Italian-style macchiato"),
    dict(image="assets/photos/instagram/hot-chocolate-and-cupcake.jpg", obj=(613, 1000), scale=(0.95, 1.0), dur=7.0,
         kicker="WINTER WARMERS", head=["Handmade", "Hot Chocolate"], sub="The cosiest cup at Fosse Park"),
    dict(image="assets/photos/website/cake-counter.jpg", obj_pan=((850, 600), (1150, 600)), S=1.8, dur=8.0,
         kicker="HANDMADE DAILY", head=["Treat Yourself", "This Winter"], sub="Cakes & patisserie made fresh"),
    dict(image="assets/photos/website/interior-pillar-seating.jpg", pan=(600, 920), top_dark=0.28, zoom0=1.0, fy=0.5, dur=8.0,
         kicker="FOSSE PARK'S ONLY INDEPENDENT CAFÉ", head=["Come In", "& Warm Up"],
         sub="Plenty of seating, upstairs & down"),
]

ALT = dict(
    tiramisu=dict(video="assets/video/source/tiramisu-dusting-reel.mp4", start=3.0, speed=1.0, dur=8.0, obj=(305, 600), S=1.65, src_size=(720, 1280),
         kicker="HANDMADE IN-HOUSE", head=["Coffee, Cream", "& Cocoa"], sub="Our tiramisu, finished by hand"),
    sieve=dict(video="assets/video/prepared/tiramisu-closeup-11s-75fps.mp4", stab=True, stab_src="assets/video/prepared/tiramisu-closeup-11s-75fps.mp4", track="tracking/tiramisu-closeup-track.json",
               c0=(365.0, 650.0), S=2.1, target=(540.0, 880.0), resid_roi=(170, 360, 370, 560), dur=6.5,
               kicker="HANDMADE IN-HOUSE", head=["Coffee, Cream", "& Cocoa"], sub="Our tiramisu, finished by hand"),
)

def sans(size, weight="Medium"):
    f = ImageFont.truetype(SANS, size)
    try: f.set_variation_by_name(weight)
    except Exception: pass
    return f

def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3

def spaced(d, c, text, font, fill, sp):
    ws = [d.textlength(ch, font=font) for ch in text]
    x = c[0] - (sum(ws) + sp * (len(text) - 1)) / 2
    for ch, w in zip(text, ws):
        d.text((x, c[1]), ch, font=font, fill=fill, anchor="lm"); x += w + sp

def layer(fn):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fn(ImageDraw.Draw(im)); return im

def build_overlays(sc):
    # gradient overlay: dark top for logo, raspberry bottom for text
    ys = np.arange(H, dtype=np.float32)
    bot = np.clip((ys - 900) / 480, 0, 1) ** 1.1 * 0.95
    top = np.clip(1 - ys / 520, 0, 1) ** 1.6 * sc.get('top_dark', 0.55)
    a = np.maximum(bot, top)
    col = np.zeros((H, 3), np.float32)
    col[:] = PANEL
    col[ys < 600] = (40, 8, 20)
    grad = np.zeros((H, W, 4), np.uint8)
    grad[..., :3] = col[:, None, :]
    grad[..., 3] = (a * 255)[:, None]
    grad = Image.fromarray(grad, "RGBA")

    kf = sans(34 if len(sc["kicker"]) <= 22 else 28, "SemiBold")
    hf = ImageFont.truetype(SERIF, 138)
    sf = ImageFont.truetype(SERIF_I, 54 if len(sc["sub"]) <= 32 else 46)
    ky = 1275
    kicker = layer(lambda d: spaced(d, (W / 2, ky), sc["kicker"], kf, ACCENT, 7))
    def hd(d):
        for i, l in enumerate(sc["head"]):
            d.text((W / 2, ky + 115 + i * 140), l, font=hf, fill=CREAM, anchor="mm", features=["-liga"])
    head = layer(hd)
    def sd(d):
        y = ky + 115 + 2 * 140 + 10
        d.line([(W / 2 - 60, y - 15), (W / 2 + 60, y - 15)], fill=ACCENT, width=3)
        d.text((W / 2, y + 40), sc["sub"], font=sf, fill=CREAM, anchor="mm", features=["-liga"])
    sub = layer(sd)
    brand = layer(lambda d: spaced(d, (W / 2, H - 62), "FOSSE PARK  ·  LEICESTER", sans(26, "Medium"), (240, 200, 210), 6))
    logo = Image.open(f"{R}/assets/brand/isha-logo-white.png").convert("RGBA")
    lw = 810; logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    brand.alpha_composite(logo, ((W - lw) // 2, 50))
    return grad, kicker, head, sub, brand

def video_frames(sc):
    n = int(sc["dur"] * FPS)
    src_dur = sc["dur"] * sc["speed"]
    vf = (f"setpts=(PTS-STARTPTS)/{sc['speed']},fps={FPS},"
          f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}")
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", str(sc["start"]), "-t", f"{src_dur + 0.5:.2f}",
                          "-i", f"{R}/{sc['video']}", "-an", "-vf", vf, "-frames:v", str(n),
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    last = None
    for _ in range(n):
        b = p.stdout.read(W * H * 3)
        if len(b) == W * H * 3:
            last = Image.frombytes("RGB", (W, H), b)
        yield last
    p.wait()

def image_frames(sc):
    src = Image.open(f"{R}/{sc['image']}").convert("RGB")
    s0 = max(W / src.width, H / src.height)
    n = int(sc["dur"] * FPS)
    fx, fy = sc["focus"]
    for k in range(n):
        z = sc.get("zoom0", 1.0) + 0.08 * k / n
        cw, ch = W / s0 / z, H / s0 / z
        cx = min(max(fx * src.width, cw / 2), src.width - cw / 2)
        cy = min(max(fy * src.height, ch / 2), src.height - ch / 2)
        yield src.resize((W, H), Image.BICUBIC, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))

def flakes(seed=7, n=130):
    r = random.Random(seed)
    return [dict(x=r.uniform(0, W), y=r.uniform(0, H), s=r.uniform(2.5, 8), v=r.uniform(70, 160),
                 sw=r.uniform(10, 40), ph=r.uniform(0, 6.28), a=r.randint(130, 225)) for _ in range(n)]

def snow(img, fl, t):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for f in fl:
        y = (f["y"] + f["v"] * t * (f["s"] / 5)) % (H + 40) - 20
        x = f["x"] + math.sin(t * 0.9 + f["ph"]) * f["sw"]; s = f["s"]
        d.ellipse([x - s, y - s, x + s, y + s], fill=(255, 255, 255, f["a"]))
    img.alpha_composite(L.filter(ImageFilter.GaussianBlur(1.2)))

def compose(sc, ov, bg, t, gt, fl):
    grad, kicker, head, sub, brand = ov
    dur = sc["dur"]
    c = bg.convert("RGBA"); c.alpha_composite(grad)
    def put(Lr, st, dy=40, du=0.7):
        a = ease((t - st) / du)
        if a <= 0: return
        if a < 1:
            Lr = Lr.copy(); Lr.putalpha(Lr.getchannel("A").point(lambda v: int(v * a)))
        c.alpha_composite(Lr, (0, int(dy * (1 - a))))
    put(brand, 0.0, 0, 0.6); put(kicker, 0.35); put(head, 0.6, 60, 0.9); put(sub, 1.2)
    snow(c, fl, gt)
    f = min(ease(t / 0.45), ease((dur - t) / 0.45))
    if f < 1: c = Image.blend(Image.new("RGBA", (W, H), PANEL + (255,)), c, f)
    return c.convert("RGB")

def stab_frames(sc):
    import cv2, json
    from scipy.ndimage import gaussian_filter1d
    tr = json.load(open(f"{R}/{sc.get('track', 'tracking/latte-art-track.json')}"))
    Ms = np.array([np.array(x["M"]) for x in tr["track"]])          # frame0 -> frame k
    # decompose similarity: [[a,-b,tx],[b,a,ty]]
    a, b, tx, ty = Ms[:, 0, 0], Ms[:, 1, 0], Ms[:, 0, 2], Ms[:, 1, 2]
    a, b, tx, ty = [gaussian_filter1d(v, 1.5) for v in (a, b, tx, ty)]
    cap = cv2.VideoCapture(f"{R}/{sc.get('stab_src', 'assets/video/prepared/latte-art-1s-5s-60fps.mp4')}")
    src = []
    while True:
        ok, f = cap.read()
        if not ok: break
        src.append(f)
    S, c0, target = sc.get("S", 1.62), sc.get("c0", (335.0, 880.0)), sc.get("target", (540.0, 830.0))
    Out = np.array([[S, 0, target[0] - S * c0[0]], [0, S, target[1] - S * c0[1]], [0, 0, 1]])
    n = int(sc["dur"] * FPS)
    def warp(i, extra=(0.0, 0.0), size=(W, H), sc_=1.0):
        M = np.array([[a[i], -b[i], tx[i]], [b[i], a[i], ty[i]], [0, 0, 1]])
        A = (Out @ np.linalg.inv(M))
        A[0, 2] -= extra[0]; A[1, 2] -= extra[1]
        A = (np.diag([sc_, sc_, 1]) @ A)[:2].astype(np.float32)
        return cv2.warpAffine(src[i], A, size, flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT101)
    # pass 1: measure leftover drift of the cup body + rim in output space (half res)
    x0, y0, x1, y1 = sc.get("resid_roi", (75, 445, 465, 630))   # half-res region for leftover-drift check
    g = [cv2.cvtColor(warp(min(k, len(src) - 1), size=(W // 2, H // 2), sc_=0.5), cv2.COLOR_BGR2GRAY) for k in range(n)]
    ref = g[0][y0:y1, x0:x1]
    dx = np.zeros(n); dy = np.zeros(n); P = 40
    for k in range(n):
        r = cv2.matchTemplate(g[k][y0 - P:y1 + P, x0 - P:x1 + P], ref, cv2.TM_CCOEFF_NORMED)
        _, _, _, loc = cv2.minMaxLoc(r)
        dx[k], dy[k] = (loc[0] - P) * 2, (loc[1] - P) * 2
        ref = cv2.addWeighted(ref, 0.9, g[k][y0 + int(dy[k] / 2):y1 + int(dy[k] / 2), x0 + int(dx[k] / 2):x1 + int(dx[k] / 2)], 0.1, 0) if False else ref
    dx = gaussian_filter1d(dx, 2.0); dy = gaussian_filter1d(dy, 2.0)
    ones = [np.full(src[0].shape[:2], 255, np.uint8)]
    for k in range(n):
        i = min(k, len(src) - 1)
        out = warp(i, extra=(dx[k], dy[k]))
        M = np.array([[a[i], -b[i], tx[i]], [b[i], a[i], ty[i]], [0, 0, 1]])
        A = (Out @ np.linalg.inv(M)); A[0, 2] -= dx[k]; A[1, 2] -= dy[k]
        m = cv2.warpAffine(ones[0], A[:2].astype(np.float32), (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
        m = cv2.GaussianBlur(cv2.erode(m, np.ones((15, 15), np.uint8)), (0, 0), 25).astype(np.float32)[..., None] / 255
        blur = cv2.GaussianBlur(cv2.resize(out, (W // 8, H // 8)), (0, 0), 6)
        blur = cv2.resize(blur, (W, H))
        out = (out * m + blur * (1 - m)).astype(np.uint8)
        yield Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB))

TARGET = (540.0, 800.0)   # where the object of interest sits on screen (centre of picture area)

def place(img, obj, S):
    """Scale img by S and put source point obj at TARGET; fill any gap with a soft blur."""
    import cv2
    A = np.array([[S, 0, TARGET[0] - S * obj[0]], [0, S, TARGET[1] - S * obj[1]]], np.float32)
    out = cv2.warpAffine(img, A, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT101)
    m = cv2.warpAffine(np.full(img.shape[:2], 255, np.uint8), A, (W, H), borderValue=0)
    if m.min() < 255:
        m = cv2.GaussianBlur(cv2.erode(m, np.ones((15, 15), np.uint8)), (0, 0), 25).astype(np.float32)[..., None] / 255
        blur = cv2.resize(cv2.GaussianBlur(cv2.resize(out, (W // 8, H // 8)), (0, 0), 6), (W, H))
        out = (out * m + blur * (1 - m)).astype(np.uint8)
    return out

def panned_image(sc):
    src = np.array(Image.open(f"{R}/{sc['image']}").convert("RGB"))
    n = int(sc["dur"] * FPS); (ax, ay), (bx, by) = sc["obj_pan"]
    for k in range(n):
        p = k / (n - 1)
        yield Image.fromarray(place(src, (ax + (bx - ax) * p, ay + (by - ay) * p), sc["S"]))

def anchored_image(sc):
    src = np.array(Image.open(f"{R}/{sc['image']}").convert("RGB"))
    n = int(sc["dur"] * FPS); s0, s1 = sc["scale"]
    for k in range(n):
        yield Image.fromarray(place(src, sc["obj"], s0 + (s1 - s0) * k / (n - 1)))

def anchored_video(sc):
    import cv2
    w, h = sc["src_size"]; n = int(sc["dur"] * FPS)
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", str(sc["start"]), "-t", f"{sc['dur'] * sc['speed'] + 0.5:.2f}",
                          "-i", f"{R}/{sc['video']}", "-an", "-vf", f"setpts=(PTS-STARTPTS)/{sc['speed']},fps={FPS}",
                          "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    last = None
    for _ in range(n):
        b = p.stdout.read(w * h * 3)
        if len(b) == w * h * 3:
            last = Image.fromarray(place(np.frombuffer(b, np.uint8).reshape(h, w, 3), sc["obj"], sc["S"]))
        yield last
    p.wait()

def frames(sc):
    if "obj_pan" in sc: return panned_image(sc)
    if "obj" in sc: return anchored_video(sc) if "video" in sc else anchored_image(sc)
    if sc.get("stab"): return stab_frames(sc)
    if "pan" in sc: return pan_frames(sc)
    return video_frames(sc) if "video" in sc else image_frames(sc)

def pan_frames(sc):
    src = Image.open(f"{R}/{sc['image']}").convert("RGB")
    s0 = H / src.height * sc.get("zoom0", 1.0)
    cw, ch = W / s0, H / s0
    n = int(sc["dur"] * FPS); a, b = sc["pan"]
    cy = min(max(sc.get("fy", 0.5) * src.height, ch / 2), src.height - ch / 2)
    for k in range(n):
        p = k / (n - 1)                      # constant speed, no easing
        cx = a + (b - a) * p                 # pan given as source-pixel centres
        yield src.resize((W, H), Image.BICUBIC, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))

def render(i, alt=None):
    sc = ALT[alt] if alt else SCENES[i]; ov = build_overlays(sc); fl = flakes()
    off = sum(s["dur"] for s in SCENES[:i])
    name = f"v{i}_{alt}" if alt else f"v{i}"
    tmp, out = f"{OUT}/{name}.tmp.mp4", f"{OUT}/{name}.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                          "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for k, bg in enumerate(frames(sc)):
        t = k / FPS
        p.stdin.write(compose(sc, ov, bg, t, off + t, fl).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[1] == "stills":
        for i, sc in enumerate(SCENES):
            ov = build_overlays(sc)
            for k, bg in enumerate(frames(sc)):
                if k == 90:
                    compose(sc, ov, bg, 3.0, 3.0, flakes()).save(f"{OUT}/still_{i}.jpg", quality=90); break
    else:
        render(int(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else None)

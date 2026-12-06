import cv2, numpy as np, json, sys
cap = cv2.VideoCapture(sys.argv[1])
fps = cap.get(cv2.CAP_PROP_FPS)
t0 = 0.0
cap.set(cv2.CAP_PROP_POS_MSEC, t0 * 1000)
ok, prev = cap.read()
pg = cv2.cvtColor(prev, cv2.COLOR_BGR2GRAY)
# cup body + rim ROI (excluding handle) in source px at t0
x0,y0,x1,y1 = map(int, sys.argv[3].split(","))
roi = np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]], np.float32)
M_acc = np.eye(3)  # maps frame0 coords -> current frame coords
track = [dict(t=t0, M=M_acc[:2].tolist())]
while True:
    ok, fr = cap.read()
    if not ok: break
    g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
    cur_roi = cv2.perspectiveTransform(roi[None], M_acc)[0]
    mask = np.zeros_like(pg); cv2.fillConvexPoly(mask, cur_roi.astype(np.int32), 255)
    p0 = cv2.goodFeaturesToTrack(pg, 400, 0.01, 7, mask=mask)
    if p0 is None or len(p0) < 8:
        track.append(dict(t=track[-1]["t"] + 1 / fps, M=M_acc[:2].tolist())); pg = g; continue
    p1, st, _ = cv2.calcOpticalFlowPyrLK(pg, g, p0, None, winSize=(31, 31), maxLevel=4)
    good0, good1 = p0[st == 1], p1[st == 1]
    A, inl = cv2.estimateAffinePartial2D(good0, good1, method=cv2.RANSAC, ransacReprojThreshold=2.0)
    if A is not None:
        M_acc = np.vstack([A, [0, 0, 1]]) @ M_acc
    track.append(dict(t=track[-1]["t"] + 1 / fps, M=M_acc[:2].tolist()))
    pg = g
json.dump(dict(fps=fps, t0=t0, track=track), open(sys.argv[2], "w"))
for k in range(0, len(track), int(fps)):
    M = np.array(track[k]["M"]); c = M @ np.array([365, 650, 1]); s = np.sqrt(abs(np.linalg.det(M[:, :2])))
    print(f"t={track[k]['t']:.1f} center=({c[0]:.0f},{c[1]:.0f}) scale={s:.2f}")

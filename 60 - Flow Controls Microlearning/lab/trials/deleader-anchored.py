import cv2, numpy as np

def callout_anchors(ink):
    """Callout bubbles: small closed rings. Find them as holes in the ink
    whose bounding box is near-square and whose fill ratio is circle-like."""
    h, w = ink.shape
    bg = (1 - ink).astype(np.uint8)
    n, lab, stats, cent = cv2.connectedComponentsWithStats(bg, 8)
    out = []
    for i in range(1, n):
        x, y, bw, bh, area = stats[i]
        if x == 0 or y == 0 or x+bw >= w or y+bh >= h:   # not enclosed
            continue
        if bw < 0.008*w or bw > 0.05*w:                   # bubble-sized
            continue
        ar = bw/float(bh)
        if not (0.6 < ar < 1.7):                          # roundish
            continue
        if area < 0.45*bw*bh:                             # filled like a disc
            continue
        out.append((cent[i][0], cent[i][1], max(bw, bh)*0.5))
    return out

def deleader_anchored(ink, min_len_frac=0.06):
    h, w = ink.shape
    dist = cv2.distanceTransform(ink, cv2.DIST_L2, 5)*2
    v = dist[ink > 0]
    p50, p75 = np.percentile(v, 50), np.percentile(v, 75)
    thin_max = 0.5*(p50+p75)
    cw = max(3, int(round(thin_max*1.6)));  heal = int(round(thin_max)) | 1
    anchors = callout_anchors(ink)
    lines = cv2.HoughLinesP(ink*255, 1, np.pi/720, threshold=100,
                            minLineLength=int(min_len_frac*max(h, w)), maxLineGap=8)
    arr = np.asarray(lines).reshape(-1, 4) if lines is not None else np.zeros((0,4),int)
    corridor = np.zeros_like(ink); kept = 0
    for x1,y1,x2,y2 in arr:
        near = False
        for (cx,cy,r) in anchors:
            rr = (r*2.2)**2
            if (x1-cx)**2+(y1-cy)**2 < rr or (x2-cx)**2+(y2-cy)**2 < rr:
                near = True; break
        if not near: continue
        kept += 1
        cv2.line(corridor,(int(x1),int(y1)),(int(x2),int(y2)),1,cw)
    thin = (dist <= thin_max).astype(np.uint8)
    remove = corridor & ink & thin
    out = ink.copy(); out[remove>0] = 0
    out = cv2.morphologyEx(out, cv2.MORPH_CLOSE,
          cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(heal,heal)))
    return out, dict(anchors=len(anchors), segs=len(arr), anchored=kept,
                     removedFrac=round(float(remove.sum())/max(int(ink.sum()),1),4))

def sbs(src, tag, mlf=0.06):
    g = cv2.imread(src, cv2.IMREAD_GRAYSCALE); ink=(g<128).astype(np.uint8)
    out, rep = deleader_anchored(ink, mlf)
    print('%-8s %s' % (tag, rep))
    b = ((1-out)*255).astype(np.uint8)
    d = np.argwhere(g<128); y0,x0=d.min(0); y1,x1=d.max(0)
    pa,pb = g[y0:y1,x0:x1], b[y0:y1,x0:x1]
    sc = 1150.0/max(pa.shape)
    r = lambda p: cv2.resize(p,(int(p.shape[1]*sc),int(p.shape[0]*sc)),interpolation=cv2.INTER_AREA)
    pa,pb=r(pa),r(pb)
    cv2.imwrite(tag+'-anch.png', np.hstack([pa,np.full((pa.shape[0],18),255,np.uint8),pb]))

sbs('C:/Users/E1552882/Documents-Local/Projects/EmersonWorkbench/55 - Interactive Models/Fisher 657 Working Model/ground-truth/p24-24.png','p24')
sbs('C:/Users/E1552882/Documents-Local/Projects/EmersonWorkbench/60 - Flow Controls Microlearning/lab/trials/out/mono-900.png','f667')

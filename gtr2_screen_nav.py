#!/usr/bin/env python3
"""Screenshot-based button/popup detection for GTR2 on X11.

Finds buttons by template matching (NCC) in a captured frame, then clicks via XTest.
Falls back to geometry-scaled canvas coords when no template is provided.
"""
import argparse, ctypes, ctypes.util, os, subprocess, sys, time
import numpy as np
from PIL import Image
import tmp_paths

# X11/XTest (same as gtr2_x11_nav.py)
X11 = ctypes.cdll.LoadLibrary(ctypes.util.find_library('X11'))
Xtst = ctypes.cdll.LoadLibrary(ctypes.util.find_library('Xtst'))
for n,a,r in [
    ('XOpenDisplay',[ctypes.c_char_p],ctypes.c_void_p),
    ('XCloseDisplay',[ctypes.c_void_p],ctypes.c_int),
    ('XFlush',[ctypes.c_void_p],ctypes.c_int),
    ('XDefaultRootWindow',[ctypes.c_void_p],ctypes.c_ulong),
    ('XRaiseWindow',[ctypes.c_void_p,ctypes.c_ulong],ctypes.c_int),
    ('XSetInputFocus',[ctypes.c_void_p,ctypes.c_ulong,ctypes.c_int,ctypes.c_ulong],ctypes.c_int),
    ('XQueryTree',[ctypes.c_void_p,ctypes.c_ulong,ctypes.POINTER(ctypes.c_ulong),ctypes.POINTER(ctypes.c_ulong),ctypes.POINTER(ctypes.POINTER(ctypes.c_ulong)),ctypes.POINTER(ctypes.c_uint)],ctypes.c_int),
    ('XFetchName',[ctypes.c_void_p,ctypes.c_ulong,ctypes.POINTER(ctypes.c_char_p)],ctypes.c_int),
    ('XFree',[ctypes.c_void_p],ctypes.c_int),
    ('XGetGeometry',[ctypes.c_void_p,ctypes.c_ulong,ctypes.POINTER(ctypes.c_ulong),ctypes.POINTER(ctypes.c_int),ctypes.POINTER(ctypes.c_int),ctypes.POINTER(ctypes.c_uint),ctypes.POINTER(ctypes.c_uint),ctypes.POINTER(ctypes.c_uint),ctypes.POINTER(ctypes.c_uint)],ctypes.c_int),
    ('XTranslateCoordinates',[ctypes.c_void_p,ctypes.c_ulong,ctypes.c_ulong,ctypes.c_int,ctypes.c_int,ctypes.POINTER(ctypes.c_int),ctypes.POINTER(ctypes.c_int),ctypes.POINTER(ctypes.c_ulong)],ctypes.c_int),
]:
    f=getattr(X11,n); f.argtypes=a; f.restype=r
Xtst.XTestFakeMotionEvent.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_ulong]
Xtst.XTestFakeButtonEvent.argtypes=[ctypes.c_void_p,ctypes.c_uint,ctypes.c_int,ctypes.c_ulong]


def od(display):
    d=X11.XOpenDisplay(display.encode())
    if not d: raise SystemExit(f'cannot open display {display}')
    return d

def walk_find(d, win, name_upper):
    rr=ctypes.c_ulong(); pr=ctypes.c_ulong(); ch=ctypes.POINTER(ctypes.c_ulong)(); n=ctypes.c_uint()
    if not X11.XQueryTree(d,win,ctypes.byref(rr),ctypes.byref(pr),ctypes.byref(ch),ctypes.byref(n)):
        return None
    res=None
    for i in range(n.value):
        w=ch[i]; np=ctypes.c_char_p(); name=None
        if X11.XFetchName(d,w,ctypes.byref(np)) and np.value:
            name=np.value.decode(errors='ignore'); X11.XFree(np)
        if name and name.strip().upper()==name_upper:
            res=w; break
        r=walk_find(d,w,name_upper)
        if r: res=r; break
    if n.value: X11.XFree(ch)
    return res

def geom(d, win):
    rr=ctypes.c_ulong(); x=ctypes.c_int(); y=ctypes.c_int(); w=ctypes.c_uint(); h=ctypes.c_uint(); bw=ctypes.c_uint(); depth=ctypes.c_uint()
    if not X11.XGetGeometry(d,win,ctypes.byref(rr),ctypes.byref(x),ctypes.byref(y),ctypes.byref(w),ctypes.byref(h),ctypes.byref(bw),ctypes.byref(depth)):
        return None
    return x.value,y.value,w.value,h.value

def find_game_window(d, name='GTR2'):
    root=X11.XDefaultRootWindow(d)
    top=walk_find(d, root, name.upper())
    if not top: return None, None, root
    rr=ctypes.c_ulong(); pr=ctypes.c_ulong(); ch=ctypes.POINTER(ctypes.c_ulong)(); n=ctypes.c_uint()
    client=top
    if X11.XQueryTree(d,top,ctypes.byref(rr),ctypes.byref(pr),ctypes.byref(ch),ctypes.byref(n)):
        best=(0,0)
        for i in range(n.value):
            w=ch[i]; g=geom(d,w)
            if g:
                _,_,gw,gh=g
                if gw*gh > best[0]*best[1]: best=(gw,gh); client=w
        if n.value: X11.XFree(ch)
    return top, client, root

def to_root(d, win, x, y):
    root=X11.XDefaultRootWindow(d)
    rx=ctypes.c_int(); ry=ctypes.c_int(); child=ctypes.c_ulong()
    X11.XTranslateCoordinates(d,win,root,int(x),int(y),ctypes.byref(rx),ctypes.byref(ry),ctypes.byref(child))
    return rx.value, ry.value

def focus(d, top, client):
    X11.XRaiseWindow(d,top); X11.XSetInputFocus(d,client,1,0); X11.XFlush(d); time.sleep(0.2)

def move(d, rx, ry):
    Xtst.XTestFakeMotionEvent(d,-1,int(rx),int(ry),0); X11.XFlush(d)

def click_root(d, top, client, rx, ry, hover=0.4, hold=0.08, release=0.05):
    focus(d, top, client)
    # park then move
    prx,pry = to_root(d, client, 5,5)
    move(d, prx, pry); time.sleep(0.1)
    move(d, rx, ry); time.sleep(hover)
    Xtst.XTestFakeButtonEvent(d,1,1,0); X11.XFlush(d); time.sleep(hold)
    Xtst.XTestFakeButtonEvent(d,1,0,0); X11.XFlush(d); time.sleep(release)
    return rx, ry

def capture(display, out):
    subprocess.run(['import','-display',display,'-window','root',out], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return Image.open(out).convert('RGB')

def ncc_find(haystack_rgb, needle_rgb, search_box=None):
    """Return (cx,cy,score) best match center in haystack coords."""
    H = np.asarray(haystack_rgb, dtype=np.float32)
    N = np.asarray(needle_rgb, dtype=np.float32)
    if search_box:
        x0,y0,x1,y1 = search_box
        Hs = H[y0:y1, x0:x1]
        ox,oy = x0,y0
    else:
        Hs = H; ox,oy = 0,0
    nh,nw = N.shape[:2]
    hh,hw = Hs.shape[:2]
    if hh < nh or hw < nw:
        return None
    # normalize needle
    n = N - N.mean()
    n_norm = np.sqrt((n*n).sum())
    if n_norm == 0: return None
    best = (-1, 0, 0)
    # stride for speed
    step = 1
    for y in range(0, hh-nh+1, step):
        for x in range(0, hw-nw+1, step):
            patch = Hs[y:y+nh, x:x+nw]
            p = patch - patch.mean()
            p_norm = np.sqrt((p*p).sum())
            if p_norm == 0: continue
            score = float((p*n).sum() / (p_norm*n_norm))
            if score > best[0]:
                best = (score, ox+x+nw//2, oy+y+nh//2)
    # refine around best
    bs,bx,by = best
    for y in range(max(0,by-oy-nh//2-step), min(hh-nh+1, by-oy-nh//2+step+1)):
        for x in range(max(0,bx-ox-nw//2-step), min(hw-nw+1, bx-ox-nw//2+step+1)):
            patch = Hs[y:y+nh, x:x+nw]
            p = patch - patch.mean()
            p_norm = np.sqrt((p*p).sum())
            if p_norm == 0: continue
            score = float((p*n).sum() / (p_norm*n_norm))
            if score > bs:
                bs,bx,by = score, ox+x+nw//2, oy+y+nh//2
    return (bx,by,bs)

# Known canvas (800x600) positions from gtr2ui.mnu / agentshare coords.
CANVAS = {
    'CONTINUE': (734, 515.5),
    'CONFIRM_POPUP': (660, 300),
    'CANCEL_POPUP': (137, 300),
    'RACE_WEEKEND': (220, 390),
    'OPEN_PRACTICE': (220, 320),
    'BACK': (100, 545),
    'DRIVE': (760, 550),
}

def canvas_to_root(d, client, cx, cy):
    g=geom(d,client)
    _,_,cw,ch=g
    x = cx * cw / 800.0
    y = cy * ch / 600.0
    return to_root(d, client, x, y)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--display', default=os.environ.get('DISPLAY',':79'))
    ap.add_argument('cmd', choices=['find-click','click','shot','detect'])
    ap.add_argument('name', nargs='?', default='CONTINUE')
    ap.add_argument('--template', help='template image path for screenshot detection')
    ap.add_argument('--search', help='search region x0,y0,x1,y1 in root coords')
    ap.add_argument('--hover', type=float, default=0.4)
    ap.add_argument('--hold', type=float, default=0.1)
    ap.add_argument('--after', type=float, default=2.0)
    ap.add_argument('--out', default=None, help='screenshot path (default: random 0600 file under ${TMPDIR:-/tmp}/opencode)')
    ap.add_argument('--min-score', type=float, default=0.55)
    args=ap.parse_args()
    if not args.out and args.cmd in ('shot', 'find-click', 'detect'):
        args.out = str(tmp_paths.unique_output_path('gtr2_screen_', '.png'))

    d=od(args.display)
    try:
        top,client,root=find_game_window(d)
        if not top: raise SystemExit('GTR2 window not found')
        if args.cmd=='shot':
            capture(args.display,args.out); print(args.out); return
        if args.cmd in ('find-click','detect'):
            img=capture(args.display,args.out)
            if args.template and os.path.exists(args.template):
                tpl=Image.open(args.template).convert('RGB')
                box=None
                if args.search:
                    box=tuple(int(v) for v in args.search.split(','))
                res=ncc_find(img,tpl,search_box=box)
                if not res: raise SystemExit('template not found')
                bx,by,score=res
                print(f'detected {args.name} at root ({bx},{by}) score={score:.3f}')
                if score < args.min_score:
                    raise SystemExit(f'low score {score:.3f} < {args.min_score}')
                if args.cmd=='find-click':
                    click_root(d,top,client,bx,by,hover=args.hover,hold=args.hold)
                    print(f'clicked {args.name}')
                    time.sleep(args.after)
                return
            # fallback: canvas coords
            if args.name.upper() not in CANVAS:
                raise SystemExit('no template and unknown name')
            cx,cy=CANVAS[args.name.upper()]
            rx,ry=canvas_to_root(d,client,cx,cy)
            print(f'canvas-fallback {args.name} canvas=({cx},{cy}) root=({rx},{ry})')
            if args.cmd=='find-click':
                click_root(d,top,client,rx,ry,hover=args.hover,hold=args.hold)
                print(f'clicked {args.name}')
                time.sleep(args.after)
            return
        # click by name
        if args.name.upper() not in CANVAS:
            # try as coords
            cx,cy = [float(v) for v in args.name.split(',')]
        else:
            cx,cy=CANVAS[args.name.upper()]
        rx,ry=canvas_to_root(d,client,cx,cy)
        click_root(d,top,client,rx,ry,hover=args.hover,hold=args.hold)
        print(f'clicked {args.name} root=({rx},{ry})')
        time.sleep(args.after)
    finally:
        X11.XCloseDisplay(d)

if __name__=='__main__':
    main()

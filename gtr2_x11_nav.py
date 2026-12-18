#!/usr/bin/env python3
"""Linux/X11 port of the agentshare gtr2-nav click pattern.

Uses XTest (Xtst) to click GTR2 menus on an Xvfb/X11 display. Mapping follows
agentshare gtr2-nav.py: 800x600 UI canvas stretched over the game client area.
For the Wine/Xvfb setup observed here the client is 1280x960 at offset (0,32)
inside a 1280x1024 window => scale 1.6, y offset 32 (child) or 0 in child coords.

This is for the isolated scratch sandbox only.
"""
import argparse, ctypes, ctypes.util, os, subprocess, sys, time
import tmp_paths

HOVER = 0.05
HOLD = 0.05
RELEASE = 0.05
# Documented >=0.3-0.4 s hold for keyboard toggles (GTR2 DirectInput toggles
# miss very short taps); used by send_key default and CLI key command.
KEY_HOLD = 0.35
KEY_RELEASE = 0.05
PARK = (5, 5)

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
    ('XStringToKeysym',[ctypes.c_char_p],ctypes.c_ulong),
    ('XKeysymToKeycode',[ctypes.c_void_p,ctypes.c_ulong],ctypes.c_uint),
]:
    f=getattr(X11,n); f.argtypes=a; f.restype=r
Xtst.XTestFakeMotionEvent.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_ulong]
Xtst.XTestFakeMotionEvent.restype=ctypes.c_int
Xtst.XTestFakeButtonEvent.argtypes=[ctypes.c_void_p,ctypes.c_uint,ctypes.c_int,ctypes.c_ulong]
Xtst.XTestFakeButtonEvent.restype=ctypes.c_int
Xtst.XTestFakeKeyEvent.argtypes=[ctypes.c_void_p,ctypes.c_uint,ctypes.c_int,ctypes.c_ulong]
Xtst.XTestFakeKeyEvent.restype=ctypes.c_int


def od(display):
    d=X11.XOpenDisplay(display.encode())
    if not d:
        raise SystemExit(f'cannot open display {display}')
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
    if not top:
        return None, None, root
    # find largest child (game client)
    rr=ctypes.c_ulong(); pr=ctypes.c_ulong(); ch=ctypes.POINTER(ctypes.c_ulong)(); n=ctypes.c_uint()
    client=top
    if X11.XQueryTree(d,top,ctypes.byref(rr),ctypes.byref(pr),ctypes.byref(ch),ctypes.byref(n)):
        best=(0,0)
        for i in range(n.value):
            w=ch[i]; g=geom(d,w)
            if g:
                _,_,gw,gh=g
                if gw*gh > best[0]*best[1]:
                    best=(gw,gh); client=w
        if n.value: X11.XFree(ch)
    return top, client, root

def to_root(d, win, x, y):
    root=X11.XDefaultRootWindow(d)
    rx=ctypes.c_int(); ry=ctypes.c_int(); child=ctypes.c_ulong()
    X11.XTranslateCoordinates(d,win,root,int(x),int(y),ctypes.byref(rx),ctypes.byref(ry),ctypes.byref(child))
    return rx.value, ry.value

def focus(d, top, client):
    X11.XRaiseWindow(d,top)
    X11.XSetInputFocus(d,client,1,0)
    X11.XFlush(d)
    time.sleep(0.2)

def move(d, rx, ry):
    Xtst.XTestFakeMotionEvent(d,-1,int(rx),int(ry),0)
    X11.XFlush(d)

def click(d, top, client, canvas_x, canvas_y, hover=HOVER, hold=HOLD, release=RELEASE, park_after=False):
    g=geom(d,client)
    if not g:
        raise SystemExit('no client geometry')
    _,_,cw,ch=g
    # map 800x600 canvas to client
    cx = canvas_x * cw / 800.0
    cy = canvas_y * ch / 600.0
    rx,ry = to_root(d, client, cx, cy)
    focus(d, top, client)
    # park away first (matches agentshare gtr2-nav.py)
    prx,pry = to_root(d, client, PARK[0], PARK[1])
    move(d, prx, pry); time.sleep(0.1)
    move(d, rx, ry); time.sleep(hover)
    Xtst.XTestFakeButtonEvent(d,1,1,0); X11.XFlush(d); time.sleep(hold)
    Xtst.XTestFakeButtonEvent(d,1,0,0); X11.XFlush(d); time.sleep(release)
    if park_after:
        move(d, prx, pry); X11.XFlush(d)
    return rx,ry,cw,ch

def shot(display, out):
    subprocess.run(['import','-display',display,'-window','root',out], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def ocr(path):
    r=subprocess.run(['tesseract',path,'stdout'], capture_output=True,text=True)
    return [l.strip() for l in r.stdout.splitlines() if l.strip()]

def send_key(d, top, client, name, hold=KEY_HOLD, release=KEY_RELEASE):
    # Keyboard/DirectInput requires the top-level GTR2 window focused;
    # focusing only the render child leaves keyboard input inert.
    X11.XRaiseWindow(d,top)
    X11.XSetInputFocus(d,top,1,0)
    X11.XFlush(d)
    time.sleep(0.2)
    ks=X11.XStringToKeysym(name.encode())
    kc=X11.XKeysymToKeycode(d, ks)
    if not kc:
        print('no keycode for', name); return False
    print(f'send_key name={name!r} keycode={kc} hold={hold:.2f}s release={release:.2f}s '
          f'focus=top:{hex(top)}', flush=True)
    Xtst.XTestFakeKeyEvent(d,kc,1,0); X11.XFlush(d); time.sleep(hold)
    Xtst.XTestFakeKeyEvent(d,kc,0,0); X11.XFlush(d); time.sleep(release)
    return True

# Known SUMMARY button positions (canvas 800x600) from gtr2ui.mnu
BUTTONS = {
    'RACE_WEEKEND': (220, 390),
    'OPEN_PRACTICE': (220, 320),
    'CONTINUE': (734, 515.5),  # APP_BUTTON_CIRCUITSELECT center
    'BACK': (100, 545),
    'CAR_TAB': (336, 66),
    'CIRCUIT_TAB': (432, 66),
}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--display', default=os.environ.get('DISPLAY',':79'))
    ap.add_argument('cmd', choices=['click','key','shot','info'])
    ap.add_argument('args', nargs='*')
    ap.add_argument('--hover', type=float, default=HOVER)
    ap.add_argument('--hold', type=float, default=HOLD)
    ap.add_argument('--key-hold', type=float, default=KEY_HOLD,
                    help='key hold duration in seconds (default >=0.3 for toggles)')
    ap.add_argument('--after', type=float, default=3.0)
    ap.add_argument('--repeat', type=int, default=1)
    ap.add_argument('--repeat-delay', type=float, default=3.0)
    args=ap.parse_args()

    d=od(args.display)
    try:
        top,client,root=find_game_window(d)
        if not top:
            raise SystemExit('GTR2 window not found')
        g=geom(d,client)
        if args.cmd=='info':
            print('top',hex(top),'client',hex(client),'geom',g)
            return
        if args.cmd=='shot':
            out=args.args[0] if args.args else str(tmp_paths.unique_output_path('gtr2_', '.png'))
            shot(args.display,out)
            print(out)
            for l in ocr(out)[:10]: print(l)
            return
        if args.cmd=='key':
            for k in args.args:
                send_key(d,top,client,k,hold=args.key_hold)
                time.sleep(0.1)
            print('sent', args.args)
            return
        # click
        name=args.args[0] if args.args else 'CONTINUE'
        if ',' in name:
            cx,cy = [float(v) for v in name.split(',')]
        elif name.upper() in BUTTONS:
            cx,cy = BUTTONS[name.upper()]
        else:
            raise SystemExit('unknown button '+name)
        for i in range(args.repeat):
            rx,ry,cw,ch = click(d,top,client,cx,cy,hover=args.hover,hold=args.hold)
            print(f'click {i+1}/{args.repeat} canvas=({cx},{cy}) root=({rx},{ry}) client={cw}x{ch}')
            if i+1 < args.repeat:
                time.sleep(args.repeat_delay)
        time.sleep(args.after)
    finally:
        X11.XCloseDisplay(d)

if __name__=='__main__':
    main()

#!/usr/bin/env python3
"""Linux/Wine GTR2 driver v2: telemetry via $rFactorShared$ (/proc mem), input via XTest.
Input scheduling (measured): steering = steady holds (autorepeat ram_ps; clean air needed),
pedals/clutch = 20 Hz pulses ONLY when duty>0 (pulse traffic kills steering autorepeat),
shifts = single 150 ms presses with pulsed clutch. Phases: gear1 -> preload steer -> box -> merge -> pit -> main lap.
"""
import ctypes, ctypes.util, math, os, re, struct, sys, time
from pathlib import Path
import tmp_paths

class Telem:
    def __init__(self):
        self.pid=int(os.popen('pgrep -x GTR2.exe | head -1').read().strip())
        self.fd=os.open(f'/proc/{self.pid}/mem', os.O_RDONLY)
        self.base=None
        candidates=[]
        for line in open(f'/proc/{self.pid}/maps'):
            p=line.split(); a,b=p[0].split('-'); s=int(a,16)
            if int(b,16)-s==40960 and 'w' in p[1]:
                d=os.pread(self.fd,40960,s)
                name=d[12:76].split(b'\x00',1)[0]
                candidates.append((s,name,d))
        # prefer named match
        for s,name,d in candidates:
            if name and any(k in name for k in (b'Ferrari',b'Modena',b'BMW',b'320',b'GTR')):
                self.base=s; break
        # fallback: first 40960 rw map with any nonzero content
        if self.base is None:
            for s,name,d in candidates:
                if any(b!=0 for b in d[:512]):
                    self.base=s; break
        # last resort: first 40960 rw map
        if self.base is None and candidates:
            self.base=candidates[0][0]
        if self.base is None: raise RuntimeError('telemetry mapping not found')
    def read(self):
        d=os.pread(self.fd,40960,self.base)
        lap,=struct.unpack_from('<i',d,4)
        pos=struct.unpack_from('<3f',d,140); vel=struct.unpack_from('<3f',d,152)
        o=struct.unpack_from('<9f',d,176)
        gear,=struct.unpack_from('<i',d,240); rpm,=struct.unpack_from('<f',d,244)
        thr,brk,steer,clutch=struct.unpack_from('<4f',d,260)
        speed=math.sqrt(sum(v*v for v in vel))
        yaw=math.degrees(math.atan2(o[2],o[0]))
        return dict(lap=lap,pos=pos,speed=speed,yaw=yaw,gear=gear,rpm=rpm,thr=thr,brk=brk,steer=steer,clutch=clutch)

NUM=r"[-+0-9.eE]+"
class Wp:
    __slots__=("i","x","y","z","px","pz","left","right","dist","branch","ptrs","hx","hz")
def parse_aiw(path):
    text=Path(path).read_bytes().decode('latin1')
    head=text.split('[Waypoint]',1)
    lap=float(re.search(r'lap_length=('+NUM+')',head[1]).group(1))
    wps=[]; cur=None
    for line in head[1].splitlines():
        line=line.split('//')[0].strip()
        if line.startswith('wp_pos='):
            cur=Wp(); cur.i=len(wps); cur.x,cur.y,cur.z=map(float,re.findall(NUM,line.split('=',1)[1])[:3])
            cur.branch=0; cur.dist=0.0; cur.ptrs=(0,0); cur.left=cur.right=0.0; cur.px=cur.pz=0.0
            wps.append(cur)
        elif cur is None: continue
        elif line.startswith('wp_perp='):
            v=list(map(float,re.findall(NUM,line.split('=',1)[1]))); cur.px,cur.pz=v[0],v[2]
        elif line.startswith('wp_width='):
            v=list(map(float,re.findall(NUM,line.split('=',1)[1]))); cur.left,cur.right=v[0],v[1]
        elif line.startswith('wp_score='):
            cur.dist=float(re.findall(NUM,line.split('=',1)[1])[1])
        elif line.startswith('wp_branchID='):
            cur.branch=int(float(re.findall(NUM,line.split('=',1)[1])[0]))
        elif line.startswith('WP_PTRS='):
            cur.ptrs=tuple(int(float(v)) for v in re.findall(NUM,line.split('=',1)[1]))
    return wps,lap
def follow(wps,start,branch):
    out=[];seen=set();i=start.i if start else -1
    while 0<=i<len(wps) and i not in seen and wps[i].branch==branch:
        seen.add(i); out.append(wps[i]); i=wps[i].ptrs[1] if len(wps[i].ptrs)>1 else -1
    return out
class Track:
    def __init__(self,path):
        self.wps,self.lap=parse_aiw(path)
        mf=[w for w in self.wps if w.branch==0]
        self.main=follow(self.wps,mf[0],0) or mf
        pf=[w for w in self.wps if w.branch==1]
        ent=[w for w in pf if not (len(w.ptrs)>0 and 0<=w.ptrs[0]<len(self.wps) and self.wps[w.ptrs[0]].branch==1)]
        pit=max((follow(self.wps,w,1) for w in ent),key=len,default=[])
        self.pit=pit if len(pit)>=0.5*len(pf) else pf
        for chain in (self.main,self.pit):
            for k,w in enumerate(chain):
                n=chain[(k+1)%len(chain)] if chain is self.main else chain[min(k+1,len(chain)-1)]
                dx,dz=n.x-w.x,n.z-w.z; dd=math.hypot(dx,dz) or 1.0
                w.hx,w.hz=dx/dd,dz/dd
        self.arc={}
        for name,chain in (('main',self.main),('pit',self.pit)):
            a=[0.0]
            for x,y in zip(chain,chain[1:]): a.append(a[-1]+math.hypot(y.x-x.x,y.z-x.z))
            self.arc[name]=a
    @staticmethod
    def yaw_of(dx,dz): return math.degrees(math.atan2(-dx,-dz))
    @staticmethod
    def wrap(a): return (a+180.0)%360.0-180.0
    def nearest(self,chain,x,z,near=None,window=80):
        n=len(chain)
        idx=range(n) if near is None else [(near+k)%n for k in range(-8,window)]
        return min(idx,key=lambda k:(chain[k].x-x)**2+(chain[k].z-z)**2)
    def lateral(self,w,x,z):
        return (x-w.x)*(-w.hz)+(z-w.z)*w.hx
    def ahead_point(self,chain_name,k,metres,x,z):
        chain=self.main if chain_name=='main' else self.pit
        arc=self.arc[chain_name]; n=len(chain)
        a=chain[k]
        s0=(x-a.x)*a.hx+(z-a.z)*a.hz
        target=arc[k]+s0+metres
        j=k; cur=arc[k]
        for _ in range(n+5):
            nj=(j+1)%n if chain_name=='main' else min(j+1,n-1)
            if nj==j: break
            seglen=math.hypot(chain[nj].x-chain[j].x,chain[nj].z-chain[j].z) or 1.0
            nxt=cur+seglen
            if nxt>=target:
                frac=max(0.0,min(1.0,(target-cur)/seglen))
                px=chain[j].x+(chain[nj].x-chain[j].x)*frac; pz=chain[j].z+(chain[nj].z-chain[j].z)*frac
                return px,pz,chain[nj]
            cur=nxt; j=nj
            if chain_name=='pit' and j>=n-1: break
        return chain[-1].x,chain[-1].z,chain[-1]
    def speed_profile(self,lat_acc=6.0,top=32.0):
        # per-wp target speed on main by curvature over +-30m window
        n=len(self.main); prof=[]
        for k in range(n):
            i0=self.main[(k-6)%n]; i1=self.main[(k+6)%n]
            a1=Track.yaw_of(i0.hx,i0.hz); a2=Track.yaw_of(i1.hx,i1.hz)
            dth=abs(math.radians(Track.wrap(a2-a1)))
            d=max(10.0, math.hypot(i1.x-i0.x,i1.z-i0.z))
            kap=dth/d
            v=top if kap<1e-9 else min(top,math.sqrt(lat_acc/kap))
            prof.append(max(7.0,v))
        # backward braking pass (decel 6 m/s2)
        for _ in range(2):
            for k in range(n-1,-1,-1):
                kp=(k+1)%n
                seg=max(1.0,math.hypot(self.main[kp].x-self.main[k].x,self.main[kp].z-self.main[k].z))
                prof[k]=min(prof[k],math.sqrt(prof[kp]**2+2*6.0*seg))
        return prof

# ---------- XTest ----------
X11=ctypes.cdll.LoadLibrary(ctypes.util.find_library('X11'))
Xtst=ctypes.cdll.LoadLibrary(ctypes.util.find_library('Xtst'))
for fn,args,rest in [('XOpenDisplay',[ctypes.c_char_p],ctypes.c_void_p),
                     ('XSetInputFocus',[ctypes.c_void_p,ctypes.c_ulong,ctypes.c_int,ctypes.c_ulong],ctypes.c_int),
                     ('XRaiseWindow',[ctypes.c_void_p,ctypes.c_ulong],ctypes.c_int),
                     ('XStringToKeysym',[ctypes.c_char_p],ctypes.c_ulong),
                     ('XKeysymToKeycode',[ctypes.c_void_p,ctypes.c_ulong],ctypes.c_uint),
                     ('XSync',[ctypes.c_void_p,ctypes.c_int],ctypes.c_int)]:
    f=getattr(X11,fn); f.argtypes=args; f.restype=rest
Xtst.XTestFakeKeyEvent.argtypes=[ctypes.c_void_p,ctypes.c_uint,ctypes.c_int,ctypes.c_ulong]
Xtst.XTestFakeKeyEvent.restype=ctypes.c_int
_disp=None
_x_ready=False
def _read_plr_bindings(path):
    """Parse the PLR's Control - * keys into {label: DIK code}.

    Returns {} if the file is missing/unreadable. Labels are the PLR's
    own names (``Shift Up``, ``First Gear``, ``Clutch In``, ...).
    DIK codes are the integer inside ``(0, N)``.
    """
    out = {}
    try:
        with open(path, errors='ignore') as fh:
            text = fh.read()
    except OSError:
        return out
    for line in text.splitlines():
        m = re.search(r'Control - ([A-Za-z ]+?)\s*=\s*"\(0,\s*(\d+)\)"', line)
        if m:
            out[m.group(1).strip()] = int(m.group(2))
    return out


def _find_top():
    # locate the GTR2 top-level window by name among direct root children (id changes per session)
    X11.XQueryTree.argtypes=[ctypes.c_void_p,ctypes.c_ulong,ctypes.POINTER(ctypes.c_ulong),ctypes.POINTER(ctypes.c_ulong),ctypes.POINTER(ctypes.POINTER(ctypes.c_ulong)),ctypes.POINTER(ctypes.c_uint)]
    X11.XFetchName.argtypes=[ctypes.c_void_p,ctypes.c_ulong,ctypes.POINTER(ctypes.c_char_p)]
    X11.XFree.argtypes=[ctypes.c_void_p]
    X11.XDefaultRootWindow.argtypes=[ctypes.c_void_p]; X11.XDefaultRootWindow.restype=ctypes.c_ulong
    root=X11.XDefaultRootWindow(_disp)
    rr=ctypes.c_ulong(); pr=ctypes.c_ulong(); ch=ctypes.POINTER(ctypes.c_ulong)(); n=ctypes.c_uint()
    if not X11.XQueryTree(_disp,root,ctypes.byref(rr),ctypes.byref(pr),ctypes.byref(ch),ctypes.byref(n)):
        return 0x1c00001
    found=None
    for i in range(n.value):
        w=ch[i]; nm=ctypes.c_char_p()
        if X11.XFetchName(_disp,w,ctypes.byref(nm)) and nm.value:
            name=nm.value.decode(errors='ignore'); X11.XFree(nm)
            if name.strip().upper()=='GTR2': found=w
    if ch: X11.XFree(ch)
    return found or 0x1c00001
TOP=int(os.environ.get('GTR2_TOP','0'),0)
KEYS={}
def _plr_dik_to_x_keycode(dik):
    """Convert a PLR keyboard DIK scan code to an X11 keycode.

    Xorg evdev keycodes are Linux/evdev keycodes + 8, and for the standard
    keyboard keys used here DIK scan codes match the evdev keycode (e.g.
    DIK Q=16 -> X keycode 24, DIK G=34 -> X keycode 42).  Passing a DIK code
    directly to XTestFakeKeyEvent sends the wrong key (or none).
    """
    if not isinstance(dik, int) or not (1 <= dik <= 88):
        return None
    return dik + 8

def _init_x():
    global _disp, TOP, KEYS, _x_ready
    if _x_ready:
        return
    display = os.environ.get('GTR2_DISPLAY', ':79')
    _disp = X11.XOpenDisplay(display.encode())
    if not _disp:
        raise RuntimeError(f'cannot open X display {display}')
    if not TOP:
        TOP = _find_top()
    KEYS = {n: X11.XKeysymToKeycode(_disp, X11.XStringToKeysym(n.encode()))
            for n in ['Up','Down','Left','Right','q','g','j','f','w','s']}
    _x_ready = True
def _kc(name):
    _init_x()
    return X11.XKeysymToKeycode(_disp,X11.XStringToKeysym(name.encode()))
_keystate={}
def set_key(name,down):
    _init_x()
    if _keystate.get(name)==down: return
    _keystate[name]=down
    Xtst.XTestFakeKeyEvent(_disp,KEYS[name],1 if down else 0,0)
def keys_flush():
    _init_x()
    X11.XSync(_disp,0)
Xtst.XTestFakeMotionEvent.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_ulong]
Xtst.XTestFakeButtonEvent.argtypes=[ctypes.c_void_p,ctypes.c_uint,ctypes.c_int,ctypes.c_ulong]
_btnstate={}
def set_button(btn,down):
    _init_x()
    if _btnstate.get(btn)==down: return
    _btnstate[btn]=down
    Xtst.XTestFakeButtonEvent(_disp,btn,1 if down else 0,0)
def warp_mouse(x,y=512):
    _init_x()
    Xtst.XTestFakeMotionEvent(_disp,-1,int(x),int(y),0)
X11.XQueryTree.argtypes=[ctypes.c_void_p,ctypes.c_ulong,ctypes.POINTER(ctypes.c_ulong),ctypes.POINTER(ctypes.c_ulong),ctypes.POINTER(ctypes.POINTER(ctypes.c_ulong)),ctypes.POINTER(ctypes.c_uint)]
X11.XGetGeometry.argtypes=[ctypes.c_void_p,ctypes.c_ulong,ctypes.POINTER(ctypes.c_ulong),ctypes.POINTER(ctypes.c_int),ctypes.POINTER(ctypes.c_int),ctypes.POINTER(ctypes.c_uint),ctypes.POINTER(ctypes.c_uint)]
X11.XTranslateCoordinates.argtypes=[ctypes.c_void_p,ctypes.c_ulong,ctypes.c_ulong,ctypes.c_int,ctypes.c_int,ctypes.POINTER(ctypes.c_int),ctypes.POINTER(ctypes.c_int),ctypes.POINTER(ctypes.c_ulong)]
X11.XFetchName.argtypes=[ctypes.c_void_p,ctypes.c_ulong,ctypes.POINTER(ctypes.c_char_p)]
X11.XFree.argtypes=[ctypes.c_void_p]
_client=None
def find_client():
    global _client
    _init_x()
    if _client: return _client
    rr=ctypes.c_ulong(); pr=ctypes.c_ulong(); ch=ctypes.POINTER(ctypes.c_ulong)(); n=ctypes.c_uint()
    if X11.XQueryTree(_disp,TOP,ctypes.byref(rr),ctypes.byref(pr),ctypes.byref(ch),ctypes.byref(n)):
        for i in range(n.value): _client=ch[i]; break
    return _client or TOP
def click_canvas(cx,cy):
    # Verified fixed mapping (all sessions): 800x600 canvas letterboxed in 1280x1024 window,
    # client 1280x960 at root (0,32): root = (cx*1.6, cy*1.6+32). Avoid XGetGeometry (crashes here).
    _init_x()
    rx=int(cx*1.6); ry=int(cy*1.6+32)
    Xtst.XTestFakeMotionEvent(_disp,-1,5,5,0); X11.XSync(_disp,0); time.sleep(0.08)
    Xtst.XTestFakeMotionEvent(_disp,-1,rx,ry,0); X11.XSync(_disp,0); time.sleep(0.06)
    Xtst.XTestFakeButtonEvent(_disp,1,1,0); X11.XSync(_disp,0); time.sleep(0.06)
    Xtst.XTestFakeButtonEvent(_disp,1,0,0); X11.XSync(_disp,0); time.sleep(0.1)
def tap_key(name,hold=0.15):
    kc=_kc(name)
    Xtst.XTestFakeKeyEvent(_disp,kc,1,0); X11.XSync(_disp,0); time.sleep(hold)
    Xtst.XTestFakeKeyEvent(_disp,kc,0,0); X11.XSync(_disp,0)
def focus_top():
    _init_x()
    X11.XRaiseWindow(_disp,ctypes.c_ulong(TOP))
    # Keyboard/DirectInput requires the top-level GTR2 window focused; focusing
    # only the render child left keyboard input inert in the cockpit. Pointer
    # motion/buttons still go to the window under the pointer.
    X11.XSetInputFocus(_disp,ctypes.c_ulong(TOP),1,0); X11.XSync(_disp,0)

def exit_game(telem):
    """Graceful in-menu exit: pause -> Return to Garage -> Leave Track -> confirm -> EXIT -> confirm.
    Coordinates verified live 2026-12-05 (LEAVE TRACK canvas (82,572); confirm tick (660,300); EXIT (81,555))."""
    print('exit_game: graceful menu exit...',flush=True)
    try:
        t=telem.read()
    except Exception:
        t=None
    if t is not None and t['rpm']>400:
        tap_key('Escape'); time.sleep(1.5)
        tap_key('Return'); time.sleep(3.0)
    click_canvas(82,572); time.sleep(2.0)    # LEAVE TRACK
    click_canvas(660,300); time.sleep(2.0)   # confirm tick -> main menu
    click_canvas(81,555); time.sleep(2.0)    # EXIT
    click_canvas(660,300); time.sleep(2.0)   # confirm exit to Windows
    for _ in range(60):
        if not os.path.exists(f'/proc/{telem.pid}'):
            print('exit_game: GTR2 exited via menus',flush=True); return True
        time.sleep(0.5)
    print('exit_game: WARN process still alive after menu exit sequence',flush=True)
    return False

def main():
    import argparse
    ap=argparse.ArgumentParser()
    ap.add_argument('--seconds',type=float,default=1200)
    ap.add_argument('--stop-after-merge',action='store_true')
    ap.add_argument('--bonus',action='store_true',help='after lap, pit in to box and stop')
    ap.add_argument('--exit-game',action='store_true',default=True,help='gracefully exit GTR2 via menus at end (default)')
    ap.add_argument('--no-exit-game',dest='exit_game',action='store_false')
    scratch = str(tmp_paths.opencode_dir())
    ap.add_argument('--log',default=None,help='CSV log path (default: random 0600 file under ${TMPDIR:-/tmp}/opencode)')
    ap.add_argument('--aiw',default=os.path.join(scratch, 'gtr2_full_sandbox', 'GameData', 'Locations', 'Anderstorp', '3Anderstorp.AIW'))
    ap.add_argument('--plr',default=os.path.join(scratch, 'gtr2_full_sandbox', 'UserData', 'Shovas', 'Shovas.PLR'))
    ap.add_argument('--check-bindings',action='store_true',help='print PLR key bindings and exit')
    args=ap.parse_args()
    if not args.log:
        args.log=str(tmp_paths.unique_output_path('drive_log_', '.csv'))
    # Introspect PLR bindings so key-name assumptions (q/g/j/...) are
    # validated against the profile actually loaded by the client.
    plr_bindings = _read_plr_bindings(args.plr)
    # Logical key names used by the drive script -> PLR binding labels.
    KEY_LABELS = {'q': 'Clutch In', 'g': 'Shift Up', 'j': 'Shift Down',
                   'f': 'First Gear', 'w': 'Ignition', 's': 'Starter'}
    if plr_bindings:
        print('PLR bindings:', ' '.join(f"{k}={v}" for k,v in plr_bindings.items()), flush=True)
    if args.check_bindings:
        return
    _init_x()
    if plr_bindings:
        for k, label in KEY_LABELS.items():
            plr_dik = plr_bindings.get(label)
            if plr_dik is None:
                print(f'WARNING: PLR has no {label!r}; keeping hardcoded keycode for {k}', flush=True)
                continue
            plr_xkc = _plr_dik_to_x_keycode(plr_dik)
            if plr_xkc is None:
                print(f'WARNING: PLR {label!r} DIK={plr_dik} is not a keyboard scan code; '
                      f'keeping hardcoded X keycode {KEYS[k]} for {k}', flush=True)
                continue
            if KEYS.get(k) is not None and plr_xkc != KEYS[k]:
                print(f'WARNING: PLR {label!r} DIK={plr_dik} -> X keycode {plr_xkc} != '
                      f'hardcoded {KEYS[k]} ({label}); using PLR X keycode', flush=True)
            KEYS[k] = plr_xkc
    track=Track(args.aiw)
    prof=track.speed_profile()
    print(f'main={len(track.main)} pit={len(track.pit)} lap={track.lap:.0f}',flush=True)
    telem=Telem()
    print(f'telem base={hex(telem.base)}',flush=True)
    focus_top(); time.sleep(0.3)
    logf=open(args.log,'w'); logf.write('t,phase,gear,rpm,speed,x,z,yaw,steer,thr,brk,clutch,cmd,lat,cap\n'); logf.flush()
    t0=time.time()
    def now(): return time.time()-t0
    def log(phase,t,cmd,lat,cap):
        logf.write(f"{now():.2f},{phase},{t['gear']},{t['rpm']:.0f},{t['speed']:.2f},{t['pos'][0]:.2f},{t['pos'][2]:.2f},{t['yaw']:.1f},{t['steer']:.2f},{t['thr']:.2f},{t['brk']:.2f},{t['clutch']:.2f},{cmd:.2f},{lat:.2f},{cap:.1f}\n"); logf.flush()
    prev_yaw=[None]; yawrate=[0.0]
    def upd_yawrate(yaw,dt):
        if prev_yaw[0] is not None and dt>0:
            r=Track.wrap(yaw-prev_yaw[0])/dt
            yawrate[0]=0.7*yawrate[0]+0.3*r
        prev_yaw[0]=yaw
    pulse_t0=time.time()
    def apply_pedals(thr_duty,brk_duty,clutch_duty):
        # 20 Hz pulses only for active pedals (duty>0.02); inactive pedals released (no traffic)
        ph=((time.time()-pulse_t0)*20)%1.0
        if thr_duty>0.02: set_button(1,ph<min(thr_duty,0.95))
        elif _btnstate.get(1): set_button(1,False)
        if brk_duty>0.02: set_key('Down',ph<min(brk_duty,0.9))
        elif _keystate.get('Down'): set_key('Down',False)
        if clutch_duty>0.02: set_key('q',ph<min(clutch_duty,0.9))
        elif _keystate.get('q'): set_key('q',False)
        keys_flush()
    def shift_press(keyname):
        kc=KEYS[keyname]
        Xtst.XTestFakeKeyEvent(_disp,kc,1,0); X11.XSync(_disp,0)
        time.sleep(0.15)
        Xtst.XTestFakeKeyEvent(_disp,kc,0,0); X11.XSync(_disp,0)
    def release_all():
        for k in list(_keystate): set_key(k,False)
        for b in list(_btnstate): set_button(b,False)
        warp_mouse(640,512)
        keys_flush()
    t=telem.read(); upd_yawrate(t['yaw'],0.02)
    print(f"start gear={t['gear']} rpm={t['rpm']:.0f} yaw={t['yaw']:.1f} pos={t['pos']}",flush=True)
    if t['rpm']<400:
        print('ABORT: engine not running at start (need fresh DRIVE spawn)',flush=True); return
    # PRELOAD steering before gear step: pick pit-stop target, hold toward it 3s clean (stationary, neutral)
    _pk0=track.nearest(track.pit,t['pos'][0],t['pos'][2])
    _cands=[]
    for w in track.wps:
        if w.branch>=2:
            _dd=math.hypot(w.x-t['pos'][0],w.z-t['pos'][2])
            _ang=Track.wrap(Track.yaw_of(w.x-t['pos'][0],w.z-t['pos'][2])-t['yaw'])
            if 3.0<_dd<25.0 and abs(_ang)<35.0: _cands.append((_dd,_ang,w))
    if _cands:
        _bt0=min(_cands,key=lambda c:c[0])[2]
        _pang=Track.wrap(Track.yaw_of(_bt0.x-t['pos'][0],_bt0.z-t['pos'][2])-t['yaw'])
    else:
        _pang=-20.0
    _preload_side='Left'  # unused (mouse steering)
    warp_mouse(640,512); keys_flush()
    # gear step (pulsed clutch + single presses), keep clutch pulsed at end for preload pause
    if t['gear']!=1 and t['rpm']>400:
        for attempt in range(8):
            tick=time.time()
            while time.time()-tick<0.5:
                apply_pedals(0,0,0.9); time.sleep(0.02)
            shift_press('g' if t['gear']<1 else 'j')
            tick=time.time()
            while time.time()-tick<0.5:
                apply_pedals(0,0,0.9); time.sleep(0.02)
            set_key('q',False); keys_flush()
            time.sleep(0.4)
            t=telem.read(); upd_yawrate(t['yaw'],0.02)
            print(f'gear attempt {attempt}: gear={t["gear"]} rpm={t["rpm"]:.0f}',flush=True)
            if t['rpm']<400:
                print('gear step aborted: stalled',flush=True); break
            if t['gear']==1: break
    # steering state (steady holds)
    st={'L':(_preload_side=='Left'),'R':(_preload_side=='Right'),'Lt':time.time(),'Rt':time.time()}
    def apply_steer(cmd,t):
        # mouse steering is positional: pointer x offset from center = steer command (verified: 440px -> -0.688)
        x=int(640+max(-1.0,min(1.0,cmd))*630)
        warp_mouse(x,512)
        keys_flush()
    # box setup
    t=telem.read()
    pit_k=track.nearest(track.pit,t['pos'][0],t['pos'][2])
    main_k=track.nearest(track.main,t['pos'][0],t['pos'][2])
    box_target=None; box_heading=t['yaw']
    cands=[]
    for w in track.wps:
        if w.branch>=2:
            dd=math.hypot(w.x-t['pos'][0],w.z-t['pos'][2])
            ang=Track.wrap(Track.yaw_of(w.x-t['pos'][0],w.z-t['pos'][2])-t['yaw'])
            if 3.0<dd<25.0: cands.append((dd,ang,w))
    okc=[c for c in cands if abs(c[1])<35.0]
    if okc:
        box_target=min(okc,key=lambda c:c[0])[2]
        print(f'box target pit-stop wp ({box_target.x:.1f},{box_target.z:.1f})',flush=True)
    else:
        print(f'box: heading drive yaw={box_heading:.1f} (cands={len(cands)})',flush=True)
    wide=max(track.pit[pit_k].left,track.pit[pit_k].right)
    box_stop_lat=wide+1.0
    print(f'pit nearest k={pit_k} wide={wide:.1f} stop_lat={box_stop_lat:.1f}',flush=True)
    # preload: hold steering toward target side 2s with clutch pulsed in (stationary), no other traffic
    if box_target is not None:
        pang=Track.wrap(Track.yaw_of(box_target.x-t['pos'][0],box_target.z-t['pos'][2])-t['yaw'])
    else:
        pang=-20.0
    pkey='Left' if pang<0 else 'Right'
    pass  # preload already done before gear step (steering key held since then)
    phase='box'; merging=False; start_lap=None; last_log=0.0; last_shift_t=0.0; stall_t=0.0; bonus_done=[False]; wedge_t=[0.0]; unsticks=[0]
    print(f'preload done steer={telem.read()["steer"]:.2f} phase=box',flush=True)
    try:
        while now()<args.seconds:
            loop_t=time.time()
            t=telem.read(); upd_yawrate(t['yaw'],0.05)
            x,z=t['pos'][0],t['pos'][2]; speed=t['speed']
            pit_k=track.nearest(track.pit,x,z,near=pit_k,window=80)
            main_k=track.nearest(track.main,x,z,near=main_k,window=80)
            lat_pit=track.lateral(track.pit[pit_k],x,z)
            if t['rpm']<400 and speed<0.2:
                stall_t+=0.05
                if stall_t>6.0:
                    print(f't={now():.1f} ABORT stalled phase={phase}',flush=True); break
            else:
                stall_t=0.0
            if phase=='box':
                if box_target is not None:
                    done=math.hypot(box_target.x-x,box_target.z-z)<4.5
                else:
                    done=abs(lat_pit)<=box_stop_lat
                if done:
                    phase='merge'; merging=True
                    print(f't={now():.1f} left box path lat={lat_pit:.1f}',flush=True)
            if phase=='merge':
                nk=min(pit_k+5,len(track.pit)-1)
                herr=Track.wrap(Track.yaw_of(track.pit[nk].x-x,track.pit[nk].z-z)-t['yaw'])
                if abs(herr)<15.0 and abs(lat_pit)<2.5:
                    phase='pit'; merging=False
                    print(f't={now():.1f} merged onto pit lane',flush=True)
                    if args.stop_after_merge:
                        print('stop-after-merge: exiting (success)',flush=True); break
            if phase=='pit' and pit_k>=len(track.pit)-6:
                phase='main'; start_lap=t['lap']
                print(f't={now():.1f} pit exit -> main lap={start_lap}',flush=True)
            if phase=='main' and start_lap is not None and t['lap']>start_lap and not args.bonus:
                print(f't={now():.1f} LAP COMPLETE {start_lap}->{t["lap"]}',flush=True); break
            if phase=='main' and start_lap is not None and t['lap']>start_lap and args.bonus and not bonus_done[0]:
                bonus_done[0]=True
                print(f't={now():.1f} LAP COMPLETE {start_lap}->{t["lap"]} (bonus: continuing to pit-in)',flush=True)
            if args.bonus and bonus_done[0] and phase=='main':
                # pit entry near main dist 3356: when nearest main wp dist passes 3330, switch to pit chain
                if 3330 <= track.main[main_k].dist <= 3480:
                    phase='pitin'; pit_k=track.nearest(track.pit,x,z)
                    print(f't={now():.1f} PIT-IN entry switch (main dist {track.main[main_k].dist:.0f}, pit k={pit_k})',flush=True)
            if phase=='pitin':
                # stop at box: near pit-stop target wp (branch>=2 nearest to spawn area) - use pit_k near spawn idx95 and low speed zone
                if abs(lat_pit)<6.0 and pit_k>=88:
                    # creep to stop: brake+clutch, then done
                    apply_pedals(0,0.8,0.9); apply_steer(0.0,t)
                    if speed<0.3:
                        print(f't={now():.1f} PIT-IN STOPPED at box area pit_k={pit_k} pos=({x:.1f},{z:.1f}) lat={lat_pit:.1f}',flush=True)
                        break
                else:
                    apply_pedals(0.5 if speed<7.0 else 0.0, 0.5 if speed>9.0 else 0.0, 0.0)
                    _tx,_tz,_w=track.ahead_point('pit',pit_k,8.0+1.2*speed,x,z)
                    _herr=Track.wrap(Track.yaw_of(_tx-x,_tz-z)-t['yaw'])
                    _cmd=max(-1.0,min(1.0,_herr/25.0*1.4))
                    apply_steer(_cmd,t)
                    if now()-last_log>5.0:
                        last_log=now(); log('pitin',t,_cmd,lat_pit,8.0)
                        print(f't={now():.1f} pitin gear={t["gear"]} rpm={t["rpm"]:.0f} v={speed:.2f} pos=({x:.1f},{z:.1f}) pit_k={pit_k} lat={lat_pit:.1f}',flush=True)
                    if now()-loop_t<0.02: time.sleep(0.02-(time.time()-loop_t))
                    continue
            # wedge recovery: engine on but not moving (against wall) -> reverse out
            if phase in ('box','pit','main','merge') and t['rpm']>800 and speed<0.4:
                wedge_t[0]+=0.05
            else:
                wedge_t[0]=0.0
            if wedge_t[0]>4.0 and unsticks[0]<3:
                unsticks[0]+=1; wedge_t[0]=0.0
                print(f't={now():.1f} UNSTICK #{unsticks[0]} at ({x:.0f},{z:.0f}) gear={t["gear"]}',flush=True)
                release_all()
                st['L']=st['R']=False
                def _shift_to(target, maxpress=4):
                    for _ in range(maxpress):
                        if telem.read()['gear']==target: return True
                        stt=time.time()
                        while time.time()-stt<0.5: apply_pedals(0,0,0.9); time.sleep(0.02)
                        shift_press('g' if target>telem.read()['gear'] else 'j')
                        time.sleep(0.4)
                    set_key('q',False); keys_flush()
                    return telem.read()['gear']==target
                _shift_to(-1)
                set_key('q',False); keys_flush()
                stt=time.time()
                while time.time()-stt<2.0: apply_pedals(0.5,0,0.55); time.sleep(0.02)
                _shift_to(1)
                # leave clutch to box slip control (no dump)
                print(f't={now():.1f} unstick done gear={telem.read()["gear"]}',flush=True)
                continue
            # chain/cap selection
            if phase in ('box','merge'):
                chain_name='pit'; k=pit_k; cap=1.8 if phase=='box' else 2.6
            elif phase=='pit':
                chain_name='pit'; k=pit_k; cap=8.0
            else:
                chain_name='main'; k=main_k; cap=prof[main_k]
            # pursuit
            look=8.0+1.2*speed if phase!='box' else 6.0+0.8*speed
            if phase=='box' and box_target is not None:
                want=Track.yaw_of(box_target.x-x,box_target.z-z); herr=Track.wrap(want-t['yaw'])
                cmd=max(-1.0,min(1.0,herr/25.0))
            elif phase=='box':
                herr=Track.wrap(box_heading-t['yaw'])
                cmd=max(-1.0,min(1.0,herr/25.0+lat_pit*0.04))
            else:
                tx,tz,_w=track.ahead_point(chain_name,k,look,x,z)
                want=Track.yaw_of(tx-x,tz-z); herr=Track.wrap(want-t['yaw'])
                cmd=max(-1.0,min(1.0,herr/25.0-yawrate[0]/90.0))
            if phase in ('box','merge','pit'):
                cmd=max(-1.0,min(1.0,cmd*1.5))
            # duties: pedals only when needed (keep steering air clean)
            thr=0.0; brk=0.0; clu=0.0
            if phase in ('box','merge'):
                err=speed-cap
                clu=max(0.30,min(0.9,0.55+err*0.30))
                thr=0.30 if speed<cap-0.5 else 0.0
                if speed>cap+1.5: brk=0.5
            elif phase=='pit':
                if speed<cap-1.0 and abs(cmd)<0.35: thr=0.6
                if speed>cap+1.0: brk=0.5
                if speed>cap+0.5: clu=0.4
                if abs(cmd)>0.45: clu=max(clu,0.55); thr=0.0
            else: # main
                if speed<cap-1.0 and abs(cmd)<0.30: thr=0.85
                elif speed<cap-1.0: thr=0.35
                if speed>cap+1.0: brk=0.6
                if abs(cmd)>0.5: clu=max(clu,0.5); thr=0.0
            if args.bonus and bonus_done[0] and phase=='main' and track.main[main_k].dist>3150:
                cap=min(cap,12.0)
            # shifts (edges with pulsed clutch); gear by speed tiers (idle-creep speeds) + rpm guards
            do_shift=None
            if args.bonus and bonus_done[0] and phase=='main' and track.main[main_k].dist>3250 and t['gear']>2:
                do_shift='j'
            elif t['gear']>=1 and t['rpm']>6800 and t['gear']<6: do_shift='g'
            elif t['gear']==1 and speed>9.5: do_shift='g'
            elif t['gear']==2 and speed>17: do_shift='g'
            elif t['gear']==3 and speed>25: do_shift='g'
            elif t['gear']>1 and t['rpm']<2100 and speed<6: do_shift='j'
            if do_shift and now()-last_shift_t>1.2 and t['gear']>=1 and t['rpm']>400:
                last_shift_t=now()
                stt=time.time(); pressed=False
                while time.time()-stt<0.6:
                    apply_pedals(0,0,0.9)
                    if not pressed and time.time()-stt>0.2:
                        shift_press(do_shift); pressed=True
                    time.sleep(0.02)
                set_key('q',False); keys_flush()
                print(f't={now():.1f} shift {do_shift} from gear {t["gear"]} rpm {t["rpm"]:.0f} v={speed:.1f}',flush=True)
                continue
            # anti-stall: revs sagging -> clutch in + throttle blip until recovered
            if t['gear']>=1 and t['rpm']<1300:
                clu=0.9; thr=max(thr,0.6); brk=0.0
            apply_pedals(thr,brk,clu)
            apply_steer(cmd,t)
            if now()-last_log>2.0:
                last_log=now(); log(phase,t,cmd,lat_pit if phase!='main' else track.lateral(track.main[main_k],x,z),cap)
                print(f't={now():.1f} {phase} gear={t["gear"]} rpm={t["rpm"]:.0f} v={speed:.2f} pos=({x:.1f},{z:.1f}) yaw={t["yaw"]:.1f} cmd={cmd:.2f} steer={t["steer"]:.2f} thr={t["thr"]:.2f}',flush=True)
            elapsed=time.time()-loop_t
            if elapsed<0.02: time.sleep(0.02-elapsed)
    finally:
        release_all()
        if args.exit_game:
            try: exit_game(telem)
            except Exception as e: print(f'exit_game failed: {e}',flush=True)
        logf.close()
        print(f'done phase={phase} t={now():.1f}',flush=True)

if __name__=='__main__':
    main()

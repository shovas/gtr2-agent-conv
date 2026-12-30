#!/usr/bin/env python3
"""Linux/Wine GTR2 driver v2: telemetry via $rFactorShared$ (/proc mem), input via XTest.
Input scheduling (measured): steering = steady holds (autorepeat ram_ps; clean air needed),
pedals/clutch = 20 Hz pulses ONLY when duty>0 (pulse traffic kills steering autorepeat),
shifts = single 150 ms presses with pulsed clutch. Phases: gear1 -> preload steer -> box -> merge -> pit -> main lap.
"""
import ctypes, ctypes.util, math, os, re, struct, sys, time
from pathlib import Path
import tmp_paths

TELEMETRY_SIZE = 40960
TELEMETRY_MAX_SPEED = 100.0
TELEMETRY_NAME_KEYWORDS = (b'Ferrari', b'Modena', b'BMW', b'320', b'GTR')


class TelemetryValidationError(RuntimeError):
    """Raised when telemetry mapping identity, sanity, or surface checks fail."""
    def __init__(self, message, *, reason='telemetry_invalid'):
        super().__init__(message)
        self.reason = reason


def _parse_proc_maps(text):
    """Parse /proc/<pid>/maps text into mapping entries (pure helper)."""
    entries = []
    for line in text.splitlines():
        parts = line.split(None, 5)
        if len(parts) < 5:
            continue
        try:
            start_s, end_s = parts[0].split('-')
            start, end = int(start_s, 16), int(end_s, 16)
        except (ValueError, IndexError):
            continue
        entries.append({
            'start': start, 'end': end, 'size': end - start,
            'perms': parts[1], 'path': parts[5] if len(parts) > 5 else '',
            'line': line,
        })
    return entries


def telemetry_mapping_name(data):
    if len(data) < 76:
        return ''
    return data[12:76].split(b'\x00', 1)[0].decode('latin-1', 'replace')


def resolve_telemetry_mapping(fd, maps_text, read_fn=None,
                              keywords=TELEMETRY_NAME_KEYWORDS,
                              expected_name=None):
    """Resolve the 40960-byte telemetry mapping without random fallback.

    A unique keyword-named mapping wins; multiple keyword-named candidates
    are ambiguous unless expected_name disambiguates exactly one. Otherwise
    only a unique printable-named candidate is accepted. Returns dict with
    base/name/map_line/selection/candidates; base is None when missing or
    ambiguous.
    """
    candidates = []
    for entry in _parse_proc_maps(maps_text):
        if entry['size'] != TELEMETRY_SIZE or 'w' not in entry['perms']:
            continue
        try:
            data = (read_fn(entry['start'], TELEMETRY_SIZE)
                    if read_fn is not None
                    else os.pread(fd, TELEMETRY_SIZE, entry['start']))
        except OSError:
            continue
        if not data or len(data) < TELEMETRY_SIZE:
            continue
        name = telemetry_mapping_name(data)
        candidates.append({
            'base': entry['start'], 'name': name,
            'map_line': entry['line'], 'data': data,
        })
    summary = [{'base': c['base'], 'name': c['name']} for c in candidates]
    named = [c for c in candidates
             if c['name'] and any(k in c['data'][12:76] for k in keywords)]
    if len(named) == 1:
        c = named[0]
        return {'base': c['base'], 'name': c['name'],
                'map_line': c['map_line'], 'selection': 'keyword_name',
                'candidates': summary}
    if len(named) > 1:
        if expected_name:
            exact = [c for c in named if c['name'] == expected_name]
            if len(exact) == 1:
                c = exact[0]
                return {'base': c['base'], 'name': c['name'],
                        'map_line': c['map_line'],
                        'selection': 'expected_name',
                        'candidates': summary}
        return {'base': None, 'name': '', 'map_line': '',
                'selection': 'ambiguous', 'candidates': summary}
    printable = [c for c in candidates
                 if c['name'] and all(32 <= ord(ch) < 127
                                      for ch in c['name'])]
    if len(printable) == 1:
        c = printable[0]
        return {'base': c['base'], 'name': c['name'],
                'map_line': c['map_line'], 'selection': 'unique_named',
                'candidates': summary}
    return {'base': None, 'name': '', 'map_line': '',
            'selection': 'not_found' if not candidates else 'ambiguous',
            'candidates': summary}


def telemetry_sanity_problems(sample, prev=None, dt=None,
                              max_speed=TELEMETRY_MAX_SPEED):
    """Pure telemetry sample validation; returns list of problem strings."""
    problems = []
    try:
        pos = sample['pos']
        speed = float(sample['speed'])
        yaw = float(sample['yaw'])
        gear = int(sample['gear'])
        rpm = float(sample['rpm'])
        lap = int(sample['lap'])
    except (KeyError, TypeError, ValueError, IndexError):
        return ['missing_or_malformed_fields']
    numeric = [pos[0], pos[1], pos[2], speed, yaw, rpm, lap,
               float(sample.get('thr', 0.0)),
               float(sample.get('brk', 0.0)),
               float(sample.get('steer', 0.0)),
               float(sample.get('clutch', 0.0))]
    if not all(math.isfinite(v) for v in numeric):
        return ['non_finite_values']
    if speed < 0 or speed > max_speed:
        problems.append(f'speed_out_of_range:{speed:.2f}')
    if rpm < 0 or rpm > 20000:
        problems.append(f'rpm_out_of_range:{rpm:.1f}')
    if gear < -1 or gear > 7:
        problems.append(f'gear_out_of_range:{gear}')
    if abs(yaw) > 720:
        problems.append(f'yaw_out_of_range:{yaw:.1f}')
    if lap < 0:
        problems.append(f'lap_out_of_range:{lap}')
    if prev is not None and dt is not None and dt > 0:
        ppos = prev.get('pos')
        pspeed = float(prev.get('speed', 0.0))
        if ppos is not None and len(ppos) >= 3 and all(
                math.isfinite(v) for v in ppos[:3]):
            disp = math.sqrt(sum((pos[i] - ppos[i]) ** 2 for i in range(3)))
            implied = disp / dt
            if (speed > 5.0 and dt >= 0.5 and
                    (disp < 0.5 or implied < 0.15 * speed)):
                problems.append(
                    f'frozen_position_while_moving:speed={speed:.1f},'
                    f'disp={disp:.2f},dt={dt:.2f}')
            elif (speed > 5.0 and
                  disp > max(5.0, (3.0 * speed + 5.0) * max(dt, 0.15))):
                # Allow game-frame update cadence (shared-memory snapshots
                # can advance by ~0.1 s between fast Python reads) while still
                # rejecting multi-metre teleports at low frame time.
                problems.append(
                    f'impossible_position_jump:implied={implied:.1f},'
                    f'speed={speed:.1f},disp={disp:.2f}')
            if pspeed < 2.0 and speed > 50.0:
                problems.append(
                    f'impossible_speed_jump:{pspeed:.1f}->{speed:.1f}')
            if prev.get('yaw') is not None and dt < 0.2:
                dyaw = abs((yaw - float(prev['yaw']) + 180.0) % 360.0 - 180.0)
                if dyaw > 150.0:
                    problems.append(f'yaw_discontinuity:{dyaw:.1f}deg')
    return problems


class TelemetryWindowValidator:
    """Rolling-window frozen-position check at 20 Hz loop cadence (pure)."""

    def __init__(self, window_s=2.0, min_speed=5.0, consecutive=3):
        self.window_s=float(window_s)
        self.min_speed=float(min_speed)
        self.consecutive=int(consecutive)
        self.samples=[]
        self._frozen_windows=0
        self._last_eval=-1e9

    def reset(self):
        self.samples=[]; self._frozen_windows=0; self._last_eval=-1e9

    def check(self, sample, now):
        self.samples.append((float(now), sample))
        keep=self.window_s*2.0
        self.samples=[item for item in self.samples
                      if float(now)-item[0] <= keep]
        if float(now)-self._last_eval < self.window_s*0.5:
            return []
        self._last_eval=float(now)
        old=None
        for item in self.samples:
            if float(now)-item[0] >= self.window_s:
                old=item; break
        if old is None:
            return []
        t0,s0=old; dt=float(now)-t0
        speed=float(sample['speed']); prev_speed=float(s0['speed'])
        if max(speed,prev_speed) <= self.min_speed:
            self._frozen_windows=0
            return []
        p0=s0.get('pos'); p1=sample.get('pos')
        if p0 is None or p1 is None:
            return []
        disp=math.sqrt(sum((p1[i]-p0[i])**2 for i in range(3)))
        implied=disp/dt if dt>0 else 0.0
        avg_speed=max(1.0,(speed+prev_speed)/2.0)
        if disp < 0.5 or implied < 0.15*avg_speed:
            self._frozen_windows+=1
            if self._frozen_windows >= self.consecutive:
                return [f'frozen_position_while_moving_window:'
                        f'speed={speed:.1f},disp={disp:.2f},dt={dt:.2f}']
        else:
            self._frozen_windows=0
        return []


class TelemetrySurfaceValidator:
    """Rolling-window off-surface/free-fall detector (pure).

    Sustained vertical-dominated motion (large |dy|/dt while horizontal xz
    travel is small) with meaningful speed is classified as off-surface
    free-fall instead of only a generic speed-range failure. Normal crests,
    slopes and bumps move horizontally too; stationary/start/pit states have
    low speed; stale-map frozen runaway has no vertical travel and is handled
    by the existing frozen/sanity checks.
    """
    def __init__(self, window_s=0.8, min_speed=8.0, min_vertical=4.0,
                 vertical_ratio=1.5, consecutive=2):
        self.window_s = float(window_s)
        self.min_speed = float(min_speed)
        self.min_vertical = float(min_vertical)
        self.vertical_ratio = float(vertical_ratio)
        self.consecutive = int(consecutive)
        self.samples = []
        self._vertical_windows = 0
        self._last_eval = -1e9

    def reset(self):
        self.samples = []
        self._vertical_windows = 0
        self._last_eval = -1e9

    def check(self, sample, now):
        self.samples.append((float(now), sample))
        keep = self.window_s * 2.5
        self.samples = [item for item in self.samples
                        if float(now) - item[0] <= keep]
        if float(now) - self._last_eval < self.window_s * 0.5:
            return []
        self._last_eval = float(now)
        old = None
        for item in self.samples:
            if float(now) - item[0] >= self.window_s:
                old = item
                break
        if old is None:
            return []
        t0, s0 = old
        dt = float(now) - t0
        p0 = s0.get('pos')
        p1 = sample.get('pos')
        if (p0 is None or p1 is None or len(p0) < 3 or len(p1) < 3
                or dt <= 0):
            return []
        try:
            dx = float(p1[0]) - float(p0[0])
            dy = float(p1[1]) - float(p0[1])
            dz = float(p1[2]) - float(p0[2])
            speed = float(sample.get('speed', 0.0))
        except (TypeError, ValueError):
            return []
        if not all(math.isfinite(v) for v in (dx, dy, dz, speed)):
            return []
        horiz = math.hypot(dx, dz) / dt
        vert = abs(dy) / dt
        if (speed >= self.min_speed and vert >= self.min_vertical and
                vert >= self.vertical_ratio * max(horiz, 0.5)):
            self._vertical_windows += 1
            if self._vertical_windows >= self.consecutive:
                return [
                    f'off_surface_free_fall:speed={speed:.1f},'
                    f'horiz={horiz:.1f},vertical={vert:.1f},'
                    f'dy={dy:.2f},dt={dt:.2f}'
                ]
        else:
            self._vertical_windows = 0
        return []


def _same_uid(pid):
    """True when /proc/<pid> belongs to the current user (never trace others)."""
    try:
        for line in Path(f'/proc/{pid}/status').read_text(errors='replace').splitlines():
            if line.startswith('Uid:'):
                return int(line.split()[1]) == os.getuid()
    except (FileNotFoundError, PermissionError, ValueError):
        return False
    return False


def find_gtr2_pid(explicit=None):
    """Return an owned GTR2.exe PID; other users' processes are never selected."""
    if explicit:
        return int(explicit)
    pids = []
    for entry in Path('/proc').iterdir():
        if not entry.name.isdigit():
            continue
        pid = int(entry.name)
        try:
            comm = (entry / 'comm').read_text().strip()
        except (FileNotFoundError, PermissionError, ProcessLookupError):
            continue
        if comm == 'GTR2.exe' and _same_uid(pid):
            pids.append(pid)
    if not pids:
        raise RuntimeError('no owned GTR2.exe process found')
    return sorted(pids)[0]


class Telem:
    def __init__(self, pid=None):
        self.pid=find_gtr2_pid(pid)
        self.fd=os.open(f'/proc/{self.pid}/mem', os.O_RDONLY)
        self.base=None; self.name=''; self.map_line=''
        self.expected_name=''; self._last_map_check=0.0
        self._last_sample=None; self._last_sample_time=None
        self._read_count=0
        self._window_validator=TelemetryWindowValidator()
        self._surface_validator=TelemetrySurfaceValidator()
        self._resolve_mapping(initial=True)
    def _read_maps(self):
        try:
            return Path(f'/proc/{self.pid}/maps').read_text(errors='replace')
        except OSError as exc:
            raise TelemetryValidationError(
                f'mapping_maps_unreadable:{exc}') from exc
    def _resolve_mapping(self, initial=False):
        res=resolve_telemetry_mapping(
            self.fd,self._read_maps(),
            expected_name=getattr(self,'expected_name','') or None)
        if res['base'] is None:
            raise TelemetryValidationError(
                f"telemetry_mapping_{res['selection']}:{res['candidates']}")
        changed = (self.base != res['base'])
        self.base=res['base']; self.name=res['name']
        self.map_line=res['map_line']; self._last_map_check=time.time()
        if initial or not getattr(self,'expected_name',''):
            self.expected_name=self.name
        if not initial:
            print(f'telemetry re-resolved base={hex(self.base)} '
                  f'name={self.name!r} selection={res["selection"]}',flush=True)
        return changed
    def _mapping_present(self):
        try:
            maps_text=Path(f'/proc/{self.pid}/maps').read_text(errors='replace')
        except OSError:
            return False
        for entry in _parse_proc_maps(maps_text):
            if (entry['start']==self.base and
                    entry['size']==TELEMETRY_SIZE and
                    'w' in entry['perms']):
                return True
        return False
    def _decode(self, d):
        lap,=struct.unpack_from('<i',d,4)
        pos=struct.unpack_from('<3f',d,140); vel=struct.unpack_from('<3f',d,152)
        o=struct.unpack_from('<9f',d,176)
        gear,=struct.unpack_from('<i',d,240); rpm,=struct.unpack_from('<f',d,244)
        thr,brk,steer,clutch=struct.unpack_from('<4f',d,260)
        speed=math.sqrt(sum(v*v for v in vel))
        yaw=math.degrees(math.atan2(o[2],o[0]))
        return dict(lap=lap,pos=pos,speed=speed,yaw=yaw,gear=gear,rpm=rpm,thr=thr,brk=brk,steer=steer,clutch=clutch)
    def read(self):
        now=time.time()
        last_check=getattr(self,'_last_map_check',0.0)
        if now - last_check >= 2.0:
            if not self._mapping_present():
                self._resolve_mapping()
            else:
                self._last_map_check=now
        try:
            d=os.pread(self.fd,TELEMETRY_SIZE,self.base)
        except OSError:
            self._resolve_mapping()
            d=os.pread(self.fd,TELEMETRY_SIZE,self.base)
        name=telemetry_mapping_name(d)
        expected=getattr(self,'expected_name','') or getattr(self,'name','')
        if expected and name != expected:
            self._resolve_mapping()
            d=os.pread(self.fd,TELEMETRY_SIZE,self.base)
            name=telemetry_mapping_name(d)
            if expected and name != expected:
                raise TelemetryValidationError(
                    f'mapping_identity_changed:expected={expected!r},'
                    f'got={name!r}')
        sample=self._decode(d)
        last=getattr(self,'_last_sample',None)
        last_t=getattr(self,'_last_sample_time',None)
        dt=(now-last_t) if last_t is not None else None
        if last is not None and dt is not None and dt > 0:
            sample['vy']=(sample['pos'][1]-last['pos'][1])/dt
        else:
            sample['vy']=0.0
        surface=getattr(self,'_surface_validator',None)
        if surface is not None:
            sproblems=surface.check(sample,now)
            if sproblems:
                raise TelemetryValidationError(
                    'off_surface_free_fall:'+','.join(sproblems),
                    reason='off_surface_free_fall')
        problems=telemetry_sanity_problems(sample,prev=last,dt=dt)
        if problems:
            if not self._mapping_present():
                self._resolve_mapping()
                try:
                    d=os.pread(self.fd,TELEMETRY_SIZE,self.base)
                except OSError as exc:
                    raise TelemetryValidationError(
                        f'mapping_read_failed_after_resolve:{exc}') from exc
                if telemetry_mapping_name(d) != expected:
                    raise TelemetryValidationError(
                        'mapping_identity_changed_after_resolve')
                sample=self._decode(d)
                problems=telemetry_sanity_problems(sample)
                if problems:
                    raise TelemetryValidationError(
                        'telemetry_invalid_after_resolve:'+','.join(problems))
            else:
                raise TelemetryValidationError(
                    'telemetry_invalid:'+','.join(problems))
        win=getattr(self,'_window_validator',None)
        if win is not None:
            wproblems=win.check(sample,now)
            if wproblems:
                if all('frozen_position' in w for w in wproblems):
                    # Position frozen at speed: let the main loop's unstick
                    # recovery handle it instead of aborting the session.
                    self.frozen=True
                else:
                    raise TelemetryValidationError(
                        'telemetry_invalid:'+','.join(wproblems))
        self._last_sample=sample; self._last_sample_time=now
        self._read_count=getattr(self,'_read_count',0)+1
        if self._read_count % 100 == 0:
            print(f'telemetry check base={hex(self.base)} name={name!r} '
                  f'samples={self._read_count} valid',flush=True)
        return sample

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
    def curvature_ahead(self, chain_name, k, metres):
        chain = self.main if chain_name == 'main' else self.pit
        return path_curvature_ahead(
            chain, k, metres, closed=(chain_name == 'main'))

    def min_width_ahead(self, chain_name, k, metres, side):
        chain = self.main if chain_name == 'main' else self.pit
        return path_min_width_ahead(
            chain, k, metres, side, closed=(chain_name == 'main'))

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

# ---------- Pure controller / recovery helpers ----------
MAIN_LOW_SPEED_STEER_CUT = 3.0

def scale_speed_profile(profile, scale=1.0):
    """Scale a per-waypoint speed cap profile (never below a crawl speed)."""
    try:
        scale = float(scale)
    except (TypeError, ValueError):
        scale = 1.0
    scale = max(0.1, min(2.0, scale))
    return [max(1.0, float(v) * scale) for v in profile]


def apply_cap_window(profile, k, radius, factor):
    """Scale one local window of a speed-cap profile around waypoint k."""
    try:
        k = int(k); radius = int(radius); factor = float(factor)
    except (TypeError, ValueError):
        return list(profile)
    if not profile or radius < 0 or not (0.1 <= factor <= 1.0):
        return list(profile)
    out = [float(v) for v in profile]
    n = len(out)
    for i in range(k - radius, k + radius + 1):
        out[i % n] = max(1.0, out[i % n] * factor)
    return out


def parse_cap_window(spec):
    """Parse ``k:radius:factor`` (e.g. ``98:10:0.55``); None when malformed."""
    if not spec:
        return None
    parts = str(spec).split(':')
    if len(parts) != 3:
        return None
    try:
        return int(parts[0]), int(parts[1]), float(parts[2])
    except ValueError:
        return None


def decide_phase_duties(phase, speed, cap, cmd, gear, rpm,
                        low_speed=MAIN_LOW_SPEED_STEER_CUT,
                        near_edge=False, off_lane=False):
    """Pure phase pedal/clutch decision (extracted from the drive loop).

    High-speed behavior is preserved: in main, large steering demand cuts
    throttle and slips/clutches (spin protection). At low speed/standstill a
    saturated steering demand must NOT starve throttle forever, or steering
    can never create yaw authority (cell4b deadlock); allow modest throttle and
    controlled clutch slip instead.

    Corridor-aware safety (2026-12-23): when near/off the lane AND moving
    faster than 3 m/s, never accelerate into the edge; force throttle 0 and
    brake, and suppress the low-rpm anti-stall guard.  At standstill/crawl
    (speed <= 3 m/s) keep throttle/clutch recovery alive so an off-line car
    can steer back to the lane instead of braking into an engine stall.
    """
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
        if abs(cmd)>0.45:
            if speed < low_speed:
                # Low-speed pit/merge saturated-steering escape: avoid
                # throttle starvation and allow modest clutch slip to align.
                thr=max(thr,0.35); clu=max(clu,0.35); brk=0.0
            else:
                clu=max(clu,0.55); thr=0.0
    else: # main / main-like
        if speed<cap-1.0 and abs(cmd)<0.30: thr=0.85
        elif speed<cap-1.0: thr=0.35
        if speed>cap+1.0: brk=0.6
        if abs(cmd)>0.5:
            if speed < low_speed:
                # Low-speed deadlock escape: keep modest throttle and
                # controlled slip so the car can move/steer.
                thr=max(thr,0.35)
                clu=max(clu,0.35)
            else:
                clu=max(clu,0.5); thr=0.0
    corridor_cut = (off_lane or near_edge) and float(speed) > 3.0
    if corridor_cut:
        thr = 0.0
        brk = max(brk, 0.45)
    if gear>=1 and rpm<1300:
        if corridor_cut:
            clu=max(clu,0.9); thr=0.0
        else:
            clu=0.9; thr=max(thr,0.6); brk=0.0
    return {'thr':thr,'brk':brk,'clu':clu}


def plan_unstick_recovery(unstick_count, current_pose, last_recovery_pose,
                          current_k, last_recovery_k, cmd):
    """Bounded progress-aware recovery plan (pure helper).

    If the previous recovery returned to essentially the same pose/waypoint,
    abort with a structured reason instead of repeating identical UNSTICKs.
    Otherwise vary reverse duration and add a small steering offset after a
    prior recovery so the retry pose differs.
    """
    if last_recovery_pose is not None:
        disp=math.hypot(current_pose[0]-last_recovery_pose[0],
                        current_pose[1]-last_recovery_pose[1])
        same_k=(last_recovery_k is not None and
                abs(int(current_k)-int(last_recovery_k))<=1)
        # Give one varied retry before declaring the recovery ineffective.
        if disp < 1.5 and same_k and unstick_count >= 2:
            return {'abort':True,'reason':'no_progress_after_unstick',
                    'reverse_seconds':0.0,'steer':0.0}
    steer=0.0
    if unstick_count > 0 and abs(cmd) > 0.05:
        base = -0.45 if cmd > 0 else 0.45
        steer = base if unstick_count % 2 == 1 else -base
    return {'abort':False,'reason':None,
            'reverse_seconds':3.0+0.5*min(unstick_count,2),
            'steer':steer}


def unstick_limit_exhausted(wedge_elapsed, unstick_count, limit=3,
                            wedge_threshold=4.0):
    """True when wedge persists after the recovery cycle limit is reached."""
    return (float(wedge_elapsed) > float(wedge_threshold) and
            int(unstick_count) >= int(limit))


# ---------- Corridor / narrow-track / 3D-log pure helpers ----------
PIT_CORRIDOR_MARGIN = 1.5
PIT_CORRIDOR_WIDE_MARGIN = 2.5
MAIN_CORRIDOR_MARGIN = 2.0
CORRIDOR_OFF_LANE_DEBOUNCE = 0.35
CORRIDOR_OFF_LANE_MIN_READS = 3
TIGHT_TURN_CURVATURE = 0.055
NARROW_WIDTH_THRESHOLD = 1.3
TELEMETRY_CSV_HEADER = (
    't,phase,gear,rpm,speed,x,z,yaw,steer,thr,brk,clutch,cmd,lat,cap,y,vy,'
    'it_thr,it_brk,it_clu\n'
)


def path_curvature_ahead(chain, k, metres, *, closed=False):
    """Absolute heading change per metre along the next ``metres`` path."""
    n = len(chain)
    if n < 2 or metres <= 0:
        return 0.0
    total = 0.0
    dist = 0.0
    j = int(k) % n
    steps = n if closed else n - 1
    for _ in range(steps + 1):
        nj = (j + 1) % n if closed else min(j + 1, n - 1)
        if nj == j:
            break
        seg = math.hypot(chain[nj].x - chain[j].x,
                         chain[nj].z - chain[j].z)
        if seg <= 1e-9:
            break
        a1 = Track.yaw_of(chain[j].hx, chain[j].hz)
        a2 = Track.yaw_of(chain[nj].hx, chain[nj].hz)
        total += abs(math.radians(Track.wrap(a2 - a1)))
        dist += seg
        j = nj
        if dist >= metres:
            break
    return total / dist if dist > 1e-6 else 0.0


def path_min_width_ahead(chain, k, metres, side, *, closed=False):
    """Minimum positive AIW half-width on ``side`` along the next ``metres``."""
    n = len(chain)
    if n == 0:
        return 0.0
    vals = []
    dist = 0.0
    j = int(k) % n
    steps = n if closed else n - 1
    for _ in range(steps + 1):
        w = chain[j]
        v = float(w.left if side == 'left' else w.right)
        if v > 0:
            vals.append(v)
        if dist >= metres:
            break
        nj = (j + 1) % n if closed else min(j + 1, n - 1)
        if nj == j:
            break
        seg = math.hypot(chain[nj].x - chain[j].x,
                         chain[nj].z - chain[j].z)
        if seg <= 1e-9:
            break
        dist += seg
        j = nj
    return min(vals) if vals else 0.0


def curvature_aware_lookahead(base_look, curvature, *, min_look=4.0, max_look=30.0):
    """Shorten the pursuit lookahead in tight corners, lengthen on straights."""
    try:
        base = float(base_look); k = max(0.0, float(curvature))
    except (TypeError, ValueError):
        return float(base_look)
    look = base / (1.0 + 8.0 * k)
    return max(float(min_look), min(float(max_look), look))


def frozen_event_update(state, frozen, pos, moved_threshold=1.0):
    """Track frozen-position events and whether the car later moved.

    Returns a new state dict with ``events``, ``unresolved`` (events not yet
    followed by >threshold movement), ``pose`` of the latest event, and
    ``new_event`` for this update. Acceptance passes must report
    ``unresolved == 0``.
    """
    events = int(state.get('events', 0))
    unresolved = int(state.get('unresolved', 0))
    pose = state.get('pose')
    moved = pose is not None and math.hypot(pos[0] - pose[0], pos[1] - pose[1]) > moved_threshold
    new_event = False
    if frozen:
        if pose is None or moved:
            events += 1
            unresolved += 1
            pose = (pos[0], pos[1])
            new_event = True
    elif pose is not None and moved:
        unresolved = 0
        pose = None
    return {'events': events, 'unresolved': unresolved, 'pose': pose,
            'new_event': new_event}


def wedge_condition(phase, rpm, speed, frozen):
    """True when the car should run unstick recovery.

    A sustained frozen position at speed is a wedge even though wheel speed
    is high; the original speed-only rule missed exactly that case.
    """
    return (phase in ('box', 'pit', 'main', 'merge', 'merge_main')
            and float(rpm) > 800
            and (float(speed) < 0.4 or bool(frozen)))


def steer_x_for_cmd(cmd, screen_width, margin=10):
    """Map steering command [-1, 1] to absolute X pointer coordinate.

    ``cmd = 0`` is screen center, ``-1``/``+1`` map to ``margin`` and
    ``screen_width - margin``.  Works on 640x480, 1280x1024, etc.
    """
    try:
        c = float(cmd)
    except (TypeError, ValueError):
        c = 0.0
    c = max(-1.0, min(1.0, c))
    w = float(screen_width)
    if w <= 1.0:
        return 0
    m = max(0.0, min(float(margin), (w - 1.0) / 2.0))
    half = w / 2.0
    x = half + c * (half - m)
    return int(round(max(0.0, min(w - 1.0, x))))


def corridor_state(phase, left, right, lat, *, margin=None):
    """Signed lateral corridor state against AIW left/right half-widths."""
    lat = float(lat)
    left = max(0.0, float(left))
    right = max(0.0, float(right))
    side = 'left' if lat >= 0.0 else 'right'
    half = left if side == 'left' else right
    if margin is None:
        if phase in ('pit', 'merge', 'merge_main'):
            # 2026-12-18: stock pit lanes can be strongly asymmetric (Anderstorp
            # wp149 left 3.72/right 1.88); live 20 Hz E1-4 telemetry reached
            # excess 1.64 m while still on the valid stock pit curve. Scale
            # the margin with mean lane width so wide stock pit lanes
            # tolerate outer-arc transients, while narrow turns (Velopark
            # wp253 mean width 1.46 m) keep the tight 1.5 m guard.
            avg_width = 0.5 * (left + right)
            margin = max(PIT_CORRIDOR_MARGIN,
                         min(PIT_CORRIDOR_WIDE_MARGIN, avg_width))
        elif phase == 'box':
            margin = None
        else:
            margin = MAIN_CORRIDOR_MARGIN
    if phase == 'box' or half <= 0.0 or margin is None:
        excess = abs(lat) - half if half > 0 else 0.0
        ratio = abs(lat) / half if half > 0 else 0.0
        return {
            'enabled': False, 'side': side, 'half_width': half,
            'margin': margin, 'excess': excess, 'ratio': ratio,
            'off_lane': False, 'near_edge': False,
        }
    margin = float(margin)
    excess = abs(lat) - half
    ratio = abs(lat) / half
    near_edge_threshold = -1.0 if phase in ('box', 'merge', 'pit') else -0.5
    near_edge = excess > near_edge_threshold
    return {
        'enabled': True, 'side': side, 'half_width': half,
        'margin': margin, 'excess': float(excess), 'ratio': float(ratio),
        'off_lane': bool(excess > margin),
        'near_edge': bool(near_edge),
    }


def corridor_steering_command(base_cmd, lat, half_width, near_edge):
    """Counter-steer toward the centerline when near/over an edge.

    Kinematics (Track.yaw_of + Track.lateral): returning to the centerline
    from ``lat > 0`` requires a positive steering command and from ``lat < 0``
    requires a negative one, i.e. the desired return command has the same
    sign as ``lat``.  Only add correction when the base command is neutral or
    steering away from the centerline; leave an already-correct command alone.
    """
    cmd = max(-1.0, min(1.0, float(base_cmd)))
    if not near_edge or half_width is None or half_width <= 0.0:
        return cmd
    lat = float(lat)
    if lat == 0.0:
        return cmd
    corr = max(-1.0, min(1.0, 0.8 * (lat / float(half_width))))
    if cmd * lat <= 0.0:
        cmd = max(-1.0, min(1.0, cmd + corr))
    return cmd


def narrow_path_lookahead(phase, speed, curvature, min_width=None):
    """Lookahead for pit/merge/box with tight-turn/narrow-width reduction."""
    speed = float(speed)
    base = 6.0 + 0.8 * speed if phase == 'box' else 8.0 + 1.2 * speed
    if phase not in ('box', 'merge', 'pit'):
        return base
    look = base
    curv = float(curvature or 0.0)
    if curv > TIGHT_TURN_CURVATURE:
        look = min(look, max(3.0, 0.60 / max(curv, 1e-4)))
    if min_width is not None and 0.0 < float(min_width) < NARROW_WIDTH_THRESHOLD:
        look = min(look, max(3.0, 1.8 + 0.9 * float(min_width)))
    return max(3.0, look)


def pit_corner_speed_cap(base_cap, curvature, min_width=None):
    """Lower pit/merge corner cap by curvature and remaining side width."""
    curv = float(curvature or 0.0)
    base = float(base_cap)
    if curv <= TIGHT_TURN_CURVATURE:
        return base
    curve_cap = math.sqrt(2.0 / max(curv, 1e-4))
    width_cap = base
    if min_width is not None and float(min_width) > 0.0:
        width_cap = max(3.0, 2.5 + 1.0 * float(min_width))
    return min(base, curve_cap, width_cap)


class OffLaneDebouncer:
    """Require sustained off-lane across multiple reads (~0.35s)."""
    def __init__(self, min_duration=CORRIDOR_OFF_LANE_DEBOUNCE,
                 min_reads=CORRIDOR_OFF_LANE_MIN_READS):
        self.min_duration = float(min_duration)
        self.min_reads = int(min_reads)
        self._since = None
        self._reads = 0

    def reset(self):
        self._since = None
        self._reads = 0

    def check(self, off_lane, now):
        if not off_lane:
            self.reset()
            return False
        now = float(now)
        if self._since is None:
            self._since = now
            self._reads = 1
        else:
            self._reads += 1
        return (self._reads >= self.min_reads and
                (now - self._since) >= self.min_duration)


def off_track_corridor_failure(phase, k, x, z, lat, left, right):
    """Return structured off-lane failure line, or None when still in lane."""
    st = corridor_state(phase, left, right, lat)
    if not st['off_lane']:
        return None
    return (
        f"FAILURE reason=off_track_corridor phase={phase} "
        f"pos=({x:.1f},{z:.1f}) k={k} side={st['side']} "
        f"lat={float(lat):.2f} half_width={st['half_width']:.2f} "
        f"excess={st['excess']:.2f} margin={st['margin']:.1f}"
    )


def format_telemetry_log_row(now_val, sample, phase, cmd, lat, cap, intended=None):
    """Format one CSV row including 3D y and derived vertical speed vy.

    ``intended`` is the (thr, brk, clu) duty decision behind the pulsed
    pedals: the sampled columns are game-reported pedal states (~0.5 Hz)
    while the harness pulses at 20 Hz, so intent is needed to tell pulse
    sampling apart from an actual override.
    """
    row = (
        f"{now_val:.2f},{phase},{sample['gear']},{sample['rpm']:.0f},"
        f"{sample['speed']:.2f},{sample['pos'][0]:.2f},"
        f"{sample['pos'][2]:.2f},{sample['yaw']:.1f},"
        f"{sample['steer']:.2f},{sample['thr']:.2f},"
        f"{sample['brk']:.2f},{sample['clutch']:.2f},{cmd:.2f},"
        f"{lat:.2f},{cap:.1f},{sample['pos'][1]:.2f},"
        f"{sample.get('vy', 0.0):.2f}"
    )
    if intended is not None:
        thr, brk, clu = intended
        row += f",{thr:.2f},{brk:.2f},{clu:.2f}"
    return row + "\n"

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


def _plr_scalar(text, key):
    m = re.search(r'^\s*' + re.escape(key) + r'="([^"]*)"', text, re.M)
    return m.group(1) if m else None


def _replace_plr_scalar(text, key, value):
    pat = re.compile(r'^(\s*' + re.escape(key) + r'=")[^"]*(")', re.M)
    new, count = pat.subn(lambda m: m.group(1) + value + m.group(2), text)
    if count != 1:
        raise ValueError(f'PLR key {key!r} expected 1 occurrence, found {count}')
    return new


def historical_plr_preset():
    """Documented historical driving preset (status-handoff/runtime-setup)."""
    return {
        'Basic Controls': '1',
        'Shift Mode': '0',
        'Auto Clutch': '0',
        'Mouse Steering': '1',
        'Mouse Throttle': '1',
        'No AI Control': '0',
    }


def plr_profile_summary(plr_path):
    """Key driving-profile fields for run evidence (None when unreadable)."""
    try:
        text = Path(plr_path).read_bytes().decode('latin1')
    except OSError:
        return None
    return {key: _plr_scalar(text, key) for key in
            ('Basic Controls', 'No AI Control', 'Vehicle File', 'Track File')}


def build_scratch_plr(source_path, dest_path, *, track=None, aiw=None,
                      car=None, preset=None, backup_path=None):
    """Build a scratch PLR copy from documented preset/values; return diff."""
    import hashlib, json, shutil
    src = Path(source_path)
    raw = src.read_bytes()
    text = raw.decode('latin1')
    new = text
    values = {}
    if preset:
        values.update({str(k): str(v) for k, v in preset.items()})
    if track is not None:
        values['Track File'] = str(track)
    if aiw is not None:
        values['AI Database File'] = str(aiw)
    if car is not None:
        values['Vehicle File'] = str(car)
        values['Reserved Vehicle File'] = str(car)
    for key, value in values.items():
        new = _replace_plr_scalar(new, key, value)
    if backup_path is not None:
        shutil.copy2(src, backup_path)
    dst = Path(dest_path)
    dst.write_bytes(new.encode('latin1'))
    changes = []
    for old_line, new_line in zip(text.splitlines(), new.splitlines()):
        if old_line != new_line:
            changes.append({'old': old_line, 'new': new_line})
    return {
        'source': str(src), 'dest': str(dst),
        'backup': str(backup_path) if backup_path is not None else None,
        'source_sha256': hashlib.sha256(raw).hexdigest(),
        'dest_sha256': hashlib.sha256(new.encode('latin1')).hexdigest(),
        'changed_lines': len(changes), 'diff': changes,
    }


def validate_plr_profile(plr_path, aiw_path=None, expected_car=None,
                         expected_preset=None, expected_sha256=None):
    """Return list of PLR/profile validation problems (empty = OK)."""
    problems = []
    try:
        raw=Path(plr_path).read_bytes()
        text = raw.decode('latin1')
    except OSError as exc:
        return [f'plr_unreadable:{exc}']
    if expected_sha256 is not None:
        import hashlib
        actual=hashlib.sha256(raw).hexdigest()
        if actual != str(expected_sha256).lower():
            problems.append(
                f'hash:sha256={actual} expected={expected_sha256}')
    bindings = _read_plr_bindings(plr_path)
    required = {
        'Shift Up': 34, 'Shift Down': 36, 'First Gear': 33,
        'Clutch In': 16, 'Ignition': 17, 'Starter': 31,
    }
    for label, expected_dik in required.items():
        dik = bindings.get(label)
        if dik is None:
            problems.append(f'binding_missing:{label}')
        elif dik != expected_dik or _plr_dik_to_x_keycode(dik) is None:
            problems.append(
                f'binding_mismatch:{label}:dik={dik},expected={expected_dik}')
    if aiw_path is not None:
        track = _plr_scalar(text, 'Track File')
        aidb = _plr_scalar(text, 'AI Database File')
        def parts(value):
            return tuple(part.lower() for part in str(value).replace('\\', '/').split('/')
                         if part and part != '.')

        aiw_parts = parts(aiw_path)
        # An absolute sandbox AIW has extra leading directories; a relative
        # argument may specify only the location and filename.
        if 'gamedata' in aiw_parts:
            aiw_parts = aiw_parts[aiw_parts.index('gamedata'):]
        elif Path(aiw_path).is_absolute():
            # Retained package roots need not be installed under GameData yet.
            aiw_parts = aiw_parts[-1:]
        aidb_parts = parts(aidb or '')
        track_parts = parts(track or '')
        if not aidb_parts or not aiw_parts or aidb_parts[-len(aiw_parts):] != aiw_parts:
            problems.append(
                f'layout:AI Database File={aidb!r} != AIW {str(aiw_path)!r}')
        if not track_parts or not aidb_parts or track_parts[:-1] != aidb_parts[:-1]:
            problems.append(
                f'layout:Track File={track!r} not in AIW location {aidb!r}')
        elif Path(aiw_path).is_file():
            # With a real sandbox AIW, verify the selected TRK actually exists.
            location = Path(aiw_path).parent
            if not any(p.is_file() and p.name.lower() == track_parts[-1]
                       for p in location.iterdir()):
                problems.append(
                    f'layout:Track File={track!r} missing beside AIW {str(aiw_path)!r}')
    if expected_car is not None:
        car = _plr_scalar(text, 'Vehicle File')
        exp_name = Path(str(expected_car)).name.lower()
        exp_full = str(expected_car).replace('\\', '/').lower()
        car_norm = (car or '').replace('\\', '/')
        ok = bool(car) and (
            Path(car_norm).name.lower() == exp_name or
            car_norm.lower() == exp_full)
        if not ok:
            problems.append(
                f'car:Vehicle File={car!r} does not match {expected_car!r}')
    if expected_preset:
        for key, expected in expected_preset.items():
            actual = _plr_scalar(text, key)
            if actual is None or actual.strip() != str(expected):
                problems.append(
                    f'preset:{key}={actual!r} expected {expected!r}')
    return problems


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
def screen_size():
    """Return current X display (width, height) via XGetGeometry on root."""
    _init_x()
    X11.XDefaultRootWindow.argtypes=[ctypes.c_void_p]
    X11.XDefaultRootWindow.restype=ctypes.c_ulong
    X11.XGetGeometry.argtypes=[ctypes.c_void_p,ctypes.c_ulong,ctypes.POINTER(ctypes.c_ulong),ctypes.POINTER(ctypes.c_int),ctypes.POINTER(ctypes.c_int),ctypes.POINTER(ctypes.c_uint),ctypes.POINTER(ctypes.c_uint),ctypes.POINTER(ctypes.c_uint),ctypes.POINTER(ctypes.c_uint)]
    X11.XGetGeometry.restype=ctypes.c_int
    root=X11.XDefaultRootWindow(_disp)
    rr=ctypes.c_ulong(); rx=ctypes.c_int(); ry=ctypes.c_int()
    w=ctypes.c_uint(); h=ctypes.c_uint(); bw=ctypes.c_uint(); dp=ctypes.c_uint()
    if X11.XGetGeometry(_disp,root,ctypes.byref(rr),ctypes.byref(rx),ctypes.byref(ry),
                        ctypes.byref(w),ctypes.byref(h),ctypes.byref(bw),ctypes.byref(dp)):
        if w.value>0 and h.value>0:
            return int(w.value),int(h.value)
    return 640,480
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
    ap.add_argument('--pid',type=int,default=None,help='explicit owned GTR2.exe PID (default: first same-UID GTR2.exe)')
    ap.add_argument('--speed-scale',type=float,default=1.0,help='scale the corner speed-cap profile (default 1.0; <1 slows down)')
    ap.add_argument('--cap-window',default=None,help='targeted local speed cap k:radius:factor (e.g. 98:10:0.55)')
    ap.add_argument('--plr-preset',choices=('historical','none'),default='historical',
                    help='require the documented keyboard/mouse driving preset (default historical)')
    ap.add_argument('--car',default=None,help='expected Vehicle File for PLR validation')
    ap.add_argument('--start-main',action='store_true',help='skip pit/merge/box and start on main lap (useful for pitless AIW or main-start baseline)')
    args=ap.parse_args()
    # 2026-12-21 Step 3: make controller tuning identifiable in run evidence.
    print(f"harness params: speed_scale={args.speed_scale} "
          f"cap_window={args.cap_window} "
          f"frozen_window={TelemetryWindowValidator().window_s}", flush=True)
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
    if Path(args.plr).is_file():
        summary = plr_profile_summary(args.plr)
        if summary:
            print('PLR profile: ' + ' '.join(
                f'{k}={v!r}' for k, v in summary.items()), flush=True)
        preset = (historical_plr_preset()
                  if args.plr_preset == 'historical' else None)
        plr_problems=validate_plr_profile(args.plr, aiw_path=args.aiw,
                                          expected_car=args.car,
                                          expected_preset=preset)
        if plr_problems:
            for p in plr_problems:
                print(f'PLR validation: {p}', flush=True)
            fatal=[p for p in plr_problems
                   if p.startswith(('layout:', 'preset:', 'car:'))]
            if fatal:
                print('FAILURE reason=plr_profile_mismatch detail=' + '; '.join(fatal), flush=True)
                return
        else:
            print('PLR validation: OK', flush=True)
    _init_x()
    _sx,_sy=screen_size()
    print(f'display screen={_sx}x{_sy} steer_cmd0_x={steer_x_for_cmd(0.0,_sx)}',flush=True)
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
    prof=scale_speed_profile(track.speed_profile(),args.speed_scale)
    _capwin=parse_cap_window(args.cap_window)
    if _capwin:
        prof=apply_cap_window(prof,*_capwin)
        print(f'local cap window k={_capwin[0]} radius={_capwin[1]} factor={_capwin[2]}',flush=True)
    print(f'main={len(track.main)} pit={len(track.pit)} lap={track.lap:.0f}',flush=True)
    try:
        telem=Telem(args.pid)
    except TelemetryValidationError as exc:
        reason=getattr(exc,'reason','telemetry_invalid')
        print(f'FAILURE reason={reason} phase=setup detail={exc}',flush=True)
        return
    print(f'telem base={hex(telem.base)} name={telem.name!r}',flush=True)
    focus_top(); time.sleep(0.3)
    logf=open(args.log,'w'); logf.write(TELEMETRY_CSV_HEADER); logf.flush()
    t0=time.time()
    def now(): return time.time()-t0
    def log(phase,t,cmd,lat,cap,intended=None):
        logf.write(format_telemetry_log_row(now(),t,phase,cmd,lat,cap,intended)); logf.flush()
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
        _sw,_sh=screen_size()
        warp_mouse(_sw//2,_sh//2)
        keys_flush()
    def _read_or_fail(where):
        try:
            return telem.read()
        except TelemetryValidationError as exc:
            reason=getattr(exc,'reason','telemetry_invalid')
            print(f'FAILURE reason={reason} phase={where} detail={exc}',flush=True)
            try: release_all()
            except Exception: pass
            try: logf.close()
            except Exception: pass
            print(f'done phase={where} t={now():.1f}',flush=True)
            raise SystemExit(0)
    t=_read_or_fail('setup'); upd_yawrate(t['yaw'],0.02)
    print(f"start gear={t['gear']} rpm={t['rpm']:.0f} yaw={t['yaw']:.1f} pos={t['pos']}",flush=True)
    if t['rpm']<400:
        # Cockpit spawns can be engine-off: clutch + ignition + starter.
        print('engine off; attempting in-car start (clutch+ignition+starter)',flush=True)
        set_key('q',True); keys_flush(); time.sleep(0.25)
        set_key('w',True); keys_flush(); time.sleep(0.15)
        set_key('w',False); keys_flush(); time.sleep(0.1)
        set_key('s',True); keys_flush(); time.sleep(1.2)
        set_key('s',False); keys_flush(); time.sleep(0.2)
        set_key('q',False); keys_flush(); time.sleep(0.8)
        t=_read_or_fail('engine_start'); upd_yawrate(t['yaw'],0.02)
        print(f"after start attempt rpm={t['rpm']:.0f} gear={t['gear']}",flush=True)
    if t['rpm']<400:
        print('ABORT: engine not running at start (need fresh DRIVE spawn)',flush=True); return
    pitless = (not track.pit) or bool(getattr(args,'start_main',False))
    if not track.pit:
        print('pitless AIW: skipping pit/merge preload, starting on main',flush=True)
    elif getattr(args,'start_main',False):
        print('--start-main: skipping pit/merge/box, starting on main',flush=True)
    # PRELOAD steering before gear step: pick pit-stop target, hold toward it 3s clean (stationary, neutral)
    _pang=-20.0
    if not pitless:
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
    _sw,_sh=screen_size()
    warp_mouse(_sw//2,_sh//2); keys_flush()
    # gear step (pulsed clutch + single presses), keep clutch pulsed at end for preload pause
    if t['gear']!=1 and t['rpm']>400:
        for attempt in range(8):
            tick=time.time()
            while time.time()-tick<0.5:
                apply_pedals(0,0,0.9); time.sleep(0.02)
            # prefer direct first-gear key when in neutral; fallback to shift up/down
            if t['gear']==0:
                shift_press('f')
            else:
                shift_press('g' if t['gear']<1 else 'j')
            # release clutch gradually with throttle to avoid stall
            tick=time.time()
            while time.time()-tick<0.8:
                apply_pedals(0.45,0,0.6); time.sleep(0.02)
            tick=time.time()
            while time.time()-tick<0.4:
                apply_pedals(0.25,0,0.2); time.sleep(0.02)
            set_key('q',False); keys_flush()
            time.sleep(0.3)
            t=_read_or_fail('gear_step'); upd_yawrate(t['yaw'],0.02)
            print(f'gear attempt {attempt}: gear={t["gear"]} rpm={t["rpm"]:.0f}',flush=True)
            if t['rpm']<400:
                print('gear step stalled; attempting restart and continuing',flush=True)
                # try to restart engine (clutch in, ignition, starter)
                set_key('q',True); keys_flush(); time.sleep(0.2)
                apply_pedals(0.0,0,1.0); time.sleep(0.2)
                set_key('w',True); keys_flush(); time.sleep(0.1)
                set_key('s',True); keys_flush(); time.sleep(1.0)
                set_key('s',False); set_key('w',False); keys_flush()
                time.sleep(0.4)
                # keep clutch in and give gentle throttle to catch
                apply_pedals(0.35,0,0.9); time.sleep(0.8)
                set_key('q',False); keys_flush()
                t=_read_or_fail('gear_step_restart'); upd_yawrate(t['yaw'],0.02)
                print(f'after restart attempt rpm={t["rpm"]:.0f} gear={t["gear"]}',flush=True)
                if t['gear']==1 and t['rpm']>400: break
                continue
            if t['gear']==1: break
    # steering state (steady holds)
    st={'L':(_preload_side=='Left'),'R':(_preload_side=='Right'),'Lt':time.time(),'Rt':time.time()}
    def apply_steer(cmd,t):
        # mouse steering is positional: pointer x offset from center = steer command
        _sw,_sh=screen_size()
        x=steer_x_for_cmd(cmd,_sw)
        warp_mouse(x,_sh//2)
        keys_flush()
    # box setup
    t=_read_or_fail('box_setup')
    main_k=track.nearest(track.main,t['pos'][0],t['pos'][2])
    if pitless:
        pit_k=None
        merge_main_t=0.0
        box_target=None; box_heading=t['yaw']
        wide=0.0; box_stop_lat=0.0
    else:
        pit_k=track.nearest(track.pit,t['pos'][0],t['pos'][2])
        merge_main_t=0.0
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
    if pitless:
        phase='main'; start_lap=t['lap']
        print(f'pitless start: phase=main lap={start_lap} main_k={main_k}',flush=True)
    else:
        phase='box'; start_lap=None
    merging=False; last_log=0.0; last_shift_t=0.0; stall_t=0.0; stall_retry=[False]; bonus_done=[False]; wedge_t=[0.0]; unsticks=[0]
    frozen_state={'events':0,'unresolved':0,'pose':None}
    import atexit as _atexit
    _atexit.register(lambda: print(f"FROZEN_EVENTS={frozen_state['events']} UNRESOLVED={frozen_state['unresolved']}", flush=True))
    last_unstick_pose=[None]; last_unstick_k=[None]; cmd=0.0
    prev_cmd=[0.0]
    corr_debounce=OffLaneDebouncer(); off_lane_warned=[False]
    print(f'preload done steer={_read_or_fail("preload").get("steer",0.0):.2f} phase={phase}',flush=True)
    try:
        while now()<args.seconds:
            loop_t=time.time()
            t=telem.read(); upd_yawrate(t['yaw'],0.05)
            x,z=t['pos'][0],t['pos'][2]; speed=t['speed']
            if not pitless:
                pit_k=track.nearest(track.pit,x,z,near=pit_k,window=80)
            main_k=track.nearest(track.main,x,z,near=main_k,window=80)
            lat_pit=track.lateral(track.pit[pit_k],x,z) if not pitless else 0.0
            if t['rpm']<400 and speed<0.2:
                stall_t+=0.05
                if stall_t>2.0 and stall_t < 8.0 and not stall_retry[0]:
                    stall_retry[0]=True
                    # try restart once per stall episode (clutch in, ignition+starter)
                    set_key('q',True); keys_flush(); time.sleep(0.1)
                    set_key('w',True); keys_flush(); time.sleep(0.05)
                    set_key('s',True); keys_flush(); time.sleep(0.6)
                    set_key('s',False); set_key('w',False); keys_flush()
                    apply_pedals(0.2,0,0.8); time.sleep(0.3)
                    set_key('q',False); keys_flush()
                    t=_read_or_fail('stall_restart'); upd_yawrate(t['yaw'],0.02)
                    x,z=t['pos'][0],t['pos'][2]; speed=t['speed']
                if stall_t>10.0:
                    print(f't={now():.1f} ABORT stalled phase={phase}',flush=True)
                    print(f'FAILURE reason=stalled phase={phase} pos=({x:.1f},{z:.1f})',flush=True); break
            else:
                stall_t=0.0; stall_retry[0]=False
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
                phase='merge_main'; merge_main_t=now()
                print(f't={now():.1f} pit exit -> main merge (lap={t["lap"]})',flush=True)
            if phase=='merge_main':
                _w=track.main[main_k]
                _lat=track.lateral(_w,x,z)
                _half=_w.left if _lat>=0 else _w.right
                if abs(_lat)<=max(3.0,0.5*max(0.0,_half)) or now()-merge_main_t>15.0:
                    phase='main'; start_lap=t['lap']
                    print(f't={now():.1f} merged to main lap={start_lap} lat={_lat:.1f}',flush=True)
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
            _frozen=getattr(telem,'frozen',False); telem.frozen=False
            frozen_state=frozen_event_update(frozen_state,_frozen,(x,z))
            if frozen_state['new_event']:
                print(f't={now():.1f} FROZEN_EVENT #{frozen_state["events"]} phase={phase} k={main_k} pos=({x:.1f},{z:.1f})',flush=True)
            if wedge_condition(phase,t['rpm'],speed,_frozen):
                wedge_t[0]+=0.05
            else:
                wedge_t[0]=0.0
            if unstick_limit_exhausted(wedge_t[0],unsticks[0]):
                print(f"FAILURE reason=unstick_limit_exhausted phase={phase} "
                      f"pos=({x:.1f},{z:.1f}) k={main_k} unsticks={unsticks[0]}",
                      flush=True)
                break
            if wedge_t[0]>4.0 and unsticks[0]<3:
                plan=plan_unstick_recovery(unsticks[0],(x,z),last_unstick_pose[0],
                                           main_k,last_unstick_k[0],cmd)
                if plan['abort']:
                    print(f"FAILURE reason={plan['reason']} phase={phase} "
                          f"pos=({x:.1f},{z:.1f}) k={main_k} unsticks={unsticks[0]}",flush=True)
                    break
                unsticks[0]+=1; wedge_t[0]=0.0
                last_unstick_pose[0]=(x,z); last_unstick_k[0]=main_k
                print(f't={now():.1f} UNSTICK #{unsticks[0]} at ({x:.0f},{z:.0f}) gear={t["gear"]} '
                      f'reverse={plan["reverse_seconds"]:.1f}s steer={plan["steer"]:.2f}',flush=True)
                release_all()
                st['L']=st['R']=False
                apply_steer(plan['steer'],t)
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
                while time.time()-stt<plan['reverse_seconds']: apply_pedals(0.5,0,0.55); time.sleep(0.02)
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
                chain_name='main'; k=main_k
                cap=min(prof[main_k],8.0) if phase=='merge_main' else prof[main_k]
            # Corridor state at the current waypoint; box spawn is off the pit
            # centerline by design, so box uses its dedicated box_target logic.
            w_here=(track.pit if chain_name=='pit' else track.main)[k]
            lat_here=lat_pit if chain_name=='pit' else track.lateral(w_here,x,z)
            corr=corridor_state(phase,w_here.left,w_here.right,lat_here)
            if corr['off_lane']:
                if phase=='merge_main':
                    if not off_lane_warned[0]:
                        off_lane_warned[0]=True
                        print(f"t={now():.1f} merge_main off_lane lat={lat_here:.2f} half_width={corr['half_width']:.2f}",flush=True)
                elif corr_debounce.check(True,now()):
                    fail_line=off_track_corridor_failure(
                        phase,k,x,z,lat_here,w_here.left,w_here.right)
                    print(f"t={now():.1f} {fail_line}",flush=True)
                    break
                if not off_lane_warned[0]:
                    off_lane_warned[0]=True
                    print(f"t={now():.1f} off_lane_transient phase={phase} "
                          f"k={k} lat={lat_here:.2f} "
                          f"half_width={corr['half_width']:.2f} "
                          f"margin={corr['margin']:.1f}",flush=True)
            else:
                corr_debounce.reset()
                off_lane_warned[0]=False
            # Narrow/tight-turn following: reduce lookahead and corner cap by
            # curvature/width ahead only for pit/merge/box (main profile stays
            # unchanged; E1/E4 archived pit curvature stays below threshold).
            base_look=6.0+0.8*speed if phase=='box' else 8.0+1.2*speed
            if phase in ('main','merge_main'):
                look=curvature_aware_lookahead(base_look,track.curvature_ahead(chain_name,k,25.0))
            elif phase in ('box','merge','pit'):
                curvature=track.curvature_ahead(chain_name,k,base_look)
                side=corr['side'] if corr['enabled'] else (
                    'left' if lat_here>=0 else 'right')
                min_width=track.min_width_ahead(
                    chain_name,k,max(12.0,base_look),side)
                look=narrow_path_lookahead(phase,speed,curvature,min_width)
                cap=pit_corner_speed_cap(cap,curvature,min_width)
            else:
                look=base_look
            # pursuit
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
            if phase in ('box','merge'):
                cmd=max(-1.0,min(1.0,cmd*1.5))
            elif phase == 'pit':
                cmd=max(-1.0,min(1.0,cmd*1.1))
            if corr['enabled'] and corr['near_edge']:
                cmd=corridor_steering_command(
                    cmd,lat_here,corr['half_width'],True)
                cap=min(cap,max(5.0,cap*0.7))
            if phase in ('box','merge','pit'):
                # rate-limit steering to reduce oscillation in narrow pit
                max_delta = 0.06
                delta = cmd - prev_cmd[0]
                if delta > max_delta: cmd = prev_cmd[0] + max_delta
                elif delta < -max_delta: cmd = prev_cmd[0] - max_delta
            prev_cmd[0] = cmd
            # duties: pure phase decision (existing logic + low-speed deadlock escape)
            duties=decide_phase_duties(phase,speed,cap,cmd,t['gear'],t['rpm'],
                                       near_edge=bool(corr.get('near_edge')),
                                       off_lane=bool(corr.get('off_lane')))
            thr=duties['thr']; brk=duties['brk']; clu=duties['clu']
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
            apply_pedals(thr,brk,clu)
            apply_steer(cmd,t)
            if now()-last_log>2.0:
                last_log=now(); log(phase,t,cmd,lat_pit if phase!='main' else track.lateral(track.main[main_k],x,z),cap,intended=(thr,brk,clu))
                print(f't={now():.1f} {phase} gear={t["gear"]} rpm={t["rpm"]:.0f} v={speed:.2f} pos=({x:.1f},{z:.1f}) yaw={t["yaw"]:.1f} cmd={cmd:.2f} steer={t["steer"]:.2f} thr={t["thr"]:.2f}',flush=True)
            elapsed=time.time()-loop_t
            if elapsed<0.02: time.sleep(0.02-elapsed)
    except TelemetryValidationError as exc:
        reason=getattr(exc,'reason','telemetry_invalid')
        print(f'FAILURE reason={reason} detail={exc}',flush=True)
    finally:
        release_all()
        if args.exit_game:
            try: exit_game(telem)
            except Exception as e: print(f'exit_game failed: {e}',flush=True)
        logf.close()
        print(f'done phase={phase} t={now():.1f}',flush=True)

if __name__=='__main__':
    main()

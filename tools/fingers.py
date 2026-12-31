#!/usr/bin/env python3
"""A Wayland compositor with nothing but a touchscreen, for tools/fingers: it has one window fill a made-up
tablet, puts fingers on it as it is told, shows a keyboard on the screen while text is typed, and
saves pictures. It knows as much of the protocol as Strata uses.

Commands come as lines on the socket `fingers` in XDG_RUNTIME_DIR; each is answered when it is done.
"""
import array, ctypes, mmap, os, select, shlex, socket, struct, sys, time

RUN = os.environ['XDG_RUNTIME_DIR']
if len(sys.argv) > 1:
    s = socket.socket(socket.AF_UNIX); s.connect(f'{RUN}/fingers'); s.sendall((shlex.join(sys.argv[1:]) + '\n').encode()); s.recv(16)
    sys.exit()

from PIL import Image, ImageDraw

W, H = (int(v) for v in os.environ.get('SIZE', '1024x768').split('x'))
SCALE = float(os.environ.get('SCALE', '2'))
FLOATS = os.environ.get('FLOATS', '') == '1'
KEYBOARD = os.environ.get('OSK', '1') == '1'

GLOBALS = [('wl_compositor', 4), ('wl_shm', 1), ('wl_output', 2), ('wl_seat', 7), ('wl_data_device_manager', 3), ('xdg_wm_base', 6),
           ('wp_viewporter', 1), ('wp_fractional_scale_manager_v1', 1), ('zwp_text_input_manager_v3', 1)]
# Requests by interface: their names and arguments (u i f number, s text, o object, n:INTERFACE new one, h descriptor, b what bind has).
R = {
    'wl_display': [('sync', 'n:wl_callback'), ('get_registry', 'n:wl_registry')],
    'wl_registry': [('bind', 'b')],
    'wl_compositor': [('create_surface', 'n:wl_surface'), ('create_region', 'n:wl_region')],
    'wl_region': [('destroy', ''), ('add', 'iiii'), ('subtract', 'iiii')],
    'wl_shm': [('create_pool', 'n:wl_shm_pool h i')],
    'wl_shm_pool': [('create_buffer', 'n:wl_buffer iiiiu'), ('destroy', ''), ('resize', 'i')],
    'wl_buffer': [('destroy', '')],
    'wl_surface': [('destroy', ''), ('attach', 'oii'), ('damage', 'iiii'), ('frame', 'n:wl_callback'), ('set_opaque_region', 'o'), ('set_input_region', 'o'),
                   ('commit', ''), ('set_buffer_transform', 'i'), ('set_buffer_scale', 'i'), ('damage_buffer', 'iiii'), ('offset', 'ii')],
    'wl_output': [('release', '')],
    'wl_seat': [('get_pointer', 'n:wl_pointer'), ('get_keyboard', 'n:wl_keyboard'), ('get_touch', 'n:wl_touch'), ('release', '')],
    'wl_pointer': [('set_cursor', 'uoii'), ('release', '')], 'wl_keyboard': [('release', '')], 'wl_touch': [('release', '')],
    'wl_data_device_manager': [('create_data_source', 'n:wl_data_source'), ('get_data_device', 'n:wl_data_device o')],
    'wl_data_source': [('offer', 's'), ('destroy', ''), ('set_actions', 'u')],
    'wl_data_device': [('start_drag', 'ooou'), ('set_selection', 'ou'), ('release', '')],
    'wl_data_offer': [('accept', 'us'), ('receive', 'sh'), ('destroy', ''), ('finish', ''), ('set_actions', 'uu')],
    'xdg_wm_base': [('destroy', ''), ('create_positioner', 'n:xdg_positioner'), ('get_xdg_surface', 'n:xdg_surface o'), ('pong', 'u')],
    'xdg_surface': [('destroy', ''), ('get_toplevel', 'n:xdg_toplevel'), ('get_popup', 'n:xdg_popup oo'), ('set_window_geometry', 'iiii'), ('ack_configure', 'u')],
    'xdg_toplevel': [('destroy', ''), ('set_parent', 'o'), ('set_title', 's'), ('set_app_id', 's'), ('show_window_menu', 'ouii'), ('move', 'ou'), ('resize', 'ouu'),
                     ('set_max_size', 'ii'), ('set_min_size', 'ii'), ('set_maximized', ''), ('unset_maximized', ''), ('set_fullscreen', 'o'), ('unset_fullscreen', ''), ('set_minimized', '')],
    'wp_viewporter': [('destroy', ''), ('get_viewport', 'n:wp_viewport o')],
    'wp_viewport': [('destroy', ''), ('set_source', 'ffff'), ('set_destination', 'ii')],
    'wp_fractional_scale_manager_v1': [('destroy', ''), ('get_fractional_scale', 'n:wp_fractional_scale_v1 o')],
    'wp_fractional_scale_v1': [('destroy', '')],
    'zwp_text_input_manager_v3': [('destroy', ''), ('get_text_input', 'n:zwp_text_input_v3 o')],
    'zwp_text_input_v3': [('destroy', ''), ('enable', ''), ('disable', ''), ('set_surrounding_text', 'sii'), ('set_text_change_cause', 'u'), ('set_content_type', 'uu'),
                          ('set_cursor_rectangle', 'iiii'), ('commit', '')],
}


def pad(b): return b + bytes(-len(b) % 4)
def text(s): b = s.encode() + b'\0'; return struct.pack('<I', len(b)) + pad(b)
def now(): return int(time.monotonic() * 1000) & 0xffffffff


class Thing:
    def __init__(self, who, kind, id=0): self.who, self.kind, self.id = who, kind, id


class Client:
    """One connection: its objects by number, and what is read and not whole yet."""
    def __init__(self, server, sock):
        self.server, self.sock, self.inbox, self.fds, self.gone, self.output = server, sock, b'', [], False, None
        self.all = {1: Thing(self, 'wl_display', 1)}
        self.next = 0xff000000

    def make(self, id, kind): t = Thing(self, kind, id); self.all[id] = t; return t
    def own(self, kind): self.next += 1; return self.make(self.next - 1, kind)

    def send(self, thing, op, form='', *args, fd=None):
        if self.gone or self.all.get(thing.id) is not thing: return
        body = b''
        for f, a in zip(form, args):
            if f == 's': body += text(a)
            elif f == 'a': body += struct.pack('<I', len(a)) + pad(a)
            elif f == 'f': body += struct.pack('<i', int(round(a * 256)))
            elif f == 'i': body += struct.pack('<i', a)
            else: body += struct.pack('<I', a.id if isinstance(a, Thing) else a or 0)
        m = struct.pack('<II', thing.id, (len(body) + 8) << 16 | op) + body
        try:
            if fd is None: self.sock.sendall(m)
            else: self.sock.sendmsg([m], [(socket.SOL_SOCKET, socket.SCM_RIGHTS, array.array('i', [fd]))])
        except OSError: self.gone = True

    def drop(self, thing):
        if self.all.get(thing.id) is not thing: return
        if thing.id < 0xff000000: self.send(self.all[1], 1, 'u', thing.id)
        del self.all[thing.id]

    def read(self):
        try: data, more, _, _ = self.sock.recvmsg(1 << 16, 4096)
        except OSError: data, more = b'', []
        for level, kind, d in more:
            if level == socket.SOL_SOCKET and kind == socket.SCM_RIGHTS: self.fds += array.array('i', d[:len(d) // 4 * 4]).tolist()
        if not data: self.gone = True; return
        self.inbox += data
        while len(self.inbox) >= 8:
            id, head = struct.unpack_from('<II', self.inbox)
            size, op = head >> 16, head & 0xffff
            if len(self.inbox) < size: break
            body, self.inbox = self.inbox[8:size], self.inbox[size:]
            t = self.all.get(id)
            if t is None: continue
            name, form = R[t.kind][op]
            a = self.args(form, body)
            f = getattr(self.server, f'{t.kind}_{name}', None)
            if f: f(self, t, *a)
            elif name in ('destroy', 'release'): self.drop(t)

    def args(self, form, m):
        out, at = [], 0
        def word(f='<I'):
            nonlocal at
            v = struct.unpack_from(f, m, at)[0]; at += 4; return v
        def string():
            nonlocal at
            n = word(); s = m[at:at + max(n - 1, 0)].decode(errors='replace'); at += (n + 3) // 4 * 4; return s
        for part in form.split():
            if part.startswith('n:'): out.append(self.make(word(), part[2:])); continue
            for f in part:
                if f == 'b': word(); kind = string(); word(); out.append(self.make(word(), kind))
                elif f == 's': out.append(string())
                elif f == 'h': out.append(self.fds.pop(0))
                elif f == 'o': out.append(self.all.get(word()))
                elif f == 'f': out.append(word('<i') / 256)
                elif f == 'i': out.append(word('<i'))
                else: out.append(word())
        return out


class Server:
    LISTS = ('touches', 'pointers', 'keyboards', 'devices', 'inputs', 'seats', 'frames')

    def __init__(self):
        self.w, self.h, self.serial, self.caps = W, H, 1, 4
        self.clients, self.windows = [], []
        for name in self.LISTS: setattr(self, name, [])
        self.down, self.drag, self.selection, self.osk, self.commits = {}, None, None, False, []
        self.tick, self.keymap, self.waiting, self.done = 0.0, None, [], False
        self.way, self.ctl = socket.socket(socket.AF_UNIX), socket.socket(socket.AF_UNIX)
        self.way.bind(f'{RUN}/wayland-0'); self.way.listen(8)
        self.ctl.bind(f'{RUN}/fingers'); self.ctl.listen(8)

    def say(self, *what): print(*what, flush=True)
    def new_serial(self): self.serial += 1; return self.serial

    # ---- what programs ask for

    def wl_display_sync(self, c, t, cb): c.send(cb, 0, 'u', self.new_serial()); c.drop(cb)
    def wl_display_get_registry(self, c, t, r):
        for n, (name, version) in enumerate(GLOBALS): c.send(r, 0, 'usu', n + 1, name, version)

    def wl_registry_bind(self, c, t, o):
        if o.kind == 'wl_shm':
            for f in (0, 1): c.send(o, 0, 'u', f)
        elif o.kind == 'wl_seat': self.seats.append(o); c.send(o, 0, 'u', self.caps); c.send(o, 1, 's', 'seat0')
        elif o.kind == 'wl_output': c.output = o; self.tell_output(o)

    def tell_output(self, o):
        o.who.send(o, 0, 'iiiiissi', 0, 0, 197, 148, 0, 'made up', 'tablet', 0)
        o.who.send(o, 1, 'uiii', 3, int(self.w * SCALE), int(self.h * SCALE), 60000)
        o.who.send(o, 3, 'i', max(int(SCALE + 0.99), 1)); o.who.send(o, 2)

    def wl_shm_create_pool(self, c, t, pool, fd, size): pool.fd, pool.map = fd, mmap.mmap(fd, size, mmap.MAP_SHARED, mmap.PROT_READ)
    def wl_shm_pool_resize(self, c, t, size): t.map = mmap.mmap(t.fd, size, mmap.MAP_SHARED, mmap.PROT_READ)
    def wl_shm_pool_destroy(self, c, t): os.close(t.fd); c.drop(t)
    def wl_shm_pool_create_buffer(self, c, t, b, at, w, h, stride, form): b.at, b.w, b.h, b.stride, b.form, b.map = at, w, h, stride, form, t.map

    def wl_compositor_create_surface(self, c, t, s): s.new, s.shown, s.role, s.calls, s.view, s.scale = 0, None, None, [], None, 1
    def wl_surface_attach(self, c, t, b, x, y): t.new = b
    def wl_surface_frame(self, c, t, cb): t.calls.append(cb)
    def wl_surface_set_buffer_scale(self, c, t, n): t.scale = n
    def wl_surface_commit(self, c, t):
        self.frames += t.calls; t.calls = []
        if t.role and not t.role.told: self.configure(t.role)
        if t.new == 0: return
        # A buffer is given back when the next one is there, as one that a screen reads from.
        if t.shown and t.shown is not t.new: c.send(t.shown, 0)
        t.shown, t.new = t.new, 0
        if t.role:
            self.commits.append(time.monotonic())
            if t.role not in self.windows and t.shown: self.windows.append(t.role); self.focus()
    def wl_surface_destroy(self, c, t): self.windows = [w for w in self.windows if w.surface is not t]; c.drop(t); self.focus()

    def xdg_wm_base_get_xdg_surface(self, c, t, x, s): x.surface = s
    def xdg_surface_get_toplevel(self, c, t, top): top.xdg, top.surface, top.told, top.title, t.surface.role = t, t.surface, False, '', top
    def xdg_toplevel_set_title(self, c, t, s): t.title = s
    def xdg_toplevel_destroy(self, c, t): self.windows = [w for w in self.windows if w is not t]; c.drop(t); self.focus()
    def configure(self, top):
        c = top.who; top.told = True
        states = struct.pack('<I', 4) if FLOATS else struct.pack('<II', 1, 4)
        c.send(top, 0, 'iia', self.w, self.h - (self.osk_high() if self.osk else 0), states); c.send(top.xdg, 0, 'u', self.new_serial())
    # As high as the one of a tablet of this size.
    def osk_high(self): return min(int(self.h * 0.46), 352) if self.w > self.h else min(int(self.h * 0.3), 264)

    def wp_viewporter_get_viewport(self, c, t, v, s): v.surface, s.view = s, None
    def wp_viewport_set_destination(self, c, t, w, h): t.surface.view = (w, h)
    def wp_fractional_scale_manager_v1_get_fractional_scale(self, c, t, f, s): c.send(f, 0, 'u', int(SCALE * 120))

    def wl_seat_get_touch(self, c, t, o): self.touches.append(o)
    def wl_seat_get_pointer(self, c, t, o): self.pointers.append(o)
    def wl_seat_get_keyboard(self, c, t, o):
        self.keyboards.append(o)
        fd, size = self.keys_fd(); c.send(o, 0, 'uu', 1, size, fd=fd); os.close(fd)
        if self.windows and self.windows[-1].who is c: c.send(o, 1, 'uoa', self.new_serial(), self.windows[-1].surface, b'')

    # ---- typing

    def zwp_text_input_manager_v3_get_text_input(self, c, t, i, seat): i.on = i.wants = False; i.count, i.inside = 0, None; self.inputs.append(i); self.focus()
    def zwp_text_input_v3_enable(self, c, t): t.wants = True
    def zwp_text_input_v3_disable(self, c, t): t.wants = False
    def zwp_text_input_v3_commit(self, c, t):
        t.count += 1
        if t.wants != t.on: t.on = t.wants; self.show_keys(t.on)
    def show_keys(self, on):
        if on == self.osk: return
        self.osk = on
        self.say('keyboard shown' if on else 'keyboard gone')
        if KEYBOARD:
            for w in self.windows: self.configure(w)

    # ---- clipboard and dragging

    def wl_data_device_manager_create_data_source(self, c, t, s): s.kinds, s.actions = [], 1
    def wl_data_source_offer(self, c, t, kind): t.kinds.append(kind)
    def wl_data_source_set_actions(self, c, t, n): t.actions = n
    def wl_data_source_destroy(self, c, t):
        if self.selection is t: self.selection = None
        c.drop(t)
    def wl_data_device_manager_get_data_device(self, c, t, d, seat): self.devices.append(d); self.tell_selection(d)
    def wl_data_device_set_selection(self, c, t, s, serial):
        if self.selection and self.selection is not s: self.selection.who.send(self.selection, 2)
        self.selection = s
        for d in self.devices: self.tell_selection(d)
    def offer(self, d, source):
        o = d.who.own('wl_data_offer'); o.source, o.action, o.taken = source, 0, ''
        d.who.send(d, 0, 'o', o)
        for k in source.kinds: d.who.send(o, 0, 's', k)
        return o
    def tell_selection(self, d): d.who.send(d, 5, 'o', self.offer(d, self.selection) if self.selection else None)
    def wl_data_offer_receive(self, c, t, kind, fd): t.source.who.send(t.source, 1, 's', kind, fd=fd); os.close(fd)
    def wl_data_offer_accept(self, c, t, serial, kind): t.taken = kind; t.source.who.send(t.source, 0, 's', kind)
    def wl_data_offer_set_actions(self, c, t, all, wish):
        can = all & t.source.actions
        t.action = wish if wish & can else can & -can
        c.send(t, 2, 'u', t.action); t.source.who.send(t.source, 5, 'u', t.action)
    def wl_data_offer_finish(self, c, t): t.source.who.send(t.source, 4)
    def wl_data_device_start_drag(self, c, t, source, origin, icon, serial):
        if not self.down or source is None: self.say('a drag without a finger'); return
        d = self.drag = Thing(c, 'drag')
        d.source, d.icon, d.device, d.finger = source, icon, t, next(iter(self.down))
        d.x, d.y = self.down[d.finger]
        d.offer = self.offer(t, source); c.send(d.offer, 1, 'u', source.actions)
        c.send(t, 1, 'uoffo', self.new_serial(), self.windows[-1].surface, d.x, d.y, d.offer)
        self.say('drag begins')

    # ---- the seat

    def focus(self):
        top = self.windows[-1] if self.windows else None
        for i in self.inputs:
            to = top if top and i.who is top.who else None
            if to and i.inside is not to: i.who.send(i, 0, 'o', to.surface)
            i.inside = to
        for k in self.keyboards:
            if top and k.who is top.who: k.who.send(k, 1, 'uoa', self.new_serial(), top.surface, b'')
        if top is None: self.osk = False

    def have(self, cap):
        if self.caps & cap: return
        self.caps |= cap
        for s in self.seats: s.who.send(s, 0, 'u', self.caps)
        self.pump(0.15)

    def under(self): return [t for t in self.touches if self.windows and t.who is self.windows[-1].who]
    def put(self, id, x, y):
        self.down[id] = (x, y)
        for t in self.under(): t.who.send(t, 0, 'uuoiff', self.new_serial(), now(), self.windows[-1].surface, id, x, y); t.who.send(t, 3)
    def shift(self, places):
        self.down.update(places)
        d = self.drag
        if d and d.finger in places: d.x, d.y = places[d.finger]; d.who.send(d.device, 3, 'uff', now(), d.x, d.y); return
        for t in self.under():
            for id, (x, y) in places.items(): t.who.send(t, 2, 'uiff', now(), id, x, y)
            t.who.send(t, 3)
    def lift(self, id):
        self.down.pop(id, None)
        d = self.drag
        if d and d.finger == id:
            # As in wlroots, the window hears no more of the finger that drags, not even that it is gone.
            self.drag = None
            if d.offer.taken and d.offer.action: d.who.send(d.source, 3); d.who.send(d.device, 4); self.say('dropped')
            else: d.who.send(d.device, 2); d.who.send(d.source, 2); self.say('drag given up')
            return
        for t in self.under(): t.who.send(t, 1, 'uui', self.new_serial(), now(), id); t.who.send(t, 3)

    def keys_fd(self):
        if self.keymap is None:
            x = ctypes.CDLL('libxkbcommon.so.0')
            for f in ('xkb_context_new', 'xkb_keymap_new_from_names', 'xkb_keymap_get_as_string'): getattr(x, f).restype = ctypes.c_void_p
            ctx = ctypes.c_void_p(x.xkb_context_new(0)); names = (ctypes.c_char_p * 5)(b'evdev', b'pc105', b'us', None, None)
            m = ctypes.c_void_p(x.xkb_keymap_new_from_names(ctx, names, 0)); self.keymap = ctypes.string_at(x.xkb_keymap_get_as_string(m, 1)) + b'\0'
        fd = os.memfd_create('keys'); os.write(fd, self.keymap); return fd, len(self.keymap)

    KEYS = {'Escape': 1, 'BackSpace': 14, 'Tab': 15, 'Return': 28, 'space': 57, 'F1': 59, 'F2': 60, 'F5': 63, 'Up': 103, 'Left': 105, 'Right': 106, 'Down': 108, 'Delete': 111,
            'comma': 51, 'period': 52, 'slash': 53, **{c: 16 + i for i, c in enumerate('qwertyuiop')}, **{c: 30 + i for i, c in enumerate('asdfghjkl')},
            **{c: 44 + i for i, c in enumerate('zxcvbnm')}, **{c: 2 + i for i, c in enumerate('1234567890')}}
    def key(self, name):
        self.have(2)
        *held, k = name.split('+'); mods = sum({'shift': 1, 'ctrl': 4, 'alt': 8}[m] for m in held)
        for b in self.keyboards:
            c = b.who
            c.send(b, 4, 'uuuuu', self.new_serial(), mods, 0, 0, 0)
            for on in (1, 0): c.send(b, 3, 'uuuu', self.new_serial(), now(), self.KEYS[k], on)
            c.send(b, 4, 'uuuuu', self.new_serial(), 0, 0, 0, 0)

    # ---- commands

    def glide(self, x, y, to_x, to_y, ms):
        """The first finger moves as a screen tells it: 60 times a second."""
        n = max(int(ms / 16), 1)
        for i in range(1, n + 1): self.shift({0: (x + (to_x - x) * i / n, y + (to_y - y) * i / n)}); self.pump(0.016)

    def command(self, line):
        name, *a = shlex.split(line)
        n = a if name in ('txt', 'key', 'shot', 'size') else [float(v) for v in a]
        def or_else(i, v): return n[i] if len(n) > i else v
        if name == 'tap':
            for _ in range(int(or_else(2, 1))): self.put(0, *n[:2]); self.pump(0.07); self.lift(0); self.pump(0.08)
            self.pump(0.04)
        elif name == 'hold': self.put(0, *n[:2]); self.pump(or_else(2, 700) / 1000); self.lift(0); self.pump(0.12)
        elif name == 'press': self.put(0, *n[:2]); self.pump(0.05)
        elif name == 'go': self.glide(*self.down[0], n[0], n[1], or_else(2, 250))
        elif name == 'lift': self.lift(0); self.pump(0.12)
        elif name == 'swipe': self.put(0, *n[:2]); self.glide(*n[:4], or_else(4, 160)); self.lift(0); self.pump(0.05)
        elif name == 'pan': self.put(0, *n[:2]); self.glide(*n[:4], or_else(4, 400)); self.pump(0.15); self.lift(0); self.pump(0.1)
        elif name == 'carry': self.put(0, *n[:2]); self.pump(0.7); self.glide(*n[:4], or_else(4, 500)); self.pump(0.3); self.lift(0); self.pump(0.3)
        elif name == 'pinch':
            x, y, wide, to = n[:4]; self.put(0, x - wide / 2, y); self.pump(0.02); self.put(1, x + wide / 2, y)
            for i in range(1, 26): w = wide + (to - wide) * i / 25; self.shift({0: (x - w / 2, y), 1: (x + w / 2, y)}); self.pump(0.016)
            self.lift(1); self.lift(0); self.pump(0.1)
        elif name == 'wait': self.pump(n[0])
        elif name == 'key':
            for k in a: self.key(k); self.pump(0.12)
        elif name == 'txt':
            i = next((i for i in self.inputs if i.on), None)
            if i is None: self.say('nothing is typed in')
            else:
                for ch in a[0]: i.who.send(i, 3, 's', ch); i.who.send(i, 5, 'u', i.count); self.pump(0.03)
        elif name == 'click':
            self.have(1)
            for p in self.pointers:
                c = p.who; c.send(p, 0, 'uoff', self.new_serial(), self.windows[-1].surface, n[0], n[1]); c.send(p, 5)
                for s in (1, 0): c.send(p, 3, 'uuuu', self.new_serial(), now(), 0x110 + int(or_else(2, 0)), s); c.send(p, 5)
            self.pump(0.2)
        elif name == 'size':
            self.w, self.h = (int(v) for v in a[0].split('x'))
            for c in self.clients:
                if c.output: self.tell_output(c.output)
            for w in self.windows: self.configure(w)
            self.pump(0.4)
        elif name == 'pace':
            t = self.commits; gaps = sorted(round((b - a) * 1000) for a, b in zip(t, t[1:]) if b - a < 0.25)
            if gaps: self.say(f'{len(t)} pictures; {gaps[len(gaps) // 2]} ms from one to the next, {gaps[len(gaps) * 95 // 100]} at 95 %, {gaps[-1]} at most')
            self.commits = []
        elif name == 'shot': self.shot(a[0])
        elif name == 'windows': [self.say('window', w.title) for w in self.windows]
        elif name == 'end': self.done = True
        else: raise ValueError('no such command')

    def picture(self, s):
        b = s.shown
        if b is None: return None
        kind, order = ('RGBA', 'BGRA') if b.form == 0 else ('RGB', 'BGRX')
        return Image.frombuffer(kind, (b.w, b.h), bytes(b.map[b.at:b.at + b.stride * b.h]), 'raw', order, b.stride, 1)

    def shot(self, path):
        full = Image.new('RGB', (int(self.w * SCALE), int(self.h * SCALE)))
        for w in self.windows:
            p = self.picture(w.surface)
            if p is None: continue
            wide, high = w.surface.view or (p.width / w.surface.scale, p.height / w.surface.scale)
            size = (round(wide * SCALE), round(high * SCALE))
            full.paste((p if size == p.size else p.resize(size)).convert('RGB'), (0, 0))
        d = ImageDraw.Draw(full, 'RGBA')
        if self.osk and KEYBOARD:
            top = (self.h - self.osk_high()) * SCALE
            kw, kh = full.width / 10, (full.height - top) / 4
            d.rectangle((0, top, full.width, full.height), fill=(60, 62, 70))
            for r in range(4):
                for k in range(10): d.rounded_rectangle((k * kw + 6, top + r * kh + 6, k * kw + kw - 6, top + r * kh + kh - 6), 10, fill=(95, 98, 110))
        if self.drag and self.drag.icon and self.drag.icon.shown:
            p = self.picture(self.drag.icon); full.paste(p, (int(self.drag.x * SCALE), int(self.drag.y * SCALE)), p if p.mode == 'RGBA' else None)
        r = 11 * SCALE
        for x, y in self.down.values(): d.ellipse((x * SCALE - r, y * SCALE - r, x * SCALE + r, y * SCALE + r), fill=(255, 80, 160, 90), outline=(255, 80, 160, 255), width=3)
        full.save(path)

    # ---- the loop

    def pump(self, seconds):
        end = time.monotonic() + seconds
        while True:
            t = time.monotonic()
            if t >= self.tick + 1 / 60:
                self.tick = t; calls, self.frames = self.frames, []
                for cb in calls: cb.who.send(cb, 0, 'u', now()); cb.who.drop(cb)
            left = end - t
            if left <= 0: return
            wait = min(left, max(self.tick + 1 / 60 - t, 0)) if self.frames else left
            for s in select.select([self.way, self.ctl] + [c.sock for c in self.clients], [], [], wait)[0]:
                if s is self.way: self.clients.append(Client(self, s.accept()[0]))
                elif s is self.ctl: self.waiting.append(s.accept()[0])
                else:
                    for c in self.clients:
                        if c.sock is s: c.read()
            for c in [c for c in self.clients if c.gone]:
                self.clients.remove(c); c.sock.close()
                self.windows = [w for w in self.windows if w.who is not c]
                for name in self.LISTS: setattr(self, name, [t for t in getattr(self, name) if t.who is not c])
                if self.selection and self.selection.who is c: self.selection = None
                self.focus()

    def run(self):
        while not self.done:
            self.pump(0.02)
            while self.waiting:
                s = self.waiting.pop(0)
                line = s.makefile().readline().strip()
                try: self.command(line)
                except Exception as e: self.say(f'{line}: {type(e).__name__}: {e}')
                try: s.sendall(b'done\n')
                except OSError: pass
                s.close()


Server().run()

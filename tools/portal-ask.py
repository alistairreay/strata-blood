#!/usr/bin/env python3
"""Another program that wants files, for tools/portal: it asks the desktop's portal and prints the answer.

    portal-ask.py call OpenFile|SaveFile|SaveFiles [JSON of options] [--parent HANDLE] [--close SECONDS] [--backend]
    portal-ask.py gtk open|several|folder|save [--name NAME] [--quit SECONDS] [--shut SECONDS]
                      a GTK 3 window whose dialog comes from the portal; with --shut, the window goes and the program stays

Options are as in the specification; paths and names of files are text, filters [["Name", [[0, "*.png"]]]].
"""
import argparse, json, os, sys, uuid

os.environ.setdefault('GTK_USE_PORTAL', '1')
from gi.repository import Gio, GLib

TYPES = {'accept_label': 's', 'modal': 'b', 'multiple': 'b', 'directory': 'b', 'filters': 'a(sa(us))', 'current_filter': '(sa(us))', 'choices': 'a(ssa(ss)s)',
         'current_name': 's', 'current_folder': 'ay', 'current_file': 'ay', 'files': 'aay'}


def value(key, v):
    raw = lambda s: os.fsencode(s) + b'\0'
    if TYPES[key] == 'ay': v = raw(v)
    if TYPES[key] == 'aay': v = [raw(s) for s in v]
    if key == 'filters': v = [(n, [tuple(r) for r in rules]) for n, rules in v]
    if key == 'current_filter': v = (v[0], [tuple(r) for r in v[1]])
    if key == 'choices': v = [(i, l, [tuple(o) for o in options], d) for i, l, options, d in v]
    return GLib.Variant(TYPES[key], v)


def say(*all): print(*all, flush=True)


def call(a):
    bus = Gio.bus_get_sync(Gio.BusType.SESSION)
    loop = GLib.MainLoop()
    options = {k: value(k, v) for k, v in json.loads(a.options).items()}
    token = 'ask_' + uuid.uuid4().hex
    title = 'Pick something'
    path = '/org/freedesktop/portal/desktop'
    if a.backend:
        handle = f'{path}/request/1_1/{token}'
        name, interface, request = 'org.freedesktop.impl.portal.desktop.strata', 'org.freedesktop.impl.portal.FileChooser', 'org.freedesktop.impl.portal.Request'
        arguments = GLib.Variant('(osssa{sv})', (handle, '', a.parent, title, options))
    else:
        handle = f'{path}/request/{bus.get_unique_name()[1:].replace(".", "_")}/{token}'
        name, interface, request = 'org.freedesktop.portal.Desktop', 'org.freedesktop.portal.FileChooser', 'org.freedesktop.portal.Request'
        options['handle_token'] = GLib.Variant('s', token)
        arguments = GLib.Variant('(ssa{sv})', (a.parent, title, options))

    def answered(code, results): say('response', code, json.dumps(results, sort_keys=True, ensure_ascii=False)); loop.quit()
    if not a.backend: bus.signal_subscribe(None, request, 'Response', handle, None, 0, lambda c, s, p, i, m, v: answered(*v.unpack()))

    def done(b, r):
        try: v = b.call_finish(r).unpack()
        except GLib.Error as e: say('error', e.message); loop.quit(); return
        if a.backend: answered(*v)
    bus.call(name, path, interface, a.method, arguments, None, 0, 2**31 - 1, None, done)
    if a.close is not None:
        def close():
            bus.call(name, handle, request, 'Close', None, None, 0, -1, None, None)
            if not a.backend: say('closed'); GLib.timeout_add(500, loop.quit)
        GLib.timeout_add(int(a.close * 1000), close)
    loop.run()


def gtk(a):
    import gi
    gi.require_version('Gtk', '3.0')
    from gi.repository import Gtk
    w = Gtk.Window(title='The one that asks'); w.set_default_size(700, 500); w.add(Gtk.Label(label='A program that wants a file'))
    if a.shut is None: w.connect('destroy', Gtk.main_quit)
    else: GLib.timeout_add(int(a.shut * 1000), lambda: w.destroy() and False)
    w.show_all()
    how = {'open': Gtk.FileChooserAction.OPEN, 'several': Gtk.FileChooserAction.OPEN, 'folder': Gtk.FileChooserAction.SELECT_FOLDER, 'save': Gtk.FileChooserAction.SAVE}[a.what]
    d = Gtk.FileChooserNative.new('Choose for me', w, how, None, None)
    d.set_modal(True); d.set_select_multiple(a.what == 'several')
    if a.what == 'save': d.set_current_name(a.name)

    def answered(d, code):
        say('gtk', Gtk.ResponseType(code).value_nick, json.dumps(sorted(d.get_filenames()), ensure_ascii=False)); Gtk.main_quit()
    d.connect('response', answered)
    GLib.timeout_add(600, lambda: d.show() and False)
    if a.quit is not None: GLib.timeout_add(int(a.quit * 1000), Gtk.main_quit)
    Gtk.main()


p = argparse.ArgumentParser()
s = p.add_subparsers(required=True)
c = s.add_parser('call'); c.set_defaults(run=call)
c.add_argument('method'); c.add_argument('options', nargs='?', default='{}'); c.add_argument('--parent', default=''); c.add_argument('--close', type=float); c.add_argument('--backend', action='store_true')
g = s.add_parser('gtk'); g.set_defaults(run=gtk)
g.add_argument('what'); g.add_argument('--name', default='new.txt'); g.add_argument('--quit', type=float); g.add_argument('--shut', type=float)
a = p.parse_args(); a.run(a)

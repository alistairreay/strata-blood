"""A stand-in for polkit on the bus of a test: it allows everything while DIR/allow is there. Usage: polkit.py DIR"""
import os
import sys

import dbus
import dbus.mainloop.glib
import dbus.service
from gi.repository import GLib

AUTHORITY = "org.freedesktop.PolicyKit1.Authority"


class Authority(dbus.service.Object):
    @dbus.service.method(AUTHORITY, in_signature="(sa{sv})sa{ss}us", out_signature="(bba{ss})")
    def CheckAuthorization(self, subject, action, details, flags, cancel):
        with open(sys.argv[1] + "/asked-polkit", "a") as log:
            log.write(action + "\n")
        return os.path.exists(sys.argv[1] + "/allow"), False, dbus.Dictionary(signature="ss")

    @dbus.service.method("org.freedesktop.DBus.Properties", in_signature="s", out_signature="a{sv}")
    def GetAll(self, interface):
        return {"BackendName": "test", "BackendVersion": "1", "BackendFeatures": dbus.UInt32(0)}


dbus.mainloop.glib.DBusGMainLoop(set_as_default=True)
bus = dbus.bus.BusConnection(os.environ["DBUS_SESSION_BUS_ADDRESS"])
loop = GLib.MainLoop()
bus.call_on_disconnection(lambda _: loop.quit())
Authority(bus, "/org/freedesktop/PolicyKit1/Authority")
name = dbus.service.BusName("org.freedesktop.PolicyKit1", bus)
loop.run()

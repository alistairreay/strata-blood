#!/usr/bin/python3.12
"""A small UDisks2 and Secret Service for the tests of src/remote.

It has a fixed disk and an encrypted one (password "right"), and a USB stick from when DIR/plug is
made: GVfs only switches off what was plugged in while it ran. Each is a loop device, because GVfs
hides what isn't mounted from a disk. Needs root. Usage: udisks.py DIR; its images and mount points are in DIR.
DIR/sys has what /sys/class/block would say of the open encrypted disk.
`touch DIR/busy` makes unmounting fail as busy, DIR/held locking; DIR/log has one line for each call.
"""
import os, signal, subprocess, sys
import dbus, dbus.service
from dbus.mainloop.glib import DBusGMainLoop
from gi.repository import GLib

HERE = sys.argv[1]
U = "org.freedesktop.UDisks2"
ROOT = "/org/freedesktop/UDisks2"
LUKS = "01234567-89ab-cdef-0123-456789abcdef"
PROPS = "org.freedesktop.DBus.Properties"
MANAGER = "org.freedesktop.DBus.ObjectManager"
objects = {}
mounted = []
loops = {}


def log(line):
    for name, at in loops.items():
        line = line.replace(at, name)
    with open(HERE + "/log", "a") as f:
        f.write(line + "\n")


def path_bytes(p):
    return dbus.ByteArray(os.fsencode(p) + b"\0")


class Error(dbus.DBusException):
    def __init__(self, name, text):
        super().__init__(text)
        self._dbus_error_name = name


class Thing(dbus.service.Object):
    def __init__(self, bus, path, props):
        super().__init__(bus, path)
        self.path, self.props = path, props
        objects[path] = self
        if len(objects) > READY:
            top.InterfacesAdded(dbus.ObjectPath(path), props)

    def change(self, iface, **values):
        self.props[iface].update(values)
        self.PropertiesChanged(iface, values, [])

    def drop(self):
        top.InterfacesRemoved(dbus.ObjectPath(self.path), list(self.props))
        del objects[self.path]
        self.remove_from_connection()

    @dbus.service.signal(PROPS, signature="sa{sv}as")
    def PropertiesChanged(self, iface, changed, gone):
        pass

    @dbus.service.method(PROPS, in_signature="ss", out_signature="v")
    def Get(self, iface, name):
        if iface not in self.props or name not in self.props[iface]:
            raise Error("org.freedesktop.DBus.Error.InvalidArgs", "No such property")
        return self.props[iface][name]

    @dbus.service.method(PROPS, in_signature="s", out_signature="a{sv}")
    def GetAll(self, iface):
        return self.props.get(iface, {})

    def node(self):
        return os.fsdecode(bytes(self.props[U + ".Block"]["Device"])[:-1])

    @dbus.service.method(U + ".Filesystem", in_signature="a{sv}", out_signature="s")
    def Mount(self, options):
        block = self.props[U + ".Block"]
        log("mount " + self.node())
        at = "%s/media/%s" % (HERE, block["IdLabel"])
        os.makedirs(at, exist_ok=True)
        subprocess.run(["mount", self.node(), at], check=True)
        mounted.append(at)
        self.change(U + ".Filesystem", MountPoints=dbus.Array([path_bytes(at)], signature="ay"))
        return at

    @dbus.service.method(U + ".Filesystem", in_signature="a{sv}")
    def Unmount(self, options):
        log("unmount %s%s" % (self.node(), " force" if options.get("force") else ""))
        if os.path.exists(HERE + "/busy") and not options.get("force"):
            raise Error(U + ".Error.DeviceBusy", "Error unmounting %s: target is busy" % self.node())
        at = os.fsdecode(bytes(self.props[U + ".Filesystem"]["MountPoints"][0])[:-1])
        subprocess.run(["umount", at], check=True)
        mounted.remove(at)
        self.change(U + ".Filesystem", MountPoints=dbus.Array([], signature="ay"))

    @dbus.service.method(U + ".Encrypted", in_signature="sa{sv}", out_signature="o")
    def Unlock(self, passphrase, options):
        log("unlock " + self.node())
        if passphrase != "right":
            raise Error(U + ".Error.Failed", "Error unlocking %s: No key available with this passphrase." % self.node())
        # What the kernel says about the mapping.
        at = "%s/sys/%s" % (HERE, os.path.basename(loop_device("dm_0")))
        os.makedirs(at + "/dm", exist_ok=True)
        for name, text in (("dev", "7:99"), ("dm/uuid", "CRYPT-LUKS2-%s-luks" % LUKS.replace("-", ""))):
            with open("%s/%s" % (at, name), "w") as f:
                f.write(text + "\n")
        clear = block("dm_0", "SECRET", "ext4", DRIVE % "vault", backing=self.path)
        self.change(U + ".Encrypted", CleartextDevice=dbus.ObjectPath(clear.path))
        return dbus.ObjectPath(clear.path)

    @dbus.service.method(U + ".Encrypted", in_signature="a{sv}")
    def Lock(self, options):
        clear = objects[BLOCK % "dm_0"]
        if os.path.exists(HERE + "/held") or clear.props[U + ".Filesystem"]["MountPoints"]:
            raise Error(U + ".Error.Failed", "Error locking %s (%s): Failed to deactivate device: Device or resource busy" % (self.node(), clear.node()))
        log("lock " + self.node())
        objects[BLOCK % "dm_0"].drop()
        self.change(U + ".Encrypted", CleartextDevice=dbus.ObjectPath("/"))

    @dbus.service.method(U + ".Drive", in_signature="a{sv}")
    def Eject(self, options):
        mine = [o for o in objects.values() if o.props.get(U + ".Block", {}).get("Drive") == self.path]
        if any(o.props.get(U + ".Filesystem", {}).get("MountPoints") or o.props.get(U + ".Encrypted", {}).get("CleartextDevice", "/") != "/" for o in mine):
            raise Error(U + ".Error.DeviceBusy", "Error ejecting %s: Device or resource busy" % self.path)
        log("eject " + self.path)
        for o in mine:
            o.drop()
        self.change(U + ".Drive", MediaAvailable=False, Size=dbus.UInt64(0))

    @dbus.service.method(U + ".Drive", in_signature="a{sv}")
    def PowerOff(self, options):
        log("power off " + self.path)
        for o in list(objects.values()):
            if o.props.get(U + ".Block", {}).get("Drive") == self.path:
                o.drop()
        self.drop()

    @dbus.service.method(U + ".Block", in_signature="sa{sv}")
    def Format(self, kind, options):
        log("format %s %s %s" % (self.node(), kind, " ".join("%s=%s" % (k, ",".join(v) if isinstance(v, dbus.Array) else v) for k, v in sorted(options.items()))))

    @dbus.service.method(U + ".Manager", in_signature="a{sv}a{sv}", out_signature="ao")
    def ResolveDevice(self, what, options):
        found = []
        for o in objects.values():
            b = o.props.get(U + ".Block")
            if b and ("path" in what and o.node() == what["path"] or "uuid" in what and b["IdUUID"] == what["uuid"]):
                found.append(dbus.ObjectPath(o.path))
        return dbus.Array(found, signature="o")

    @dbus.service.method(U + ".Manager", in_signature="a{sv}", out_signature="ao")
    def GetBlockDevices(self, options):
        return dbus.Array([dbus.ObjectPath(p) for p in objects if "/block_devices/" in p], signature="o")


class Top(dbus.service.Object):
    @dbus.service.method(MANAGER, out_signature="a{oa{sa{sv}}}")
    def GetManagedObjects(self):
        return {dbus.ObjectPath(p): o.props for p, o in objects.items()}

    @dbus.service.signal(MANAGER, signature="oa{sa{sv}}")
    def InterfacesAdded(self, path, what):
        pass

    @dbus.service.signal(MANAGER, signature="oas")
    def InterfacesRemoved(self, path, what):
        pass


DRIVE = ROOT + "/drives/%s"
BLOCK = ROOT + "/block_devices/%s"
READY = 1000


def drive(name, model, removable, key, media=True):
    empty = dbus.Dictionary({}, signature="sv")
    Thing(system, DRIVE % name, {U + ".Drive": {
        "Vendor": "Test", "Model": model, "Revision": "", "Serial": name, "WWN": "", "Id": model, "Configuration": empty, "Media": "",
        "MediaCompatibility": dbus.Array([], signature="s"), "MediaRemovable": removable and media, "MediaAvailable": True, "MediaChangeDetected": True,
        "Size": dbus.UInt64(1 << 30), "TimeDetected": dbus.UInt64(1), "TimeMediaDetected": dbus.UInt64(1), "Optical": False, "OpticalBlank": False,
        "OpticalNumTracks": dbus.UInt32(0), "OpticalNumAudioTracks": dbus.UInt32(0), "OpticalNumDataTracks": dbus.UInt32(0), "OpticalNumSessions": dbus.UInt32(0),
        "RotationRate": dbus.Int32(0), "ConnectionBus": "usb" if removable else "", "Seat": "seat0", "Removable": removable, "Ejectable": removable,
        "SortKey": key, "CanPowerOff": removable, "SiblingId": ""}})


def loop_device(name):
    if name not in loops:
        image = HERE + "/" + name
        with open(image, "wb") as f:
            f.truncate(4 << 20)
        subprocess.run(["mkfs.ext4", "-q", image], check=True)
        loops[name] = subprocess.run(["losetup", "-f", "--show", image], check=True, capture_output=True, text=True).stdout.strip()
        os.symlink(loops[name], HERE + "/dev/" + name)
    return loops[name]


def block(name, label, kind, on, backing="/"):
    at = loop_device(name)
    crypto = kind == "crypto_LUKS"
    props = {U + ".Block": {
        "Device": path_bytes(at), "PreferredDevice": path_bytes(at), "Symlinks": dbus.Array([], signature="ay"), "DeviceNumber": dbus.UInt64(os.stat(at).st_rdev),
        "Id": name, "Size": dbus.UInt64(1 << 30), "ReadOnly": False, "Drive": dbus.ObjectPath(on), "MDRaid": dbus.ObjectPath("/"), "MDRaidMember": dbus.ObjectPath("/"),
        "IdUsage": "crypto" if crypto else "filesystem" if kind else "", "IdType": kind, "IdVersion": "2" if crypto else "", "IdLabel": label,
        "IdUUID": LUKS if crypto else "UUID-" + name if kind else "", "Configuration": dbus.Array([], signature="(sa{sv})"), "CryptoBackingDevice": dbus.ObjectPath(backing),
        "HintPartitionable": True, "HintSystem": False, "HintIgnore": False, "HintAuto": False, "HintName": "", "HintIconName": "", "HintSymbolicIconName": "",
        "UserspaceMountOptions": dbus.Array([], signature="s")}}
    if crypto:
        props[U + ".Encrypted"] = {"CleartextDevice": dbus.ObjectPath("/"), "HintEncryptionType": "luks2", "MetadataSize": dbus.UInt64(0), "ChildConfiguration": dbus.Array([], signature="(sa{sv})")}
    elif kind:
        props[U + ".Filesystem"] = {"MountPoints": dbus.Array([], signature="ay"), "Size": dbus.UInt64(1 << 30)}
    return Thing(system, BLOCK % name, props)


class Secrets(dbus.service.Object):
    """Has the password of the encrypted disk once DIR/saved exists."""

    @dbus.service.method("org.freedesktop.Secret.Service", in_signature="a{ss}", out_signature="aoao")
    def SearchItems(self, what):
        hit = os.path.exists(HERE + "/saved") and what.get("gvfs-luks-uuid") == LUKS
        found = dbus.Array(["/org/freedesktop/secrets/item/1"] if hit else [], signature="o")
        return found, dbus.Array([], signature="o")


class Item(dbus.service.Object):
    @dbus.service.method("org.freedesktop.Secret.Item", out_signature="o")
    def Delete(self):
        log("forget")
        os.remove(HERE + "/saved")
        return dbus.ObjectPath("/")


def stop(*_):
    for at in list(mounted):
        subprocess.run(["umount", at])
    for at in loops.values():
        subprocess.run(["losetup", "-d", at])
    loop.quit()


def look():
    if os.path.exists(HERE + "/plug"):
        os.remove(HERE + "/plug")
        drive("stick", "Stick", True, "01hotplug/2", media=False)
        block("sda", "PHOTOS", "vfat", DRIVE % "stick")
    if not system.get_is_connected():
        stop()  # a test that failed took the bus with it
    return True  # and Python looks at signals


DBusGMainLoop(set_as_default=True)
os.makedirs(HERE + "/dev", exist_ok=True)
system = dbus.SystemBus()
top = Top(system, ROOT)
Thing(system, ROOT + "/Manager", {U + ".Manager": {"Version": "2.10.1", "SupportedFilesystems": dbus.Array(["vfat"], signature="s"), "SupportedEncryptionTypes": dbus.Array(["luks2"], signature="s"), "DefaultEncryptionType": "luks2"}})
drive("ssd", "Fixed", False, "00coldplug/00fixed/a")
drive("vault", "Vault", True, "01hotplug/3")
block("nvme0", "DATA", "ext4", DRIVE % "ssd")
block("sdb", "", "crypto_LUKS", DRIVE % "vault")
READY = 0
secrets = Secrets(dbus.SessionBus(), "/org/freedesktop/secrets")
item = Item(dbus.SessionBus(), "/org/freedesktop/secrets/item/1")
names = [dbus.service.BusName(U, system), dbus.service.BusName("org.freedesktop.secrets", dbus.SessionBus())]
for b in (system, dbus.SessionBus()):
    b.set_exit_on_disconnect(False)  # `stop` has to clean up
loop = GLib.MainLoop()
signal.signal(signal.SIGTERM, stop)
GLib.timeout_add(100, look)
loop.run()

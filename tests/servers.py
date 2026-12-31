#!/usr/bin/python3
"""A WebDAV and an FTP server on this machine that serve one folder, for the tests of src/remote: just enough of
both for GVfs. `servers.py DIR` serves DIR/files to user "me" with the password "secret", writes the ports to DIR/ports
and what it was asked to DIR/asked. While DIR/slow exists, files arrive slowly; while DIR/stuck exists,
nothing is answered. While DIR/cut exists, the connection ends in the middle of a file; while DIR/edit exists, a file
is changed as soon as it was read. With a certificate and its key in DIR/cert.pem the first is WebDAV over HTTPS, and FTP
takes AUTH TLS."""
import base64
import http.server
import os
import shutil
import socket
import socketserver
import ssl
import sys
import threading
import time
import urllib.parse
from email.utils import formatdate
from xml.sax.saxutils import escape

DIR = sys.argv[1]
ROOT = os.path.join(DIR, "files")
USER, WORD = "me", "secret"
TLS = None
if os.path.exists(os.path.join(DIR, "cert.pem")):
    TLS = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    TLS.load_cert_chain(os.path.join(DIR, "cert.pem"))
LOG = open(os.path.join(DIR, "asked"), "a", buffering=1)


def pace():
    while os.path.exists(os.path.join(DIR, "stuck")):
        time.sleep(0.05)
    if os.path.exists(os.path.join(DIR, "slow")):
        time.sleep(0.05)


def asks(what):
    return os.path.exists(os.path.join(DIR, what))


def edited(at):
    if asks("edit"):
        with open(at, "a") as f:
            f.write("+")


class Dav(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def say(self, code, body=b"", kind="text/plain", **more):
        self.send_response(code)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Content-Type", kind)
        for k, v in more.items():
            self.send_header(k.replace("_", "-"), v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def path_of(self, uri):
        p = os.path.normpath(urllib.parse.unquote(urllib.parse.urlsplit(uri).path, errors="surrogateescape"))
        return os.path.join(ROOT, p.lstrip("/"))

    def begin(self):
        size = int(self.headers.get("Content-Length") or 0)
        at = self.path_of(self.path)
        LOG.write(f"{self.command} {self.path}\n")
        want = "Basic " + base64.b64encode(f"{USER}:{WORD}".encode()).decode()
        if self.headers.get("Authorization") != want:
            self.rfile.read(size)
            self.say(401, WWW_Authenticate='Basic realm="files"')
            return None, 0
        pace()
        return at, size

    def do_OPTIONS(self):
        if self.begin()[0]:
            self.say(200, DAV="1", Allow="OPTIONS, GET, HEAD, PUT, DELETE, PROPFIND, MKCOL, MOVE, COPY")

    def entry(self, at, uri):
        s = os.stat(at)
        folder = os.path.isdir(at)
        kind = "<D:collection/>" if folder else ""
        size = "" if folder else f"<D:getcontentlength>{s.st_size}</D:getcontentlength>"
        return (f"<D:response><D:href>{escape(uri)}</D:href><D:propstat><D:prop><D:resourcetype>{kind}</D:resourcetype>{size}"
                f"<D:getlastmodified>{formatdate(s.st_mtime, usegmt=True)}</D:getlastmodified></D:prop>"
                "<D:status>HTTP/1.1 200 OK</D:status></D:propstat></D:response>")

    def do_PROPFIND(self):
        at, size = self.begin()
        if not at:
            return
        self.rfile.read(size)
        if not os.path.exists(at):
            return self.say(404)
        uri = urllib.parse.urlsplit(self.path).path
        out = [self.entry(at, uri)]
        if self.headers.get("Depth") != "0" and os.path.isdir(at):
            for n in sorted(os.listdir(os.fsencode(at))):
                out.append(self.entry(os.path.join(at, os.fsdecode(n)), uri.rstrip("/") + "/" + urllib.parse.quote(n)))
        body = '<?xml version="1.0" encoding="utf-8"?><D:multistatus xmlns:D="DAV:">' + "".join(out) + "</D:multistatus>"
        self.say(207, body.encode(), "application/xml")

    def do_GET(self):
        at, _ = self.begin()
        if not at:
            return
        if not os.path.isfile(at):
            return self.say(404)
        size = os.path.getsize(at)
        self.send_response(200)
        self.send_header("Content-Length", str(size))
        self.end_headers()
        if self.command == "HEAD":
            return
        with open(at, "rb") as f:
            if asks("cut"):
                self.wfile.write(f.read(size // 2))
                self.wfile.flush()
                self.connection.shutdown(socket.SHUT_RDWR)
                self.close_connection = True
                return
            while d := f.read(65536):
                pace()
                self.wfile.write(d)
        edited(at)

    do_HEAD = do_GET

    def do_PUT(self):
        at, size = self.begin()
        if not at:
            return
        new = not os.path.exists(at)
        if self.headers.get("If-None-Match") == "*" and not new:
            self.rfile.read(size)
            return self.say(412)
        with open(at, "wb") as f:
            while size > 0 and (d := self.rfile.read(min(size, 65536))):
                f.write(d)
                size -= len(d)
                pace()
        self.say(201 if new else 204)

    def do_DELETE(self):
        at, _ = self.begin()
        if not at:
            return
        if os.path.isdir(at):
            shutil.rmtree(at)
        elif os.path.exists(at):
            os.unlink(at)
        else:
            return self.say(404)
        self.say(204)

    def do_MKCOL(self):
        at, _ = self.begin()
        if not at:
            return
        if os.path.exists(at):
            return self.say(405)
        os.mkdir(at)
        self.say(201)

    def do_MOVE(self):
        at, _ = self.begin()
        if not at:
            return
        to = self.path_of(self.headers["Destination"])
        if not os.path.exists(at):
            return self.say(404)
        there = os.path.exists(to)
        if there and self.headers.get("Overwrite") == "F":
            return self.say(412)
        if self.command == "COPY":
            shutil.copytree(at, to) if os.path.isdir(at) else shutil.copyfile(at, to)
        else:
            os.replace(at, to)
        self.say(204 if there else 201)

    do_COPY = do_MOVE


class Ftp(socketserver.StreamRequestHandler):
    def say(self, text):
        self.wfile.write((text + "\r\n").encode(errors="surrogateescape"))

    def real(self, arg):
        p = os.path.normpath(os.path.join(self.here, arg))
        return p, os.path.join(ROOT, p.lstrip("/"))

    def data(self, work):
        self.say("150 go")
        c, _ = self.listener.accept()
        if self.private:
            c = TLS.wrap_socket(c, server_side=True)
        with c:
            work(c)
            if self.private:
                c.unwrap()
        self.say("226 done")

    def send(self, c, at):
        with open(at, "rb") as f:
            if asks("cut"):
                return c.sendall(f.read(os.path.getsize(at) // 2))
            while d := f.read(65536):
                pace()
                c.sendall(d)
        edited(at)

    def store(self, c, at):
        with open(at, "wb") as f:
            while d := c.recv(65536):
                pace()
                f.write(d)

    def listing(self, c, at):
        for n in [".", ".."] + sorted(os.listdir(at)):
            p = os.path.join(at, n)
            s = os.lstat(p)
            link = os.path.islink(p)
            bits = ("l" if link else "d" if os.path.isdir(p) else "-") + "rwxr-xr-x"
            tail = f" -> {os.readlink(p)}" if link else ""
            when = time.strftime("%b %d  %Y", time.gmtime(s.st_mtime))
            c.sendall(f"{bits} 1 me me {s.st_size} {when} {n}{tail}\r\n".encode(errors="surrogateescape"))

    def handle(self):
        self.here = "/"
        self.listener = None
        known = None
        since = None
        self.say("220 files")
        self.private = False
        while line := self.rfile.readline():
            line = line.decode(errors="surrogateescape").rstrip("\r\n")
            verb, _, arg = line.partition(" ")
            verb = verb.upper()
            LOG.write(verb + ("" if verb == "PASS" else " " + arg) + "\n")
            pace()
            if verb == "USER":
                known = arg
                self.say("331 password")
            elif verb == "PASS":
                good = known == USER and arg == WORD
                known = USER if good else None
                since = good
                self.say("230 in" if good else "530 Login incorrect")
            elif verb == "AUTH" and TLS:
                self.say("234 go on")
                self.connection = TLS.wrap_socket(self.connection, server_side=True)
                self.rfile = self.connection.makefile("rb")
                self.wfile = self.connection.makefile("wb", buffering=0)
            elif verb in ("PBSZ", "PROT") and TLS:
                self.private = verb == "PROT" and arg == "P"
                self.say("200 ok")
            elif verb == "QUIT":
                self.say("221 bye")
                return
            elif not since:
                self.say("530 who are you")
            elif verb == "FEAT":
                self.say("211-Features:\r\n UTF8\r\n EPSV\r\n SIZE\r\n211 End")
            elif verb == "SYST":
                self.say("215 UNIX Type: L8")
            elif verb in ("TYPE", "OPTS", "NOOP", "ABOR", "STAT"):
                self.say("200 ok")
            elif verb == "PWD":
                self.say(f'257 "{self.here}"')
            elif verb == "CWD":
                p, at = self.real(arg)
                if os.path.isdir(at):
                    self.here = p
                    self.say("250 there")
                else:
                    self.say("550 no such folder")
            elif verb in ("EPSV", "PASV"):
                if self.listener:
                    self.listener.close()
                self.listener = socket.create_server(("127.0.0.1", 0))
                port = self.listener.getsockname()[1]
                self.say(f"229 on (|||{port}|)" if verb == "EPSV" else f"227 on (127,0,0,1,{port >> 8},{port & 255})")
            elif verb == "LIST":
                path = arg.split(" ", 1)[1] if arg.startswith("-") and " " in arg else ("" if arg.startswith("-") else arg)
                _, at = self.real(path)
                self.data(lambda c: self.listing(c, at)) if os.path.isdir(at) else self.say("550 no such folder")
            elif verb == "SIZE":
                _, at = self.real(arg)
                self.say(f"213 {os.path.getsize(at)}" if os.path.isfile(at) else "550 no")
            elif verb == "RETR":
                _, at = self.real(arg)
                self.data(lambda c: self.send(c, at)) if os.path.isfile(at) else self.say("550 no such file")
            elif verb == "STOR":
                _, at = self.real(arg)
                self.data(lambda c: self.store(c, at))
            elif verb in ("DELE", "RMD", "MKD", "RNFR", "RNTO"):
                _, at = self.real(arg)
                try:
                    if verb == "DELE":
                        os.unlink(at)
                    elif verb == "RMD":
                        os.rmdir(at)
                    elif verb == "MKD":
                        os.mkdir(at)
                    elif verb == "RNFR":
                        os.lstat(at)
                        source = at
                    else:
                        os.rename(source, at)
                    self.say("350 to what" if verb == "RNFR" else "250 done")
                except OSError as e:
                    self.say(f"550 {e.strerror}")
            else:
                self.say("502 what")


os.makedirs(ROOT, exist_ok=True)
dav = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Dav)
if TLS:
    dav.socket = TLS.wrap_socket(dav.socket, server_side=True)
socketserver.ThreadingTCPServer.daemon_threads = True
ftp = socketserver.ThreadingTCPServer(("127.0.0.1", 0), Ftp)
threading.Thread(target=ftp.serve_forever, daemon=True).start()
with open(os.path.join(DIR, "ports.new"), "w") as f:
    f.write(f"{dav.server_port} {ftp.server_address[1]}")
os.rename(os.path.join(DIR, "ports.new"), os.path.join(DIR, "ports"))
dav.serve_forever()

# Strata in Blood

A port of [Strata](https://github.com/lgse/strata), the keyboard-first file
manager for Omarchy and other Linux desktops, from Rust to
[Blood](https://github.com/anomalyco/blood).

<p>
  <img width="440" alt="Strata in Blood column view running on an iPad 3" src="screenshots/strata-columns.png" />
  <img width="440" alt="Strata in Blood built-in preview pane" src="screenshots/strata-preview.png" />
</p>

It uses no toolkit. It speaks the Wayland and X11 protocols itself, draws in
software or, where that would be too slow, with OpenGL ES 2, and paints only
what changed. The only library it links is glibc. Others are loaded when
something needs them: FreeType and HarfBuzz for other alphabets, GIO for
servers, the driver for the GPU.

It reads and writes the same settings, folder views, tabs, pins, themes and
custom actions as the original, so either can take over from the other.

It previews images, text, Markdown, PDF, sound and video, is the file chooser of
other programs if you like, and has a [touch mode](#touch-mode), which
the original doesn't. What it leaves out is [below](#what-is-missing).

## Compared with the original

|                                     | Original 1.5.1 | This port |
|-------------------------------------|---------------:|----------:|
| Program                             |       107.9 MB |   10.1 MB |
| Start until the window appears      |         156 ms |     26 ms |
| CPU time for that                   |         100 ms |     30 ms |
| Memory (PSS), home folder           |          79 MB |     16 MB |
| Memory (PSS), 100,000 files         |         179 MB |     36 MB |
| CPU time to open those              |         580 ms |    110 ms |
| CPU time, 150 rows down             |       2,950 ms |    400 ms |
| CPU time, 40 pages down             |       1,510 ms |    210 ms |
| CPU time, 3 s of scrolling          |       2,790 ms |    300 ms |
| CPU when left open for 6 s          |        0-10 ms |         0 |
| CPU while a 720p video plays        |  185 % of a core |    35 % |
| Memory (PSS) while it plays         |         193 MB |    124 MB |

Both ran in turn on the same x86-64 virtual machine under Sway without a screen,
five times each (the video three times) with nothing else going on; these are the
medians. ffmpeg, which decodes the video in both, is counted with it. There was no
GPU: the original drew with Mesa's software renderer, the port with its own. On
a machine with a GPU the original spends less CPU on drawing; that was not
measured, and neither was what either takes of a GPU. `tools/compare` repeats
all of this but the video. The original also does more: see below.

## Install

On Omarchy, or any Arch Linux, x86-64:

    curl -LO https://github.com/alistairreay/strata-blood/releases/latest/download/strata-blood-x86_64.pkg.tar.zst
    sudo pacman -U strata-blood-x86_64.pkg.tar.zst

On aarch64 the same with `strata-blood-aarch64.pkg.tar.zst`, and on 32-bit ARM,
ARMv7 with NEON, such as the iPad 3, with `strata-blood-armv7h.pkg.tar.zst`.
The checksums are in `SHA256SUMS` beside them. To compile it yourself:

    git clone https://github.com/alistairreay/strata-blood
    cd strata-blood/pkgbuild
    makepkg -si

This fetches the Blood compiler (140 MB) for the build only and runs the tests.
The compiler keeps a cache in `~/.cache/blood`, which you can delete.

The program is called `strata`, like the original's, and `strata-blood` takes
the place of the packages `strata`, `strata-bin` and `strata-rc-bin`: pacman
asks before it removes one of those. Your settings stay. To remove it again,
`sudo pacman -R strata-blood`.

Some things use other programs and libraries when they are there: phones,
network shares and drives `gvfs` and `udisks2`, sound and video `ffmpeg` and
`libpulse`, PDF `poppler-glib`. Without them the preview says what to install;
pacman lists all of them as optional.

### As your file manager

Installing it changes no defaults. To have it open the folders that other
programs open:

    xdg-mime default io.github.lgse.Strata.desktop inode/directory

And for "show in folder" of browsers and others:

    install -Dm644 -t ~/.local/share/dbus-1/services /usr/share/strata/io.github.lgse.Strata.FileManager1.service

"Complete setup" in Settings > General > Desktop integration does both and sets
Omarchy's shortcuts for the file manager, and makes this the file chooser as
below. "Restore default" takes all of it back.

### As the file chooser of other programs

Browsers and other programs that ask the desktop for files, by way of
`xdg-desktop-portal`, can get this program's windows for opening and saving.
Installing the package doesn't change which ones they get. To turn it on, and
off again:

    strata --install-portal
    strata --uninstall-portal

That changes one line of your `portals.conf`, the one about the file chooser;
the chooser you had stays behind it as the one to fall back on. Close open file
dialogs first. If a program still shows the old one, start it again; some never
ask the portal, or only when told to (`GTK_USE_PORTAL=1`, and
`widget.use-xdg-desktop-portal.file-picker` set to `1` in Firefox).

An address of a picture or another file (`https://…`) can be typed where the
name goes: it is fetched with `curl` and handed over.

### Releases

`.github/workflows/package.yml` builds the packages for all three architectures
on GitHub when a version is tagged or when it is started by hand, and adds them
to the [release](https://github.com/alistairreay/strata-blood/releases).

### 32-bit ARM

The package for ARMv7 is built on an x86-64 machine, with the
[ARMv7 port of Blood](https://github.com/alistairreay/blood/releases/tag/v0.0.28-linux-armv7-neon):

    pkgbuild/armv7

`pkgbuild/armv7` lists what that needs. It leaves
`dist/strata-blood-armv7h.pkg.tar.zst`. The program is built for speed and for
the Cortex-A9 with NEON, which makes it larger: 17 MB. Version 1.5.1 scrolls at
60 frames a second on an iPad 3; what came after it was only tried under
emulation so far.

Previews and small pictures of files are made in a sandbox, on every
architecture: that needs a kernel with user namespaces, seccomp and Landlock
(`CONFIG_SECURITY_LANDLOCK`, Linux 6.2). Without them the preview says so, and
everything else works.

## Touch mode

Rows, buttons and text get larger, a long press opens a menu or picks a file up,
"Select" puts ticks on rows and a bar with what to do with them at the bottom,
and in narrow windows the sidebar is a drawer and the preview a sheet. That comes
and goes by itself, with a touch or a click of the mouse, or stays as Settings >
Appearance says. With a mouse nothing looks different. [docs/TOUCH.md](docs/TOUCH.md)
says how it is meant.

## Drawing

The software draws unless it would take too long for a window of that size,
which the first picture tells; then the GPU does. To choose:

    STRATA_RENDERER=gpu strata
    STRATA_RENDERER=software strata

The GPU needs a compositor with version 4 of `linux-dmabuf`, such as Hyprland,
Sway or GNOME, and a driver with GBM. If something is missing, or fails later,
the software goes on. On X11 the software always draws.

To see how evenly a machine scrolls, start it like this, scroll through a large
folder and close the window:

    STRATA_FRAMES=1 strata /usr/bin

It then says how many pictures were shown, how many the screen had to wait for,
what each cost, and what drew them.

## What is missing

Left for a later build:

- plugins in Luau
- previews of office documents, sheets, 3D models, routes and camera RAW
- formulas and diagrams in Markdown, which are shown as they are written
- installing new versions from within the program, which only tells of them

[docs/PARITY.md](docs/PARITY.md) goes through everything the original does, and
says what works here, what works in part, and what was never tried on real
hardware.

## Build by hand

Needs Blood 0.0.28, Clang and lld:

    tools/build

That leaves `out/strata`, one file with its fonts and icons in it. To install
the rest, see `package()` in `pkgbuild/PKGBUILD`.

## Tests

    blood test

No display needed. File operations are tested on real files in folders of their
own, with every step made to fail once. Some tests skip themselves where the
system doesn't let them run: overlay file systems and small disks need root.

    tools/test-as-user src/ops     # as an ordinary user, when you are root
    tools/test-armv7 src/ops       # for ARMv7, under qemu
    tools/test-cage-armv7          # previews in their sandbox, with a Linux of its own for ARMv7
    tools/pair SCRIPT              # the same steps here and in the original, pictures side by side
    tools/fingers SCRIPT           # touch mode tests on a virtual tablet
    tools/portal SCRIPT            # other programs ask it for files, through xdg-desktop-portal
    tools/monkey out/strata 1 120  # random keys and clicks in a cage
    tools/compare out/strata       # what it costs

## Layout

    src/fs                      folders, sorting, searching, history, mounts, the trash's contents
    src/ops                     copying, moving, deleting, undo, archives
    src/remote, src/bus         servers, phones and drives, through GVfs and UDisks; D-Bus
    src/desktop                 settings, keys, themes, programs, custom actions, updates
    src/words                   20 languages
    src/preview                 what is read of files, in a sandbox of its own
    src/ui                      windows, drawing, text, controls
    src/view                    what the file manager looks like and does
    src/launch, src/run.blood   the command line, one process for all windows, the loop
    docs                        parity with the original, and how the parts fit together
    pkgbuild                    the Arch packages

## License

MIT, like the original, whose design, texts and icons it uses.
[THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md) lists what else is in it.

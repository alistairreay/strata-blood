# Parity with Strata 1.5.1 (c311f006)

`[x]` works and is tested · `[~]` works in part · `[ ]` missing · `[>]` left for a later build · `[-]` left out on purpose

These wait for a later build; what was written of them is on the branch named:

- `[>]` Plugins in Luau, their extras and catalog (`later-plugins`)
- `[>]` Previews of office documents, sheets, 3D models and routes (`later-documents`)
- `[>]` Pictures of cameras in RAW (`later-media`)

<!-- Each owner keeps the section of their folder. One line per feature, as a user would name it. -->

## Files and folders (src/fs)

- [x] Places as paths of bytes or URIs, also names that aren't UTF-8; `file://`, `~` and what other programs send; credentials never shown
- [x] Folders read on threads, the first rows at once, with kinds, sizes, times and links; hidden files and `.hidden`; limits of entries and time; folders that don't answer are said to be slow and given up after 10 seconds, and links that lead to a dead server hold up neither their folder, its size nor a search
- [x] Order by name (numbers by value, accents and capitals as the original), size, type, extension, times, dimensions, duration; folders first; the filter with several words, one wrong letter and `*`
- [x] Changes of a folder as they happen (inotify): gathered, renames kept together, a storm of changes read anew, folders that are deleted, renamed or mounted over
- [x] What a folder holds in all: size, files and folders, with limits of time and depth, without `/proc` and the like
- [x] Types by name and content from shared-mime-info, with aliases, parents, icons and descriptions in the language
- [x] The trash of all disks as one folder, with where items came from and when they were thrown away
- [x] Recent files, and taking them out of the list
- [~] Recent: files on servers (URIs other than `file://`) and private items of other programs aren't shown
- [x] Pinned folders in the GTK bookmarks file: added, moved, removed, in sections; changed by others meanwhile; folders by letter
- [x] Mounts, what is a share, a device or a system folder, and how much space is left
- [x] Finding by name in many folders at once while they are still read: ranking, words in any order, typing errors, `*` and `?`, words in paths, `!`, `^`, `$` and `'`; ignore files; exclusions; limits of entries, time and depth, and what was left out
- [x] The same on servers that have no place in the file system, through GVfs. Tested with GIO's `file://`, not with a real server
- [x] Results follow what is created, deleted and renamed while the search is open
- [x] Visited folders, by how often and how lately, in the original's file; those on an encrypted volume are kept on the volume
- [x] Which volumes are encrypted apart from the home folder (LUKS below LVM and RAID, Btrfs, gocryptfs and others). Tested with made-up tables, not with a real encrypted disk
- [~] Aliases that Finder made on a Mac: found and followed, but opening a file doesn't ask for it yet
- [x] A file is saved whole or not at all, never over what someone else wrote meanwhile, never through a link

What a tab knows and does, without drawing (`src/fs/browser`):

- [x] The path of folders: opening beside, in place, above and as the first; typed places and files; showing files in their folder; back and forward with the cursor where it was; the limit to one folder
- [x] The cursor and what is selected: plain, Ctrl, Shift, Space, `v` and `V`, all, inverted, a rubber band in lists, groups and grids that scrolls at the edge, with 100,000 entries
- [x] Clicks, double clicks, a click on a selected name to rename it, and what a press may drag; columns that follow the cursor after a moment
- [x] A glance into a folder without opening it, committed or closed
- [x] Order and groups: per folder or for all, folders first, headings by type; by size, times and dimensions once they are known; Recent and cameras in orders of their own
- [x] Order by duration, and the lengths of sounds and videos in the lists: `ffprobe` reads them for the files in sight, and for all when the order wants them
- [x] Hidden files, and showing them when one is looked for
- [x] Reading again and changes from outside: the selection, the cursor and the first row in sight stay; renamed and removed folders on the path; bursts; changes that wait for an operation; answers that come too late
- [x] Folders that nothing tells about (shares, no inotify watch left): looked at every 3 seconds at most in the tab in front, read when their time moved
- [x] Servers and devices that go away and come back, folders that don't answer, folders that only an administrator may read
- [x] What an interrupted operation left behind: told once per folder, empty probes removed
- [x] The rules for new names and which part of a name is selected for renaming; typed paths with completion
- [x] Results of a filter in place of a folder's entries
- [x] Tabs of the last time: places that are gone, servers that are asked for a password, what is saved
- [-] Reading each folder again when going back: a folder that is still open is kept as it is, since it is watched

## Starting the program (src/launch, src/run.blood)

- [x] The command line: files and folders (each in its own window), URIs, `--`, names that aren't UTF-8, `--version`, `--help`, `--gapplication-service`; messages as the original's
- [x] One process for the session: a second start hands over its arguments, folder and activation token and ends with the answer; when that process is just ending, the start takes its place
- [x] Other programs: `org.freedesktop.Application`, `org.gtk.Application`, and `org.freedesktop.FileManager1` (folders, items selected in their folder, their properties)
- [x] Several windows: they open and close, share operations, devices and settings, and keep everything else for themselves: tabs, search, filter, dialogs, names being typed, the page of the settings (compared with `tools/pair`)
- [x] `--unlock-volume`: a window that waits for the volume and asks for its passphrase. Finding the volume is tested with a stand-in for UDisks2, the whole start not yet
- [x] `--install-udiskie-unlock`, `--uninstall-udiskie-unlock` and `--udiskie-hook`. Not with a real udiskie
- [~] Phones that KDE names `mtp:udi=…`: looked up in /sys (tested with made-up devices; no phone here)
- [x] `--portal`, `--install-portal`, `--uninstall-portal`, `--dismiss-portal-prompt`: see "The file chooser of other programs"

## File operations (src/ops)

Tested as root and as an ordinary user, with system calls that are made to fail one after the other. All tests pass with their files on real tmpfs, ext4, XFS and btrfs; on ext2, overlayfs, ntfs-3g, exfat-fuse and bindfs a varied tree was copied, moved, replaced, undone and deleted and then compared. The kernel here has no FAT, exFAT or ntfs3 driver, and there was no NFS or SMB share: their rules are only tested with made-up answers.

- [x] Copying, moving and linking: nothing is ever written over by accident, what is copied is proven before a move deletes its source, a move is on the disk before its source goes
- [x] What is kept: contents, holes, shared blocks (reflinks), times, permissions, owners, ACLs, extended attributes, several names of one file, links, pipes. Devices and sockets are left out and named
- [x] Taken names: ask, replace, keep both, skip, merge, for one or for all; copies are named as the original names them
- [x] Replacing: the old item goes to the trash, or waits beside the new one until that is safe on the disk
- [x] Names that a disk can't hold are changed and told: FAT, exFAT, NTFS and SMB characters, reserved names, capitals and accents that are one name there, length
- [x] Progress with bytes and items (the window works out speed and time left); pausing at a question; cancelling at any point, with what is half done cleaned up
- [x] A full disk, errors of the disk in the middle, and a source or target that someone changes meanwhile, all made to happen in tests; no real disk was pulled out
- [x] The trash: at home and on other disks, its notes, restoring, emptying, deleting for good, folders that may not be written to
- [x] Undo and redo of copying, moving, linking, renaming, creating, replacing, merging, throwing away, extracting and packing. More than the original: creating a file or folder can be undone too
- [x] Renaming one and many, also where only capitals change on a disk that ignores them; new files and folders
- [x] What an interrupted operation left behind is recognised and brought back, or removed if nothing needs it
- [x] What keeps a folder from being deleted is named, and a file inside it that can be shown is offered. Programs that hold a file open are named as the kernel names them
- [~] Folders on servers through GVfs's folder: the rules for them are here and tested with made-up answers. The original's check for 60 seconds after a server refused something isn't here (see also src/remote)
- [x] Extracting zip, 7z, tar (plain, gz, bz2, xz, zst) and single compressed files: all or some of it, with passwords, names in old encodings, limits against bombs, no way out of the folder through paths or links. Zip with deflate, deflate64, bzip2, LZMA, xz, zstd and PPMd; 7z with LZMA, LZMA2, PPMd, bzip2, deflate, the filters for programs, and AES
- [~] Extracting RAR: with libunrar, or libarchive without encryption, if installed, in a sandbox (bubblewrap and Landlock). The original brings its own unrar. Never tried on ARM: its test does nothing without a library, and there was none for ARM
- [x] Packing zip, 7z, tar and tar.gz, with passwords for zip and 7z. Zip and tar.gz as small as those of zip and gzip in less than half the time; 7z is made in pieces of 4 MB on all cores, which for one large file gave 2 % more than `xz -6`, the level that the original uses (the original itself wasn't measured)
- [~] What is in a zip, 7z or tar archive is listed for its preview, within the original's limits, also with a password, and single members of it are unpacked. RAR isn't listed, which the original does
- [x] Pictures, text and web addresses that are dropped or pasted become files, which can be undone. Pictures other than PNG keep their format, where the original makes PNG of them

## Remote places and devices (src/remote)

"Stand-in" is a small UDisks2, Secret Service or polkit of `tests/`; no real disk or phone was there. `tests/real-servers` runs OpenSSH and Samba.

- [x] Devices: disks and volumes in GVfs's order, grouped by drive, disks of the system from fstab, shares last, how full they are, what is hidden. With GVfs's own monitor on a stand-in for UDisks2
- [x] Mounting, unmounting, ejecting and switching off, with the programs that keep a device busy, and what is still being written. Same stand-in
- [x] Encrypted volumes: unlocking with a passphrase, a wrong one, locking, forgetting the saved one, ejecting, and what is said while one is in use. The original says after locking that it could not identify the device when the kernel doesn't tell the UUID of the container (as with BitLocker); here it is looked up before. Same stand-in
- [x] Formatting what can be taken out: file systems, labels, quick or whole. Same stand-in
- [~] Phones and cameras: rows, one folder for all photos, addresses as KDE writes them. Only tested with made-up answers of GVfs, never with a device
- [x] Connecting to servers: names, passwords, domains, anonymous, a password typed with the address, signing in again after a mistake, the warning about connections that aren't encrypted, disconnecting; keys of SSH servers, passphrases, certificates. With real SFTP, SMB, WebDAV and FTP servers, the last two also over TLS
- [~] The same for AFP and NFS: the addresses and messages are tested, but no such server was tried
- [x] Folders on servers: listed in parts, refreshed, watched where the server tells of changes, slow and silent servers. With real WebDAV and FTP servers
- [~] Copying and moving from, to and between servers: taken names, replacing, merging, cancelling, a connection that is cut off, a source that changes meanwhile, links kept or left out, an item moved onto itself under another address. More than 32 moves on a WebDAV server, where GVfs alone hangs. Tested with real SFTP, SMB, WebDAV and FTP servers, and in the window with a real SSH server from a window to a real server
- [~] Renaming, new files and folders, deleting and the trash on servers, undo and redo. The same
- [x] The size of folders, the owner, type and free space of things on servers, for Properties
- [x] Changing permissions on servers, of one item, not of a link. With real SFTP (GVfs sends only the nine bits for reading, writing and executing) and as administrator; SMB, WebDAV and FTP have none and say so. Properties asks for it and shows what the server then says
- [x] Files fetched for previews: at most 64 MB (films 256 MB), four at a time, readable for their user only, removed afterwards
- [x] Administrator access through `admin://`: refused and given. With the real backend of GVfs and a stand-in for polkit
- [~] Network: the folder, and why it is empty. No other device answered here

## Settings, keys and desktop integration (src/desktop)

- [x] Settings: the file with its values, rules and unknown keys, changes from outside while it runs, tabs of the last time, folder views, icons and colours of items
- [x] Folder settings kept on an encrypted volume, by its UUID wherever it is mounted; a setting turns that off, also for thumbnails and visited folders; files on such a volume aren't named among the recent ones. Tested in parts, not with a real encrypted disk
- [x] Keys: every command with its keys in both maps, own keys from the settings file, matching a press, sequences, problems of a key, labels and the list of shortcuts
- [x] Themes: files of one's own written, changed and deleted (choosing and following them is with the settings in src/view)
- [x] Applications: desktop entries, the default for a type and Open With lists in GIO's order (compared with GIO on 400 made-up setups), making one the default, launching with field codes, over the bus, or in a terminal, programs used last, the shared list of recent files, links to the web, Finder aliases
- [x] mpv, VLC, Celluloid and MPlayer begin where the preview of a video was, opened from the preview or from the files, and the preview is quiet then. Compared with a program that only writes down what it is told, never with a real player
- [-] Open With through the portal: only for Flatpak
- [x] Custom actions: the files, which belong to what is selected, the editor's reading and writing, import and export, ten examples, running with progress, output and stopping, two at once, the list of jobs
- [x] Document templates: listed, added and removed
- [~] udiskie setup: changing its settings, undoing that, starting it again (`strata.desktop.udiskie`). The user's own file comes back byte for byte when nothing else changed. Differences: YAML with tags is refused; `yes`, `off` and the like count as yes and no, as udiskie itself reads them. Never tried with a real udiskie
- [~] Updates: looking for them at the start and daily, three channels, release notes, the list of releases, what a package says of itself, the AUR, and installing in place with signatures, a try before and after, the old program kept, cancelling and restarting. Tested against a server and releases made here; there is no release on GitHub yet. **No key signs releases so far**: until `src/desktop/updates/keys.blood` has one (`tools/sign-release`), new releases are only told
- [-] Updates through Omarchy's or pacman's repositories: this port isn't in them
- [x] File providers: registrations and who may change them, the conversation with a provider, marks on files, rows in menus and below "Send to…", outcomes of actions, reloading. Reading what providers say was compared with the original on 200,000 made-up answers (14 differ: bytes that aren't UTF-8 in fields nobody reads are refused here). Differences: one that keeps failing rests longer each time, up to 64 s, unless the user waits for it. Tested with providers in shell, and by hand with the KDE Connect provider of lgse/strata-extras up to a stand-in for KDE Connect, which got the files. Never tried with a real KDE Connect or LocalSend
- [x] Integrations: a catalog in a folder (`STRATA_INTEGRATION_CATALOG`), installing, updating, turning off, removing, requirements, translations, the check for authors (`--check-integration`)
- [>] The community's integrations, which are downloaded
- [>] The settings of plugins; what the settings file has about plugins is kept as it is

## The file chooser of other programs (src/desktop/portal)

Tried with xdg-desktop-portal 1.18.4 in a D-Bus session of its own under sway without a screen (`tools/portal`), asked by plain D-Bus
calls, a GTK 3 program and Chromium with its sandbox; under Xvfb with Openbox; and the 32-bit program under qemu. Never tried: GTK 4, a real Hyprland, KDE or GNOME, Firefox,
Flatpak programs, xdg-desktop-portal 1.19 and newer, a session with systemd.

- [x] OpenFile, SaveFile and SaveFiles with every option of the specification, `Close`, several requests at once, names that aren't UTF-8; Chromium opened one file and several and saved a page. What programs send is limited in size, number and length, as in the original; a whole request may be 8 MiB
- [x] The process: D-Bus starts it, it stays while a dialog is open, ends after two minutes without one, and ends when its program file was replaced; the next request starts the new one. A dialog that is open then stays until it is answered; the original closes it
- [x] The window belongs to the one that asks (xdg-foreign on Wayland, `WM_TRANSIENT_FOR` on X11), is modal and floats; when that window goes, or the program, the request ends. Tried with GTK 3 on both
- [~] Hyprland: the rule that keeps the dialog in the middle, and the size of the screen, with 100 ms for each question. Only with a stand-in for its socket
- [x] The next dialog has the size that the user gave the last one
- [x] The last folders, one for each program and one for all, "Share the last folder across apps". Programs outside of a Flatpak often have no name for the portal; those share one
- [x] Addresses (`https://…`) in place of a name: fetched by `curl`, with progress and cancelling, no redirects, old ones swept after a day; a picture that the filter doesn't take becomes a PNG in the sandbox. Tried with a server on this machine. Differences: the limit is the free space and 30 s without a byte, not 60 s in all; grey pictures with a profile become 16-bit grey
- [x] Setting it up and undoing it, from the command line and in Settings: one line of `portals.conf` changes, everything else in it stays byte for byte, and so does `mimeapps.list` once it is undone. Differences: with the package's own files nothing is copied to the home folder; the default program for folders is set without `xdg-mime`; the rows in Settings are read when the dialog opens, not every two seconds
- [~] Restarting the desktop's portal through systemd and D-Bus: without systemd here, only the message for that was seen
- [~] The shortcuts of Omarchy 3 and 4: only by tests, with made-up files and answers of Hyprland
- [-] The offer at the first start: the original's documentation has it, its program doesn't show it either. `--dismiss-portal-prompt` leaves the same mark

## Languages (src/words)

- [x] 20 languages with every text of the original, checked against `data/locales` by a test; English as fallback
- [x] The language from the setting, or from `LANGUAGE`, `LC_ALL`, `LC_MESSAGES` and `LANG` as GNU orders them; a change applies at the next start
- [x] Plural forms, list separators, quotation marks, capitals (Turkish i), sentences joined per language
- [x] Numbers, sizes, rates, percentages and durations written as each language does
- [x] Dates: relative, ISO 8601, long, the system's (LC_TIME), and the user's own pattern
- [x] Reasons for failed file operations in words

## Previews (src/preview)

- [x] Files are read by a helper in a sandbox, never by the program itself: bubblewrap, Landlock, seccomp, limits of memory, CPU time, file size and time, no network, one process for each file. Without bubblewrap or Landlock nothing is decoded and the preview says why
- [x] One helper for all windows, kept while it is used, started again when it dies; what isn't wanted any more is cancelled
- [x] Pictures: PNG, JPEG, GIF, BMP, WebP, SVG, TIFF, ICO, and those that ImageMagick or a library of the system can read (AVIF, HEIC, JPEG XL, PSD ...); the orientation of EXIF (the original shows such JPEGs lying on their side); large ones are made smaller while they are decoded
- [~] HEIC: goes the way of the other formats of the system, but there was no file to test it with
- [x] Animated GIF, WebP and PNG play when they are clicked, frame by frame from the helper
- [x] Text with colours, line numbers, all encodings, wrapping, search and selection; logs from their end, followed as they grow; long files in windows
- [x] Pictures of files in the lists: the shared cache of freedesktop (read and written), rows in sight first, memory with a limit, none written for private volumes
- [x] Size of pictures and data of the camera from EXIF, in Properties
- [x] The preview beside the files, compared with the original step by step (`tools/pair`): follows the cursor, resizes, zoom, panning, turning, details for files without a preview; the card that looks into a folder; the same in several windows
- [x] Files on servers: pictures up to 64 MiB and the first MiB of a text are fetched for the preview, as the original does, and removed afterwards
- [x] Small pictures of files on servers in the lists, where `gvfsd-fuse` shows them among the folders here, as in the original. With a real WebDAV server
- [x] What is in a zip, 7z or tar (gz, bz2, xz, zst), one folder at a time, with the keys and clicks of the original in both sets of keys; the question for the password; damaged, unsupported and too large ones say so. It is listed in the helper, where nothing can be opened. Compared step by step in columns, icons, list and with the 10xer keys, but for an unsupported one, which only a test has seen
- [~] Photos on cameras (`gphoto2`), and on phones without `gvfsd-fuse`, have icons in the lists; the original asks GVfs for the device's own small pictures
- [-] Previews in a Flatpak through its portal: there is no Flatpak of this program
- [x] The player, compared with 1.5.1 by `tools/pair` paused and playing: the picture with the light around it, controls that come and go over tall videos, badges, the wave of the whole file as the timeline with chapters, what is under the pointer as a small picture with its time, dragging and Escape, volume and mute (one setting for all windows), the place among the files of its kind, the one before and the next. There is neither a speed, a loop nor a full window, as in the original
- [x] Sounds: cover, record, title, artist, album and track, the spectrum while it plays, compared as above. The title is bold and not extra bold
- [x] Videos go on where they were left, as long as the program runs; "Autoplay" and "Video preview start"; the sound ends with the file, the tab, the preview and the window, looked up in a sound server that has no loudspeaker. Two windows play at once, as in the original
- [x] The player's keys in both sets, compared. The keys with Ctrl and Alt, which both lists of shortcuts name, did nothing in 1.5.1 in this container (Ctrl+Alt+Space chose the file); here they work. The bubble of the pointer stays after a key, there it goes
- [x] The player with fingers (more than the original): a tap shows and hides the controls or plays, two taps on a side go 5 seconds, a swipe goes to the next file, the timeline takes a finger that is beside it; low windows, the screen's keyboard and an upright tablet leave out the record and the spectrum first, never the timeline and the buttons. On a made-up tablet, not on an iPad
- [~] What the player tells a screen reader (names of buttons, timeline, volume, pictures, what failed) was read in a test for the timeline only, and never heard with Orca
- [~] What a playing video costs beside its decoding: 5 % of one x86-64 core for 720p at 30 pictures a second, painted by the software, as nothing but the picture's tiles is painted and nothing is laid out; nothing while paused. With a graphics processor the picture is handed over in its own colours; that was compared pixel by pixel in tests, but never timed on a real one or on 32-bit ARM
- [x] Decoding sound and video with the system's `ffmpeg` in the helper, as in the original: files with one of them or both, of different lengths, without an index, broken off, still being written, turned, mirrored, with odd sizes or pixels that aren't square, and HDR shown as it is. Jumping, also while dragging; stopping costs nothing, and a hidden one gives everything back; four at once. A flash and its beep are 6 ms apart, measured at a PulseAudio server that throws the sound away. At a real sound card nobody has listened
- [x] What a machine can't decode in time is left out in steps, first what is seen least, and the sound goes on; what it can't do is remembered until the program ends. The original leaves out pictures it has decoded already. Seen with 4K at 60 pictures a second on x86-64; not measured on an iPad
- [x] Sound through PulseAudio (PipeWire has it too), else ALSA, else a clock and a note that there is none. Both libraries were tried on x86-64 and with 32-bit ARM's own ones under qemu
- [~] Decoding on graphics processors (VA-API, Vulkan) in a wider cage of its own, with both settings and the exception for AMD's Polaris. Without one here only the way back was tried: a device that is none, after which ffmpeg decodes on the processor
- [x] Small pictures of videos (`ffmpegthumbnailer`, else ffmpeg) and the covers of sounds in the lists
- [~] On 32-bit ARM, with a Linux kernel in qemu (`tools/test-cage-armv7`): 108 tests of the previews with the program of the package in the whole cage, with a PDF drawn by poppler, a picture read by ImageMagick, and a small video with sound of which all pictures came. Starting ffprobe and ffmpeg took about 3 s each there, once per video and once per jump. Never tried on an iPad
- [>] Pictures of cameras in RAW
- [x] PDF: all pages one below the other, the bar with the page's number, going to a page, zoom with the keys, Ctrl and the wheel, two fingers and a double tap (sharp after a moment, the old picture until then), selecting over pages, copying, searching the whole document with counts and marks. Drawn by poppler-glib in the helper when it is installed, else the preview names the package. Tried with 500 and 10,000 pages, pictures of 6000 by 6000, locked, cut and lying files, and on 32-bit ARM under qemu (without a window). Compared with the original beside it: scrolling by keys and wheel, zoom, the find bar with its counts, selecting and copying, the page's number, pages of different sizes, files that lost their end, locked, empty and broken ones
- [~] PDF: a damaged one says that the preview couldn't be completed in other words than the original, and one without a catalog isn't rebuilt. A notch of the wheel zooms by 15 %, as the original's source says; its program does it by 52 %. More than the original: files on servers up to 64 MiB, zoom with two fingers and with plus and minus, selecting past the edge scrolls. As in the original there are no links, no turning and no table of contents
- [x] Pictures of PDF files in the lists; Diagnostics tries one, and a small video and a sound
- [x] Markdown and HTML as a page or as they are written, with a button and the setting; each keeps its place. Unlike in the original, the end of a line in a Markdown file is a space, as Markdown says, and not a new line. Headings, lists, tasks, quotes, code in colours with a button to copy it, tables, links, pictures out of the document's own folder (16 at most, never from the network), and what was left out is said on top. Compared with the original by `tools/pair`; documents of 1 MB open at once and scroll with 60 pictures a second on x86-64 without a graphics processor, not measured on an iPad
- [x] In a page: selecting with pointer, keys and fingers over all blocks, copying as plain text and cells of tables as rows, searching with marks and counts, larger text with two fingers, plus and minus (more than the original; Ctrl and the wheel are for the text of the whole window, as there), Tab and Enter for links, columns and code, http and https links only. Aloud: headings, texts, cells and links (looked at in tests, not with Orca)
- [x] Tables of a page: sorted by a click on a column or with Shift by several, columns made wider, sideways scrolling, a head that stays in sight while its rows do. Unlike the original they align columns as the document says, are searched too and have no window of their own to scroll in
- [~] Formulas and diagrams (Mermaid) of a page are shown as they are written; the original draws them
- [~] RTF as a page: paragraphs, bold, italic, underlined and struck text, as in the original; quotation marks and dashes with names, which it leaves out. Never compared side by side
- [>] Office documents, sheets, 3D models, routes
- [>] Pictures of documents, folders and AppImages in the lists; pictures of camera files from GVfs

## Plugins

- [>] Plugins in Luau, their previews, permissions, catalog and settings (`later-plugins`)

## Window, drawing and controls (src/ui)

Tested where nothing else is said: under sway without a screen (Wayland) and under Xvfb with Openbox (X11), on x86-64. Nobody has
run it on an iPad, under Hyprland, KDE or GNOME yet.

- [x] Windows on Wayland: moved, resized, enlarged, minimized, full screen, with a frame of the program's own or the desktop's; sizes of 1, 1.25, 1.5 and 2 without blur; several windows of one program; coming to the front with an activation token
- [x] The same on X11, without a library: with and without a window manager, compositor, shared memory, the extensions Present and XInput; size of text from `Xft.dpi`
- [x] A window that rests draws nothing and takes no time of the processor; a pointer that moves over a list paints two rows; of a list of 100,000 rows only those in sight are there
- [x] Scrolling with wheel and touchpad, by dragging the bar, and with a finger that throws; pictures are moved, not painted anew. Wheel and touchpad were tried with sway's virtual pointer, fingers with a made-up Wayland server
- [x] Touch: a tap, a long press for the menu, dragging handles, two fingers to enlarge (made-up server)
- [x] A form of the interface for fingers, which the original doesn't have (`docs/TOUCH.md`): larger rows and buttons, one bar with few buttons, ticks for selecting, a bar at the bottom for what is selected, the sidebar as a drawer and the preview as a sheet in narrow windows, menus with a row of large icons, "Undo" after the trash, a thumb for long lists, two fingers for sizes. It comes and goes with what was used last, or by Settings > Appearance. Tried at 1024x768 and 768x1024 at scale 2 with a made-up compositor that has a touchscreen and a keyboard on the screen (`tools/fingers`); never on a tablet
- [x] With a mouse nothing of that shows: 20 pictures of bars, views, menus, dialogs and settings are the same to the pixel as without it
- [~] Drawing by the graphics processor (OpenGL ES 2), chosen when the software would be too slow: its pictures are the same as the software's on Mesa's llvmpipe without a window; handing its buffers to a compositor has never run, since no machine here has such a processor. Not on X11
- [~] Effects drawn by a shader, for the 10xer mode: the same holds; without a graphics processor they are left out
- [x] Windows that can be seen through, and blur behind them (`ext_background_effect_v1` and KDE's); on X11 with picom, where KDE's blur is asked for but wasn't seen
- [x] Text: the bundled JetBrains Mono and the interface font of one's choice, ligatures, other alphabets and emoji from the system's fonts, names cut in the middle, letters also when the program's own files are gone
- [x] Themes: all bundled ones, files of one's own, Omarchy's; density, roundness, size of text, transparency, single measures and colours; text is made readable on every ground. Compared with the original's numbers in tests
- [x] The interface icons and those of types in their own colours, as compact paths
- [x] Pictures, scaled well, also as frames of an animation
- [x] Buttons, switches, ticks, choices, dropdowns, sliders, dividers, links, badges, banners, progress, tooltips, toasts, popovers, dialogs; menus with menus beside them, by pointer, keys and first letters
- [~] Dialogs fade in, but don't grow a little meanwhile, and are gone at once when they close; the original fades them out too
- [x] Fields: selecting, words and lines, undo and redo, clipboard, a menu, secrets that leave no trace; dead keys and Compose
- [~] Input methods: with `text-input-v3` on Wayland (made-up server, not with fcitx or IBus). Not on X11
- [x] The clipboard: text, files that are copied or cut as Nautilus, Dolphin and others write them, anything else by its type, megabytes at once; what is selected, by the middle button. With wl-clipboard and xclip
- [x] Dragging files out of and into the window, copied, moved or linked, with a picture of what is dragged and how many. With a GTK 3 program, both ways, on Wayland and X11
- [x] Lists, tables with headings that are sorted, moved and resized, grids that fill the width
- [x] Text of many lines, coloured, with numbers, finding, wrapping and editing; files of megabytes
- [x] A screen reader is told what is in the window, what changes and what has the keyboard, and can press (AT-SPI; tried with the registry and a program that lists the tree, not with Orca)
- [>] Sheets and charts for previews
- [~] X11: a touchpad's fine steps and touch are written but were never tried

## The file manager (src/view)

### The window's frame (src/view/shell)

- [x] The bar: back, forward and up where the original has them, search, appearance, settings, a sign with a text while devices are busy; buttons of the window as the desktop wants them; it moves and enlarges the window
- [x] Tabs: opened, closed, brought back where they were, moved with the pointer and with keys, scrolled when they are too many, closed under a resting pointer without moving away from it; middle click; those of the last start come back
- [x] The path: names that lose their middle, the way scrolled to its end, the menu of the parts, the copied path; typing a place with completion as in a shell (Tab, the arrows, Return), also of folders on servers that are open; places that can't be opened are told in a dialog
- [x] The header of the pane in icons and list: back with the list of places behind when it is held, forward, up, order
- [x] Back, forward and up by keys, by the buttons of a mouse and from menus
- [x] The sidebar: places and their order, pinned folders in sections that are made, named, moved, folded and removed, drives, phones and shares with what they are full to, the trash and whether it is full; full, only icons or hidden, by itself when the window is too narrow for it beside the files and a preview; its width; menus and keys; numbers of pins
- [x] Rows moved within the sidebar and between sections, and dragged out of it to "New tab" and between tabs
- [x] Files dragged onto folders and the trash in the sidebar, onto tabs, names of the path and "New tab", and folders between the pins; resting opens
- [~] Folders dragged in from other programs are offered a gap between the pins before it is known whether they are any
- [x] The line at the bottom: how many files and folders, how many of them are selected and how large, what a filter leaves, the clipboard, what can be pasted, free space
- [x] One view for all folders or each folder's own, in all tabs and windows
- [x] Encrypted volumes: unlocked, locked, and by `--unlock-volume`
- [x] Keys within the bars: Tab from the files to the line at the bottom and around, the arrows, Home and End
- [~] A click on a button of the bars, or a drag of a pinned folder, leaves the keyboard with the files; in the original the button gets it, the files' selection pales, and an arrow goes from there
- [~] Submenus lie beside their menu, not over its edge as the original's
- [~] Small things: text in the footer is up to 1 px off; the row of a device isn't marked while its password is asked for; a tab under the pointer is lit from the start, not from the first movement; after Return into a column that is open already the title names that folder, the original's (1.5.1) the one before
- [~] Devices: only tried with a stand-in for UDisks2, not with real ones. Unlocking, locking and ejecting from the menu work there, also when the volume is busy
- [x] The notice of a new version at the foot of the sidebar; it opens the page Updates of the settings

### The files (src/view/files)

Compared with the program 1.5.1 step by step (`tools/pair`) unless a line says otherwise.

- [x] Columns: a click or an arrow opens a folder in the next one, its folder stays lit, they are resized one by one or all, scrolled sideways, closed from their headers or by a click on blank space
- [x] The list: its columns are chosen, resized, fitted to what they hold and moved, with the same left in the settings, and it is sorted by them; what is selected stays so, and the cursor stays in sight
- [x] Icons in their sizes, with names on two lines and the size or the number of items below
- [x] Selecting: a click, with Ctrl and Shift, a rubber band that scrolls, the arrows, Home, End, pages, by typing a name; what is left when files go away or get another name
- [x] The outline of the cursor, which only keys bring, and what is lit under the pointer
- [x] One or two clicks to open, for files and folders and for each view; the middle button
- [x] Groups by type in the list, with headings that stay at the top
- [x] Icons of types from the theme and in Catppuccin's colours; the user's own icons, emoji and colours; marks of links, of cut, copied and shelved files, of file providers (with a made-up one). The user's own icons weren't compared
- [x] Small pictures in place of icons, asked for when the listing rests
- [x] Renaming in place, with what is wrong with a name below it, and with paths that take the file elsewhere
- [x] Files dragged within the window and to other windows: into folders, which open when something rests over them, with Ctrl and Shift; the listing scrolls near its ends
- [x] The dialog "Copy or move?" after a drop onto another disk, from one window to another, with the files that both leave
- [~] Dragging from and to other programs: only tried with made-up ones
- [~] When a folder in icons or the list opens under something that is dragged and it is let go without another movement, it goes into that folder; in the original nothing happens
- [x] Folders that are empty, being read or unreadable, results of filters and searches. The lock on the icon of a folder that can't be read wasn't compared, as everything was tried as root
- [~] Folders that are slow, and a server that is gone: not compared side by side
- [x] Bars that show while something moves and fade; rows are drawn at whole pixels
- [x] Touch: scrolling, a tap that stops it and opens nothing, a long press for the menu or to drag, columns that slide; tried with `tools/fingers`, not on a tablet
- [~] Small things: a row or a heading that comes under a resting pointer is lit in the header of the list, and Ctrl alone doesn't take the light from a row; columns that close don't fade; after a change of view the list brings what is selected into sight, where the original may show another place
- [ ] Scrolling by holding the middle button
- [ ] The red mark of a server that was lost on its entry in Network

### What is done with files (src/view/act)

"The original" is the program 1.5.1 beside which this was looked at; it is older than the source that is ported, and lacks "Paste as Symlink", the menu "Extract", cards for every operation and all operations on servers.

- [x] The menus of files, of blank space and of the trash: rows, their order, keys, what is greyed out, the lines above them; by the pointer and by the menu key; templates, "Send to…" with devices that can be taken out, the user's own actions. Compared side by side
- [x] Rows of file providers under their names or below "Send to…", with their pictures, and what comes of them. Compared with two made-up providers; none that exists was tried
- [~] Opening files: with the program for their type, with another, several at once, folders in tabs and windows, programs and scripts after a question. The dialog of all programs was hardly tried
- [x] New folders and files, naming, "New Folder with Selection", duplicating, links
- [x] Copying and moving: by the clipboard, menus, "Move to…" and "Copy to…", dragging with each key held; taken names with each answer, for one or for all; what is replaced goes to the trash first; 30,000 files at once and undone. Compared side by side, with the files that both leave
- [x] The clipboard: files of this program and of others, cut files are dimmed until they are pasted or something else is copied, paths and names as text
- [x] A picture on the clipboard is pasted as a file, and pictures, text and web addresses that other programs drop become files. Compared side by side on Wayland with a made-up source, with the files that both leave; on X11 seen by itself. No real browser was there to try. Pictures keep their format where the original makes PNG files of them, and Undo takes such files back, which the original doesn't
- [~] The trash: into it, back from it, emptied, deleted for good after a question; what has no trash is asked about. Emptying the trash of other disks was never tried
- [x] Undo and redo, in the order things were done, also of a part that was left
- [x] The dock: cards with how far it is, how fast and how long, cancelled, ended, with a countdown that stands still under the pointer; notes. With files of 1.4 GB
- [x] A tab or window with something running isn't closed, another window is; a question before anything has begun goes with its tab
- [~] The same on servers, and between them and this machine. In the window only with a real SSH server: new folder, naming, duplicating, grouping, undo, copying and moving both ways, a taken name, cancelling, deleting without a trash
- [x] The shelf: files are put on it, dragged onto it and from it, copied or moved to where one is, with taken names. Compared side by side
- [x] The user's own actions: rows in the menu and in "Actions", the question before, how they run, the list of jobs with progress, details, failures, clearing. Compared side by side. The text of a job can't be marked and copied
- [x] A terminal in a folder, also on an SSH server
- [~] Archives: compressing (name, format, password, a taken name), "Extract here" of one or several, to a folder, with the archives thrown away once all came out; passwords, one report for several, undo, what is selected then. ZIP, 7Z, TAR.GZ and TAR, with and without a password, cancelling, the keys of the 10xer mode, a damaged archive among good ones, right and wrong passwords compared side by side with the files that both leave; a folder of one's choice (in the file chooser) and throwing away only by themselves, as 1.5.1 has neither menu row
- [x] Files and folders out of an archive that were chosen in its preview: beside it, or to a folder that is asked for (Ctrl+E), with the password from the preview. "Extract here" was compared by the files that both leave; so was Ctrl+E, which asks in the file chooser
- [ ] Dragging them out of the preview onto a folder; telling two files of one name in an archive apart (both come out)
- [x] Items that an interrupted operation left behind: a card that tells of them, the sign in the header, the dialog with what each holds; put back, shown, thrown away; originals under a hidden name get another at once. Nothing is said of them while an operation is at work there. Compared side by side, with the files that both leave; on servers only as far as the tests go
- [x] What the 10xer mode says for a moment when there is nothing to cut, yank, paste, delete, restore, rename or open. Compared side by side

### Settings and the look (src/view/settings)

"The original" is the program 1.5.1 beside which this was looked at. "Compared" means: the same steps in both, with pictures side by side and the files that both leave.

- [x] The look from the settings: the bundled themes, one's own with live reload (also of a file that is broken for a while), `overrides.toml`, size, weight and font of the text, roundness, scroll bars, glow, transparency. Compared for some of the themes and overrides, not for each.
- [~] Cards in `overrides.toml` for the sidebar, the pane, the header and the footer: `fill`, `border` and the sidebar's `padding` are drawn; `margin`, `radius`, `border_width`, `elevation` and the others' `padding` are read but do nothing
- [x] The theme that Omarchy has, also when it changes, and the desktop's light and dark through the portal, tried with a stand-in for each. Compared
- [ ] Light and dark from GSettings where there is no portal: "Follow system light/dark mode" is hidden then, the original shows it
- [x] The settings file: one with everything that the original writes is the same afterwards but for the setting that was changed. Unknown keys, and those of parts that are left out, stay. A comment is lost at the first change, as in the original. Differences: only what was changed is written, not all defaults; the name of a theme that isn't there stays instead of being replaced
- [x] The dialog: its pages, the search with marks and the way to the setting, by keyboard and pointer, and the questions over it. Compared in one size of window; for narrow ones there are only tests
- [x] General and Appearance: nearly every setting was changed in both, with the same names and values in the file. "Default view", "Remember view per folder", "Open folders and switch tabs while dragging", the custom date format, templates and "Privacy" are only in the newer source and were tried alone or by tests
- [x] The default directory, folders that searches leave out, templates and the folder of an action are chosen in the file chooser. Compared, with what both leave in the settings or on the disk; templates only by themselves, as 1.5.1 has none
- [x] The theme library: search, light and dark, a new theme, changing and deleting it, the picker for a colour. Compared. The picker's button "Done" looks plainer
- [x] The font of the interface: only fonts that have all letters and that this program can read. Compared. One that is written into the settings file by hand isn't checked for its letters
- [x] The language, with "Restart now". Compared
- [x] Keyboard: both maps, search, recording, a key that something else has, taking keys away, resetting. Compared but for "Reset all", which was only tried alone. Commands of left-out parts have no row
- [x] The keys for sound and video in the settings and in the list of shortcuts (F1)
- [x] Actions: new, from the library, changed, copied, deleted, turned off, exported, imported. Compared but for importing, which was only tried alone. An icon that isn't known stays in the file; the original drops it. The folder isn't watched
- [~] Integrations: installing, turning off, removing, commands to copy, with a catalog in a folder. Compared with made-up ones; the community's list is left for later
- [~] Unlocking encrypted volumes with udiskie: tried with tests, never with a real udiskie. Its state is read when the dialog opens, not all the time
- [~] Updates: channel, looking by itself or now, notes. "Install a specific release" and the dialog of an update are missing, as no release is signed for it
- [~] Diagnostics: only what this program relies on is checked. Running and copying the report compared. The text can't be selected
- [~] About: no row for the commit and no mark for previews; the links lead to this port
- [~] Thumbnails of encrypted volumes are removed from the system disk; never tried with a real volume
- [x] Rows for sound and video: playing by itself, where a video starts, decoding on a graphics processor and which way. Compared
- [>] Rows for plugins and units: hidden, their values stay

### Dialogs (src/view/ask)

Looked at beside the program 1.5.1 (`tools/pair`) unless a line says otherwise. Where the source is newer, it counts.

- [x] Taken names while copying, moving and packing: replace, keep both, skip, merge, for one or for all; which answer has the keyboard first
- [~] Both files are compared in two lines of this program's own, with size and date
- [x] Deleting for good, emptying the trash and restoring: how much it is, also on servers, and that nothing brings it back. Return presses the button that has the keyboard, which is Cancel where nobody asked for deleting. The trash was only tried here: the original's shows nothing without GVfs's own
- [x] Errors with what can be done about them; several failures in one; a dialog over another
- [x] Properties: of files, folders, several items and the trash, on this machine and on WebDAV, FTP and SSH servers; sizes counted meanwhile; permissions, which are saved at once; the owner and group; what opens it; size and camera of pictures
- [~] After a permission is saved the keyboard stays on it; in 1.5.1 it sometimes goes to the cross. "Pin" isn't offered for Network, which is in the sidebar already
- [x] Details of sounds and videos in Properties: size, length, rates, codecs, HDR, channels, subtitles, chapters. Never compared side by side
- [ ] Details of documents in Properties. For PDF files the original has none either
- [~] Customizing: colours, icons, emoji, back to the default. The colours were compared, the picker for a colour of one's own and that for emoji weren't
- [x] Compressing: name, format, password, a taken name; the password of an archive that is locked, right and wrong
- [x] "Connect to server", from the menu of Network: the address, the warning about connections that aren't encrypted, name and password, a wrong one, the key of an SSH server. With real servers on this machine
- [x] Open With: programs for the type and all others, searched, with their icons; "always" makes one the default
- [~] Drives: properties, unlocking, formatting with its last question, programs that keep one busy. Only with a stand-in for UDisks2 and by tests, not beside the original
- [~] Programs that are missing: what is offered and the command that installs them. Only by tests
- [x] By keyboard only: Tab, Return, Escape, Left and Right between the buttons, the outline that only keys bring; the same in 10xer mode
- [~] The arrows that nothing else takes move to the nearest control in the original, from the colours down to the icons for instance; here only Tab goes there
- [x] Short buttons are at least 72 wide, and the main button of an error is blue, as in the source; 1.5.1 has narrower ones
- [x] Passwords: overwritten when their dialog goes away, never in what a screen reader gets nor in a log

### Finding, and keys by the letter (src/view/find)

Compared with the program 1.5.1 step by step (`tools/pair`) unless a line says otherwise. Where that is older than the source, the source and its documentation count.

- [x] The filter of a folder (Ctrl+F, or by typing), with patterns, `docs/` to go into a folder, in all views, with what stands there when nothing matches; it closes in columns when the keyboard goes elsewhere
- [x] Results from the folders below as they are found, with where they are; they follow what changes on the disk within about a second
- [x] A result that gets another name stays selected under it, by F2 with Return or Tab and by `r`, and Delete right after takes it. All keys wait up to two seconds for the name, so that quick typing reaches the right field; the program 1.5.1 loses it in columns. Compared by the files that both leave, in all three views
- [x] Search (Ctrl+K) over the home folder or all drives, with places that were used before anything is typed; the jump to a folder (Ctrl+Shift+K) with frequent ones, pinning from it. The original has no commands or prefixes in it either
- [~] Search from the root of a server that is open: not tried with one
- [x] Jumping by the first letters of a name when typing doesn't filter
- [x] The window with all shortcuts (F1), its categories and its search. The keys for the size of thumbnails stand there in every view, as in the source; 1.5.1 leaves them out in columns
- [x] The 10xer mode: moving, ranges, find with `n` and `N`, yank, cut and paste, the prompts in the last line, sequences with the panel of what can follow (`g`, `s`, `c`, `t`, bookmarks), Escape taking back one thing at a time
- [~] In the 10xer mode Ctrl+T does nothing while a prompt is open, where the original opens a tab; the keys that turn the mode on and off do nothing while a menu is open
- [~] "Copy as" and each step with tabs in the 10xer mode have tests, but weren't compared by what is on the clipboard and by pictures
- [~] The splash of the 10xer mode has fewer branches in its lightning, and needs the graphics processor
- [~] Small things: when what a 10xer filter shows is renamed so that it doesn't match, the cursor goes to the next entry, in the original to the first; Escape after a long way down in results keeps the row that was on top; an empty folder keeps the keyboard, which the original gives to a button; the last line stands 1 px off in places
- [x] Speed with 100,000 files in the folder, 900x420 and drawn by software: while typing in the filter, in `/` and in the search, a pass takes 2 ms at most, painting 4, 8 and 14 ms. The time from a key to the last result wasn't measured

### The file chooser (src/view/choose)

One window for other programs, "Move to…", "Copy to…", "Extract to folder…", "Send to" and Settings: the views of the main window with a bar below them. Compared with `strata --portal` 1.5.1, both asked over the bus with the same requests; the answers were the same to the letter.

- [x] Opening one file, several, folders; saving one and several: the bar with name, filter, choices as lists and switches, "Open files read-only", the button's own text, errors. Compared by pictures
- [x] What is typed: names, paths (relative, `~`, quoted, `file://`), folders to go into, and why something can't be used; suggestions with Tab, arrows, Return and Escape. The original's cases are tests
- [x] Saving over something asks, with Cancel first. A folder of that name, a name that isn't UTF-8, and a link that leads nowhere are told apart. This program never writes the file itself
- [x] A double click counts when the button is let go. Return and Ctrl+Return, Space, Escape one step at a time, F1, Ctrl+F and Ctrl+K, whose results go through the filter; there Return only shows a file. The 10xer keys with their hints. Compared
- [x] New folders, renaming, properties, compressing and the trash, as the original's short menu has them; nothing is opened, dragged out or opened in a tab
- [x] Files by their address: the circle, what has come, cancelling, and the question whether a picture that the filter doesn't take is made into a PNG. Compared with a server of its own. Escape stops the download first; the original closes the window
- [x] The size: by the screen and the window that asks, and what it is resized to is kept for the next. Compared
- [x] With fingers, which the original doesn't have: the name and the buttons are at the top, where no keyboard on the screen covers them; a tap selects, several files have ticks, several folders "Select"; the window takes nearly all of the screen. Tried at 1024x768 and 768x1024 with made-up fingers and keyboard, also turned while typing; never on a real tablet
- [~] A second "Move to…" from the same window while one is open cancels the first; the original brings the first to the front
- [~] Within one device ("Send to", "Choose folder…"): without a sidebar and without Ctrl+K, and nothing outside is taken. A link in it that leads elsewhere is refused. Tried by itself with a folder that stood in for a device, never with a real one
- [~] An error goes away when another folder is opened; in the original it stays until the next try

## Packages

- [x] Arch Linux: x86-64 and aarch64, each built and tested on a machine of its kind; ARMv7 with NEON, built on x86-64 with the ARMv7 port of Blood. The original has none for ARMv7
- [~] The program on ARMv7: all tests pass under qemu but those that qemu can't run, and the whole program was used in a window there: columns, icons, copying, renaming, the trash and undo, search, settings. Previews need a sandbox that qemu doesn't have; their tests passed with a real ARM kernel. 1.5.1 was used on a third iPad and scrolled at 60 pictures a second there; what came after it was not yet
- [x] The desktop entry, its icon and the notices. The D-Bus service for "show in folder" comes along turned off; the README says how to turn it on
- [x] The program is one file with its fonts, icons, themes and languages, and links only glibc
- [x] A checksum for each file of a release
- [-] Releases signed for updating in place: pacman installs the packages, and the program only tells of new versions, also a copy that didn't come from a package
- [-] Packages for Fedora, Nix and the AUR, and the scripts that install and remove without a package

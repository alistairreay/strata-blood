# Porting guide

This is a port of [Strata](https://github.com/lgse/strata) (Rust, Rune) at commit `c311f006`, version
1.5.1, to [Blood](https://github.com/anomalyco/blood) 0.0.28. The goal is **every feature**, in a program that
is smaller, uses less memory, less CPU and less GPU, and is faster. The same files on disk (settings, bookmarks,
themes, plugins, actions, sessions) work with either program.

The original is in `/home/user/strata`. Its `docs/*.md` say what a feature does, its `tests` and
`tests/qa` scenarios say what exactly. Port behaviour, not structure: 480,000 lines of Rust should become
a fraction of that here.

## Scope

The first release (1.5.1) is the whole file manager, with previews of images, text and archives. The second (1.6.0) adds:

- previews of Markdown and HTML as pages, of PDF, and of sound and video with a player
- the file chooser for other programs (XDG portal), which also asks for folders within the program ("Move to…", "Browse")
- a form of the interface for fingers: `docs/TOUCH.md`, which everything new follows from the start

Left for later: Luau plugins, office documents, sheets, 3D models, routes, camera RAW (see the top of `docs/PARITY.md`). Settings that
belong to them are read and written back unchanged. Whatever comes from a stranger's file is read in the sandbox. Two machines set
the pace: a desktop with Hyprland, and an iPad 3 (ARMv7, Cortex-A9, 1 GB, GLES2, 2048x1536, touch), where 60 frames a second is
the goal and has been reached.

## Rules

1. **No toolkit, no big libraries at start.** The program links only libc. Everything else (libxkbcommon,
   HarfBuzz, FreeType, EGL/GBM/GLESv2, libgio for GVfs, libarchive/unrar ...) is opened with `dlopen` the first
   time something needs it, and the program goes on without a library that isn't there.
2. **Nothing runs when nothing happens.** No timers that tick for their own sake, no polling. An idle window
   uses 0 % CPU and draws no frames. Everything waits in one `poll` in the main loop.
3. **The main thread never waits for a disk, a network or a program.** Work that may take time goes to a
   thread and comes back through a mailbox and an eventfd. Results carry the request's number so that stale ones
   are dropped.
4. **Paths are bytes.** `std.bytes.Bytes`/`Vec<u8>`, not `str`. Names that are not UTF-8 must survive every
   operation. Show them with `std.text.from_utf8_lossy`.
5. **Never lose data.** Port the original's order of operations, no-clobber placement, fsync and identity
   checks for file operations faithfully (`docs/filesystem-compatibility.md`). When unsure, refuse.
6. **32-bit too.** The program also runs on ARMv7 (`tools/build armv7`). A pointer, `size_t`, `long` and
   `off_t` there have other sizes: use `std.ffi.CSize`, `CSsize`, `CLong`, `COff`, and `strata.sys.word`.
   Don't declare a C function that returns a 64-bit number; let it write through a pointer. Struct layouts
   differ (`stat`: use `statx`, which is the same everywhere).
7. **Memory.** Keep what a list of 100,000 files needs small: one shared buffer for names and an array of
   small `Copy` records, not a heap object per file. Give memory back after something big (`malloc_trim`).
8. **Text for people goes through `strata.words.t("key")`**, with the original's keys from `data/locales`: `t1(key, "name",
   value)`, `t2`, `t3` and `tf(key, [("name", value)])` fill in `%{name}`; `count(kind, n)`, `size`, `rate`, `percent`,
   `integer`, `decimal`, `duration`, `list`, `sentences`, `quoted`, `error(errno)`, `detail` and `Dates` do the rest. They need
   `strata.sys.Sys`. After a change in `data/locales`, run `blood run tools/words.blood`.
9. **Everything visible uses the theme's tokens**, never fixed colours.
10. **Tests.** Every module gets tests next to it, `name_tests.blood`, that need no display. Port the
    original's cases that check behaviour, especially for file safety, parsers and keys. A test makes its
    own temporary directory.
11. Comments say what the reader can't see: why, limits, formats. In plain words, no narration.

## Blood

Read `/home/user/alistairreay/blood/skills/blood/SKILL.md`, then
`skills/blood/references/{language,traps}.md` there before writing any. `blood guide TOPIC` and
`blood map --sig 'std.text.*'` answer most questions. `/home/user/alistairreay/omactivity-blood` (MIT) is a
complete program in the same style, and the base of `src/ui`; read it for how services, threads
(`collector.blood`), child programs and C libraries are used. `omacalc-blood` (MIT) has X11 and AT-SPI. Take
nothing from `omacam-blood`: it is GPL, this program is MIT.

    export PATH=/opt/blood/host:$PATH BLOOD_TOOLCHAIN=local
    blood check                       # the whole package, seconds
    blood test src/fs                 # tests of a folder or file; -k NAME for some
    tools/test-as-user src/fs         # the same as uid 1001: GitHub and users are not root
    tools/test-armv7 src/fs           # the same on 32-bit ARM under qemu: once for all that calls C
    tools/pair my.sh                  # does the same in the port and the original: pictures side by side
    tools/fingers my.sh               # uses it with fingers, on a made-up tablet of 1024x768 at scale 2: pictures (the commands are in it)
    tools/monkey out/strata 7 120     # random keys and clicks for 120 s, in a cage: does it end by itself?
    OPT=0 tools/build                 # to try things: a quarter of the time, names where it ends
    tests/real-servers                # connecting and copying with a real SSH and Samba server, as root
    tools/build                       # release build into out/strata
    tools/build armv7                 # the same for ARMv7, and a smoke test under qemu
    tools/test-cage-armv7             # before every release: that program with a kernel for ARM: the cage, programs in it, a video

GitHub builds only what is tagged or started by hand, to save its minutes: don't start it, test here.

The machine is shared by several agents: 4 cores, 16 GB. Check and test only your own folder while
working. Never run a test suite in a loop, never leave a program running.

Pure packages can be added to `package.blood` with `caps: []`: `image`, `svg`, `md`, `html`, `xml`, `zip`,
`tar`, `xz`, `lz4`, `brotli`, `pdf`, `syntax`, `fuzzy`, `regex`, `toml`, `yaml`, `csv`, `mermaid`, `math.tex`,
`diff`, `lua`, `time`, `bsqlite`. Run `blood pkg lock` after. Look at what a package can do before using it, and
at what it adds to the size: `ls -l out/strata` before and after.

## Layout

A folder is a namespace: `src/fs/*.blood` is `strata.fs`. A folder inside it may be its own
(`src/fs/ops` is `strata.fs.ops`). Each has one owner; another agent's folder is read, not edited. If you
need something from it that isn't on `main`, add a line to `docs/NEEDS.md` (who needs what from which folder, with
the signature you would like), land it, and go on with something else or with a stand-in in your folder. Look at
`docs/NEEDS.md` for your own folder each time you land; do what it asks early, and remove the line. A mistake
in someone's code that stops you may be fixed there, with a small commit of its own.

| Folder | What | From |
|---|---|---|
| `src/sys` | system calls, child programs, paths, number parsing | everyone may add |
| `src/bus` | D-Bus client, session and system | everyone may add |
| `src/words` | `t(key)`, plural forms, dates, sizes; 20 languages | strata-core i18n, data/locales |
| `src/fs` | locations, entries, listing, sorting, watching, search, trash listing, mounts, MIME types, bookmarks, recent files, the `Browser` state machine | strata-core/model, strata-fs/{adapters,app,services} |
| `src/ops` | copy, move, link, rename, create, trash, delete, restore, undo, conflicts, archives, leftovers, jobs | strata-fs/adapters/local_operations |
| `src/remote` | GVfs through libgio, mounting, network discovery, UDisks, admin access, device actions | strata-fs volume/gio, strata-app drive_ops |
| `src/desktop` | settings, keys and keymaps, sessions, themes' files, updates, custom actions, templates, file providers, portal and udiskie setup, applications and default programs, single instance | strata-desktop, strata-app |
| `src/preview` | everything that turns a file into something to show; the sandboxed helper; thumbnails | strata-preview |
| `src/plugin` | Luau plugins: manifest, runtime, host functions, view tree | strata-luau, strata-plugin-ir, strata-app/plugins |
| `src/ui` | window, input, drawing, text, animation, theme tokens, controls | strata-platform, strata-kit, strata-components |
| `src/view` | the file manager's interface, one file or folder per part | strata-app |
| `src/view/doc` | Markdown and HTML as a page | strata-components/document_view, strata-app/preview/document |
| `src/view/pdf`, `src/preview/pdf*` | PDF | strata-components/pdf_view, strata-app/preview/pdf, strata-preview/sandbox_helper/pdf |
| `src/preview/media` | reading, decoding and hearing sound and video | strata-preview/media, sandbox/media, sandbox_helper/media, strata-app/preview/media/{stream,peaks,storyboard,details} |
| `src/view/play` | the player | strata-components/media_player, strata-app/preview/media |
| `src/view/choose` | the file chooser's window | strata-app/chooser, host/chooser_window |
| `src/desktop/portal` | the portal: requests of other programs, their windows, setting it up | strata-app/portal, host/portal, strata-desktop/portal_setup |
| `src/main.blood`, `src/run.blood` | options and the main loop | src, strata-app/application |

## How parts talk

**Services.** Functions that touch the system say `needs { strata.sys.Sys }`. A folder that needs more C
functions declares its own `extern service` in its folder and adds the symbols to `package.blood`; those of
a library that is opened later are called by address (`strata.sys.library`, `function`, `call`, or an
`@indirect` function of the folder's own service for other argument types).

**Background parts** (a watcher, a search, an operation, the bus, a thumbnailer) are a struct with:

- `fd` (or `fds() -> Vec<i32>`): the main loop polls it for input;
- `due() -> i64`: the time (`strata.sys.now_ms`) it wants to be called at the latest, or `std.i64.MAX`;
- `take(mut self, now) -> Vec<Event>`: called when the descriptor is readable or `due` has passed. It never
  blocks. Its folder defines the `Event` enum.

**The interface is immediate mode.** Every pass, a part's `show(mut ui: strata.ui.Ui, mut state, box)`
declares what is on the screen *and* handles its input: `if ui.button(id, box, label).clicked { ... }`. There
is no tree of widgets and no messages. `Ui` hashes what is declared into tiles and paints only the tiles
that changed, so declaring everything again is cheap; a list declares only the rows that can be seen. A pass
happens only after input, a finished job, or when something asked for another frame (`ui.again_at`).
See `docs/UI.md` for the functions; `src/ui/ui.blood` is the truth.

**State.** `strata.view.App` owns everything: one `Session` (settings, theme, bus, jobs) and a `Window` for
each window with its tabs. Parts keep their own state in a struct they define; `App` has a field for each.
A part acts on the program through `strata.view.Todo` items that it pushes to `app.todo`, which the main loop
carries out after the pass.

## Working together

Each agent has a git worktree in `/home/user/wt/<name>` on a branch of that name. Commit there, small and
often. When something others can use works, run `tools/land` in the worktree: it rebases on `main`, checks the
package and moves `main`. Land early (types and signatures first), and at least each time a piece is
complete. Never leave `main` broken. If a rebase conflicts in `package.blood` or `package.lock`, keep both sides
and run `blood pkg lock`.

Commits end with:

    Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
    Claude-Session: https://claude.ai/code/session_01QrR7Wj8UKgKQj4TLQ2MMXU

**`docs/PARITY.md` is the ledger.** It lists the original's features by folder. Mark yours: `[x]` works and
is tested, `[~]` works in part (say what is missing), `[ ]` missing, `[-]` left out on purpose (say why). It must be
honest: it goes into the README. Add lines for features you find in the source that are not listed.

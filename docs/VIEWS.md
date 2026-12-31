# The file manager's screens

`src/view/app.blood` has what all parts share: `App` (the files' readers, the keymap, the window, the parts' own
states), `Window`, `Tab`, and `Todo`. `src/run.blood` is the loop. Read both first; they are short. Then `docs/UI.md` for the kit,
and the doc comments of `src/fs/browser` for everything a tab knows and does.

## Parts

| Folder | What | In the original (`strata-app/src` unless said) |
| --- | --- | --- |
| `shell` | the window's bar and its buttons, tabs, the location (breadcrumbs and typing), the pane's header, the sidebar with places, pins, devices, network, the footer | `shell`, `sidebar`, `tab_strip`, `location`, `pane_header`, `footer`, `slots`, `device_labels`, `new_window` |
| `files` | columns, icons, list: rows, icons of files, sorting by headers, rubber band, renaming in place, dragging and dropping, empty and failed folders | `columns`, `icons`, `list`, `folder_views`, `listing`, `entry_icon`, `icons`, `sort`, `rename`, `dnd`, `drop_dialog`, `pointer`, `pane` |
| `act` | opening, making, copying, moving, trash, deleting, undo and redo, clipboard, context menus, the dock of running transfers, terminal, custom actions, shelf, servers for the browser | `commands`, `menus`, `clipboard`, `transfer`, `undo`, `trash`, `launch`, `terminal`, `custom_actions`, `shelf`, `leftovers`, `archive`, `write_access` |
| `ask` | dialogs: conflicts, deleting, errors, properties, customizing folders, compressing, connecting to servers, drives, open with, passwords | `conflict_dialog`, `error_dialog`, `properties`, `customize`, `compress`, `connect_server`, `drive_dialogs`, `mount_prompts`, `open_with`, `missing_tools`, `open_failed`, `rename_failed` |
| `find` | the palette (commands, folders, search in subfolders), the filter, jumping by letters, sequences of keys, the 10xer mode's keys, the list of shortcuts | `palette`, `filter`, `shortcuts`, `tenxer`, `window_keys` |
| `settings` | the settings dialog, all pages; the look of the program made from the settings | `settings_dialog`, `appearance`, `theme`, `interface_font` |
| `peek` | the preview beside the files (images and text), thumbnails for `files` | `preview`, `peek`, `thumbnails`, `details` |

What widgets look like, to the pixel, is in `strata-components` and `strata-kit`. `strata-gallery` shows how they are used.

Each part has a `State` in `App` and the same functions; keep their signatures:

- `show(mut ui, mut app, mut b)`: declares it in every pass. It cuts what it needs off `b`; the order of the parts is in `App.show`,
  and `files` gets what is left. Popovers, menus and dialogs are declared by the part they belong to.
- `run(mut ui, mut app, command) -> bool`: does one of the 186 commands if it is this part's and possible now. Keys, menus and the
  palette all come through `App.run`, so a menu item is a command wherever there is one.
- `fds`, `due`, `take`: background work, as in `docs/PORTING.md`.

State that a part needs from another is read (`app.shell.x`) or changed through a function of that part's folder; say in
`docs/NEEDS.md` what you are missing, with a signature. What must happen outside of a pass goes to `app.todo`. Add variants to `Todo`,
and fields to `App`, `Window` and `Tab`, as you need them: small commits of their own, landed at once.

Settings are in `app.saved.now` (`strata.desktop.Settings`). To change one, set it there and call `app.save(mut ui)`: it is written to
the file in the background, and what depends on it is redone. What is kept per folder is in `app.folders.views`; call
`app.folders.changed(now)` after a change. `app.version` goes up with every change of either, also when another program made it, so
remember it with whatever you derive from them. `strata.view.settings` makes the look from the settings: read `ui.look`, never set it.

Texts go through `strata.words` (`t`, `tf`, `count`) with the original's keys, which are the English texts. Text in
`data/locales` that nothing uses is a hint that something is missing.

## Speed

A pass over a window with a folder of 100,000 files should take less than 1 ms here and 5 ms on the iPad 3. So: touch only rows
that can be seen, allocate little per row, no work per entry of the folder in a pass. Nothing may wait for a disk in a
pass or in `take`. When nothing happens no pass is made.

## Looking at it

`tools/build` makes `out/strata` in half a minute (`OPT=0 tools/build` is quicker). Run it in your own headless Sway with your own
`XDG_RUNTIME_DIR` and `HOME`; `tools/compare` shows how, with `wtype` for keys and `grim` for pictures. The original to compare with is
`/opt/strata-orig/strata-1.5.1-x86_64-unknown-linux-gnu/strata`: take a picture of both with the same folder, window size and theme, and
look at them side by side. Do that for everything you draw. When done, `tools/quit DIR` ends
all that runs with that `XDG_RUNTIME_DIR`: closing Sway alone leaves GVfs and the program, and the machine has 128 inotify instances for all. Pointer input: see how the kit's owner does it
(`docs/UI.md`), or a small program that speaks `zwlr_virtual_pointer_v1`.

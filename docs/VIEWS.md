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
| `doc` | Markdown, HTML and rich text as a page, for `peek` | `document_view` in `strata-components`, `preview/document`, `preview/viewer` |
| `peek` | the preview beside the files, thumbnails for `files` | `preview`, `peek`, `thumbnails`, `details` |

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

There can be several windows. `app.win` is the one that is spoken of: in `show`, `run` and what comes of a tab it is the right one,
and `ui` speaks of the same one. The others are in `app.others`. So what a part remembers of one window (a text that is typed, a drag, a
menu, how far something is scrolled, an open panel) must not be in its `State` but in a struct of the part in `Window`:
`pub shell: strata.view.shell.Here = strata.view.shell.Here {}`, used as `app.win.shell.x`. `State` keeps what all windows share. In `take`
`app.win` is just the last one that was shown: before telling something about a tab, call `app.turn_to_tab(mut ui, number)`, which
answers false when the tab is gone; `App.take` turns back. After a change of settings, all windows' tabs are out of date, not only
those of `app.win`: remember `app.version` in your struct in `Window`. `Todo.NewWindow` opens a window, `Todo.CloseWindow` closes this one,
`Todo.Quit` all.

Settings are in `app.saved.now` (`strata.desktop.Settings`). To change one, set it there and call `app.save(mut ui)`: it is written to
the file in the background, and what depends on it is redone. What is kept per folder is in `app.folders.views`; call
`app.folders.changed(now)` after a change. `app.version` goes up with every change of either, also when another program made it, so
remember it with whatever you derive from them. `strata.view.settings` makes the look from the settings: read `ui.look`, never set it.

Texts go through `strata.words` (`t`, `tf`, `count`) with the original's keys, which are the English texts. Text in
`data/locales` that nothing uses is a hint that something is missing.

## Kinds of previews

`peek` does what all previews have in common: following the files, fetching from servers, the header with the name, "open" and "close",
the bar for searching. What makes one kind is in `src/view/peek/kinds.blood`, one line for each kind in every function: what is asked
of the helper (`Panel.begin`), what is drawn (`draw`), the header's buttons (`Panel.tools`, `use_tool`), searching (`Panel.hits`, `find`,
`find_step`, `find_end`), keys (`pressed` while the files have the keyboard, `command` for commands), and what happens when another file is shown
(`Panel.shut`), when nobody sees the panel (`Panel.in_sight`) and before the file is opened elsewhere (`leaves`). Its top says how to add
one. The kinds themselves are folders of their own: `doc` for Markdown, HTML and rich text as pages, `play` for sound and video,
`pdf`. They know nothing of the panel.

A document has two views, the page and its source. A file begins with the one that the setting `render_documents_by_default` says;
the button in the header changes it for this file only, until another one is shown. `Request.flags` has `AS_PAGE` for the page; when there
can't be one the helper answers with the source and a warning that says why, and there is no button.

`doc.Page` draws a page. It cuts the document into units (a block, 3 KB of a long one, a row of a table); only units near the window are
laid out, the others have a guessed height. When a guess above the window was wrong, `Page.arrange` says by how much and
`Ui.scroll_shift` moves on, so nothing jumps. A place in the text is a unit, a cell of it and a byte in that cell's text (`Place`), which also
holds when a table is sorted. Pictures are asked for with `Previews.ask_beside`: the helper opens only what lies in the document's folder,
wherever links lead.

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
(`docs/UI.md`), or `tools/pointer`. `tools/pair SCRIPT` does all of this for both programs.

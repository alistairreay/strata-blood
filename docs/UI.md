# The interface kit

`strata.ui` is immediate mode: in each pass the program declares the whole window, and each part learns in the same
call what the user does to it. This file says how to use it; the doc comments in `src/ui` say the rest. Functions that
draw text or icons need `strata.ui.Kit`, which includes `strata.sys.Sys`: write `needs { strata.ui.Kit }` on views.
`tools/ui-demo` builds a window with all controls (`src/ui/demo/demo.blood`): the shortest examples are there.

## The loop

    let shell = strata.ui.Shell.new(strata.ui.derive(theme, tastes, overrides))
    let win = shell.window(strata.ui.Spec { title: "Strata" })        // 0: there is no display; shell.error
    loop:
        while shell.begin(win, now) { app.show(mut shell.ui); shell.end(now) }
        poll(shell.fds() and the program's own, until shell.due(now) or its own due())
        shell.take(ready fds, now)
        shell.wake(win)                      // when something it shows has changed by itself

`shell.closing(win)` says that the user wants it closed, `shell.lost()` that the display went away. There can be
several windows: see below.

`begin` answers false while nothing happened: an idle window makes no passes. A pass takes at most one press, key, drop
or paste, so a part never sees two at once. `ui.again()` asks for another pass before anything is shown: when a part
changed what an earlier part of this pass showed. `ui.again_in(ms)` asks for one later. Hit testing uses the areas of the
previous pass.

## Labelled options

Blood takes labelled arguments only for the fields of a last parameter that is a struct. Controls use that:
`ui.button(id, b, "Save", kind: .Confirm, icon: "check")` fills a `ButtonLook`. Text options are owned: `.clone()` what
you still need. Other trailing defaults go by position.

## Names

`strata.ui.id("sidebar")`, `id.with("home")`, `id.at(row)`: a 64-bit hash. The kit keeps scroll offsets, text cursors,
animations and what is open by `Id`, and drops them some passes after they were last declared. State that belongs to the
program stays in the program.

## Boxes

`Box { x, y, w, h }`, `strata.ui.box(x, y, w, h)`. A part cuts its box from the outside in; each cut answers the piece and
shrinks the rest: `b.cut_top(h, gap)`, `cut_bottom`, `cut_left`, `cut_right` (`b` must be a variable). Others answer a new box:
`inset(by)`, `trim(left: 4.0, top: ..)`, `center(w, h)`, `row(n, i, gap)`, `column(n, i, gap)`, `wide(w)`, `high(h)`, `move_by(dx, dy)`, `and(other)`;
`has(x, y)`, `right()`, `bottom()`, `empty()`.

## Look

`ui.look` has the theme's tokens, named as in strata-kit: grounds (`bg_base`, `bg_deep`, `layer_01`..`layer_04`, `surface_raised`,
`bg_accent`, `fill_muted`), states (`hover`, `pressed`, `selected()`), ink (`text_base`, `text_muted`, `text_faint`, `text_accent`, `icon_base`,
`icon_muted`, `icon_accent`), lines (`border_muted`, `border_base`, `border_strong`, `border_focus`, `std_border`), tones (`success`, `warning`,
`danger`, `info`, each `fg`, `bg`, `border`, `icon`), measures (`xxs`..`xxl`, `radius_xs`..`radius_xl`, `row_list`, `row_columns`, `row_sidebar`, `bar`,
`control`, `icon_sm/md/lg`), and the slots of single parts (`sidebar`, `list`, `collection`, `columns`, `icons`, `tabs`, `pane`, `scroll`, `media`).
Colours are 0xAARRGGBB; `strata.ui.color` has `fade`, `mix`, `blend`, `parse` ... `look.round(r)` is a radius under the setting for roundness,
`look.px(v)` a length that grows with the text, `look.between(compact, airy)` one that follows density.

A `Style` is a font, size, colour and line height: `look.ui`, `ui_medium`, `ui_compact`, `small`, `small_medium`, `body`, `text_small`, `mono`, `title`,
`heading`, and `look.gtk(em, font)` for dialogs. `st.in_color(c)`, `st.in_font(strata.ui.UI_BOLD)`.

Themes: `strata.ui.theme.bundled("tokyo-night")`, `read(id, toml)`, `omarchy(..)`; `derive(theme, tastes, overrides, active)` makes the `Look`; `ui.set_look(look)`.

## Areas

    let t = ui.area(id, b, flags)        // what is declared later lies above
    let t = ui.press(id, b)              // an area that Space and Enter press too

`Touch`: `hovered`, `pressed` (went down now), `down`, `released`, `clicked`, `count` (2: a double click; set for presses too), `right`
(a context menu is asked for: right button, or a finger that stays), `middle`, `dragging` (moved more than 8 px since the press),
`dx`, `dy` (since the last pass), `x`, `y`, `from_x`, `from_y`, `mods`, `finger`. Flags: `SCROLLS`, `TRACKS` (every move of the pointer on it makes a
pass), `DRAGS` (a finger drags it instead of scrolling: for handles, not for rows of a list, which the pointer drags anyway), `PASSIVE` (only tells `hovered`), `DROPS`.

For fingers (see `TOUCH.md`): `LIFTS` (a finger that stays takes it up: `lifted`, then `dragging`; `right` comes only when it lets go
without having moved), `SWIPES` (takes a finger that sets off sideways, and is not there for anything else: declare it before what lies in
it). A finger that comes down while something moves stops that and presses nothing. `ui.press` with less than `ui.look.target` also takes
fingers beside it. Rows of a menu that are `large` stand beside each other at its top. `look.button_high()` is the height of a dialog's
buttons. `ui.flick()` is how fast a finger was that has just let go, `ui.is_touched()` whether one is there.

A `Slide` is something that comes in from an edge and goes back: `go(open)`, `pull(t, by, speed)` with the area that the finger moves,
and `place(ui, id, ms)` tells from 0 to 1 how far it is in sight. `ui.shade()` darkens the window behind it, all at
once: a shade that changes with every picture has all of the window painted anew each time.

The pointer moving within one area makes no pass. For a list with thousands of rows declare one area for the list with
`TRACKS`, or one per visible row; `ui.over(b)` says whether the pointer is in a box. `ui.holds(id)`, `ui.pointer()`, `ui.mods()`,
`ui.cursor(.Hand)`, `ui.pinch()`, `ui.wheel(id)`.

## Focus and keys

    ui.focusable(id, by_press = true) -> bool   // takes part in Tab; answers whether it has the focus
                                                // (what Tab comes to is scrolled into sight)
    ui.focus(id, shown = false)  ui.unfocus()  ui.has_focus(id)  ui.focused()  ui.ring(id)
    ui.key("Ctrl+C") -> bool                    // takes the key if it was pressed and no one took it; "Enter|Space" for several
    ui.starts_at(id)                            // Tab starts here while nothing has the keyboard
    let n = ui.reach() ... ui.reach_last(n)     // what was declared since is reached last: bars that are cut off first
    ui.reach_after(id)                          // a list after the buttons over it
    ui.own_key(id, "Down") -> bool              // the same, only while id has the focus
    ui.stroke()  ui.take_key()                  // the key itself, to look up in a keymap:
                                                // press(sym: s.raw, held: s.held(), code: s.code, text: s.text, base: s.base)
    ui.typed() -> str                           // text that no one took, for finding by first letters

While text is typed in a field, the keys that edit text are kept from `key` and `stroke`; Enter, Escape, Tab, Up, Down and
those with other modifiers are not. While a dialog or menu is open only it gets keys. `strata.ui.chord("Ctrl+Shift+P")` reads a shortcut,
`Chord.label()` writes it, `Stroke.is(chord)` compares. The mouse's side buttons are the keys Back and Forward.

## Layers, clips, fading

    ui.layer(.Popover, keys = false) ... ui.layer_end()     // Popover < Dialog < Menu < Toast < Tooltip < Drag
    let was = ui.clip(b) ... ui.unclip(was)
    let had = ui.fade(0.5) ... ui.unfade(had)
    ui.sees(b)                                               // whether any of it can be seen

## Drawing

`fill(b, color, radius)`, `frame(b, color, radius, line)`, `lines(b, points, color, width)`, `rule(b)`, `shadow(b, blur, down, radius)`,
`gradient(b, from, to, down, radius)`, `surface(b, fill, radius)` (the ground of a panel), `text(x, y, s, st)`, `label(b, s, st, align, middle)` (one line,
cut with "…"), `paragraph(b, s, st, max: 3, align: .Center, anywhere: true)`, `paragraph_height(w, s, st, ..)`, `text_width(s, st)`,
`icon(b, "folder", color, size)`, `color_icon(..)` (in the icon's own colours, for the `ctp-` ones), `picture(b, id, radius)`. Names of icons are those in
`data/interface-icons` without `strata-`. Pictures: `ui.c.pictures.add(w, h, pixels)` answers the id, `drop(id)` frees it; `strata.ui.fit(b, w, h)` is the box
that keeps the sides. For the frames of an animation `replace(id, w, h, pixels)` keeps the id. A picture is scaled when it is painted, whole: of one that is
enlarged beyond the window, cut out what is visible. `ui.stretch(b, id)` paints one that is made larger or smaller all the time (a page while it is
zoomed): blurred between its pixels and without corners, but nothing is made anew for another size. Large ones go in bands of 256 rows, so that only
those in sight are given to the GPU. `pictures.add_as(w, h, pixels, solid)` is for those of which one knows whether they let something through.

`effect(b, shader, data)` draws a box with a fragment shader of OpenGL ES 2, for decoration that may be missing: `ui.effects` says whether it can be shown.
`Canvas.effect` in `src/ui/pictures.blood` says what the shader finds; pass the time in `data`, and `ui.again_in(8.0)` keeps it moving.

Drawing records; what is painted are the tiles whose contents changed. What scrolls is moved within the buffer, and only what comes into
sight is painted, as long as one plain colour lies under it (fill the ground before `scroll`, not in it) and nothing covers it whole.

The software draws, because the driver of a graphics processor takes more memory than the whole program. With the first picture the kit
measures how long a scrolled one will take (`Shell.too_slow`), and has OpenGL ES 2 draw if that is too long, or when an effect is shown.
`STRATA_RENDERER=gpu` or `software` decides it, or `shell.painter`. If the driver fails, also later, the software goes on with the same picture,
and `~/.local/state/strata/renderer` keeps that driver from being tried again; delete that file to try it.

## Motion

`ui.ease(id, target, ms = 120, curve = .Out, from)` moves towards the target and makes passes only while it does;
`ease_color(id, on, off_color, on_color)`; `cycle(ms)` goes round for as long as it is called. All stand still when motion is reduced
(`ui.still`).

## Controls

| Call | Answers |
| --- | --- |
| `button(id, b, label, kind:, icon:, enabled:, tip:, on:)`, `button_width(label, icon)` | pressed |
| `icon_button(id, b, icon, tip, enabled:, on:, size:, color:, ring:)` | pressed |
| `check(id, b, label, mut on)`, `toggle(id, b, name, mut on)`, `radio(id, b, label, on)` | changed |
| `segmented(id, b, labels, on)`, `segmented_width(labels)`, `dropdown(id, b, name, options, on)` | `Option<u64>`: the one chosen now |
| `slider(id, b, name, mut value, from, to, step:, ticks:)` | changed |
| `field(id, b, mut text, name, hint:, secret:, wrong:, bare:, most:, style:, pad:)` | `Edited`: `changed`, `submitted`, `cancelled`, `focused`, `gained`, `lost` |
| `select(id, from, to)`, `select_all(id)`, `selection(id)` | of a field, in bytes |
| `link`, `swatch` | pressed |
| `split(id, b)` | how far a divider was dragged |
| `tip(id, b, text, delay)` | after the area it belongs to |
| `progress(id, b, part)`, `spinner`, `badge`, `keycaps`, `banner`, `empty`, `skeleton` | |

What is open is known by its id: `ui.open(id, at)`, `close(id)`, `toggle_open`, `is_open(id)`, `any_open()`.

    if t.right { ui.open_menu(id, t.x, t.y, [item("open", "Open", icon: "folder", keys: "Enter"), line(), ...], MenuLook { header: [..], across: true }) }
    if ui.menu(id) is .Some(action) { ... }             // call it in every pass

`item(action, label, icon:, keys:, detail:, enabled:, danger:, checked:, sub:)`, `line()`, `title(label, icon)`. `set_menu(id, items)` changes an open one.
`MenuLook` has `header`, `starts` (at `x`, not centred there), `least` (width), `hidden` (until `set_menu`) and `across` (lines go to the edges,
as the original has it in the menus of files only).

    if ui.dialog(id, "Rename", subtitle: .., icon: .., width: ..) is .Some(p) {
        let d = p
        ... d.body.cut_top(42.0, 12.0) ...              // it becomes as high as what is cut from it
        let a = ui.actions(mut d, "Rename", "Cancel", danger, enabled)    // Enter and Escape as well
        ui.dialog_end(move d)
        if a != .None { ui.close(id) }
    }
    if ui.popover(id, 260.0) is .Some(p) { ...; ui.popover_end(move p) }      // closes by itself

`ui.toast(text, icon:, danger:, ms:, action:)`; `ui.toasted()` answers the action that was pressed.

## Scrolling and lists

    let v = ui.scroll(id, b, w, h, bars) ... ui.scroll_end(v)       // v.at(x, y, w, h): from contents to the window
    let rows = ui.list(id, b, count, row_height, pad, bars)
    for i in rows.first..rows.end { let b = rows.row(i) ... }
    ui.list_end(rows)

`rows.row_at(y)`; `reveal_row(id, row, high, pad, smooth)`, `reveal(id, box, margin, smooth)`, `scroll_to(id, x, y, smooth)`, `scroll_offset(id)`,
`is_scrolling(id)`, `scroll_keys(id)`; `keep_scroll(id, x, y)` before `ui.scroll` puts it there in this pass, for what is dragged or changes its size. Only visible rows are declared, so the length of a list costs nothing. Fingers and touchpads throw it,
as fast as the times say at which the window system saw them. What you move yourself goes by `ui.tick`, which is as even as the screen's pictures.

`tools/ui-demo && out/ui-demo --bench [SECONDS] [software|gpu] [paint [whole]]` rolls through 100,000 rows and says how many pictures were
missed and what they cost: in a window as large as the screen, or with `paint` 2048 by 1536 pixels in memory.

A table has headings over its rows. The columns are your list of `Column { id, title, width, least, most, align, sorts, fills, set }`
in the order shown; the kit changes `width` and `set` while the user drags an edge, everything else you do yourself:

    let t = ui.table(id, b, mut columns, .Some((sorted_column, descending)), count, row_height)
    match t.did { .Sort { column } => .., .Width { column, done } => .., .Fit { column } => .., .Move { from, to } => .., .Menu { x, y } => .., .None => {} }
    for i in t.rows.first..t.rows.end { let row = t.rows.row(i); /* draw */ t.cell(row, column) }
    ui.table_end(t)

A grid shares the width among cells of at least `least`:

    let c = ui.grid(id, b, count, least, high, pad, most_per_row)
    for i in c.first..c.end { let cell = c.cell(i) }       // and c.cell_at(x, y), c.per for the arrow keys
    ui.grid_end(c)

`reveal_cell(id, i, per, high, smooth)` scrolls to one, and `per_row(room, least, pad, most)` counts without drawing. Names of files under
icons: `ui.caption(b, name, style, lines)` breaks them where names are broken, leaves out the middle of those that are too long, and
answers the lines and the width, for a fill behind them (`ui.c.caption(name, style, w, lines)` first, then `ui.draw_caption(b, caption, style)`).

## Text of many lines

    let src = strata.ui.source(text)                    // kept with your state
    src.spans = ...                                     // Span { at, len, ink }: Ink is what a piece of code is
    let c = ui.code(id, b, mut src, "Source", CodeLook { numbers:, wrap:, edits:, ends:, bars:, style: })

A text to read, or with `edits` to write: only rows in sight are laid out, so a file of megabytes scrolls as a small one. It selects with the pointer,
by words, by lines (also from the numbers) and with Shift and the arrows, and copies; what is selected is `ui.selection(id)` and `ui.select(id, from, to)`,
in bytes. `c` has `changed`, `focused`, `left` (the left arrow in a text that is only read: leave it), `menu` (where the right button was; an edited
text shows its own menu) and `at_end`. `src.set_text(..)`, `src.append(more, most)` for a log, then `ui.scroll_to(id, 0.0, 1e9)` if it was `at_end`.
`src.find(words)` marks what it finds in `src.found`; `ui.code_reveal(id, src, at, row_height)` brings a place into sight. In a text that is written Tab
indents and Ctrl+Tab leads out; `ui.editor_frame(id, b)` draws a frame and answers the room in it. After `changed` give it new spans: `src.turn` counts.

## The clipboard and dragging

    ui.copy_text(s)   ui.copy_as(clips)          // clips: Clip { to: NOBODY, kind, bytes }, the same thing as each of several kinds
    ui.copy_as(strata.ui.file_clips(uris, cut, text))      // files, as this and other file managers read them
    ui.can_paste(strata.ui.file_kinds())   ui.clip_own     // whether there is any of that; whether it was copied here
    ui.paste(id, kinds)                          // asks; text if no kinds are given
    if ui.pasted(id) is .Some(clip) { if clip.files() is .Some((uris, cut)) { .. } }       // in a later pass; no kind: there was nothing
    ui.asks.push(.Uncopy)                        // after files that were cut have been moved

Out of the window: when a touch starts `dragging`, once, `ui.drag(Drag { clips, actions: [.Copy, .Move, .Link], label, icon, count })`. When it is over,
`ui.drag_over()` answers what became of it (`.None`: nothing). Into it, over an area with `DROPS`:

    if ui.drop_over(id) {                        // something is dragged over it; ui.drag_is_own(), ui.drag_has(kind)
        ui.accept(strata.ui.file_kinds(), if ui.mods() & CTRL != 0 { .Copy } else { .Move })     // in every pass, or it can't be dropped
    }
    if ui.dropped(id) is .Some((clip, action)) { .. }      // action: what was agreed on with the other program

## The window

`ui.w`, `ui.h`, `ui.window` (`maximized`, `fullscreen`, `tiled`, `server`; `floats()`), `ui.active()`. The program draws its own bar:
`ui.asks.push(.Move)`, `.Minimize`, `.Maximize`, `.Fullscreen`, `.Close`, `.WindowMenu { x, y }`, `.Title { text }`. The edges of a window
that floats are dragged without your doing.

`Shell.window(spec)` opens as many windows as you like; each is declared by its own `begin(number, now)`..`end(now)`, and `ui` keeps their states
apart. `close(number)`, `closing(number)`, `present(number, token)` (to the front). Before you start another program: `ui.ask_token(id)`, then
`ui.token(id) -> Option<str>` in a later pass is its XDG_ACTIVATION_TOKEN, and its DESKTOP_STARTUP_ID ("" if there is none).

## Accessibility

`ui.say(id, role, name, b, flags, value)` tells a screen reader what is there; controls do it themselves, views do it for rows, tiles,
lists, tabs and dialogs. It costs nothing while no one listens (`ui.listened`). The kit makes the AT-SPI tree of it, says what
changes, and has the area with that id clicked when the reader presses it: so `id` is that of the `ui.area` or `ui.press`, and what is said
first (`.List`, `.Dialog`, `.Tabs`, `.Table`, `.Group`) holds what is said after it on the same layer and lies inside its box. The selected
`.Row` of a list counts as the one with the keyboard while no control has it. What one can't see on a row (its size, that it is a link)
belongs in `value`. The connection is there only while the session says that a screen reader is on (`org.a11y.Status`).

## X11

Where there is no Wayland the kit speaks to the X server itself; `DISPLAY` with an `ssh -X` works, more slowly. Nothing changes for views. What
X11 lacks: the graphics processor (so `ui.effects` is false), and input methods (dead keys and Compose work).

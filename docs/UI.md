# The interface kit

`strata.ui` is immediate mode. The signatures here are the plan the views are written against; the
kit's owner may refine them, keeps this file true, and tells the others.

## A pass

    ui.begin(size, scale, now)          // takes the queued input events, one press or key per pass
    ...parts declare themselves...
    ui.end()                            // settles hover, focus and layers; says whether to paint

Hit testing uses the areas of the previous pass, top layer first, so what is drawn over something also takes
its input. A pass that changed what an earlier part of it showed asks for another one: `ui.again()`.

## Identity

`Id` is a 64-bit hash: `strata.ui.id("sidebar")`, `id.with("home")`, `id.at(row)`. State that belongs to the
kit (scroll offsets, text cursors, animations, open menus) is kept by `Id` and dropped when it wasn't declared for
some passes. State that belongs to the program stays in the program.

## Look

`ui.look` has the theme as tokens (`Look`): `bg`, `surface`, `raised`, `well`, `fg`, `bright`, `secondary`, `muted`, `accent`,
`on_accent`, `line`, `hover`, `pressed`, `selection`, `danger`, `warning`, `success`, `scrim`, `shadow` ..., and the
metrics that depend on density and text size: `ui.look.row`, `.pad`, `.gap`, `.radius`, `.icon`, `.text`, `.small`. They
correspond to strata-kit's tokens, with its rules for deriving them from a Base16 or Omarchy theme.

## Areas and input

    ui.area(id, box, flags = 0) -> Touch
        // Touch: hovered, pressed (button went down now), down, released, clicked, double,
        //   triple, right (context click), middle, held (long press), dragging, dx, dy, x, y, mods, wheel
    ui.focusable(id, box) -> bool             // takes part in Tab; answers whether it has the focus
    ui.focus(id) / ui.has_focus(id) / ui.unfocus()
    ui.key(stroke) -> bool                    // takes this key when it was pressed in this pass and nobody did
    ui.typed() -> str                         // text typed in this pass that nobody took
    ui.cursor(shape)                          // what the pointer looks like here

    ui.layer(kind) ... ui.layer_end()         // Popover, Dialog (with scrim), Tooltip, Drag: over everything before
    ui.clip(box) ... ui.unclip()

## Drawing

`ui.fill`, `ui.frame`, `ui.lines`, `ui.text`, `ui.label`, `ui.paragraph`, `ui.icon(box, name, color)`, `ui.image(box, picture, fit)`,
`ui.shadow`, `ui.gradient`, `ui.fade(alpha) ... ui.unfade()`, and `ui.shader(box, kind, params)` for the 10xer effects.
Pictures are `strata.ui.Picture` handles made by `ui.pictures.add(w, h, bgra)`, dropped by a budget.

## Motion

    ui.ease(id, target, ms = 120, curve = .Out) -> f64      // moves towards target; asks for frames only while it moves
    ui.spring(id, target) -> f64
    ui.again_at(ms)                                         // a pass at that time

All are instant when motion is reduced (settings or the desktop).

## Controls

Each takes an `Id` and a `Box`, handles pointer, keyboard, focus ring and accessibility, and answers what
happened: `button`, `icon_button`, `toggle`, `checkbox`, `radio`, `segmented`, `slider`, `stepper`, `field` (one line, with
selection, undo, clipboard, IME, placeholder, error), `editor` (several lines), `dropdown`, `menu` (nested, with
shortcuts, icons, sections, typeahead), `popover`, `dialog` (header, body, actions, Escape and Enter), `tooltip`, `scroll`
(kinetic, bars, keyboard), `split` (drag to resize), `tabs`, `list` (virtual rows, any height), `table` (columns that resize and
sort), `grid`, `progress`, `spinner`, `badge`, `link`, `swatch`, `banner`, `toast`, `skeleton`, `empty`, `rich` (styled text with
selection and links), `code` (highlighted text, line numbers, selection, search).

## Layout helpers

`Box.cut_top(mut b, h) -> Box`, `cut_bottom`, `cut_left`, `cut_right`, `inset`, `split_h(n, gap)`, `center(w, h)`: a part cuts
its box into pieces from the outside in.

## Accessibility

`ui.say(id, role, name, state)` puts a node into the tree that AT-SPI answers from; controls do it themselves. The tree is
kept only while a screen reader is listening.

# What folders need from each other

One line each: `needed-by -> folder: what, with the signature`. The owner of the folder removes the line when it is on `main`.

- view/settings -> view/shell, view/files: `overrides.toml` can make cards of the sidebar, the pane, the header and the footer. `ui.look.{sidebar,pane,header,footer}_card` has `margin`, `padding`, `radius`, `fill`, `border`, `border_width` and `elevation` from it; so far only `fill`, `border` and the sidebar's `padding` are drawn (docs/themes.md of the original, "Cards").
- view/settings -> desktop: the list of shortcuts (`src/desktop/keys/reference.blood`, `MEDIA_ROWS` and "in media") names keys for sound and video, which this build doesn't play. The settings hide those commands (`LEFT_OUT` in src/view/settings/keyboard.blood).

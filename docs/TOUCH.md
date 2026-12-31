# With fingers

The original is made for keyboard and mouse. This port also runs on tablets: the machine to think of is an iPad 3, 1024 by 768
points (or 768 by 1024) at scale 2, 1 GB, two Cortex-A9 and GLES2, where every picture has to be ready in 16 ms. The interface has
one more form for that, not a second program: the same parts, larger, with buttons for what otherwise needs a key, a right
button or a pointer that rests.

**When.** `ui.look.touch` says it. The setting `touch_mode` is `auto`, `on` or `off`. `auto` follows what was used last: a finger that
touches turns it on, a click or wheel of a mouse, or a touchpad, turns it off; a pointer that only moves changes nothing. At the start
it is on when the seat has a touchscreen and no pointer. A change is taken at once but never under a finger that is down.
With `off`, and with a mouse, everything looks exactly as it does without this: comparing with the original goes on.
`STRATA_TOUCH=1` or `0` settles it for trying, whatever the setting says. The original leaves `touch_mode` in the settings file when it
saves (tried with 1.5.1); this port writes it only when it isn't `auto`.

**Measures.** `ui.look.target` is the least height and width of anything that is pressed: 44 with fingers, `ui.look.control` otherwise.
What is drawn may be smaller than its area. 8 between two things that do different things. Text is 15, not 13, unless a
larger size was chosen; targets grow with text that is larger than that. Take rows (`row_list`), bars (`bar`), icons (`icon_md`) and
controls (`control`, and `button_high()` in dialogs) from `ui.look`, never from numbers of your own, and most of it comes by itself.

**Nothing is hidden.** What shows up only under a pointer (sizes, close buttons, handles) is always there or somewhere else. Every
command of a context menu that people need is reachable without a long press as well.

**Taps.** One tap opens a folder; one tap on a file shows its preview, which has a button to open it. A long press selects and lifts:
let go for the menu, move to drag. "Select" in the bar, or a second long press, starts selecting: then a tap selects, rows have ticks,
and a bar at the bottom has what can be done with what is selected.

**Room.** The sidebar is a drawer that comes over the files when the window is narrower than 900 (from the button or the left edge);
the preview is a sheet over them when it is narrower than 1000. Both go back by a swipe, a tap beside them, or Back. In a tall window
dialogs and settings take the whole width.

**Moving.** Lists are thrown and stop under a finger. Two fingers change the size of icons and of what a preview shows. In a
preview a swipe goes to the next and the one before.

**Writing.** A field that gets the focus asks for the keyboard on the screen (`text-input-v3`), and what is written stays in sight when
that takes half of the window. What Enter and Escape do has buttons.

**Speed.** A pass and its painting on the iPad take under 16 ms; nothing that is thrown waits for a picture, a name or a file.

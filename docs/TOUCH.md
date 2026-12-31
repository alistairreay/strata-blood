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
What is drawn may be smaller than its area: `ui.press` and the buttons made of it take a finger that
comes down beside something smaller than 44 for it, as long as nothing else lies there. 8 between two things that do different things. Text is 15, not 13, unless a
larger size was chosen; targets grow with text that is larger than that. Take rows (`row_list`), bars (`bar`), icons (`icon_md`) and
controls (`control`, and `button_high()` in dialogs) from `ui.look`, never from numbers of your own, and most of it comes by itself.

**Nothing is hidden.** What shows up only under a pointer (sizes, close buttons, handles) is always there or somewhere else. Every
command of a context menu that people need is reachable without a long press as well.

**The bars.** One bar at the top: the sidebar, Back, the path, and at the right Search, Select, how the files are shown, and "more", which
has everything else that the small buttons do with a mouse (forward, up, a new tab, the filter, the order, settings, and what the menu
of the folder has). Tabs have a strip of their own above it once there are two. The window's own buttons are there only where the window
floats; without that the compositor has them. The line at the bottom says what is there or selected, and becomes a bar of buttons while
something is being selected, or can be pasted.

**Taps.** One tap opens a folder; one tap on a file shows its preview, which has a button to open it; two open it. A long press selects
and lifts: let go for the menu, move to drag. "Select" in the bar or at the top of that menu starts selecting: then a tap selects, rows
have ticks, and the bar at the bottom has what can be done with what is selected. (A second long press was to start it, too. It can't: the
menu of the first is open by then, and a finger that stays once more on the same file wants to drag it.) A finger that comes down to
stop what moves opens nothing. Where files are chosen for another program, a tap selects;
the preview comes along only beside the files, never as a sheet over the name and the buttons.

**Room.** The sidebar is a drawer that comes over the files when the window is narrower than 900 (from the button or the left edge);
the preview is a sheet over them when it is narrower than 1000. Both go back by a swipe (the preview by its header, downwards; its
contents scroll themselves), by a tap beside the drawer, or Back. Columns are all of one width, as many as fit with 300 each, and the
strip of them rests only where one begins. Below 900 a single one takes all of the width. In wider windows its other half stays free,
as in the original, and the next column or the preview comes to stand there, without the first one moving. Below 900 dialogs that show more than a question, and settings, take the whole width.

**Menus.** What is used most stands in one row at the top, with large icons and names below: cut, copy, rename, open with and the trash
for files; a new folder, a new file, paste, undo and forward behind "more". The rest is grouped by how often it is needed, so that the
menu of a file fits into a window 768 high. What a tap does anyway (the preview) and what belongs to the folder (a new folder) isn't in
the menu of a file. Where it still doesn't fit, it fades out at that end, with an arrow. After something went to the trash a line at the
bottom says so for six seconds and has a button that brings it back. Dialogs made for choosing from a list don't ask for the keyboard at first.
Pages of the settings always have their names, since no pointer rests on an icon.

**Moving.** Lists are thrown and stop under a finger; long ones have a thumb at the edge that can be grabbed. Two fingers change the
size of icons and of what a preview shows. In a preview a swipe goes to the next file and the one before, where nothing in it moves
sideways itself.

**Playing.** A tap on a video plays and pauses it, or shows and hides the buttons where they lie over it. Two taps on the left or right
of it jump 5 seconds, each further tap 5 more. The timeline takes a finger that is up to 10 beside it. Where it is low, the record, the
space around and the spectrum of a sound give way, never the timeline and the buttons.

**Writing.** A field that gets the focus asks for the keyboard on the screen (`text-input-v3`), and what is written stays in sight when
that takes half of the window. What Enter and Escape do has buttons.

**Choosing files.** The name and the buttons stand at the top of the file chooser instead of the bottom, since a window that floats isn't
always made smaller by the keyboard. The options stay at the bottom and are away while a name is written in a low window. "Select" ticks
several folders, as a tap goes into one; "more" has what the header of a column has for a mouse.

**Speed.** A pass and its painting on the iPad take under 16 ms; nothing that is thrown waits for a picture, a name or a file.

# What folders need from each other

One line each: `needed-by -> folder: what, with the signature`. The owner of the folder removes the line when it is on `main`.

- view/ask -> ui: in dialogs, arrow keys that no control takes move the keyboard to the nearest control in that direction, as Rune's `directional_focus` does (`rune-runtime/src/runtime/input/directional_focus.rs`). Now only Tab leaves a group.
- view/files -> fs/browser: `Column.watched` true as soon as the watch stands, not only after the first change, so that the first operation in a folder of 100,000 files doesn't read it again
- view/files -> remote: which servers were lost, for the red mark on their entries in Network
- view/files -> ui: `Touch` says when the middle button goes up, for scrolling by holding it
- view/find -> view/ask: "Close" in the dialogs for errors ("Unable to rename item", "Unable to open location") is red in the original, here it has the accent colour.

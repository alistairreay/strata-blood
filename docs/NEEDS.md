# What folders need from each other

One line each: `needed-by -> folder: what, with the signature`. The owner of the folder removes the line when it is on `main`.

- preview -> preview/doc: `pub fn strata.preview.doc.run(job: strata.preview.Job, kind: u16) -> strata.preview.Answer needs { strata.sys.Sys, strata.preview.Kernel }`, which runs in the file's own sandboxed process (see `src/preview/job.blood`); put the call into `work` in `src/preview/work.blood` when it is there. Page pictures of PDFs, thumbnails of documents, 3D models and routes would be kinds of it too, unless you say otherwise.
- desktop -> ui: in `Event.Key`, what is held as one mask with Shift, Ctrl, Alt and the logo key apart (`strata.desktop.keys.{SHIFT, CTRL, ALT, SUPER}`), and `base: u32`, the character the key types with nothing held (or 0). `strata.desktop.keys.press(sym:, held:, code:, text:, base:)` turns it into what commands are compared with; until then pass `other` as `ALT`.

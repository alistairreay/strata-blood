# What folders need from each other

One line each: `needed-by -> folder: what, with the signature`. The owner of the folder removes the line when it is on `main`.

- `src/fs/browser -> src/fs`: from the loader, by request number: `Batch { id, listing }`, `Done { id, truncated, can_write, can_trash, can_delete }`, `Failed { id, message, denied, not_mounted }`; from the watcher: `Upsert { entry, name }`, `Remove { name }`, `Move { from, entry, name }`, `Rescan`, `Gone` (the folder itself went away).
- preview -> preview/doc: `pub fn strata.preview.doc.run(job: strata.preview.Job, kind: u16) -> strata.preview.Answer needs { strata.sys.Sys, strata.preview.Kernel }`, which runs in the file's own sandboxed process (see `src/preview/job.blood`); put the call into `work` in `src/preview/work.blood` when it is there. Page pictures of PDFs, thumbnails of documents, 3D models and routes would be kinds of it too, unless you say otherwise.

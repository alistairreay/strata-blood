# What folders need from each other

One line each: `needed-by -> folder: what, with the signature`. The owner of the folder removes the line when it is on `main`.

- ops -> preview: `strata.ops.list_archive(file, bytes, name, password, stopped: () -> bool) -> strata.ops.Listing` lists zip, 7z and tar (`access`: open, needs a password, wrong password, unsupported; `entries` with `name`, `folder` and `size`; `why` if it can't) within the original's limits. It only reads the descriptor `file`, so it can run in the sandbox; needs `strata.ops.Files` (`strata.ops.Files.Live`, over `strata.ops.Calls`) and `strata.sys.Sys`.

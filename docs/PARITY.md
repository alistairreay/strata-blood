# Parity with Strata 1.5.1 (c311f006)

`[x]` works and is tested · `[~]` works in part · `[ ]` missing · `[>]` left for a later build · `[-]` left out on purpose

The first build is the file manager with previews of images and text. These wait for a later one; what was
written of them is on the branch named:

- `[>]` Plugins in Luau, their extras and catalog (`later-plugins`)
- `[>]` Previews of Markdown as a page, PDF, office documents, sheets, 3D models and routes (`later-documents`)
- `[>]` Audio and video: playing, details, storyboard, waveform, thumbnails; camera RAW; archive listings (`later-media`)
- `[>]` The file chooser for other programs (XDG portal), with windows that belong to another program's

<!-- Each owner keeps the section of their folder. One line per feature, as a user would name it. -->

## Files and folders (src/fs)

## File operations (src/ops)

## Remote places and devices (src/remote)

## Settings, keys and desktop integration (src/desktop)

- [ ] Settings: the file, its values and rules, live reload, session, folder views
- [~] Keys: every command with its keys in both maps, matching a press, sequences, problems of a key, labels and the list of shortcuts; the changes in the settings file are still to be read and written
- [ ] Themes: the catalog, own theme files, following Omarchy
- [ ] Applications: desktop entries, defaults, Open With, launching
- [ ] Custom actions and document templates
- [ ] udiskie setup, single instance, command line options
- [ ] Updates
- [ ] File providers and integrations
- [>] The settings of plugins and `--install-portal`; what the settings file has about plugins is kept as it is

## Languages (src/words)

- [x] 20 languages with every text of the original, checked against `data/locales` by a test; English as fallback
- [x] The language from the setting, or from `LANGUAGE`, `LC_ALL`, `LC_MESSAGES` and `LANG` as GNU orders them; a change applies at the next start
- [x] Plural forms, list separators, quotation marks, capitals (Turkish i), sentences joined per language
- [x] Numbers, sizes, rates, percentages and durations written as each language does
- [x] Dates: relative, ISO 8601, long, the system's (LC_TIME), and the user's own pattern
- [x] Reasons for failed file operations in words

## Previews (src/preview)

## Plugins (src/plugin)

## Window, drawing and controls (src/ui)

## The file manager (src/view)

## Packages

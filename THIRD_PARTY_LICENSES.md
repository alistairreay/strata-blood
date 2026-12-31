# Third-party notices

Strata in Blood is a port of [Strata](https://github.com/lgse/strata), whose design, texts and icons
it uses; that is under the MIT license in [`LICENSE`](LICENSE). It also includes, or derives assets
from, the following projects. The program contains no Rust code and none of Strata's Rust dependencies.

## Blood

- Project: <https://github.com/anomalyco/blood>
- Version: 0.0.28; for ARMv7 its port at <https://github.com/alistairreay/blood>
- Copyright: 2026 Anomaly
- License: MIT
- Included: the standard library and the packages `color`, `image`, `svg`, `text.font`, `md`, `html` and
  `ui.tokens`, as far as the program uses them

## Unicode emoji data

- Projects: <https://www.unicode.org/Public/18.0.0/emoji/>, <https://github.com/unicode-org/cldr>
- Version: Unicode emoji 18.0 and CLDR release-49
- Copyright: 1991–2026 Unicode, Inc.
- License: Unicode License V3
- Derived asset: `data/emoji.tsv`, the emoji, their names and their English keywords, written by `generate.py` of the original Strata
- Full license: [`data/licenses/Unicode.txt`](data/licenses/Unicode.txt)

The dialog that customizes folders and files offers them.

## JetBrains Mono

- Project: <https://github.com/JetBrains/JetBrainsMono>
- Version: 2.304
- Copyright: JetBrains s.r.o.
- License: SIL Open Font License 1.1
- Included asset: `data/fonts/JetBrainsMono[wght].ttf`, not modified, packed into the program
- Full license: [`data/licenses/JetBrainsMono-OFL-1.1.txt`](data/licenses/JetBrainsMono-OFL-1.1.txt)

## Lucide

- Project: <https://github.com/lucide-icons/lucide>
- Version: 1.35.0
- Copyright: Lucide Contributors and Feather Icons contributors
- License: ISC
- Derived asset: the icons in `data/interface-icons`, as compact paths tinted with the colours of the theme
- Full license: [`data/licenses/Lucide-ISC.txt`](data/licenses/Lucide-ISC.txt)

## Catppuccin VSCode Icons

- Project: <https://github.com/catppuccin/vscode-icons>
- Revision: `b6915da9f6889b683a110aa747de96c2820a537d` (v1.26.0)
- Copyright: 2023 Catppuccin, 2023 thang-nm
- License: MIT
- Derived assets: the icons of file types in `data/interface-icons`, and which names and endings they are for
- Full license: [`data/licenses/Catppuccin-VSCode-Icons-MIT.txt`](data/licenses/Catppuccin-VSCode-Icons-MIT.txt)

## Tinted Theming schemes

- Project: <https://github.com/tinted-theming/schemes>
- Revision: `fdca32a0d14ec80ad83a78a9ccb85592ca6cb9e1`
- Copyright: Tinted Theming and the scheme authors identified by the upstream files
- License: MIT
- Derived asset: `data/themes/catalog.toml`
- Full license: [`data/licenses/Tinted-Theming-MIT.txt`](data/licenses/Tinted-Theming-MIT.txt)

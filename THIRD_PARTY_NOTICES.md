# Third-Party Notices

This repository redistributes browser libraries and fonts for offline and
intranet use. The root MIT License applies only to the original Skills,
scripts, templates, and documentation authored for this repository. It does
not replace or supersede any third-party license.

## Bundled resources

- `web-resources-server/libs/` contains third-party JavaScript, CSS, images,
  workers, and webfonts. Copyright and license terms belong to their respective
  upstream projects. License files retained in individual library directories
  take precedence.
- `web-resources-server/fonts/` contains Inter, Roboto, Merriweather,
  JetBrains Mono, Noto Sans SC, Noto Serif SC, LXGW WenKai, and Zhuque
  Fangsong, Smiley Sans, and Resource Han Rounded CN font assets. These remain under their upstream font licenses,
  including the SIL Open Font License where applicable.
- `render-web-artifacts/assets/mermaid.min.js` is Mermaid and remains under
  the MIT License included in `render-web-artifacts/assets/mermaid.LICENSE`.

The machine-readable and human-readable resource catalogs are available in
`web-resources-server/inventory.json` and
`local-web-resources/components/catalog.md`.

## License-gated resources

The following resources are retained for compatibility and are never selected
by default by the Skill:

| Resource | Version | License note |
|---|---:|---|
| Handsontable | 16.1.1 | Commercial use requires confirming the applicable Handsontable license. |
| Intro.js | 8.3.2 | AGPL or commercial license. |
| fullPage.js | 4.0.37 | GPLv3 or commercial license. |
| TinyMCE | 8.1.2 | GPLv2-or-later or commercial license. |

Downstream users are responsible for confirming that their use, modification,
deployment, and redistribution comply with the applicable upstream terms.

## Additional resources

Arquero (BSD-3-Clause), simple-statistics (ISC), and Phosphor Icons (MIT) include their package LICENSE files. Smiley Sans v2.0.1 and Resource Han Rounded v0.990 include upstream SIL OFL 1.1 texts. Rounded font WOFF2 files retain the complete upstream glyph set. Per-file sources and checksums are recorded in `web-resources-server/resources.lock.json`.

## v6 distribution

- Heroicons, Element Plus, Floating UI Core and DOM, Interact.js, Lenis,
  Konva, PhotoSwipe and Three.js include their MIT notices. Leaflet includes
  its BSD-2-Clause notice. Material Symbols Outlined includes its Apache-2.0 license.
- Geist, Manrope, Space Grotesk, ZCOOL XiaoWei and ZCOOL QingKe HuangYou
  include their OFL licenses. Existing Inter, Roboto, JetBrains Mono and both
  WenKai families were subset for web delivery against the previous glyph
  coverage. The WenKai Medium subsets retain the old bold paths for compatibility.
- Review the [GSAP terms](https://gsap.com/standard-license/) and the
  [Remix Icon license](web-resources-server/libs/icons/remixicon/License)
  for the intended use. Tabler's older 200-filled and 300-filled variants
  remain for existing pages. Other variants include the new WOFF2 subsets.
- ApexCharts 5.3.5 is now marked license-gated. Review the
  [bundled terms](web-resources-server/libs/charts/apexcharts/LICENSE) before use.
- Chromium, FFmpeg, Pandoc and Pillow are external tools. They are not
  distributed as static browser assets. Package versions and origins of
  bundled files are recorded in the server lock and the renderer npm lock.

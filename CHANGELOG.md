# Changelog — Histogram Pro

All notable changes to this project are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

---

## [1.7.0.0] — 2026-12

### Added

- **Font and size for every text.** Axis labels and axis titles (each with their own), the labels of the mean, median, quartile, benchmark and normal-curve lines, the range bar (minimum and maximum boxes, shortcuts and summary), zone labels, value labels, legend, small-multiple titles, the statistics panel and annotations each have a *Font* and a *Font size*. The range bar grows with its text. Free, except on the cards that are Pro.
- **Annotations (Pro).** A new *Annotation* field: a text measure whose value, on the rows that have one, is shown as a note beside the bar that holds them — "Supplier strike", "New warehouse". One note per bar, with *(+N)* when it holds more; notes are written from left to right up to the maximum, clear of the bars, with a leader line and a dot. The tooltip of the bar shows the first note and *(+N)*. *Annotations* card: show, maximum notes (0–12, default 5), font, size, text colour, background and line colour.
- **Strip plot (Pro).** One dot per row under the axis, so the rows behind each bar are visible — gaps, clusters and single extreme values a bar hides. Dot size, colour and opacity. Above 5,000 rows, evenly spaced rows of the sorted data are drawn. The dots dim with the range bar, the selection and cross-highlighting, as the bars do.
- **Line width.** Mean, median, P25/P75, normal curve (Pro) and cumulative line (Pro), from 0.5 to 8. The legend draws each line at its width; the dots of the cumulative line follow it.
- **Background card.** A colour for the whole visual (empty = the style's) and *Transparent*. With small multiples, the style's background goes on each panel and the visual stays transparent, so the panel background and the visual background are set independently.
- **Copy or paste format** (*Style template* card). While editing, a panel inside the visual shows its formatting as text, to copy into another Histogram Pro in the same report or another one. Colours, fonts, sizes, lines and switches travel; texts, fx rules, bins, trims, cut points, the benchmark value and accessibility settings stay. No network, no files, no permissions. Free.

### Changed

- **Text sizes are in points**, like the native visuals. The default sizes are new (9 pt for axis, labels and legend; 10 pt for axis titles and small-multiple titles; 8 pt for annotations; 7 pt as the minimum, which can be set from 5 to 24 pt). A size you typed by hand keeps its number and looks about a third larger. The default font is the one shared by the TCViz visuals.
- **The chart shrinks as a whole in small tiles.** Below 760 × 440 px the chart is drawn at its full layout and scaled down (to 60 % at most), so it keeps its proportions instead of losing the plot to the axes. Text is never drawn below the minimum size.
- **Report-size layout.** The labels of the mean, median and quartile lines share a row when they do not touch, instead of one row per line. When value labels would overlap on narrow bars, the label of the taller bar is kept; every value is still in the tooltip. The note *"Axis clipped to the long tail"* has its own band and no longer covers the axis. The statistics panel is as wide as its text.
- **Pro preview watermark.** It now also says how to get Pro: *"1-month free trial: Buy now"*. No price, because it depends on the country.
- **Licensing.** Pro is sold on a new plan in Partner Center (`histogram-pro`). The visual accepts both plans: licences bought on the earlier plan keep working.

### Fixed

- **Selections that could freeze Power BI Desktop.** When a bar cannot use the exact filter (drill mode, or a model with no table.column target), the visual selects row by row; it now does so up to 1,000 rows and above that declines and says so. The exact filter is unchanged, up to 10,000 distinct values.
- **Filter and selection at the same time.** The exact filter and the row selection are never active together: applying one clears the other.
- **Context menu on a bar.** A bar that holds several rows opened the context menu with the identity of its first row only. It now opens without a row identity; a bar with a single row still passes it.

---

## [1.6.0.0] — 2026-11

### Added

- **Dynamic format strings.** Power BI now hands the visual the format string of each row. A histogram mixes rows in every bin, so when all the rows share the same string — the currency chosen in a report, a calculation group — the axis, the bin ranges in the tooltip, the mean, median and quartile lines, the statistics panel and the labels use it. When the rows carry different strings, the column's format is used. Measures in the *Tooltips* well follow the same rule. Free.
- **Accessibility card.** A new last card in the format pane, free:
  - *High contrast*: **Automatic** follows the Windows contrast theme; **On** draws black on white even without it.
  - *Focus color* and *Focus width* of the keyboard focus around a bar.
  - *Minimum text size* (default 6): axis, labels, legend, statistics panel, zone labels, small-multiple titles and the visual's own small texts are never drawn smaller.

### Changed

- **Pro preview watermark.** It is now the common TCViz watermark: *"Pro preview"* and the Pro features in use, centred over the chart; it never changes or hides any value. As before, it only appears while editing without a licence.
- **Statistics panel in small tiles (Pro).** It no longer covers the bars: when the six lines would take more than 40 % of the chart height it shows n, μ and M only, and in very small tiles it is not drawn (the tooltip of each bar still gives the figures).

---

## [1.5.0.0] — 2026-11-05

### Changed

- **The default look now follows the report's theme.** A visual with no style and no colour of its own takes its colours from the theme, as a native visual does. **This also applies to reports already built**: if yours relied on the old default look, choose *Classic* in *Style template → Template*. Colours you set yourself are kept.

### Added

- **Range bar.** Two handles under the axis filter the report by a range of values. Drag them, type the minimum and maximum, or use the keyboard. The bars outside the range dim. Free.
- **Range shortcuts and summary (Pro).** Q1 to Q4, No outliers and Top 10% in one click, and a line that says how many rows the range holds and their share of rows and of value. Colours for the bars inside and outside the range.
- **Style templates.** *Report theme* and *Classic* are free. *Boardroom*, *Ledger*, *Editorial*, *Signal*, *Aurora* and *Terrace* are Pro, and choosing one draws it at once on your data under the Pro preview watermark.
- **On-object formatting.** Bars, axes, legend, statistics panel, zone labels, range bar and panel titles can be selected on the canvas and formatted there. In that mode a click chooses what to format and does not filter. Free.
- **Setup guide.** Once a field is in Values, a visual with no stored settings shows a short panel that says which fields are missing and offers the styles. It can be brought back from the format pane.
- **Small multiples (Pro).** Title alignment and bold, space between panels, panel background and panel border. One range bar under the whole grid filters the report and dims the bars of every panel. It is left out when the panels would be too short to read.
- **Zone labels (Pro).** Their own background, opacity, text colour and size. Without a colour of your own, the text turns black or white when the zone colour cannot be read.
- **Localization.** Twelve languages: English, Spanish, Portuguese (Brazil and Portugal), French, German, Italian, Dutch, Polish, Japanese, Chinese (Simplified) and Korean.

### Fixed

- **The statistics panel could not be previewed.** Without a licence, the switch showed on and no panel was drawn. It now starts off and, turned on, is drawn under the watermark. Opacity and the legend entry of the normal curve also follow the preview.
- **`allowInteractions`** was read from the wrong place, so range bar and clicks stayed active in hosts that turn interactions off.
- **A bar with a hierarchy in Detail selected only its first 100 rows.** It now selects all of them, or declines and says so above 10,000.
- **High contrast.** Statistics text, normal curve, value labels, legend entries, notices and the landing page now take the theme's colours.
- **A typed range with a thousands separator** such as 1,234.5 reset the range.
- **The last bar of a clipped axis filtered too little.** With a long tail, that bar holds everything above the axis, but clicking it left those rows and the maximum out of the filter.
- **The visual's stylesheet was not reaching the package.** The focus outline of a bar and other small rules now apply.

---

## [1.4.0.0] — 2026-10-08

### Added

- **Value zones (Pro).** Two cut points split the axis into three shaded zones — small, medium and large deals, fast, normal and slow tickets. Each zone is labelled, in front of the bars, with its **share of rows** and its **share of total value**: *"> 50K: 8% of rows · 46% of value"* states the concentration a histogram only implies. The share of value can be turned off for measures where a sum means nothing. A value equal to a cut belongs to the lower zone. The zone also appears in the tooltip.
- **Small multiples (Pro).** A new *Small multiples* field draws one histogram per value. Every panel shares the same bins and the same vertical scale, so bar heights compare across panels; mean, median, quartiles, zones and the statistics panel are computed per panel. Columns can be fixed or left automatic; titles have their own size and colour; the legend is drawn once for the grid, on top or at the bottom.
- **Cumulative frequency line (Pro).** A 0–100% line on its own right-hand axis — the share of rows up to each bin — with its value in the tooltip and an entry in the legend.
- **Bar colouring by benchmark.** The bars on each side of the benchmark take their own colour, and the benchmark line now has an editable label. Free.
- **Visible selection, Ctrl+click and bookmarks.** The selected bars stay highlighted while the others dim. Ctrl+click adds a bar to the selection or takes it out. The selection is stored with the report, so bookmarks bring back both the filter and the highlighted bars.
- **Conditional formatting on bar colour.** *Bar color* now has a working **fx** button (rules and field values). Before, the visual asked for it in the format pane but `capabilities.json` did not declare the rule, so Power BI never offered it.
- **Formatting.** Background colour and opacity for the statistics panel and for the labels of the reference lines and zones; legend font size and colour; legend at the bottom.
- **Localization.** The format pane and every text drawn on the chart are available in English and Spanish, following Power BI's language.
- New icon.

### Fixed

- **Drill-down did not work.** With a hierarchy in *Detail (rows)*, clicking a bar applied a filter, and Power BI only drills on a selection. When the field can be drilled the visual now selects, and drill-down works as in a native chart. Without a hierarchy it still filters by every row behind the bar.
- **Numbers did not follow the report.** Values below one thousand were shown as *0.0K*. Numbers now use the measure's format string and the report's locale, and only large values are scaled to K / M.
- **X-axis labels overlapped** on narrow charts. The number of labels now adapts to the width.
- **Labels of reference lines and zones were drawn behind the bars.** They are now in front, on a configurable background, in a band reserved at the top of the plot: the bars are scaled to stop below it, so the tallest bar and its value label are never covered by μ, M, Q1 or Q3. The labels stack only in the rows in use.
- **A normal distribution was reported as a clipped long tail.** Tukey's fences always leave about 0.7% of a normal outside them, so the axis was clipped and the chart announced a long tail that did not exist. The axis is now clipped only when the full range is at least 1.5 times the fenced range.
- **A flat normal curve looked like a broken line.** With a long tail, σ is far wider than the clipped axis and the bell is flat over the visible range — correct, but unreadable. When its peak is below a fifth of the tallest bar, a label next to the curve says so: *"Normal curve flat: data far from normal (σ = …)"*.
- **Value labels were missing on short bars.** Every bar with at least one row shows its count.
- **The legend disappeared in small panels**, and the *bottom* position was ignored. Both fixed.
- **After a mouse click, the first bar showed a focus ring.** Focus is now restored after a repaint only while navigating with the keyboard.
- **Desktop detection** used the browser's user agent; it now reads Power BI's host environment.

---

## [1.3.0.0] — 2026-09-23

### Added

- **Pro preview.** Until now a free user who turned on the statistics panel, the normal curve, value labels, a custom bin count, outlier trimming or bar styling saw **nothing happen**: the setting was silently reverted to its default and the chart carried on as before. That does not read as "there is something here to buy", it reads as a visual that ignores you. The feature is now drawn *working*, under a "Pro preview" watermark that names it, while you edit a report without a licence. In reading view — and anywhere the licence cannot be read, such as Publish to Web, embedding or export — the free result renders with no watermark and no prompt, so a published report never uses a feature nobody paid for. The preview is granted **per feature**, never in bulk: inserting the visual hands out nothing, because nothing has been asked for yet.

### Fixed

- **The banner naming the Pro feature was never readable.** Power BI shows one notification at a time and the last call replaces the previous one; `notifyFeatureBlocked` and `notifyLicenseRequired` were raised back to back, so the persistent Upgrade bar wiped out the banner immediately. The banner now comes first and the Upgrade bar follows 10.5 seconds later, once the banner has gone. The timer is cancelled in `destroy()`, because Power BI recreates the visual on every page change.
- **The notice never cleared.** Whether a Pro feature had been "attempted" was read from the *presence* of the property in `metadata.objects`. Power BI keeps a property there forever once it has been written — even after the user returns the setting to its free value — so the prompt stayed up for good. It now compares the **value** against the free default. A legitimate value can never be a sentinel.
- **The preview never appeared, and vanished on returning to the page.** The visual only repainted when the licence resolved to Pro. The first render happens before the licence resolves, so on the free branch the preview was computed as false and never drawn again. It now repaints on both branches.

### Changed

- **The clipped-axis notice is in English.** It was the only Spanish string the visual drew — in a visual whose format pane and every other label are in English — and it had no accents either. It now reads *"Axis clipped to the long tail · the last bar holds everything above X"*.
- **Four `fetch` calls were being shipped inside the package.** They come from `d3-fetch`, which the visual never calls: `tsconfig.json` had `module: "commonjs"`, which turns the imports into `require()` and defeats webpack's tree-shaking, so all of d3 was bundled. With `module: "esnext"` the dead code never enters. This matters beyond housekeeping — accessing external services is the first thing on the certification "not allowed" list, and `pbiviz package --certification-audit` now reports no external requests where it previously reported four. Fixing the build is the right answer here rather than `--certification-fix`, which only strips the calls from the output.
- **The toolchain was failing certification requirements.** Lint had no configuration in the format `pbiviz` expects, so every build skipped it silently — and that is where the certification rules are checked. Tools are now 7.2.1, the API 5.11.1, TypeScript 5.5.4 with `@types/node` pinned to 22, plus the `qs`/`uuid` overrides: `npm audit` reports 0 vulnerabilities and lint runs clean.

---

## [1.2.1.0] — 2026-09-14

### Fixed

- **A paying customer could stay on Free.** `getAvailableServicePlans()` returns each plan's
  `spIdentifier` as the full Partner Center **Service ID** (`publisher.offer.plan`), as the
  licensing API documentation states. The visual compared it with the bare plan ID
  `histogram-pro-tcviz` using `===`, which never matches the full Service ID. It now accepts a
  Service ID ending in `.histogram-pro-tcviz`, and the bare plan ID as well.
- **A failed licence lookup could ask a paying customer to buy.** When
  `getAvailableServicePlans()` threw, the visual fell back to Free but still treated the licence
  information as available, so purchase notifications could appear. It now marks the licence as
  unreadable and shows no purchase prompt, as it already did when Power BI reports the
  information unavailable.

---

## [1.2.0.0] — 2026-09-10

### Fixed

- **The distribution was drawn from the 30,000 rows with the highest values.** The data
  reduction was `top`, which does not truncate: with a measure bound it selects the highest
  N by that measure. Past 30,000 rows the histogram showed only the upper tail, and the
  shape of the distribution — which is the whole product — was false. Nothing on screen
  said so. It is now `window`, which takes the first N in model order, and the visual
  streams the remaining segments.

- **A long tail collapsed the chart into its first bin.** The x-axis ran from the minimum
  to the maximum, so a single extreme value stretched it and buried everything else. On a
  real dataset of 500,000 rows with a median of 666 and a maximum of 1.4 million, all
  500,000 fell in the first bin: the chart did not look skewed, it looked broken. The axis
  is now derived from Tukey's fences (Q1 − 1.5·IQR to Q3 + 1.5·IQR), applied only when it
  actually narrows the range.

  **No rows are dropped.** Values beyond the axis are counted in the end bin, and the chart
  says so. Trimming the axis is a presentation decision; discarding rows would change the
  counts, the mean and the standard deviation, which is precisely what a histogram cannot
  afford. Manual outlier trimming (Pro) still overrides this when set.

- **Clicking a bar could hang the report.** Cross-filtering built one selection ID per row,
  each carrying a full scope identity, so a bin holding thousands of rows either built
  thousands of heavy objects or filtered a subset — leaving the rest of the report showing
  figures that did not match the bar the user clicked.

- **A paying customer could be shown the free tier.** The licence check ran in the
  constructor, resolved asynchronously and only assigned a flag — it never repainted. If
  Power BI did not call `update()` again, the customer kept ten fixed bins and no
  statistics. In a report that renders once, permanently.

### Added

- **Exact cross-filtering.** Clicking a bar applies a `BasicFilter` over the rows in the
  bin, which carries plain scalars — the mechanism native slicers use for large value
  lists. Above 10,000 distinct values the visual declines and says which lever fixes it,
  rather than filtering a subset and giving a silently wrong answer. Measured ceiling: at
  25,000 values a report is unusable and at 50,000 it hangs.

- **Segment streaming.** When Power BI signals there are more rows, the next segment is
  requested and combined. Power BI Desktop runs in Electron and cannot stream segments, so
  it stops at the first 30,000; the chart says so and names the fix.

- **Power BI's own licensing notifications**, which carry the purchase path.
  `notifyFeatureBlocked` when a Pro setting is changed without a licence, and
  `notifyLicenseRequired` while Pro settings are stored without one — which covers the
  lapsed trial, where the user changes nothing, the chart quietly reverts, and the stored
  settings make it read as the visual breaking.

- **`host.allowInteractions`** is checked before selecting, clearing and opening the
  context menu, on the bars and on the background, with mouse and keyboard.

### Changed

- **A licence in the `Warning` state is honoured.** Only `Active` was accepted; per the
  licensing API "only the active and warning states represent a usable license". `Warning`
  is a payment grace period, so a paying customer no longer loses features while a billing
  problem is resolved.

- **`isLicenseUnsupportedEnv` and `isLicenseInfoAvailable` are honoured.** In Publish to
  Web, embedded, national clouds, PDF/PPT export, or when the user is offline, a Pro
  customer reads as Free. The visual renders the free experience there without prompting
  anyone to buy what they may already own.

### Removed

- **The Free caption drawn inside the chart** — a black bar along the bottom reading
  "⬆ Unlock Pro: custom bins, outlier trim, stats, normal curve". It was licensing UI of
  the visual's own, which Microsoft's guidance advises against, it behaved as a watermark
  on the free tier, and there was nothing to click. Power BI's notifications replace it.

---

## [1.1.0.0] — 2026-07-27

### Added
- **Report page tooltips** — `tooltips.supportedTypes.canvas: true` enables custom report page tooltips in addition to default tooltips
- **Drilldown support** — add a category to *Detail (rows)* to enable Power BI's drill-up/drill-down hierarchy controls
- **Conditional formatting** — Bar Color now supports Power BI's native conditional formatting rules (data-driven color via Format pane)
- **High contrast mode** — visual automatically adapts all colors (bars, axes, grid, stat lines) when Power BI's high contrast theme is active, using `host.colorPalette.isHighContrast`
- **`allowInteractions` capability** — registered so Power BI correctly enables mouse interactions in all report modes

### Changed
- Support page contact email updated to `support@tcviz.com`
- Support page now includes demo video embed and links to case study and issue tracker

### Documentation
- Added `docs/use-case.html` — retail sales distribution case study
- Added `CHANGELOG.md` (this file)

---

## [1.0.0.6] — 2026-07

### Fixed
- Stability and rendering improvements
- Incremented for AppSource resubmission after certification review

---

## [1.0.0.5] — 2026-06

### Fixed
- Resolved rendering event timing issue (`renderingFinished` called before async operations settled)

---

## [1.0.0.4] — 2026-06

### Fixed
- Context menu (`showContextMenu`) now works correctly on right-click on bars and background

---

## [1.0.0.3] — 2026-05

### Added
- Value labels on bars (Pro) — count or percentage, configurable font size and color

### Fixed
- Normal curve scaling corrected for non-uniform bin widths

---

## [1.0.0.1] — 2026-05

### Fixed
- License check guard for environments where `host.licenseManager` is unavailable
- Landing page now renders correctly when no data is connected

---

## [1.0.0.0] — 2026-04

### Initial release
- 10-bin histogram (Free tier)
- Configurable bins 2–100, outlier trimming, normal curve, stats panel (Pro)
- Mean and median reference lines
- Cross-filtering and context menu
- Standard tooltips with range, count, and % of total
- Rendering events (`renderingStarted` / `renderingFinished` / `renderingFailed`)
- Landing page when no data is connected

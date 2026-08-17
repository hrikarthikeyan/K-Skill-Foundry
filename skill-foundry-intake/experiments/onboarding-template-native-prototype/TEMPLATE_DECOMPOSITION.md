# Autodesk PowerPoint template — design decomposition

**Source file:** `skill-foundry-intake/inbox/autodesk-ppt-template.potx` (placed in the intake inbox by the project owner; not yet designated as enterprise-canonical).

**Method:** read-only inspection via `template_foundation.py` (`describe_master`, `get_theme_colors`, `get_theme_fonts`, `layout_type`, `describe_layout_shapes`) plus direct OOXML XML inspection (background fills, color-map overrides) for facts the module does not expose. Nothing in this file was modified to produce this document — inspection only, no `clear_slides()`, no slide added.

## 1. Headline findings

1. **This is a 3-master template, not a single flat layout list.** Package totals: 13.333 x 7.5 in (16:9 widescreen), **46 layouts** across **3 slide masters**, and **102 pre-existing example slides** shipped inside the file itself (one file, used as both a design system and a worked example gallery).
2. **Master 0 = "cover" layouts** (10): 3 Title Slide variants + 2 Divider variants, each explicitly published as a `(Light)`/`(Dark)` pair in its own name.
3. **Master 1 = "content" layouts, Light** (18): Agenda/Title-and-Content/Quote/etc. Background = theme `bg2` (`#F5F5F0`, off-white).
4. **Master 2 = the same 18 "content" layouts, Dark** — identical names to Master 1 (bar one typo, see below). Background = theme `tx1` (`#000000`, black). This is the dark-mode counterpart of every Master 1 content layout.
5. **Defect found: one layout name is misspelled.** Master 2's dark counterpart of "Title, Subtitle, 2-Column Content" is named **"Title, Subtitle, 2-Colulmn Content"** (`Colulmn`, not `Column`) in the template file itself. Confirmed present in the example gallery too (one of the 102 slides uses this exact misspelled name).
6. **API-reachability defect found (not in the template, in our current tooling): 17 of Master 2's 18 dark layouts are unreachable by name.** `get_layout_by_name()` (and therefore `deck_bridge`/`hybrid_render`) returns the **first** layout with a matching name across masters, in master order. Since Master 1 (Light) is enumerated before Master 2 (Dark) and 17 of their 18 names are byte-identical, requesting e.g. `"Title Only"` **always** resolves to Master 1's light layout — Master 2's dark "Title Only" cannot currently be selected by name at all. The one exception is ironic: the misspelled "2-Colulmn" layout IS reachable precisely because the typo makes its name unique. This is a real gap in `template_foundation.get_layout_by_name()` if dark-mode content layouts are ever needed — not fixed here (out of scope for a documentation pass), flagged for a future decision.

7. **Defect found: one copyright line is stale.** "Title Slide 2 (Light)"'s static copyright text box reads **"© 2025 Autodesk. All rights reserved."** — every other cover layout (including its own "(Dark)" pair) reads "© 2026". A one-year-old string on a single layout out of ten. See the Master 0 table in section 4.

## 2. Theme

Identical across all 3 masters (one shared theme part).

**Fonts** — major (headings): `Artifakt Legend` · minor (body): `Artifakt Element`

| Slot | Hex | Role (typical) |
|---|---|---|
| `dk1` | `#000000` | Dark 1 (primary text/black) |
| `lt1` | `#FFFFFF` | Light 1 (primary background/white) |
| `dk2` | `#666666` | Dark 2 (secondary dark) |
| `lt2` | `#F5F5F0` | Light 2 (secondary background, off-white) |
| `accent1` | `#F09D4F` | Accent 1 |
| `accent2` | `#F2510A` | Accent 2 |
| `accent3` | `#1D91D0` | Accent 3 |
| `accent4` | `#2AD0A9` | Accent 4 |
| `accent5` | `#FFFE00` | Accent 5 |
| `accent6` | `#D5D5CB` | Accent 6 |
| `hlink` | `#1278AF` | Hyperlink |
| `folHlink` | `#D34612` | Followed hyperlink |

## 3. Master architecture

| Master | Role | Layouts | Background |
|---|---|---|---|
| 0 | Cover (title/divider) slides | 10 | mixed per-layout (light/dark achieved via literal shape fills, not a master-level color-map swap — see 3.1) |
| 1 | Content slides — **Light** | 18 | theme `bg2` (`#F5F5F0`) |
| 2 | Content slides — **Dark** | 18 | theme `tx1` (`#000000`) |

### 3.1 How Master 0's Light/Dark pairs actually work

None of Master 0's 10 layouts use a `<p:clrMapOvr>` color-map override — every one inherits the master's plain color mapping. The Light/Dark distinction in e.g. "Title Slide 1 (Dark)" comes from a **literal black rounded-rectangle shape** placed on that specific layout (visually confirmed: a black card with white placeholder text, sitting on the master's own light background) — a per-layout design choice, not a systematic theme-level toggle. Master 1 vs Master 2, by contrast, ARE a systematic toggle: two whole masters with the same background-fill mechanism (`bg2` vs `tx1`) applied once per master and inherited by all 18 layouts under it.

## 4. Layout catalogue

### Master 0 — Cover

| Layout name | Type | Placeholders (idx: type = name) | Non-placeholder shapes |
|---|---|---|---|
| Title Slide 1 (Light) | obj | 10: PICTURE (18)<br>26: BODY (2)<br>27: BODY (2)<br>12: BODY (2)<br>11: BODY (2)<br>30: BODY (2) | Graphic 2 (GROUP (6))<br>Copyright Line 5 (TEXT_BOX (17)) — '© 2026 Autodesk. All rights reserved.' |
| Title Slide 1 (Dark) | obj | 10: PICTURE (18)<br>12: BODY (2)<br>26: BODY (2)<br>27: BODY (2)<br>11: BODY (2)<br>30: BODY (2) | Graphic 2 (GROUP (6))<br>Copyright Line 5 (TEXT_BOX (17)) — '© 2026 Autodesk. All rights reserved.' |
| Title Slide 2 (Light) | obj | 0: TITLE (1)<br>1: BODY (2)<br>11: PICTURE (18)<br>12: BODY (2)<br>30: BODY (2)<br>31: BODY (2) | Graphic 2 (GROUP (6))<br>Copyright Line 5 (TEXT_BOX (17)) — '© 2025 Autodesk. All rights reserved.' |
| Title Slide 2 (Dark) | obj | 0: TITLE (1)<br>1: BODY (2)<br>11: PICTURE (18)<br>12: BODY (2)<br>30: BODY (2)<br>31: BODY (2) | Graphic 2 (GROUP (6))<br>Copyright Line 5 (TEXT_BOX (17)) — '© 2026 Autodesk. All rights reserved.' |
| Title Slide 3 (Light) | obj | 11: BODY (2)<br>12: BODY (2)<br>0: TITLE (1)<br>1: BODY (2) | Rectangle: Single Corner Rounded 1 (AUTO_SHAPE (1))<br>Graphic 2 (GROUP (6))<br>Copyright Line 5 (TEXT_BOX (17)) — '© 2026 Autodesk. All rights reserved. ' |
| Title Slide 3 (Dark) | obj | 11: BODY (2)<br>12: BODY (2)<br>0: TITLE (1)<br>1: BODY (2) | Rectangle: Single Corner Rounded 1 (AUTO_SHAPE (1))<br>Rectangle 2 (AUTO_SHAPE (1))<br>Graphic 2 (GROUP (6))<br>Copyright Line 5 (TEXT_BOX (17)) — '© 2026 Autodesk. All rights reserved. ' |
| Divider Slide 1 (Dark) | obj | 11: BODY (2)<br>12: BODY (2)<br>30: BODY (2) | Freeform: Shape 5 (FREEFORM (5))<br>logo (GROUP (6)) |
| Divider Slide 1 (Light) | obj | 11: BODY (2)<br>12: BODY (2)<br>30: BODY (2) | Freeform: Shape 2 (FREEFORM (5))<br>logo (GROUP (6)) |
| Divider Slide 2 (Light) | obj | 11: BODY (2)<br>12: BODY (2)<br>29: PICTURE (18)<br>30: BODY (2) | Freeform: Shape 6 (FREEFORM (5))<br>Round Single Corner Rectangle 1 (AUTO_SHAPE (1))<br>Graphic 2 (GROUP (6)) |
| Divider Slide 2 (Dark) | obj | 11: BODY (2)<br>12: BODY (2)<br>33: PICTURE (18)<br>30: BODY (2) | Round Single Corner Rectangle 1 (AUTO_SHAPE (1))<br>Graphic 2 (GROUP (6)) |

### Master 1 — Content — Light

| Layout name | Type | Placeholders (idx: type = name) | Non-placeholder shapes |
|---|---|---|---|
| Agenda Slide 1 | obj | 11: BODY (2)<br>28: BODY (2)<br>29: PICTURE (18)<br>30: BODY (2) | (none) |
| Agenda Slide 2 | obj | 11: BODY (2)<br>28: BODY (2) | Freeform: Shape 6 (FREEFORM (5))<br>Graphic 2 (GROUP (6)) |
| Agenda Slide 2 (with Image) | obj | 11: BODY (2)<br>10: PICTURE (18)<br>30: BODY (2) | (none) |
| Title Only | obj | 0: TITLE (1)<br>28: BODY (2)<br>4: SLIDE_NUMBER (13) | (none) |
| Title with Subtitle | obj | 38: BODY (2)<br>0: TITLE (1)<br>4: SLIDE_NUMBER (13)<br>28: BODY (2) | (none) |
| 2-Line Title with Subtitle | obj | 38: BODY (2)<br>0: TITLE (1)<br>4: SLIDE_NUMBER (13)<br>28: BODY (2) | (none) |
| Title and Content | obj | 51: OBJECT (7)<br>0: TITLE (1)<br>28: BODY (2)<br>4: SLIDE_NUMBER (13) | (none) |
| Title, Subtitle, and Content | obj | 38: BODY (2)<br>51: OBJECT (7)<br>0: TITLE (1)<br>28: BODY (2)<br>4: SLIDE_NUMBER (13) | (none) |
| Title, Subtitle, 2-Column Content | obj | 38: BODY (2)<br>51: OBJECT (7)<br>52: OBJECT (7)<br>0: TITLE (1)<br>28: BODY (2)<br>4: SLIDE_NUMBER (13) | (none) |
| Full Image Slide | obj | 14: PICTURE (18)<br>18: BODY (2)<br>11: BODY (2) | (none) |
| Title, Content, Image | obj | 0: TITLE (1)<br>51: OBJECT (7)<br>52: PICTURE (18)<br>28: BODY (2)<br>30: BODY (2) | (none) |
| Title, 2-Column Content, Image | obj | 0: TITLE (1)<br>51: OBJECT (7)<br>52: OBJECT (7)<br>53: PICTURE (18)<br>28: BODY (2)<br>30: BODY (2) | (none) |
| 2-Sided Content + Images | obj | 38: BODY (2)<br>51: PICTURE (18)<br>0: TITLE (1)<br>53: BODY (2)<br>56: BODY (2)<br>54: BODY (2)<br>57: PICTURE (18)<br>58: BODY (2)<br>28: BODY (2)<br>30: BODY (2)<br>59: BODY (2) | Rectangle 3 (AUTO_SHAPE (1)) |
| Light/Dark Half | obj | 10: SLIDE_NUMBER (13)<br>51: OBJECT (7)<br>52: OBJECT (7)<br>0: TITLE (1)<br>53: BODY (2)<br>28: BODY (2) | Rounded Rectangle 6 (AUTO_SHAPE (1))<br>Rounded Rectangle 17 (AUTO_SHAPE (1)) |
| Big Quote | obj | 1: SUBTITLE (4)<br>0: TITLE (1)<br>28: BODY (2)<br>4: SLIDE_NUMBER (13) | object 2 (FREEFORM (5)) |
| Quote + Full Image | obj | 10: PICTURE (18)<br>1: SUBTITLE (4)<br>0: TITLE (1)<br>30: BODY (2) | Rectangle 1 (AUTO_SHAPE (1)) |
| Quote + Image | obj | 31: PICTURE (18)<br>33: BODY (2)<br>0: TITLE (1)<br>28: BODY (2)<br>4: SLIDE_NUMBER (13)<br>59: BODY (2) | Rounded Rectangle 4 (AUTO_SHAPE (1)) |
| End Slide | obj | (none) | Graphic 1 (PICTURE (13))<br>TextBox 3 (TEXT_BOX (17)) — 'Autodesk and the Autodesk logo are registered trademarks or trademarks of Autodesk, Inc., and/or its subsidiaries and/or affiliates in the USA and/or other countries. All other brand names, product names,\x0bor trademarks belong to their respective holders. Autodesk reserves the right to alter product and services offerings, and specifications and pricing at any time without notice, and is not responsible for typographical or graphical errors that may appear in this document. © 2026 Autodesk. All rights reserved.' |

### Master 2 — Content — Dark

| Layout name | Type | Placeholders (idx: type = name) | Non-placeholder shapes |
|---|---|---|---|
| Agenda Slide 1 | obj | 29: PICTURE (18)<br>28: BODY (2)<br>0: TITLE (1)<br>30: BODY (2) | (none) |
| Agenda Slide 2 | obj | 28: BODY (2)<br>0: TITLE (1) | Freeform: Shape 2 (FREEFORM (5))<br>Graphic 2 (GROUP (6)) |
| Agenda Slide 2 (with Image) | obj | 10: PICTURE (18)<br>0: TITLE (1)<br>30: BODY (2) | (none) |
| Title Only | obj | 0: TITLE (1)<br>4: SLIDE_NUMBER (13)<br>28: BODY (2) | (none) |
| Title with Subtitle | obj | 38: BODY (2)<br>0: TITLE (1)<br>4: SLIDE_NUMBER (13)<br>28: BODY (2) | (none) |
| 2-Line Title with Subtitle | obj | 38: BODY (2)<br>0: TITLE (1)<br>4: SLIDE_NUMBER (13)<br>28: BODY (2) | (none) |
| Title and Content | obj | 51: OBJECT (7)<br>0: TITLE (1)<br>4: SLIDE_NUMBER (13)<br>28: BODY (2) | (none) |
| Title, Subtitle, and Content | obj | 38: BODY (2)<br>51: OBJECT (7)<br>0: TITLE (1)<br>4: SLIDE_NUMBER (13)<br>28: BODY (2) | (none) |
| Title, Subtitle, 2-Colulmn Content | obj | 38: BODY (2)<br>51: OBJECT (7)<br>52: OBJECT (7)<br>0: TITLE (1)<br>4: SLIDE_NUMBER (13)<br>28: BODY (2) | (none) |
| Full Image Slide | obj | 14: PICTURE (18)<br>18: BODY (2)<br>11: BODY (2) | (none) |
| Title, Content, Image | obj | 0: TITLE (1)<br>51: OBJECT (7)<br>53: PICTURE (18)<br>28: BODY (2)<br>30: BODY (2) | (none) |
| Title, 2-Column Content, Image | obj | 0: TITLE (1)<br>51: OBJECT (7)<br>52: OBJECT (7)<br>53: PICTURE (18)<br>28: BODY (2)<br>30: BODY (2) | (none) |
| 2-Sided Content + Images | obj | 38: BODY (2)<br>51: PICTURE (18)<br>0: TITLE (1)<br>53: BODY (2)<br>54: BODY (2)<br>56: BODY (2)<br>57: PICTURE (18)<br>28: BODY (2)<br>30: BODY (2)<br>59: BODY (2)<br>58: BODY (2) | Rectangle 3 (AUTO_SHAPE (1)) |
| Light/Dark Half | obj | 0: TITLE (1)<br>51: OBJECT (7)<br>52: OBJECT (7)<br>53: BODY (2)<br>10: SLIDE_NUMBER (13)<br>28: BODY (2) | Rounded Rectangle 6 (AUTO_SHAPE (1))<br>Rounded Rectangle 17 (AUTO_SHAPE (1)) |
| Big Quote | obj | 1: SUBTITLE (4)<br>0: TITLE (1)<br>28: BODY (2)<br>4: SLIDE_NUMBER (13) | (none) |
| Quote + Full Image | obj | 10: PICTURE (18)<br>1: SUBTITLE (4)<br>0: TITLE (1)<br>30: BODY (2) | (none) |
| Quote + Image | obj | 31: PICTURE (18)<br>33: BODY (2)<br>0: TITLE (1)<br>28: BODY (2)<br>4: SLIDE_NUMBER (13)<br>59: BODY (2) | Rounded Rectangle 4 (AUTO_SHAPE (1)) |
| End Slide | obj | (none) | Graphic 1 (PICTURE (13))<br>TextBox 2 (TEXT_BOX (17)) — 'Autodesk and the Autodesk logo are registered trademarks or trademarks of Autodesk, Inc., and/or its subsidiaries and/or affiliates in the USA and/or other countries. All other brand names, product names,\x0bor trademarks belong to their respective holders. Autodesk reserves the right to alter product and services offerings, and specifications and pricing at any time without notice, and is not responsible for typographical or graphical errors that may appear in this document. © 2026 Autodesk. All rights reserved.' |

## 5. Example-slide usage (the template's own 102 slides)

The template ships 102 example slides covering 29 of the 46 defined layouts (17 layouts have zero example usage — mostly Master 2's shadowed dark layouts, see finding 6).

| Layout | Times used |
|---|---|
| Title Only | 36 |
| Title with Subtitle | 18 |
| Agenda Slide 1 | 4 |
| 2-Line Title with Subtitle | 4 |
| Title and Content | 4 |
| Agenda Slide 2 | 2 |
| Agenda Slide 2 (with Image) | 2 |
| Title, Subtitle, and Content | 2 |
| Full Image Slide | 2 |
| Title, Content, Image | 2 |
| Title, 2-Column Content, Image | 2 |
| 2-Sided Content + Images | 2 |
| Light/Dark Half | 2 |
| Big Quote | 2 |
| Quote + Full Image | 2 |
| Quote + Image | 2 |
| End Slide | 2 |
| Title Slide 1 (Light) | 1 |
| Title Slide 1 (Dark) | 1 |
| Title Slide 2 (Light) | 1 |
| Title Slide 2 (Dark) | 1 |
| Title Slide 3 (Light) | 1 |
| Title Slide 3 (Dark) | 1 |
| Divider Slide 1 (Dark) | 1 |
| Divider Slide 1 (Light) | 1 |
| Divider Slide 2 (Light) | 1 |
| Divider Slide 2 (Dark) | 1 |
| Title, Subtitle, 2-Column Content | 1 |
| Title, Subtitle, 2-Colulmn Content | 1 |

## 6. Design-fidelity note for content authors

`prs.slides.add_slide(layout)` (what every renderer in this skill uses) copies only **placeholder** shapes from the layout onto the new slide's own XML. Non-placeholder decorative shapes (logos, background graphics, static legal/copyright text — see the "Non-placeholder shapes" column above) are NOT copied as separate shape objects. This does **not** mean they are missing from the rendered slide: OOXML slides visually inherit and render their layout's static shapes as backdrop automatically (confirmed by rendering a probe deck through LibreOffice — the Autodesk logo and "© 2026 Autodesk" line appear correctly on generated slides even though they are absent from `slide.shapes`). It only matters if code inspects `slide.shapes` and expects to find them there.

## 7. Practical placeholder idx conventions observed

Recurring idx values across Master 1/2's content layouts (not enforced by OOXML, just this template's own consistent authoring pattern):
- `idx=0` — Title (type `TITLE`)
- `idx=4` — Slide number (type `SLIDE_NUMBER`), present on most content layouts
- `idx=28` — Footer-position text (bottom-left)
- `idx=30` — a second, even smaller footer-position text, seen on Master 0's cover layouts
- `idx=38` — Subtitle line directly under the title, on layouts named "Title, Subtitle, ..."
- `idx=51`/`idx=52` — Content body (type `OBJECT`), `52` only present on the 2-column variant


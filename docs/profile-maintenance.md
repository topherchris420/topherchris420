# Profile maintenance

This repository is Christopher Woodyard's GitHub profile. The README is the entrance to the laboratory, not the laboratory notebook: within ten seconds a visitor should know who Christopher is, what he builds, and what they can try right now, and within a minute they should be holding something to explore.

## Structure

| Layer | File | Job |
| --- | --- | --- |
| Front door | `README.md` | A short first-person introduction, links into art, music and interactive research, the generated atlas, and the ledger's top-rung evidence summary |
| Extended profile | `docs/profile-longform.md` | The previous illustrated front page, preserved with its original recordings, interactive exhibits, experiments and dated claims |
| Founder's note | `docs/the-question-behind-the-lab.md` | Christopher's full essay on experience, measurement, and creative practice |
| Exhibition | `docs/exhibition.md` | The complete illustrated tour: six rooms, pinned captures and animations, methods, evidence labels, retained failures, and the connection diagram |
| Atlas data | `docs/atlas.json` | Every public repository plus public sites of private projects: theme, one-sentence description, what a visitor can do, maturity, links. Source of truth for the atlas |
| Atlas page | `docs/atlas.md` | Generated from `atlas.json` by `tools/build_atlas.py`, together with the README's atlas block |
| Research map | `docs/project-map.md` | The five research questions, the wider catalog by question, and what didn't survive contact |
| Ledger | `experiments/README.md`, `experiments/ledger.json` | Scoped evidence states and source records; the JSON is the source of truth |
| Build history | `experiments/unreasonably-fast.md` | Git-dated timelines and what AI did or did not shorten |
| Feasibility | `experiments/impossible-six-months-ago.md` | What recently became attemptable and what it still cannot tell us |
| Archive | `experiments/archive.md` | Earlier repositories read as strata, including the ones no longer public |
| Reviews | `docs/portfolio-review.md` | The dated 13 October editorial review, kept as written |
| Checks | `tools/check_profile.py`, `.github/workflows/check.yml` | Run on every push: ledger, states on every page, links and anchors, pinned media, figures, private-repository links, atlas sync, image weight |
| Coverage | `.github/workflows/atlas.yml` | Weekly: compares the atlas with the owner's public repositories (`tools/build_atlas.py --discover`) |
| Illustrations | `tools/draw_assets.py`, `tools/svgkit.py`, `tools/glyphs.json` | Draw every SVG in `assets/`, light and dark, from one layout. `tools/extract_glyphs.py` refreshes the glyph cache; see `tools/FONTS.md` |
| Captures | `assets/captures/*.webp` | Genuine screenshots of live public sites, taken when a project's repository has no capture of its own |

`docs/superpowers/` is a superseded June 2026 plan kept as a record; nothing in it describes the current profile.

## Research Observatory

`tools/build_observatory.py` joins the atlas and ledger by canonical project URL. It generates `docs/observatory.html`, `docs/research.md` and `docs/observatory-manifest.json`. It never infers an evidence state from a maturity label. Unmatched ledger records are retained; duplicate identities and unsafe or non-public source URLs stop the build.

The viewer is a self-contained offline file with no remote assets, tracking or network calls. Its complete records are rendered before JavaScript. Search, question/state/theme filters, archived-project inclusion, three-project comparisons, URL state, JSON exports, light/dark modes and printing enhance that reading edition. Every state retains its scope; states are not sorted into a leaderboard. A project can hold both supported and failed claims.

Edit the HTML/CSS/JavaScript under `tools/`, then run `python3 tools/build_observatory.py`. The manifest hashes the exact input and output bytes. CI checks deterministic output and runs regression tests on Python 3.11 and 3.12. Downloaded snapshots do not update themselves; links still require a connection. GitHub displays HTML source, so readers must save the raw file and open it locally. No hosted deployment is assumed.

The 10 November 2026 review added R.A.I.N. ATLAS, refreshed Lop Nur Twin's published scope, and corrected Sentinel's source visibility. Other evidence dates remain unchanged. `atlas.json.coverage_checked` dates the repository inventory; it does not claim a complete scientific review.

## The front page

1. **Introduce the person.** Lead with a few warm first-person paragraphs about Christopher's art, music, curiosity, and independent research. Keep the title accessible in plain text, not just an image.
2. **Offer a handful of real experiences.** Link directly to Vanta, the studio, Indigo People, the simulated fly viewer, and the CIRCLE workbench. Keep the invitation informal and honest about what is simulated. Under *Choose a door*, each of the five numbered doors (drive, make, edit, pilot, question) has one bold first action and one recording of someone doing it; *Or just watch* pairs the crash test with the Lop Nur Twin film. Each recording links to the same experience as its door, and each door's text must still say what to do without it. In *Six projects to explore*, the project name links to the source and a bold, verb-first link opens something to try.
3. **Preserve the research standards.** The generated project-atlas block and ledger top-rung summary remain on the front page in optional expandable sections because the automated checks depend on their current content.
4. **Keep the richer edition available.** `docs/profile-longform.md` preserves the previous illustrated introduction, including the cabinet banner, pinned GIFs and screenshots, detailed evidence examples, and dated claims. The original recordings remain reachable without dominating a first visit.
5. **Link into the wider collection.** Keep the complete atlas, illustrated exhibition, evidence ledger, collaboration address, and the artist's work one click away.
6. **End with an invitation.** *Say hello* gathers the collaboration address, an issue link for broken links or overstated claims, the Ko-fi link from `.github/FUNDING.yml`, and the long-form tour, and closes with the closing quotation.

## The full exhibition

`docs/exhibition.md` retains the detailed tour that previously occupied the front page. Its six door illustrations, full exhibits, recorded failures, Pine Gap and CIRCLE animations, and art remain accessible. Local assets use `../assets/`; links to other documentation resolve from `docs/`. The tour links back to the profile at the top.

The connection diagram and accompanying table live in the exhibition. The projects are separate systems organized around shared questions; never present them as one integrated architecture. Keep the exhibition's review date accurate and its captures identified as dated snapshots. The checker validates ledger markers throughout public Markdown, including the exhibition.

### An exhibit

```text
### Name
**A plain-language question the project actually asks**
[real capture or labelled illustration, linked to the live experience]
Two or three sentences: what a visitor experiences and what the system does.
<sub>Caption: what the image shows, when it was captured, and its scope.</sub>
`MATURITY LABEL` · [**Primary action →**](live) · [Source](repo)
<details> Under the hood: what's distinctive · what was recorded · what failed · what isn't claimed
<!-- ledger:ID -->
Evidence ladder: `STATES` (scope).
</details>
```

Start with what is fascinating, then what the system does, then links to the method and evidence. Long methodology belongs in the project's own repository.

### Choosing what to feature

The exhibition is curated; the atlas is complete. A new public repository goes into `docs/atlas.json` first. Feature it only if it gives a visitor a distinct, honest way into the practice, has something real to show, and has been read closely enough to describe its boundaries. Prefer projects a visitor can try without installing anything.

## Editorial rules

- Lead with something a visitor can experience. Connect the software, research, music and art through the actual work, and let the projects be the protagonists.
- Describe capabilities from current public source files and live sites. Distinguish an implementation, a prompt's intention, a roadmap, and a measured outcome. Never upgrade a claim to make a sentence work.
- Name the scope of every result: synthetic, simulated, scripted, live-model, public-data, or physical. Keep each project's own boundaries in its copy:
  - Pine Gap and Lop Nur Twin are public-source reconstructions and fictional games, not operational information; keep weapons-related game content and Blacksite imagery out of the profile.
  - GHOSTWHEEL is simulation only; no real vehicle can be connected, and no vulnerability in any real vehicle is claimed.
  - Luca is for devices and networks the user owns or may assess; a match is evidence to investigate, not proof of compromise. Credit Kaspersky's TinyCheck as its base.
  - Project Ascent is not an appraisal or financial advice; its 9.98% median error applies only to the DC single-family and rowhouse configuration it validated.
  - CIRCLE is not cleared for fabrication or human connection. Sentinel and DNA Music Molecules measure nothing about the body.
  - Nocturne controls no lights; DC figures are model estimates.
  - Quantum Noise Profiler's hardware warning accuracy is not established.
  - TRIAD's selective-risk metric is established prior art; its blind comparators were written by an AI agent of the same model family. The NIST submission implies no endorsement.
- Credit other people's work. `james_library`'s Rust runtime descends from ZeroClaw; Luca derives from TinyCheck; Anna is built on the Anna's Archive codebase; forks name their upstream in the atlas.
- **Private source, public site.** When a repository is private but its site is public (DNA Music Molecules, Waveform), link the site, label it *source not public*, and never link the repository. Such a project gets no new ledger state: `EXECUTABLE` means someone else can run it from a repository. Repositories that become private go into `no_longer_public` in `docs/atlas.json`; the check then fails on any link to them.
- Link text names the project, not the host. Some Vercel hostnames are historical and do not describe the project.
- Do not link a live site that promotes material the profile should not (Anna's live index includes a shadow-library directory) or that shows an outdated build. Link the repository instead.
- Use the evidence ladder in `experiments/README.md`. Same-seed reruns and same-author repetitions are not `REPRODUCED`; a project's local *supported* or *passed* verdict on a simulation is not `SUPPORTED`. A pre-registered test against external or physical evidence that the claim survives is `SUPPORTED`, at the scope of that test.
- Keep failures visible with their sources, even when later work addresses them. Never remove an earlier failed run to improve the story. Add new ones to the research map's *What didn't survive contact* and choose a few for the front page.
- Take timelines from Git history. Do not invent performance, clinical, safety, novelty, affiliation, or institutional claims.
- Keep contact information to the publicly listed collaboration address. Preserve the artist's voice and the closing quotation.
- No statistics cards, skill bars, badge walls, or decorative animation. Native headings and links must carry the whole page without images.

## Images

**Real captures only.** Use a project's own committed screenshots or recordings, pinned to a 40-digit commit, or a capture of its live public site taken for this profile and stored in `assets/captures/` as WebP (≤ 400 KB; the check enforces it). Each caption says what the image shows and its scope; captures of live sites carry their date. Never use design mockups, generated "screenshots", AI-generated people, or third-party photographs of real sites. Credit basemap imagery (Mannahatta's Esri/Maxar basemap).

The current captures were taken with headless Chromium at 1440 px and resized to 1200 px, on 21 October 2026 unless the table says otherwise:

| File | Source | Shows |
| --- | --- | --- |
| `mannahatta-storm.webp` | phaseroot.vercel.app | The illustrative example after a sealed 50 mm storm |
| `drr-live-lab.webp` | dynamic-resonance-rooting.vercel.app | A planted edge recovered in the live lab |
| `sentinel-studio.webp` | hello-goodbye-iota.vercel.app | Sentinel's opening screen |
| `luca-synthetic-demo.webp` | luca-rho-five.vercel.app | The synthetic sample report |
| `project-33-page.webp` | topherchris420.github.io/33 | The project page |
| `waveform-workstation.webp` | waveform-teleportation.vercel.app | The workstation's opening screen |
| `nocturne-restoration-brief.webp` | `examples/restoration/report.html` at `90a98878`, opened offline | Its report on an invented district |
| `qnp-evidence-explorer.webp` | `docs/assets/evidence-explorer.png` at `192a8a03`, cropped | The ibm_fez pilot in the offline explorer |
| `circle-workbench.webp` | topherchris420.github.io/circle/workbench.html, 2 December 2026, 1440 × 810 | The recorded simulated session paused at 02:10 of 06:00 at 8× speed |
| `echo-film-tour.webp` | lop-nur-twin.vercel.app/film/tour/, 14 December 2026, 1440 × 900, cropped to the player | The opening frame of *The World Kept the Record* |

### Recordings

The GIFs in `assets/motion/` show someone using the real thing. `node tools/record_loops.mjs` makes them; name one to record only that one, and `--list` names them all. It needs Playwright with Chromium, ffmpeg and gifsicle, and is never run by CI.

- **What is real.** The script opens the public site, or a local copy of its source if the site turns automated browsers away (`AT=http://localhost:…`), and presses the controls a visitor would, or cuts a project's own committed recording at a pinned commit. It adds a pointer, because a headless browser does not draw one. It also makes the menu choice in Lop Nur Twin directly, because a headless browser cannot draw a native menu. Nothing is mocked or sped up. The Chord Press runs on a stepped clock, so software rendering does not slow the pen, and there is a cut while its camera walks to the press.
- **Why GIF.** GitHub gives readers a pause button for `.gif` files and holds them still for people who ask for reduced motion. It does neither for animated WebP.
- **Live or local.** During the 23 December session, Vercel began asking the scripted browser to pass a security check on Lop Nur Twin, Vanta and GHOSTWHEEL. The script stops when that happens. Those three loops were recorded from local copies of their public source instead.
- **Budgets.** 2 MB for each recording and 5 MB for all of those on the front page; the check enforces both. Each should make its point in under 15 seconds.
- **When a site changes,** record its loop again and update the date here, the alt text and the caption.

| File | Source | Shows |
| --- | --- | --- |
| `pine-gap-mustang.gif` | satellite-vision-scape `docs/media/mustang-drive.mp4` at `69ff7428`, seconds 9.5 to 16 | The game at its own speed; a script pressed the player's keys. The cut starts after the avatar, who carries a weapon, is in the car |
| `pine-gap-crash.gif` | satellite-vision-scape `docs/media/proving/crash.mp4` at `188e419c`, from second 5.4 | The Proving Ground's test wagon and Crash Wall, then the inspection view |
| `chord-press.gif` | vanta's `/studio?tier=low` (its own *Light* quality setting) at `a57f2a0a`, built and run locally, 23 December 2026 | The studio's opening view, then the Chord Press drawing G3 and C4 |
| `humantouch-keep-may.gif` | ciaochris-humantouch.hf.space/?example=may, 23 December 2026 | The sample edit: *will* turned back to *may*, then the final draft |
| `mannahatta-one-storm.gif` | phaseroot.vercel.app, 23 December 2026 | *Change one thing* on the Queens lot: a wider rain garden, then permeable paving |
| `lop-nur-equal-meals.gif` | lop-nur-twin's `/collision-lab#study` at `ee0f080e`, run locally, 23 December 2026 | Seed 308: 83 → 83 total meals, then 2,744 and 0 seconds inside |
| `ghostwheel-refusal.gif` | ghostwheel at `2d61ab40`, built and run locally, 23 December 2026; the build's files have the same hashed names as the live site's | A short drive, then a replayed command refused |
| `dna-fault-line.gif` | arpa-h.vercel.app, 23 December 2026 | *Fault line* playing through the codon lens, then the base lens; no sound |

Pinned media from other repositories:

| Project | Artifact | Revision |
| --- | --- | --- |
| Pine Gap | `docs/media/agent-drive.gif`, the scripted baseline at 10× (not an AI model) | `3457607680492edf4e4c9117859429846695f10c` |
| R.A.I.N. Lab | `docs/screenshots/rain-lab-meeting.png`, `rain-lab-record.png` (scripted; no model ran) | `f1dfe3f880c071f98836ab46edcce6f92641b613` |
| James | `docs/assets/james-conversation.png`, a real session with Gemma 3 4B | `465f58dda921a7de0575b50348cbc5b5ae43122b` |
| TRIAD | `results/milestone7-plots/bike-sharing.png`, a negative result | `917fc17338dffdc13f924c498c64aab493ad211a` |
| Project Ascent | `evidence/ascent-studio-preview.png`, the fictional sample home | `698e8fe8a345bf9a5522a0d8031a230775c14182` |
| Jasmine | `docs/images/test-real-model.png`, a small local model answering from a PDF | `b66dcbdca5df8b61a1b04993910663ac24a92df3` |
| CIRCLE | `diagrams/circle-3d-animation.gif` (concept render) and `diagrams/physiology-polygraph.png` (simulated physiology) | `774ddf8750dbe03fd207403d1b4bc428816f3967` |
| Vanta | `public/work/impasto-head.webp`, Christopher's painting | `120c6c4d36356fc7a7b5ffa3fc8729d1ecc0b069` |
| Vanta | `public/work/green-machine-cover.webp` and `public/work/pine-gap-agent-run.webp`, the album cover and still used on small screens and with reduced motion | `7c710012003edba67b9cf702d80c0a9d14d92b07` |
| Lop Nur Twin | `docs/media/readme/gallery/live-fly.jpg` (ECHO) and `garden.jpg` (Eva), recorded 10 November 2026 | `92ee8a675f45d0fff0c8875a726370516c50010f` |

Keep the Pine Gap driving GIF prominently in the longer profile tour, with a link to the playable world's radio and Indigo People. The original illustrated placement is retained in `docs/profile-longform.md`; the GIF itself is silent. Preserve the Pine Gap and CIRCLE animations: the author asked for their restoration on 13 October 2026. Keep their captions: the Pine Gap GIF is the scripted baseline, and the CIRCLE GIF is a concept render whose labels are not claims. The checker verifies that external media are pinned to a commit; it does not fetch them, so re-check pinned URLs when refreshing a capture.

## Illustrations

All SVGs are self-contained: vector paths only, no scripts, remote resources, embedded raster images or animation. Text is drawn as outlines from `tools/glyphs.json` (Fraunces for display, JetBrains Mono for labels, Inter for body text, all under the SIL Open Font License), so every visitor sees the same letterforms. Light and dark variants are paired in a `<picture>` element with the light version as the fallback, and everything an image says also appears in its alt text or in the page.

Edit the content tables in `tools/draw_assets.py` (`CABINET`, `DOORS`, `CHAIN`), then run `python3 tools/draw_assets.py` and update the README's alt text to match. `constellations-*.svg` (the September 27 map in `docs/project-map.md`) and `latency-*.svg` (the September 27 timeline in `experiments/unreasonably-fast.md`) are dated snapshots drawn earlier; keep their dates in their captions.

| Role | Light | Dark |
| --- | --- | --- |
| Background | `#F4F7F4` | `#091A1D` |
| Panel | `#FBFCFA` | `#0D2226` |
| Rule | `#CDDCDA` | `#234044` |
| Ink | `#12383C` | `#E8F2ED` |
| Muted | `#476B6E` | `#ADC7C3` |
| Accent (deep spectral teal) | `#0B5D63` | `#8BD5CC` |
| Warm (a person decides) | `#A0522D` | `#E8A87C` |

## Adding a public repository

1. Read its README and source. Write one entry in `docs/atlas.json`: one sentence on what is implemented, a short *what you can do*, a maturity label from the atlas legend, and its live URL if one works.
2. Run `python3 tools/build_atlas.py`, then `python3 tools/check_profile.py`.
3. If it makes claims worth tracking, add a ledger entry, a row in `experiments/README.md`, and a line in `docs/project-map.md`.
4. Feature it in the short front-page introduction only by editorial decision; update `CABINET` or `DOORS` when the illustrated exhibition or long-form profile needs a matching change.

## Updating evidence

1. Update the entry in `ledger.json` with the source that justifies the state and a `last_reviewed` date. The top-level `reviewed` date equals the latest `last_reviewed`.
2. Mirror changed states in `experiments/README.md`, `docs/exhibition.md`, and any front-page ladder lines. If an entry reaches or loses `SUPPORTED` or `REPRODUCED`, update the **so far** lines on both the profile and exhibition; the check names any entry they leave out.
3. Never promote a state because of a deployment, a demo, or a passing build. Demote freely, and say why in the ledger.
4. Add newly discarded approaches to the research map.

## Before publishing

Run the full command sequence in [CONTRIBUTING.md](../CONTRIBUTING.md), including the Observatory generation and regression tests.

1. Run `python3 tools/check_profile.py`. Add `--external` to confirm that outside links answer; Bandcamp and Ko-fi refuse automated clients and are listed for a check by hand.
2. Render the README in light and dark modes at desktop and phone widths: check introductory text, expandable atlas/evidence details, heading order, and links. Check the banner and responsive images in `docs/profile-longform.md`. When editing the exhibition, also inspect its door grid and two-column pairs.
3. Run `git diff --check` and review the complete diff.

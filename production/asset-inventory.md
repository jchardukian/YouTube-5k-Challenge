# Licensed asset inventory and rules (documentary pilots)

Status 2026-11-29. Owner of this file: Claude. Nothing here has been downloaded yet unless the "In repo" column says so.
Rule: every asset used in a video gets a row in that pilot's `assets.csv` (file, source URL, author, licence, date checked, how used).
If the licence cannot be confirmed, the asset is not used.

## 1. Usable now (in repo or generated, $0)
| Asset | Source | Licence | In repo |
|---|---|---|---|
| Diagrams, cutaways, maps, timelines, counters | Drawn in code (`production/samples/make_samples.py`, `production/pilots/make_thumbs.py`) | Our own work | yes |
| Fonts: Inter, DejaVu | System packages | Inter: SIL OFL 1.1; DejaVu: free licence (Bitstream Vera derivative) | system |
| Placeholder voice (flite `slt`) | Ubuntu package `flite` | BSD-style (CMU) | system; **not for publication** (quality) |
| Encoder/assembly: ffmpeg, Pillow, ImageMagick | Ubuntu/pip | LGPL/GPL tools; output is ours | system |

## 2. Free sources to use once the network allows (blocked from this worker today)
| Source | Typical licence | Check before use | Host(s) needed |
|---|---|---|---|
| US National Archives (NARA) catalog | Mostly public domain (US federal works) | Per-item "Use restrictions" field | catalog.archives.gov |
| Naval History and Heritage Command photos | US Navy works, public domain | Per-photo credit; some are donated/copyrighted | www.history.navy.mil |
| Library of Congress (Prints & Photographs) | Varies; many "No known restrictions" | Per-item "Rights advisory" | www.loc.gov, tile.loc.gov |
| National Park Service (Alcatraz) | NPS-created images public domain; many collection items are not | Per-item credit line | www.nps.gov |
| Wikimedia Commons | Per file: PD, CC BY, CC BY-SA | File page licence + attribution text; avoid "fair use" files | commons.wikimedia.org, upload.wikimedia.org |
| NASA images | Generally not copyrighted | NASA media guidelines; no endorsement implied | images.nasa.gov |
| Music | YouTube Audio Library (free for YouTube use) | Attribution requirement per track | Studio access (needs channel) |
| OpenStreetMap data for maps | ODbL; attribution required | "© OpenStreetMap contributors" on screen | download.geofabrik.de or overpass APIs |

## 3. Never used
Footage or photos from news outlets, films, other YouTube channels, stock sites without a licence, "fair use" files on Commons,
AI imitations of a living artist's style, real-person likeness generation.

## 4. Per-pilot needs (from the drafts in `production/pilots/`)
| Pilot | Code-drawn (ready) | Archive images to find | Sensitive points |
|---|---|---|---|
| P1 Alcatraz | cellhouse cutaway, timeline, island/bay map, supply-boat diagram, escape counter | NPS/NARA cellhouse and dining-hall photos (1934–63) | none known |
| P2 WWII carrier | side cutaway with decks, galley flow diagram, watch-rotation clock | NHHC/NARA crew-life photos (berthing, mess, flight deck) | combat deaths: factual tone |
| P3 Antwerp heist | vault floor plan, numbered security layers, timeline, map | none needed (avoid news photos); maybe PD Antwerp street map from OSM | real people: stick to court/reputable sources; legal read |

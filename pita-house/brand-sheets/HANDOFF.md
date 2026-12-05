# Pita House: brand sheets handoff

Read this first if you are picking the work up in a new session.

## Where we are (5 Dec 2026)

- Image credits: Kie.ai about 8,300 left; Higgsfield is empty (0.03).

- Two brand-sheet concepts are built, one per sheet, and sent to the designer as PNGs:
  - **Concept A · Olive Print**: flat linocut / screen-print look.
  - **Concept B · Painted Village**: the client's hand-painted mural look, simplified.
- Both sheets use the same layout: logo on beige and on dark olive, type, mural scene, room preview on the red walls, palette, two patterns, six spot drawings, real food photos (cut out and arch-framed), and a colour test on the wall red.
- **Next step (agreed with the designer):** the designer picks or mixes the concepts, then we design **each panel separately** at real size. Do not start panels before the designer has chosen and given panel sizes.

## Round 3 (5 Dec): Concept B murals

The designer picked **Concept B · Painted Village** and asked for both murals. See `walls/README.md` for measurements, files, how they were made and what is left before print.

## Round 2 (5 Dec, later): page 2 per concept

- Each concept now has a **page 2**: the mural with many more small details, six real dishes styled to pop, and 18 spot drawings in three sets. Page 1 now shows the more detailed mural too.
- Styled food (Kie `nano-banana-pro`, 2K): each real photo cut out onto beige, bursting out of a dark olive arch, with a few loose ingredients around it. Picks are in `tools/picks2.json`: gyro 032, falafel plate 012, Greek gyro salad 015, tabouli 024, Pita House bowl 111, baklava 003 (rerun `r22`).
- **The first baklava attempt invented a tall pistachio baklava that is not theirs and was rejected.** The rerun prompt (`tools/prompts/food-003-r2.txt`) describes the real piece. Check every styled dish against the real plate before print.
- The styled food images stay out of this repo (they are the client's photos). In `jobs.json` the uploaded photos appear as `{private-photo-upload}`; re-upload the originals to get working links.
- Concept B's new mural (`b-mural2-v1`) removed the hilltop tower.
- Kie limits how often you can call it: start no more than about 8 jobs at once, or calls fail with code 429.

## Decisions already made (do not reopen)

- The red walls are staying. Graphics use **beige as the main ground**, dark olive second, mustard and wine red in small touches. No terracotta (it fights the wall red).
- Palette: Beige `#EBD9BA`, Dark olive `#2B3820`, Sage olive `#7D8450`, Mustard `#D3993A`, Wine red `#751C26`. Wall red is about `#B0281F` (sampled from phone photos; match to a real paint swatch before print).
- Logo: the client's olive-branch line logo with "pita house" in thin lowercase script (`../moodboard/ref/client-logo-black-on-white.png`). It has to be used creatively, never alone as the sign.
- Scene: an eastern Mediterranean stone hill village behind a big olive tree (from the client's beige concept), not Italian fields.
- Fonts: Fraunces (headings), Instrument Sans (small text), both in `../fonts/`.
- Food: use only the restaurant's own professional photos. Never let AI repaint the food. Cut out onto beige or frame in an arch.

## Standing rules from the designer

- Talk before building or drawing anything new. Do not change their work without telling them first.
- Never use "PH", initials or monograms. No address or location on the logo.
- No prices on permanent graphics (walls, counter, window film, signs). Prices and offers go on flyers, menus, counter stands and one changeable poster.
- Offers to feature later: 2 gyros $7.99 (the big special), falafel sandwich $7.49, Pita House bowl $11.99, Greek salad $11.99, tabouli, baklava. Spell it "Tabouli".
- Generate artwork with AI image tools (Kie.ai). Printing: vinyl, and perforated film on glass.
- Nothing goes public (listings, socials) before Ali signs off.

## What is NOT in this repo, and why

The repo is public. These stay out:
- The client's food photos, the food cut-outs and the finished sheets (they contain the photos).
- Internal estimates.

To rebuild the sheets you need the photos again: Google Drive, folder "04 — Full Food Photo Collection" (id `1SP45_fOPa0sOSJnLk9XqM9GGafhMY20J`) inside "Pita House — North High Brand Handoff". Files 001–127 are loose JPGs under 10 MB each.

Photos used on the sheets: 015 Greek gyro salad, 041 tabouli, 032 gyro with fries, 012 falafel plate.
Photo picks for the featured dishes: 2 gyros → 032; Pita House bowl → 111 (owner must confirm); Greek salad → 015; tabouli → 024; baklava → 003. No falafel sandwich photo exists yet.
Their shots are 1800–2048 px wide: good to about 18–20 in wide; bigger panels need the photographer's originals or upscaling.

## Files here

- `art/`: the chosen AI artwork at full size (scenes, patterns, spot drawings, room previews) plus the logo recoloured in olive, beige and wine.
- `tools/`: the scripts that made the sheets.
  - `gen.py`: generates artwork with Kie (`gpt-image-2-image-to-image`). `python3 bs/gen.py KEY N [--tag r2] [--prompt-file f] [--scene NAME]`.
  - `jobs.json`: every prompt, by key. The client's beige concept picture is referenced as `{client-beige-room-ref}`: upload `c054da2f…jpeg` (the beige village room the designer sent on 5 Dec) to a temporary public URL and put it back in before regenerating. `prompts/`: revised prompts the reviewers wrote.
  - `picks.json`: which candidate was chosen for each slot.
  - `prep.py`: corrects each picture's ground to exact beige, lifts the spot drawings off their ground, copies the food photos.
  - `cutout.py`: cuts the round bowls out of overhead food photos without AI (fits an ellipse to the rim).
  - `build.py`: writes `sheet-a.html` and `sheet-b.html`; render with `node ../tools/render.js render.json`.
  - `ground.py`: prints an image's ground colour versus beige.
- The scripts expect this layout in a scratch folder: `<scratch>/kie.py`, `<scratch>/food/photos/`, `<scratch>/bs/{gen,prep,build,cutout,ground}.py`, `bs/jobs.json`, `bs/out/`, `bs/art/`. `kie.py` is in `tools/` too. The Kie API key is injected by the session proxy (`Authorization: Bearer proxy-injected`).

## Known issues to fix before anything prints

- Concept A scene (`a-scene-v3`): faint glyph-like marks in the stair hatching and a muddy patch under the pergola. Invisible at sheet size, but retouch before large print.
- AI art is about 1536 × 1024 px. For a 25 ft wall it must be redrawn or upscaled heavily. Concept A (flat shapes) can be traced to vector; Concept B (painted) cannot, and needs a high-resolution regeneration or an illustrator.
- Room previews are mock-ups made from the client's own concept picture, not photos of the real room.
- Concept B room preview (`b-room-v1`): the far hilltop has a small tower that could read as a church tower. Remove it before showing it widely; the scene `b-scene-v3` itself should be checked for the same.
- `a-spots-r22` and `a-room-r21` were regenerated by a reviewer with the revised prompts in `tools/prompts/`.

## Open questions for the designer and owner

- Which concept, or which mix of the two.
- Panel sizes still missing: the four food boards, the rectangle outside sign, the black top strips, each front window pane, the black metal door. Counter height: the plan says 31 in, the designer said 36 in.
- From the owner: a falafel sandwich photo; confirm photo 111 is the Pita House bowl; a baklava photo out of the box.
- Sign permit or design review on N High St has not been checked.

## Measurements already known (from Codex's floor plan in Drive)

- Big mural wall (right when entering): 25 ft × 12 ft.
- Cashier counter: long face 13 ft 8 in × 31 in; return 9 ft 4 in × 31 in (provisional).
- Skyline wall facing the register: 15 ft 1 in × 11 ft 7 in.
- Street entry with sidelights and upper glass: 5 ft 6 in × 11 ft 7 in; display bays about 5 ft 9 in and 5 ft 8 in wide.
- Square sign: 9.5 sq ft per face.
- Alley passage lower runs at 32½ in high: 13 ft 10 in, 3 ft 7 in, 3 ft 6 in, 20½ in, 5 ft 9 in.

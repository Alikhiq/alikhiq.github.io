# Concept B · Painted Village: the two murals (5 Dec)

The designer picked **Concept B** and asked for both murals. Nothing here is approved yet: the layouts go to the designer, then to Ali.

## Walls (designer's measurements, 5 Dec)

- **Wall 1, the big wall** (booth side, where the Shah's New York mural is now): **23 ft 5 in wide**. Height not measured yet: the floor plan says 12 ft. Booth backs run along the bottom; their height is not known yet (42 in assumed).
- **Wall 2, facing the register** (where the Shah's neon sign is now): **15 ft 1 in wide** × 11 ft 7 in (floor plan). What stands in front of it is not known yet.

## What was made

- `art/wall1-village-master.jpg`: 6336 × 3564 px, no logo. The village from page 2, widened, with a calm meadow added at the bottom so the cat, bench, oven and doors stay above the booth backs. The crop for a 23 ft 5 in × 12 ft wall drops the top 317 px (sky and the tip of the tree crown). Chosen from three candidates (`w1-v3`).
- `art/wall2-arch-master.jpg`: 4800 × 3584 px, no logo. Option 1: a view through a limestone arch onto olive terraces; logo goes in the sky inside the arch. Crop 67 px off each side for 15 ft 1 in × 11 ft 7 in.
- `art/wall2-grove-master.jpg`: 4800 × 3584 px, no logo. Option 2: olive grove with ladder and harvest baskets; logo upper left. Same crop.
- The logo is the client's own vector (`../../moodboard/ref/client-logo.svg`) in dark olive `#2B3820`, kept as a separate vector layer: about 4 ft 8 in wide on wall 1, about 3 ft 6 in wide on wall 2. Placements are in `tools/compose-jobs.json`.
- Elevation sheets with measurements and the logo placed were sent to the designer. They are not kept here, like the other finished sheets.

## How it was made

1. `tools/gen_walls.py` + `tools/jobs.json`: Kie `nano-banana-pro`, 4K, page-2 mural (`b-mural2-v1`) as the reference. Wall 1 at 21:9 (3 candidates), wall 2 at 4:3 (2 arch + 2 grove).
2. Six independent reviewers checked every candidate tile by tile. Findings: all wall-1 candidates kept key details in the bottom third (fixed by the meadow extension); small figure-like smudges in two far doorways, a melted pot, a Y-shaped smudge, squiggly door hardware (wall 1); fake handwriting on two arch stones (wall 2 arch). Grove v1 rejected (blurred branch, empty patch).
3. Retouches: crops re-painted with Kie and blended back (`tools/fix_merge.py`); the arch-stone scribbles removed by local inpainting.
4. Bottom extension: Kie painted the meadow into a 16:9 canvas; it was aligned to the original (ECC, correlation 0.991) and joined along a best-match seam (`tools/ext_merge2.py`).
5. `tools/find_sky.py` finds the clean sky area for the logo; `tools/compose.py` places the logo and draws the elevations.

## Still to do before print

- Measure: wall 1 floor-to-ceiling height and booth-back height; wall 2, what stands in front of it. Then set the final crops.
- Upscale for print. Native size gives about 22 ppi on wall 1 and 26 ppi on wall 2. Kie `topaz/image-upscale` (factor 2) timed out three times on Kie's side on 5 Dec (no credits charged); retry, or use another upscaler. Target 45 ppi or more.
- Wall 1 small items the reviewers rated minor and left alone: a muddled pergola, a stepped wall that goes nowhere, a saturated orange lemon pot, bright lemons. Wall 2 arch: heavy terracotta band of pots, bright lemons, slightly lopsided arch.
- Print a colour proof against the real wall red before the full run.

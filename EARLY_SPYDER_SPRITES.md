# Spyder opening monster sprites

This update redraws the five monsters shown in the opening shop (`budaye`, `dollfin`, `grintot`, `ignibus`, `memnomnom`), the five Paper Town starters (`rockitten`, `lambert`, `nut`, `tweesher`, `agnite`), and the three common Route 1 wild monsters (`pairagrin`, `aardorn`, `cataspike`). Rockitten's Paper Town walking sheet is also updated.

Each battle asset remains a 128 × 88 transparent PNG. The game slices it into a 64 × 64 front view, a 64 × 64 back view, and two 24 × 24 icons. Rockitten's walking sheet remains 48 × 128, arranged as three 16 × 32 frames for each of four directions. The original filenames and monster data are unchanged, so Tuxemon loads the new art through its existing asset lookup. The original artwork and its credits remain in the project's history and `ATTRIBUTIONS.md`.

## Art prompts

The built-in image generation tool edited each original battle sheet using this prompt pattern, with the creature description from the table below:

> Redraw the same creature as appealing high-quality game pixel art: **[creature description]**. Preserve recognisable identity, original color family and clean silhouette. Match a crisp hand-pixelled, bold-outline aesthetic of a polished 16-bit monster game, with a limited palette and expressive features. Create one front-facing full-body pose in the upper-left quadrant, one matching rear-facing full-body pose in the upper-right quadrant, and two tiny matching head icons at lower-left. Keep generous transparent spacing between parts. Front and rear must depict the same creature and remain readable after shrinking to 64 by 64 pixels; icons must remain readable at 24 by 24 pixels. No scenery, labels, border, watermark, blur, or gradients. Genuinely transparent background.

| Monster | Creature description supplied to image generation |
| --- | --- |
| Budaye | Tan woodland fox-pup, large dark-ringed eyes, pointed ears, green and pink tail tuft |
| Dollfin | Blue dolphin-like water creature, rounded snout, fins, curved tail, green aquatic crest |
| Grintot | Small squat brown earth creature, curled spiral shell, curious eyes |
| Ignibus | Charcoal and ember armored tortoise, volcanic shell, glowing seams, flame tail |
| Memnomnom | Golden fluffy cat, tall ears, whiskers, bright eyes, dark green curled tail |
| Rockitten | Gray stone kitten, pale green ear tips, bright eyes, rocky paws |
| Lambert | Warm brown lamb-deer, cream wool, curled golden horns, dark hooves |
| Nut | Blue-gray wind-up robot, square body, one large circular eye, spring antenna |
| Tweesher | Nimble blue and cream bird, swept blue crest, small beak and light wings |
| Agnite | Green and red fire lizard, spiky orange flame mane, blazing tail |
| Pairagrin | Two gray grinning creatures joined side-by-side, yellow accents, chunky paws |
| Aardorn | Golden-brown aardvark-like creature, long snout, large ears, spiky back |
| Cataspike | Curled yellow cat-like creature, blue-tipped spikes and eyes, crescent silhouette |

For Rockitten's overworld sheet, the tool used the original walking sheet and new battle art as references. The prompt requested four separated full-body pixel-art views of the same creature: front, left profile, right profile, and back, on transparent background. These were fitted into the existing four-row directional layout with three small walking frames per row.

The generated art was fitted to the game's sprite rectangles with nearest-neighbor sampling and hard alpha edges. This keeps small icons and battle poses within the existing regions. No map, encounter, monster statistic, or progression data changed.

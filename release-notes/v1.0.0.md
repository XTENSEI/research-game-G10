# v1.0.0

Gift of Education, first 1.0 release. Built by CI from the tagged commit.

## Art status: the cast is not finished yet

This is the one thing 1.0 does not deliver. Twelve characters are on final hand-drawn
art. Ten are still on placeholder pixel sprites, waiting for paintings that have not
arrived yet:

grandparent, mark, sophie, lady, towtou, genie, thaumiel, tenebris, gill, scal

They are sized, shadowed and framed to match the painted cast (see below), so they
sit correctly in dialogue boxes, but they are not the final drawings. They will be
replaced in a later release once the source art lands.

## What this is

An educational RPG across three underwater biomes. River washes onto a moonlit beach,
falls into a storybook world, and has to solve riddles, win rhythm battles and recover
the Elixir of Literacy to cure Nadia.

## Version on screen

The title screen shows the build version in the bottom right corner. The number is read
from the crate at compile time, so it always matches the tag the binary was built from.

## Art: one drawn height for the whole cast

- Every character is scaled through a single `CAST_H = 88 px` constant, so the tall
  painted sprites and the short placeholder sprites stand at the same height on screen.
- Shadows are baked onto each character's own canvas at the bottom edge and use the
  same scale factor as the body, so nobody floats above or drags a mis-sized shadow.
- Portraits are generated as 192x192 busts, which fixes dialogue boxes that used to
  squash full-body expression variants (nadia_sick, nadia_cured, jill_shocked).
- Placeholder characters use nearest-upscaled 192 px portraits and body-canvas shadows,
  so they sit in the dialogue box like the painted cast.

## Hand-drawn cast

River, Nadia, Kenny, Queen Crab, the two seahorse guards, the angelfish, the shark
stonefish, jack, jill and the three anglerfish are all generated from the source
paintings: 288 px canvases, five walk frames each, baked silhouette shadows.

## Downloads

- **Windows**: `GiftOfEducation-windows-x86_64.exe`. Standalone GUI binary, double-click to play.
- **Linux**: `GiftOfEducation-linux-x86_64.tar.gz`. Extract and run `GiftOfEducation`; every asset is bundled inside.
- **Browser**: `GiftOfEducation-web.zip`. Extract, serve over HTTP and open `play.html`.

## How it was checked

Unit tests plus QA scene captures from the packaged binary (title, intro, kelp, coral,
jill, thaumiel, grandparent, ending), then the CI matrix building Linux, Windows and
the WebGL bundle from this tag.

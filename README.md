# cs.weapon

Blender add-on that spawns CS2 weapons, knives and gloves with any skin:
every paint kit with its pattern seed (0 to 1000) and float (clamped to the
skin's wear range), rendered by the game's own paint shaders, live in
EEVEE and Cycles. StatTrak, name tags, stickers and charms sit where the
game puts them, CS2 inspect links spawn the exact item, and weapons can
come with their skeleton and animations.
Target: Blender 5.3, compatible back to 4.5.

**[⬇ Download cs_weapon.zip (latest release)](https://github.com/ed3ntim/cs.weapon/releases/latest/download/cs_weapon.zip)**
(the add-on only; it creates the weapon library from your own game
install, see [Weapon library](#weapon-library))

## Installation

1. Download [`cs_weapon.zip`](https://github.com/ed3ntim/cs.weapon/releases/latest/download/cs_weapon.zip)
   (all versions: [Releases](https://github.com/ed3ntim/cs.weapon/releases)).
2. Blender: *Edit > Preferences > Get Extensions > ⌄ > Install from Disk...*
   and pick the zip (drag & drop onto the Blender window works too).
3. Create the weapon library: *Preferences > Add-ons > cs.weapon > Create
   Library* (see [Weapon library](#weapon-library)).
4. 3D Viewport sidebar (`N`), tab **cs.weapon**.

*Check for Update* in the preferences looks for a newer release on GitHub
and installs it on click. With *Allow Online Access* (*Preferences >
System*) the add-on checks once a day and shows a popup once per new
version. Your weapon library is kept.

To remove the add-on: *Preferences > Add-ons > cs.weapon > Uninstall
cs.weapon* (or Blender's own *⌄ > Uninstall* next to the extension).
Weapons already spawned in your files and the exported library stay as
they are.

## Usage

### Library

- Search by name, filter by type (rifle, knife, gloves ...), weapon and
  paint style. List or grid view with the inventory icons.
- The info box shows style, float range and icon of the selected skin.
- Every weapon also has its vanilla finish.

### Placement

- Set **Pattern** (seed) and **Float**; the wear tier (FN ... BS) is shown
  next to it.
- **Spawn at Cursor** adds it at the 3D cursor. **Apply to Selected** gives
  selected weapons the skin and keeps their object, pattern and float.

### Inspect links

Paste a CS2 inspect link with item data (`steam://rungame/...
csgo_econ_action_preview <hex>`, the console command or the bare hex
code) into the field at the top and press **Spawn**: the item comes with
its skin, pattern, float, StatTrak count, name tag, stickers (with
position, rotation and wear) and charm (needs cs.charm). Old links of the
form `S...A...D...` hold no item data and cannot be read.

### Active weapon

- **Pattern** and **Float** stay live: change them at any time, the
  material follows. Duplicates are independent.
- **StatTrak** with a live counter (kills, or the game's ERROR!, USER and
  UNKNWN states) and **Name Tag**, both at the game's attachment points.
- **Stickers**: five slots per weapon as in the game, filled from a
  [cs.sticker](https://github.com/ed3ntim/cs.sticker) library. Per sticker
  wear, rotation, offset and size. *In Material* draws them into the weapon
  material like the game does; *As Meshes* creates sticker meshes, e.g.
  for export.
- **Add Charm** hangs the charm picked in
  [cs.charm](https://github.com/ed3ntim/cs.charm) at the weapon's charm
  point.
- **Special Shader** (optional): effects the game's weapon shader puts on
  weapons, knives and gloves on some maps. *Rain*: drops and
  wetness; wetness, speed and time are live, *Animate* runs the drops with
  the timeline. *Frost*: frost and ice crystals; *Frost* sets
  how far it has grown (cloth and rubber freeze first, metal last), *Melt*
  adds wet, glossy crystals. Needs the textures in the library (see below).
- **Material > Bake Skin** bakes color, roughness, metalness and normal (stickers
  included) into textures on a plain Principled material, for export to
  other programs. **Restore Live Material** switches back.
- **Delete Weapon** removes the weapon with its StatTrak, name tag,
  stickers and armature. A charm on it stays.

### As Armature

When the library has skeletons, **As Armature** (in *Placement*)
spawns the weapon under its own armature with the game's bones (`weapon`,
`weapon_offset`, `bolt`, `clip`, `cliprelease`, `trigger` ...). The
model's clips (reload, shoot, inspect ...) come along as actions named
`<weapon> | <clip>`. StatTrak, name tag, sticker meshes and charm follow
the rig. Gloves get the game's arm skeleton (`arm_upper_L`, `hand_R`,
fingers), the same bone names as the CS2 agents.

### Single gloves

With a glove selected, **Both / Left / Right** above *Spawn at Cursor* picks
the pair or one glove. A single glove is centred on the 3D cursor and, as
armature, comes with the arm bones of its side only. *Apply to Selected*
keeps the hand.

### Materials

The skins run the game's own composite shaders (decompiled from your CS2
installation by the exporter) live per pixel: solid colors, hydrographic,
spray paint with halftone, anodized, custom paint jobs, patina, gunsmith,
case hardening and the glove paints, each with pattern placement and wear
from seed and float. On top: pearlescence, iridescence and glitter from the
weapon shader. Without the exported shader a skin falls back to a simpler
material.

## Weapon library

Valve's models, textures and shaders are copyrighted game assets and are not part of this
repository or the release. The add-on exports them from **your own** CS2
installation with
[Source2Viewer](https://github.com/ValveResourceFormat/ValveResourceFormat):

1. *Preferences > Add-ons > cs.weapon > Create Library*. Every weapon,
   knife and glove with all skins, skeletons and animations, about 15 GB.
2. The library goes to `cs-library/cs_weapon` in your user folder. To put it
   elsewhere, set another empty folder first.
3. If CS2 is not found, choose its folder under *CS2 Folder*.

Downloading Source2Viewer needs *Preferences > System > Allow Online
Access*. After a CS2 update click *Update Library*; the library only
changes when the export succeeds.

### Command line

The same export without Blender's window (it clears the subfolders of
`--out`). It needs Python 3.9+ with `pip install zstandard` (Blender's
bundled Python has it).

```
python tools/export_cs2_weapons.py --out D:/cs2_weapons --download-s2v
```

- CS2 is found through Steam; otherwise pass `--cs2 <path>`.
- `--download-s2v` fetches Source2Viewer-CLI; alternatively `--s2v <path>`.
- `--only weapon_ak47,weapon_knife_karambit` exports only some weapons.
- `--rig` adds the skeletons and animations, as the button does.
- The raw export (about 26 GB) is deleted at the end; `--keep-raw` keeps it
  in `--out`. The `--skip-export` options below need it.
- `--skip-export` rebuilds the library from the existing raw export.
- `--skip-export --sticker-markup` adds the sticker slots and charm points
  of the models to an existing library, `--skip-export --rig` the
  skeletons and animations (both need CS2 and Source2Viewer).
- `--special-shaders-only` adds the special shader textures (rain drops, frost) to an existing
  library, nothing else is exported.
- Run it again after a CS2 update.
- Libraries exported before cs.weapon 1.0.2 have broken glove normals
  (dark cracks on the gloves at every wear). Fix one in place, without a
  full export: `python tools/fix_glove_normals.py --library <folder with
  catalog.json> --download-s2v` (needs `pip install pillow`).

Optionally bake the library into a personal add-on zip:

```
python tools/build_zip.py --with-weapons D:/cs2_weapons
→ dist/cs_weapon-<version>-full.zip   (for your own use only, do not share)
```

The exported assets are Valve's: for personal use only, do not
redistribute them.

## For add-on developers

`cs_weapon.api` (`API_VERSION`) lets other add-ons list skins, spawn
weapons (also rigged), play clips, read attachment matrices (muzzle,
shell eject, StatTrak ...) and react to every spawn. See the docstring of
[`cs_weapon/api.py`](cs_weapon/api.py).

## Development

Tests run headless in Blender:

```
blender -b --factory-startup --python tests/run_tests.py
```

- Test fixture (self-made demo rifle): `blender -b --factory-startup --python tools/generate_demo.py`
- Release zip: `python tools/build_zip.py`, check with
  `blender --command extension validate dist/cs_weapon-<version>.zip`

## License

[PolyForm Noncommercial 1.0.0](LICENSE.md), Copyright 2026 ed3n.
Free for noncommercial use. Any commercial use (selling the add-on, paid
bundles, paid services) needs a written agreement, see
[COMMERCIAL.md](COMMERCIAL.md). Contact: contact@ed3n.gallery

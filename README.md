# Mirror Hall

A native pixel-art portal-world ROM browser for the EverDrive-GB X7,
inspired by walking through game worlds rather than navigating a list.
This is a source-only local patch, not a replacement firmware or an
official Krikzz product. **Current candidate: V11 (prior versions preserved in Git history).**

Target: genuine EverDrive-GB X7 Model 17 Rev.E, OS 1.06, FPGA 07, on
Game Boy Color. It replaces the browser presentation and direction
input loop while preserving the stock file enumeration, action dispatcher,
game loader, saves, RTC, in-game menu, and other overlays. Exact stock
input and bounds are enforced. No proprietary OS or ROM binaries are
included.

## V11 visual refinements

- Back mirror now uses a crisp left-pointing arrow with a warm highlight
  on continuous blue glass instead of a tan square inset.
- Thick edge chevrons retain the gentle 1px bounce and warm outline but
  have a darker teal spine.

Only 29 bytes within three original 8×8 art tiles differ from V10.
Executable code, palette, loader, movement and startup are unchanged.

## V10 refinements

- **Tan transitions:** keep LCD enabled and apply a uniform floor-tan
  palette mask in early VBlank before rebuilding or clearing a room.
  Restore the proper palette in early VBlank after the completed draw;
  a short tan screen is intentional instead of the LCD-off white flash.
- **Return portals:** child rooms spawn the traveler beside a distinct
  Back portal at the bottom center. Approach it and press A to
  return through the original B dispatcher; B remains compatible.
  Returning places the traveler beside the original parent portal and
  restores the selected directory index. Root rooms have no Back portal.
- **Muted thick chevrons:** tan/olive 1px bounce every 16 frames, only
  where an adjacent map segment exists.

Child and empty rooms on every adjoining segment retain the Back portal
without changing stock item counts or metadata. V9 normalized movement,
transparent focus cursor, directional animation and compact title marquee
remain intact. V10 was confirmed on the owner’s hardware.

## Controls

- Walk with the directional pad. Hold any direction for independent 2px
  movement per new video frame; the traveler animates with original
  directional poses.
- Walk near a mirror to reveal its name and four corner highlights.
  A opens the nearby item through stock dispatch. A in open floor does
  nothing. B returns through the hierarchy. Select and Start retain
  stock settings/last-game handling, including stock A/B inversion.
- At a room edge, walk into the adjacent screen. The layout centers one
  to twelve entries, preserves order and supports indices above 255.
  It is a discrete screen transition, not a continuously scrolling map.
- Exact GB/GBC suffixes are hidden only in the display copy; stored paths
  and actual selected IDs are unchanged.

## Build locally

Python 3.13 and Pillow 12.3.0 were used for V11. Set up a local virtual
environment and install the pinned dependency:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python tools/setup_dependencies.py
```

The setup script fetches **exact pinned** GPL-licensed upstream tool
sources from [Amoleo-OS](https://github.com/ValadAmoleo/Amoleo-OS);
it checks the individual file digests before extracting only the tool
dependencies and original license/notice files into ignored local
directories. For an existing trusted clone containing both commits:

```sh
python tools/setup_dependencies.py --reference /path/to/Amoleo-OS
```

No upstream project binaries are vendored. The assembler pin is
`38e6ab3a4a6a0083f040b3fd375ae54ac56dd283`, timing simulator pin
`b44b3910d4391ada9d805c3289b670e725481216`. They are not automatically
upgraded. The private/local tool dirs can be independently deleted after
review and recreated by the setup script; it refuses to overwrite them.

Supply a **lawfully obtained, owner-provided stock OS file** from your
own supported cartridge. Create the owner-only directory with `install -d -m 700 private private/original`,
then copy it to `private/original/GBCOS.BIN` in this checkout. Never commit
the input. Supported exact SHA-256:

```text
c61824768584b01f7fabe290eccc5dd9e10d78c49cc948a9addba1fb86204635
```

Size: 81,920 bytes. No other revision is accepted, and this project does
not download stock OS files.

```sh
python src/make_art.py
python patch.py
python tests/check_v11.py
python tests/extra_v11.py
python tests/art_v11.py
```

The art generator regenerates the tile source from the included licensed
sprite strip and original procedural floor/mirror art. Matching
bytes are embedded in the V11 browser assembly. The patcher writes only
the local ignored file `private/test-card/GBCSYS/GBCOS.BIN`; expected
V11 SHA-256:

```text
76caf8f3b019100496973f859502ff73429190dc9d4714583a3a3f504c66dc76
```

Keep the entire `private/` directory off Git. The build never requires
a connected SD card or real game ROM, and does not write to a
cartridge. Tests use synthetic FAT32 directories and blank dummy game
files in memory, stop before entering a game, and generate ignored local
preview images. Failures abort rather than attempting another OS version.

### Optional hardware trial

Only on a separately backed-up spare SD card and compatible hardware,
replace **only** `GBCSYS/GBCOS.BIN` with the locally generated file;
do not flash firmware or change saves. Preserve the stock original and
full card backup. Test free movement, nearby A, directory return,
map edge, settings and a disposable game save/power cycle. Revert to
stock if anything is unexpected. The preserved stock loader and
simulation tests are not a guarantee of every hardware/save/RTC behavior.

## Verification and scope

Exact stock SHA and byte-range guards reject incompatible input. V10
reclaims obsolete stock browser presentation/page-count computations
at A4B1–A676, A67F–A6F7 and A871–A88E. The original action dispatcher,
directory/index computations, stock count branch, stack epilogue,
actual loader/save/RTC/in-game routines remain unchanged; no firmware
or validation modifications. The virtual Back portal uses stock B
dispatch respecting button inversion, never a synthetic file entry.

Core, extra and art suites verify 2,467 primary, 459 extra and
90 additional frame samples (3,016 total):
all layouts 1–12, empty/nested/multi-segment rooms, actual selected
index 272 parent restoration and stock launch metadata/stack, logical
A/B inversion and fallback, six poses, normalized diagonal motion,
marquee, OAM cursor priority, arrow phases and edge transitions. Every
palette mask/reveal write occurs in VBlank; no LCD disable observed.
Actual destination map completes before reveal; uniform tan frames
are verified. No dropped VRAM/OAM timing or SD writes; unchanged
proximity movement causes no room redraw or SD reads.

The exact V11 binary hash and mutated input rejection are verified.
The art suite rebuilds V10 from its signed source commit in Git history
(a full clone is required), verifies V10 output hash, and proves exactly
29 altered bytes within the three art tiles. Earlier V7–V10 versions were
tested by the owner; V11 awaits its physical test. No hardware was accessed during repository preparation. Reports
and preview images are local, not part of the source release.

## License and attribution

The Mirror Hall implementation uses GPL-3.0 (see [LICENSE](LICENSE)),
consistent with the pinned GPL tool references; their copyright/license
and notice files are preserved on extraction. The included six-pose
sprite strip derives from **Hooded_Figure_animated.png by GumpyFunction**
from [GB Studio Community Assets](https://github.com/DeerTears/GB-Studio-Community-Assets/blob/master/Sprites/Animated/README.md).
Original MIT copyright/license and attribution are included in
[assets/LICENSE-community.txt](assets/LICENSE-community.txt) and
[assets/NOTICE](assets/NOTICE). The strip is recolored into the native
three-opaque-color sprite palette; mirror/floor artwork is original.

This project does not grant rights to proprietary vendor software,
games, trademarks or other third-party material. Original/patched stock
OS, proprietary disassembly, commercial games, save data, output
binaries and private machine artifacts must never be committed or
distributed. This source-only snapshot is intended for private
review before any public release.

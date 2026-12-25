# Mirror Hall

A native pixel-art portal-world ROM browser for the EverDrive-GB X7,
inspired by walking through game worlds rather than navigating a list.
This is a source-only local patch, not a replacement firmware or an
official Krikzz product. **Current candidate: V9 (V7 and V8 preserved in Git history).**

Target: genuine EverDrive-GB X7 Model 17 Rev.E, OS 1.06, FPGA 07, on
Game Boy Color. It replaces the browser presentation and direction
input loop while preserving the stock file enumeration, action dispatcher,
game loader, saves, RTC, in-game menu, and other overlays. Exact stock
input and bounds are enforced. No proprietary OS or ROM binaries are
included.

## V9 refinements

- **Normalized diagonals:** axial speed remains 2px per frame; fractional
  carry alternates 1px/2px diagonal components for near-constant Euclidean
  speed, with precise reversal and safe boundary clamps.
- **Transparent focus cursor:** four native 8×16 hardware objects overlay
  the existing room instead of replacing floor cells. CGB OAM ordering
  keeps cursor ink above overlapping actor pixels and leaves the
  underlying portal/floor intact.
- **Quieter arrows:** one-pixel chevrons bounce by 1px every 16 frames,
  only where a neighboring map segment exists.

V8's compact title strip, long-name marquee, six directional walk poses
and VBlank-hidden room/dialog transitions remain intact.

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

Python 3.13 and Pillow 12.3.0 were used for V9. Set up a local virtual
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
python tests/check_v9.py
python tests/extra_v9.py
```

The art generator regenerates the tile source from the included licensed
sprite strip and original procedural floor/mirror art. Matching
bytes are embedded in the V9 browser assembly. The patcher writes only
the local ignored file `private/test-card/GBCSYS/GBCOS.BIN`; expected
V9 SHA-256:

```text
a06f53c76a72f5e58c2c96405a26cd4d324261923d03f1703044912eff885aff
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

V9 uses the same audited browser direction/presentation ranges and
palette data as V8; no new original code regions are overwritten. Exact
stock SHA and byte-range guards reject incompatible input. Core and
extra timing tests check 2,264 asserted simulated frame samples:
centered layouts, nested/empty rooms, edge crossings, long-name marquee
and reset, exact stock loader handoff (including index 272), A/B swap,
six directional poses, normalized diagonal motion and reversal, native
transparent cursor/background pixel equality and real actor overlap,
quiet arrow phases, VBlank-only LCD hides and full hidden redraws.
Stable-proximity movement takes one simulated frame; occasional focus
changes can take two frames due to safe OAM scheduling. No full-room
redraw occurs for normal movement or focus changes.

The exact V9 binary hash and a mutated input rejection are verified.
V7 and V8 were tested on the owner's physical hardware; V9 awaits its
physical test. No hardware was accessed during repository preparation.
Reports and preview images are local, not part of the source release.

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

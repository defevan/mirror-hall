# Mirror Hall

A native pixel-art portal-world ROM browser for the EverDrive-GB X7.
Walk through a hall of mirrors to choose games and folders instead of
navigating a list.

[![Mirror Hall gameplay: enter a folder, walk right into another room, and start a game](docs/media/gameplay.gif)](docs/media/gameplay.mp4?raw=true)

[Watch or download the 7-second MP4](docs/media/gameplay.mp4?raw=true).
Recorded in the V14 simulator with synthetic filenames; footage ends at the
original game-loader handoff, before running a game.

**V14 is an experimental, source-only local patch.** It is not firmware,
not a standalone OS, and not an official Krikzz product. This repository
does not distribute original or modified proprietary OS files.

**Supported target:** genuine EverDrive-GB X7 Model 17 Rev.E, OS 1.06,
FPGA 07, on Game Boy Color. Other revisions, cartridge clones and DMG are
not supported by this patch.

## What it does

- Free walking at 2px/frame axially, normalized diagonal speed, and six
  directional walk poses. Approach a mirror for a transparent focus
  cursor and title; A near it opens the original game/folder action.
  A in open floor does nothing.
- Centered layouts with up to twelve regular entries per segment.
  Walk through an available screen edge to reach adjacent entries.
  A dedicated Back mirror exists only in the first child-room segment;
  enter it with logical A to return. Browser logical B is inert in
  every room, including while focused on Back. Stock dialog B still
  cancels normally. With stock A/B inversion, physical B becomes
  logical A and physical A becomes logical B.
- Long titles scroll in a compact name strip. GB/GBC suffixes are hidden
  in the display copy only. The actual stock file paths, selection IDs,
  A/B inversion, Select and Start behavior are retained.
- Quiet tan room transitions, with LCD enabled. The removable OS's
  cosmetic initialization text is blanked; startup instructions and
  error messages remain unchanged. Earlier cartridge firmware output
  is not controlled by this patch.
- Held action buttons are latched on stock menu handoff. Canceling
  the stock Game Menu with B no longer becomes a second browser Back
  action. Position/selection/room are retained; B remains inert in the
  browser even after release. A fresh supported action (A, Select or
  Start) works immediately. A new focus can briefly settle after redraw.

## Build locally

Install Git and Python 3.13 (tested with Pillow 12.3.0 on Linux).
Use a complete Git clone, not a shallow clone or downloaded source ZIP,
because regression tests rebuild exact earlier source revisions from Git history.

```sh
git clone https://github.com/defevan/mirror-hall.git
cd mirror-hall
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python tools/setup_dependencies.py
```

The dependency script fetches **only the reviewed files** at exact
upstream commit URLs, verifies each SHA-256 (including license and
notice files), refuses redirects and existing dependency directories,
and extracts into ignored local directories. It does not clone the
upstream project or download any of its unrelated assets or binaries.

The [Amoleo-OS](https://github.com/ValadAmoleo/Amoleo-OS) assembler pin
is `38e6ab3a4a6a0083f040b3fd375ae54ac56dd283`, and its timing-simulator
pin is `b44b3910d4391ada9d805c3289b670e725481216`. For an existing
trusted upstream Git clone containing both commits, use
`python tools/setup_dependencies.py --reference /path/to/Amoleo-OS`.
Both routes preserve the upstream notices and verify identical files.

Supply a **lawfully obtained, owner-provided stock OS file** from your
own supported cartridge. The patch does not download it.

```sh
install -d -m 700 private private/original
# Manually copy your own stock GBCOS.BIN to private/original/GBCOS.BIN.
sha256sum private/original/GBCOS.BIN
```

Exact supported SHA-256 (81,920 bytes):
```text
c61824768584b01f7fabe290eccc5dd9e10d78c49cc948a9addba1fb86204635
```

No other input is accepted. Then build and test:

```sh
python src/make_art.py
python patch.py
python tests/check_v14.py
python tests/extra_v14.py
python tests/art_v14.py
python tests/startup_v14.py
python tests/cancel_v14.py
python tests/buttons_v14.py
```

The output is local only: `private/test-card/GBCSYS/GBCOS.BIN`.
Expected V14 SHA-256 (81,920 bytes):

```text
42b4fffb931e1d9171a44f2b9a1a65fac5cb3783ab3276ab29fa0be08ce35422
```

Keep `private/` out of Git. Art regeneration produces the tile source
also embedded in the assembly. Tests use synthetic FAT32 and generated
metadata fixtures in memory, stop before executing a game, and create
only ignored local previews. No real game ROM or card is required.

## Try it on hardware (optional, at your own risk)

1. Confirm the exact model, OS version, FPGA and Game Boy Color above.
   Back up the **entire** spare SD card, including saves and original
   `GBCSYS/GBCOS.BIN`. Keep your known-good stock file separately.
2. On the spare card only, replace **only** `GBCSYS/GBCOS.BIN` with the
   verified local output. Do not flash firmware, change FPGA contents,
   edit saves, copy output into a public release, or use your main card
   for the initial trial. Safely eject the card.
3. Cold power-on. Check navigation, child and later-room return behavior,
   B cancel in stock dialogs, browser B inertness, A-only Back return, settings, and title/arrow rendering on your
   actual display. Test a disposable game's save and power cycle before
   using existing saves. Power off and restore the known-good file/card
   if anything behaves unexpectedly.

No guarantee of every hardware, IPS, save, RTC or save-state behavior.
The owner tested V14's navigation on the supported physical hardware
and approved it. The regression counts below are simulated; physical
save, RTC, save-state and every game/display combination have not been
independently validated.

## Verification and technical limits

The exact stock SHA-256 and audited byte ranges fail closed. Original
action dispatcher, directory/index computations, loader/save/RTC/in-game
routines and all initialization instructions are unchanged. A single
cosmetic startup data byte outside the browser overlay and documented
palette data are allowed; no firmware, authentication or validation
modifications. This is original browser presentation/action glue using
stock interfaces, not a distributed vendor disassembly.

All six suites passed: **4,741 asserted timing samples** (2,902 core,
597 extra, 90 art, 475 cancellation, 677 button regression), plus exact startup and four
synthetic result-code error/warning render comparisons. The tests
rebuild pinned V11/V12/V13 from signed source history (no old binary
dependencies), verify exact source and output hashes, unchanged art,
no later-room hidden Back action, actual parent index 272 restoration,
normalized movement, cursor overlap/priority, completed tan reveal,
stock menu cancellation and exact loader handoff after a fresh action.
The browser-button suite verifies logical B inertness in root, child,
later segment and nested rooms; only logical A on Back returns the
parent. A synthetic counterfactual removing the two-byte action latch
reopens Main Menu on held B+Select or prematurely exits on held
B+Start; the real V14 consumes both held chords and supports fresh
Start immediately. The counterfactual exists only in test memory.
The cancellation fixture is metadata only; it is not an executable
game. No dropped timing writes or SD writes were observed in those
simulated traces. Hardware and actual initialization error detection are
not simulated. The source retains existing loader behavior, not a
guarantee against data loss.

## License and attribution

Mirror Hall's original source, build and test code is offered under the
[GNU General Public License version 3](LICENSE). This license applies
to the original implementation, not the vendor OS or the user's patched
binary. Upstream GPL-3.0-or-later source/tools and notices retain their
original terms and are fetched independently from exact pinned commits.

The included `assets/hooded.png` is the unchanged upstream
**Hooded_Figure_animated.png by GumpyFunction** from
[GB Studio Community Assets](https://github.com/DeerTears/GB-Studio-Community-Assets/blob/master/Sprites/Animated/README.md).
It remains MIT licensed; see [complete MIT notice](assets/LICENSE-community.txt)
and [source attribution](assets/NOTICE). The generated native sprite
tile representation maps the six poses to three opaque palette colors
and transparency. Mirror/floor/arrow artwork is original to Mirror Hall.
Vendor names and marks identify compatible hardware only; there is no
affiliation or endorsement.

See [CONTRIBUTING.md](CONTRIBUTING.md) for source-only contributions,
bug reports and the release checklist. Never distribute original or
patched proprietary OS files, games, vendor disassembly or save data.

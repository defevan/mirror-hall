"""Generated non-executable 32 KiB stock menu metadata fixture."""


def game_metadata():
    # No copyrighted logo, actual game code or owner-specific ROM.
    # Header only, used in synthetic FAT storage; tests stop before launch.
    fixture=bytearray(32768)
    title=b"MIRROR DEMO"
    fixture[0x134:0x134+len(title)]=title
    fixture[0x143]=0x80
    fixture[0x147]=0
    fixture[0x148]=0
    fixture[0x149]=0
    checksum=0
    for value in fixture[0x134:0x14d]:
        checksum=(checksum-value-1)&255
    fixture[0x14d]=checksum
    return bytes(fixture)

"""A small PNG for the demo scenarios (a comment with a picture, BR-16.7), made here so no picture file or library is needed.
The picture is a plain timetable-like grid: pale bands with darker lines, 320 x 160 px."""
import struct
import zlib


def _chunk(kind: bytes, data: bytes) -> bytes:
    return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data) & 0xFFFFFFFF)


def timetable_png(width: int = 320, height: int = 160) -> bytes:
    rows = []
    for y in range(height):
        line = bytearray([0])                                         # filter type 0 (none) for each scan line
        for x in range(width):
            if y % 32 == 0 or x % 64 == 0:
                line += bytes((70, 76, 130))                          # grid line (indigo)
            elif (y // 32) % 2 == 0:
                line += bytes((238, 240, 250))                        # pale band
            else:
                line += bytes((250, 235, 242))                        # pale rose band
        rows.append(bytes(line))
    header = struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)  # 8 bit, RGB, no interlace
    return b'\x89PNG\r\n\x1a\n' + _chunk(b'IHDR', header) + _chunk(b'IDAT', zlib.compress(b''.join(rows), 9)) + _chunk(b'IEND', b'')

"""Skeletons: NKSH chunks in level files.

The payload starts with the skin's vertex count and its bone count, then the skeleton's name (NUL-terminated, padded
to four bytes). After the 72-byte skin vertices come each bone's parent (0xFFFFFFFF for none) and its rest pose,
seven floats. With chunk flag 1 every bone then has its name, padded like the skeleton's, and a collision blob with
its size in front."""
import struct
from dataclasses import dataclass

SKIN_VERTEX_SIZE = 0x48


@dataclass
class Bone:
    index: int
    name: str
    parent: int


@dataclass
class Skeleton:
    name: str
    bones: list


def _string(data, p):
    end = data.index(b'\0', p)
    return data[p:end].decode('latin-1'), p + ((end - p + 4) & ~3)


def read(chunk):
    data = chunk.payload
    vertices, count = struct.unpack_from('>2I', data, 0)
    name, p = _string(data, 8)
    p += vertices * SKIN_VERTEX_SIZE
    parents = struct.unpack_from('>%dI' % count, data, p)
    p += 4 * count + 28 * count
    names = ['bone_%d' % i for i in range(count)]
    if chunk.extra & 1:
        for i in range(count):
            names[i], p = _string(data, p)
            p += 4 + struct.unpack_from('>I', data, p)[0]
    return Skeleton(name, [Bone(i, names[i], parents[i]) for i in range(count)])


def skeletons(container):
    return [read(c) for c in container.chunks if c.id == 'NKSH']

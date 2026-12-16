"""Reads and writes Asura level and resource containers: .wii, .enBE, .asrBE and .guiBE files.

A file is either the stream itself, starting with 'Asura   ', or 'AsuraZlb' followed by u32 1, the compressed size,
the uncompressed size and a zlib stream. 'AsuraCmp' files use another compressor and are not handled. The stream is
'Asura   ', then chunks, then a 4-byte tail. Each chunk is a 16-byte big-endian header, holding a 4-character ID, the
total size with the header, a version and an extra word, followed by its payload. The loader takes both forms."""
import struct
import zlib
from dataclasses import dataclass


@dataclass
class Chunk:
    cid: bytes          # as stored, so 'NACH' for an HCAN chunk
    version: int
    extra: int
    payload: bytes

    @property
    def id(self):
        """The ID as stored, such as 'PMIU' or 'TXTH'."""
        return self.cid.decode('latin-1')

    @property
    def name(self):
        return self.cid[::-1].decode('latin-1')

    def encode(self):
        return struct.pack('>4sIII', self.cid, 16 + len(self.payload), self.version, self.extra) + self.payload


class Container:
    def __init__(self, chunks, tail=b'\0\0\0\0', compressed=True):
        self.chunks = chunks
        self.tail = tail
        self.compressed = compressed

    @classmethod
    def read(cls, path):
        data = open(path, 'rb').read()
        compressed = data[:8] == b'AsuraZlb'
        if compressed:
            _, csize, usize = struct.unpack('>III', data[8:20])
            stream = zlib.decompress(data[20:20 + csize])
            if len(stream) != usize:
                raise ValueError('%s: stream is %d bytes, header says %d' % (path, len(stream), usize))
        elif data[:8] == b'Asura   ':
            stream = data
        else:
            raise ValueError('%s: not an Asura container (%r)' % (path, data[:8]))
        if stream[:8] != b'Asura   ':
            raise ValueError('%s: stream header %r' % (path, stream[:8]))
        chunks, p = [], 8
        while p + 16 <= len(stream):
            cid, size, version, extra = struct.unpack('>4sIII', stream[p:p + 16])
            if size < 16 or p + size > len(stream):
                break
            chunks.append(Chunk(cid, version, extra, stream[p + 16:p + size]))
            p += size
        return cls(chunks, stream[p:], compressed)

    def stream(self):
        return b'Asura   ' + b''.join(c.encode() for c in self.chunks) + self.tail

    def write(self, path, compressed=None):
        s = self.stream()
        if self.compressed if compressed is None else compressed:
            z = zlib.compress(s, 9)
            data = b'AsuraZlb' + struct.pack('>III', 1, len(z), len(s)) + z
        else:
            data = s
        open(path, 'wb').write(data)
        return len(data)


def resource_files(container):
    """The embedded files, which are RSCF chunks, as [(index, name, chunk)]."""
    out = []
    for i, c in enumerate(container.chunks):
        if c.cid == b'FCSR':
            p = c.payload
            # u32 type, an unknown u32, u32 data size, a NUL-terminated name padded to 4, then the data.
            end = p.index(b'\0', 12)
            out.append((i, p[12:end].decode('latin-1'), c))
    return out

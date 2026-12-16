"""Text pages: TXTH chunks, as in misc/menu/Menu_En.asrBE.

A version 1 page is the entry count, the page's hash and the size of its text storage (every string with its
terminator, in UTF-16 units times two), then per entry the text's hash, its length in UTF-16 units with the
terminator, and the big-endian UTF-16 text. Last comes a block of label names, the debug names of the hashes, which
the game skips: its size, then the names, NUL-terminated and padded so the chunk ends on a 4-byte boundary."""
import struct


def read(chunk):
    """(page hash, [(hash, text)], [label]) of a version 1 TXTH chunk."""
    if chunk.id != 'TXTH' or chunk.version != 1:
        raise ValueError('expected a version 1 TXTH chunk')
    data = chunk.payload
    count, page_hash, _storage = struct.unpack_from('>3I', data, 0)
    p = 12
    entries = []
    for _ in range(count):
        text_hash, chars = struct.unpack_from('>2I', data, p)
        p += 8
        entries.append((text_hash, data[p:p + 2 * chars].decode('utf-16-be').rstrip('\0')))
        p += 2 * chars
    label_size = struct.unpack_from('>I', data, p)[0]
    p += 4
    labels = [s.decode('latin-1') for s in data[p:p + label_size].split(b'\0')[:-1]]
    p += label_size
    if p != len(data):
        raise ValueError('TXTH has %d bytes after its labels' % (len(data) - p))
    return page_hash, entries, labels


def payload(page_hash, entries, labels):
    """A version 1 TXTH payload."""
    strings = b''
    for text_hash, text in entries:
        w = (text + '\0').encode('utf-16-be')
        strings += struct.pack('>2I', text_hash, len(w) // 2) + w
    storage = sum(len(text) + 1 for _, text in entries) * 2
    body = struct.pack('>3I', len(entries), page_hash, storage) + strings
    label_data = b''.join(label.encode('latin-1') + b'\0' for label in labels)
    label_data += b'\0' * (-(len(body) + 4 + len(label_data)) % 4)
    return body + struct.pack('>I', len(label_data)) + label_data

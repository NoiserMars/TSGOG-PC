"""Menu pages: PMIU chunks, as in GUIMenu/gamemenu.guiBE.

A page is a tree of widgets. Each widget starts with its version and type ID, then its root record (name, colour,
position, ID, flags, state conditions, modifiers, animators), then a few type-specific fields and its children. The
records carry no sizes, so a widget's extent is only known by reading it field by field. parse() reads a page and
gives every item its byte span as _start and _end, and every child list the offset of its count, so callers can copy
and cut widgets as bytes. Only the fields the change scripts use are kept: name, id, children, navigationExitIds,
textId and the page's defaultWidgetId."""
import struct

MENU_PAGE, IMAGE, TEXT, PATH, ANIMATION, STATUS_TEXT = 0x001, 0x3E9, 0x3EA, 0x3EB, 0x3EC, 0x3ED
BUTTON, CHECK_BOX, SLIDER, TEXT_BOX, TEXT_LIST_BOX, GROUP = 0x7D1, 0x7D2, 0x7D3, 0x7D4, 0x7D5, 0x7D6
ANIMATING_IMAGE, PROGRESS_BAR, NUMERIC, LIST_BOX, LIST_BOX_ENTRY, CAROUSEL = 0x7D7, 0x7D8, 0x7D9, 0x7DA, 0x7DB, 0x7DC


class Children(list):
    """A widget's children, with the offset of the count before them."""
    count_offset = 0


class Reader:
    def __init__(self, data):
        self.data = data
        self.offset = 0

    def take(self, n):
        if self.offset + n > len(self.data):
            raise ValueError('menu page ends early at %#x' % self.offset)
        self.offset += n
        return self.offset - n

    def u8(self):
        return self.data[self.take(1)]

    def u32(self):
        return struct.unpack_from('>I', self.data, self.take(4))[0]

    def skip_u32(self, n=1):
        self.take(4 * n)

    def string(self):
        """A NUL-terminated string, padded to four bytes counted from its start."""
        start = self.offset
        end = self.data.index(b'\0', start)
        self.offset = start + ((end - start + 4) & ~3)
        return self.data[start:end].decode('latin-1')

    def wide(self):
        self.take(2 * self.u32())

    def console_var(self):
        if self.u32() == 0:
            self.string()

    def console_cmd(self):
        if self.u32() == 0:
            self.string()
            self.string()

    def commands(self):
        if self.u32() == 0:
            for _ in range(self.u32()):
                self.skip_u32()
                self.console_cmd()

    def condition(self):
        if self.u32() == 0:
            if self.u32() == 0:   # the console variable's version
                self.string()
                self.string()
                self.skip_u32()

    def conditions(self):
        if self.u32() == 0:
            self.skip_u32()
            for _ in range(self.u32()):
                self.condition()

    def modifier(self):
        if self.u32() != 0:
            return
        self.skip_u32(2)
        kind = self.u32()
        if kind in (1, 2, 3):
            self.skip_u32()
        elif kind in (4, 8):
            self.skip_u32(4)
        elif kind == 5:
            self.skip_u32(3)
        elif kind == 6:
            self.wide()
        elif kind == 7:
            self.take(self.u32())
        elif kind == 9:
            self.string()
        elif kind != 0:
            raise ValueError('unknown menu modifier data type %d' % kind)


def root(r, item):
    version = r.u32()
    item['name'] = r.string()
    r.skip_u32(7)   # colour and local position
    item['id'] = r.u32()
    r.skip_u32()    # flags
    r.skip_u32(2 if version == 0 else 2 * r.u32())   # state conditions
    r.skip_u32()    # translucency mode
    if 2 <= version < 9:
        r.skip_u32(2)
    if version > 2:
        r.skip_u32(2)
    if version > 3:
        r.skip_u32(2)
    if version > 4:
        r.condition() if version < 10 else r.conditions()
    if version > 5:
        for _ in range(r.u32()):
            r.modifier()
    if version > 7:
        for _ in range(r.u32()):
            animator = r.u32()
            r.string()
            r.skip_u32(2 if animator else 1)


def children(r):
    kids = Children()
    kids.count_offset = r.offset
    for _ in range(r.u32()):
        kids.append(widget(r))
    return kids


def widget(r):
    start = r.offset
    version, kind = r.u32(), r.u32()
    item = page(r, version) if kind == MENU_PAGE else widget_body(r, version, kind)
    item['_start'], item['_end'] = start, r.offset
    return item


def widget_body(r, version, kind):
    item = {'children': []}
    root(r, item)
    if IMAGE <= kind <= STATUS_TEXT:
        r.skip_u32(3)   # version and size
    else:
        base = r.u32()
        item['navigationExitIds'] = [r.u32() for _ in range(4)]
        if base:
            r.u8()
    if kind == IMAGE:
        r.skip_u32(5)
        r.string()
        item['children'] = children(r)
    elif kind == TEXT:
        if version < 4:
            r.string()
        elif version < 6:
            r.wide()
        if version >= 6:
            r.skip_u32()
        if version > 1:
            item['textId'] = r.u32()
        r.string()
        r.skip_u32((1 if version else 0) + (1 if version > 2 else 0) + (1 if version >= 5 else 0) +
                   (1 if version > 6 else 0))
        item['children'] = children(r)
    elif kind == ANIMATION:
        skin = r.u32()
        if version or skin:
            r.skip_u32(2)
        r.skip_u32(8 + (3 if version >= 2 else 0))
        if version >= 3:
            r.u8()
        item['children'] = children(r)
    elif kind == PATH:
        path_version = r.u32()
        if path_version < 0x2712:
            if path_version < 10000:
                r.take(16 * path_version)
            else:
                r.take(16 * r.u32() + (12 if path_version > 10000 else 0))
        else:
            r.skip_u32()
        r.skip_u32(3 * r.u32())
        item['children'] = children(r)
    elif kind in (GROUP, LIST_BOX_ENTRY):
        item['children'] = children(r)
    elif kind == PROGRESS_BAR:
        item['children'] = children(r)
        r.skip_u32(3 + 12)
    elif kind == ANIMATING_IMAGE:
        item['children'] = children(r)
        for _ in range(r.u32()):
            r.skip_u32()
            r.string()
            r.skip_u32(8)
        for _ in range(r.u32()):
            r.skip_u32()
            r.take(2)
            count = struct.unpack_from('>H', r.data, r.take(2))[0]
            r.skip_u32(count)
    elif kind == NUMERIC:
        item['children'] = children(r)
        r.skip_u32(8 + 2 + 3)
        if version:
            r.console_var()
        if version >= 2:
            r.skip_u32(2)
        if version >= 3:
            r.skip_u32()
    elif kind == BUTTON:
        item['children'] = children(r)
        r.skip_u32(2)
        if version > 1:
            r.commands()
        if version > 2:
            r.skip_u32(2)
    elif kind == CHECK_BOX:
        item['children'] = children(r)
        if version:
            r.console_var()
        if version > 1:
            r.skip_u32()
    elif kind == SLIDER:
        item['children'] = children(r)
        r.skip_u32()
        if version:
            r.skip_u32(3)
        if version > 1:
            r.console_var()
    elif kind == TEXT_BOX:
        item['children'] = children(r)
        r.skip_u32()
        if version:
            r.skip_u32()
        if version > 2:
            r.u8()
        if version > 3:
            r.u8()
        if version > 1:
            r.console_var()
    elif kind in (LIST_BOX, CAROUSEL):
        item['children'] = children(r)
        r.skip_u32(4)
        r.commands()
        template = widget(r)
        if version >= 1:
            for _ in template['children']:
                if version >= 2:
                    r.skip_u32()
                r.console_cmd()
        r.skip_u32(2)
        if version >= 3:
            r.u8()
    elif kind == TEXT_LIST_BOX:
        item['children'] = children(r)
        r.skip_u32(4)
        r.string()
        if version:
            r.skip_u32()
        if version > 1:
            r.commands()
        if version > 2:
            r.console_cmd()
        if version > 3:
            r.skip_u32(2 + 5)
        if version > 4:
            r.skip_u32(2)
        if version > 5:
            r.skip_u32()
    elif kind == STATUS_TEXT:
        r.string()
        r.skip_u32(2)
        r.console_var()
        for _ in range(r.u32()):
            r.skip_u32(2 + (1 if version else 0) + 1 + 4)
        item['children'] = children(r)
    else:
        raise ValueError('unknown menu widget type %#x' % kind)
    return item


def page(r, version):
    item = {}
    root(r, item)
    r.skip_u32(2)   # size
    item['children'] = children(r)
    item['defaultWidgetId'] = r.u32()
    if version:
        r.string()
    if version > 1:
        r.skip_u32()
    if version > 2:
        r.console_cmd()
        r.console_cmd()
    if version > 3:
        r.skip_u32()
    return item


def parse(content):
    """The page a PMIU payload holds, with the byte spans of the page and every widget in it."""
    r = Reader(content)
    item = widget(r)
    if r.offset != len(content):
        raise ValueError('menu page has %d bytes after it' % (len(content) - r.offset))
    return item


def walk(item):
    yield item
    for child in item.get('children', []):
        yield from walk(child)

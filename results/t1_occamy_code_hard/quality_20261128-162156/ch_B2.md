```python
import re


def _parse_int(s: str) -> int:
    """Parse an optionally signed decimal integer string."""
    # Must be digits with optional sign; no leading zeros except for 0 itself?
    # The spec says "optionally signed decimal integer". Let's be strict:
    # optional sign then digits. We'll reject leading zeros for non-zero numbers?
    # Actually, let's just parse it like int() but validate format.
    if not s:
        raise ValueError("bad integer")
    i = 0
    sign = 1
    if s[0] in '+-':
        sign = -1 if s[0] == '-' else 1
        i = 1
    if i >= len(s):
        raise ValueError("bad integer")
    if not s[i:].isdigit():
        raise ValueError("bad integer")
    val = int(s)
    return val


def _encode_int(v: int) -> str:
    return '#' + str(v)


def _encode_bool(v: bool) -> str:
    return '?Y' if v else '?N'


def _unescape_string(s: str) -> str:
    """Unescape a string value (after the -> and after any type prefix handling)."""
    result = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == '\\':
            if i + 1 >= len(s):
                raise ValueError("unknown escape")
            nxt = s[i + 1]
            if nxt == '\\':
                result.append('\\')
                i += 2
            elif nxt == 'n':
                result.append('\n')
                i += 2
            elif nxt == ',':
                # In list items, \, is literal comma. But in strings?
                # The spec says: "In strings and list items, \\ is a literal \ and \n is a newline. In list items \, is a literal ,."
                # So \, only in list items. In strings, \, would be... unknown escape? 
                # Actually the escape handling is described generally. Let me re-read.
                # "After escaping, a string value whose first character is #, ? or @ is written with one extra \ in front"
                # The escapes: \\ and \n are for strings and list items. \, is only for list items.
                # So in a string context, \, is not a valid escape -> unknown escape.
                raise ValueError("unknown escape")
            else:
                raise ValueError("unknown escape")
        else:
            result.append(c)
            i += 1
    return ''.join(result)


def _unescape_list_item(s: str) -> str:
    """Unescape a list item."""
    result = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == '\\':
            if i + 1 >= len(s):
                raise ValueError("unknown escape")
            nxt = s[i + 1]
            if nxt == '\\':
                result.append('\\')
                i += 2
            elif nxt == 'n':
                result.append('\n')
                i += 2
            elif nxt == ',':
                result.append(',')
                i += 2
            else:
                raise ValueError("unknown escape")
        else:
            result.append(c)
            i += 1
    return ''.join(result)


def _needs_extra_backslash(s: str) -> bool:
    """Check if a string value's first character is #, ?, or @."""
    if not s:
        return False
    return s[0] in '#?@'


def _encode_string(v: str) -> str:
    """Encode a string value into its canonical escaped form."""
    # First, escape backslashes and newlines
    escaped = []
    for c in v:
        if c == '\\':
            escaped.append('\\\\')
        elif c == '\n':
            escaped.append('\\n')
        else:
            escaped.append(c)
    s = ''.join(escaped)
    # If first char is #, ?, or @, add one extra \ in front
    if _needs_extra_backslash(s):
        s = '\\' + s
    return s


def _encode_list(v: list) -> str:
    """Encode a list of non-empty strings."""
    items = []
    for item in v:
        # List items never get the extra backslash; just escape \ and \n
        escaped = []
        for c in item:
            if c == '\\':
                escaped.append('\\\\')
            elif c == '\n':
                escaped.append('\\n')
            else:
                escaped.append(c)
        items.append(''.join(escaped))
    return '@' + ','.join(items)


def parse(text: str) -> list[dict]:
    """Parse the record format text into a list of dicts."""
    if text == "":
        return []
    
    records = []
    # Split by %% lines
    lines = text.split('\n')
    current_record = None
    
    for line in lines:
        if line == '%%':
            if current_record is not None:
                records.append(current_record)
                current_record = None
            # If there's a trailing %% with no record after, it just ends.
            # Actually, what about consecutive %%%%? That would create an empty record? 
            # The spec says records separated by %%. An empty text means no records.
            # Let's think: "Records are separated by a line consisting exactly of %%."
            # So %% is a separator. If text is "a -> 1\n%%\nb -> 2", we get two records.
            # If text is "a -> 1\n%%", that's one record followed by a separator with nothing after.
            # I think trailing separator just means end. Let's handle: if current_record is not None, append it.
            continue
        
        if line == '':
            # Blank line? The spec says "puts no blank lines anywhere" for dump.
            # But parse should handle? The spec doesn't mention blank lines in input.
            # Let's be lenient and skip blank lines? Actually, let's not skip - but the format
            # says each other line is one field. A blank line isn't a field. 
            # Hmm, to be safe, I'll skip empty lines since they're not meaningful.
            # Actually wait - what if a field value is empty string? That's represented as "" for str.
            # A blank line in the middle would be ambiguous. Let me just skip empty lines.
            continue
        
        if current_record is None:
            current_record = {}
        
        # Parse field line: key -> value
        idx = line.find(' -> ')
        if idx == -1:
            raise ValueError("field line without ' -> ': " + repr(line))
        key = line[:idx]
        value_str = line[idx + 4:]
        
        # Validate key
        if not re.match(r'^[A-Za-z_]+$', key):
            raise ValueError("invalid key: " + repr(key))
        
        # Parse value
        value = _parse_value(value_str)
        current_record[key] = value
    
    # Don't forget the last record
    if current_record is not None:
        records.append(current_record)
    
    return records


def _parse_value(value_str: str) -> object:
    """Parse an encoded value string into a Python value."""
    if not value_str:
        # Empty string value
        return ''
    
    first = value_str[0]
    
    if first == '#':
        int_part = value_str[1:]
        return _parse_int(int_part)
    elif first == '?':
        word = value_str[1:]
        if word == 'Y':
            return True
        elif word == 'N':
            return False
        else:
            raise ValueError("unknown ? word: " + repr('?' + word))
    elif first == '@':
        rest = value_str[1:]
        if rest == '':
            return []
        # Split by comma, but respect escapes? 
        # In the encoded form, commas inside list items are escaped as \, if they're literal.
        # But wait - the canonical form: list items never get the extra backslash for #?@.
        # However, a list item could START with #, ?, @ and still need escaping if it contains \ or \n.
        # The splitting by comma: we need to split on unescaped commas.
        items = _split_list_items(rest)
        result = []
        for item in items:
            if item == '':
                raise ValueError("list contains empty string")
            # Unescape the item
            unescaped = _unescape_list_item(item)
            result.append(unescaped)
        return result
    else:
        # It's a string. But wait - the string might have been written with an extra backslash
        # if its first char is #, ?, or @. We need to handle that.
        # The parse: a string value is everything after ' -> '. 
        # If the first char is \ and the second is #, ?, or @, that's the "extra backslash" that
        # dump adds. We need to remove it.
        # But also, the string could legitimately start with \# if... no. The spec says the extra
        # backslash is ONLY added by dump for strings starting with #, ?, @. And parse should
        # reverse this.
        # 
        # Actually, let me think carefully. The value_str is the raw encoded text. For a string:
        # - If the original string starts with #, ?, or @, dump writes \ followed by the escaped form.
        # - So when parsing, if value_str starts with \ and the next char is #, ?, or @, we strip that \.
        # - Then we unescape the rest (handling \\ and \n).
        #
        # But what if the original string is literally "\#x"? Then:
        # - The string is "\#x" (backslash, hash, x). First char is \, not #,?,@. So no extra backslash.
        # - dump escapes the backslash: \\#x. So value_str = "\\#x".
        # - parse: first char is \, next is \ (not #,?,@), so we don't strip. We unescape: \\ -> \, then #x. Result "\#x". Correct.
        #
        # What if original string is "#x"? 
        # - dump: first char #, so extra backslash, then escaped form of "#x" which is "#x" (no escapes needed).
        # - value_str = "\#x". parse: first char \, next #, so strip -> "#x". unescape -> "#x". Correct.
        #
        # What if original string is "\\#x" (two chars: backslash, backslash, hash, x = 3 chars)?
        # - Wait, "\\#x" as a Python string is 3 chars: \, \, #, x? No. Let me be careful.
        # - Original string: characters are ['\', '\', '#', 'x']? No. Let me think of it as the string containing backslash-backslash-hash-x.
        # - Actually let's say original = "\\#x" in Python source = 3 chars: \, \, #... no.
        # - "\\#x" in Python = the string with chars: backslash, backslash, hash, x? No! "\\#" is backslash followed by hash = 2 chars.
        # - I'm confusing myself. Let me just say: original string s. dump processes it.
        #
        # The rule: dump first escapes \ -> \\ and \n -> \n. Then if first char of (escaped) string is #,?,@, prepend \.
        # 
        # So for parse, given value_str:
        # 1. If it starts with \ and second char is #, ?, or @, strip the leading \.
        # 2. Unescape the rest (\\ -> \, \n -> \n).
        #
        # This should correctly round-trip.
        
        # Check for the extra backslash
        if len(value_str) >= 2 and value_str[0] == '\\' and value_str[1] in '#?@':
            value_str = value_str[1:]
        
        return _unescape_string(value_str)


def _split_list_items(rest: str) -> list[str]:
    """Split the rest of a list encoding by unescaped commas."""
    items = []
    current = []
    i = 0
    while i < len(rest):
        c = rest[i]
        if c == '\\':
            # Take the next char as literal (it's an escaped char)
            if i + 1 >= len(rest):
                raise ValueError("unknown escape")
            current.append(c)
            current.append(rest[i + 1])
            i += 2
        elif c == ',':
            items.append(''.join(current))
            current = []
            i += 1
        else:
            current.append(c)
            i += 1
    items.append(''.join(current))
    return items


def dump(records: list[dict]) -> str:
    """Dump records into the canonical text format."""
    if not records:
        return ""
    
    parts = []
    for record in records:
        field_lines = []
        for key, value in record.items():
            encoded = _encode_value(value)
            field_lines.append(f"{key} -> {encoded}")
        parts.append('\n'.join(field_lines))
    
    return '%%\n'.join(parts)


def _encode_value(value: object) -> str:
    """Encode a Python value into its canonical form."""
    if isinstance(value, bool):
        # Must check bool before int since bool is subclass of int
        return _encode_bool(value)
    elif isinstance(value, int):
        return _encode_int(value)
    elif isinstance(value, list):
        return _encode_list(value)
    elif isinstance(value, str):
        return _encode_string(value)
    else:
        raise ValueError("unsupported value type: " + type(value).__name__)
```
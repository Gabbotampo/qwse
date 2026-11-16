```python
import re
from typing import Any


def parse(text: str) -> list[dict]:
    """Parse the record format text into a list of dictionaries."""
    if not text:
        return []

    # Split into lines, preserving empty lines if any (though spec says no blank lines)
    lines = text.split('\n')

    # Split records by lines that are exactly "%%"
    record_blocks = []
    current_block: list[str] = []
    for line in lines:
        if line == '%%':
            if current_block or record_blocks:  # Handle consecutive %% or trailing %%
                record_blocks.append(current_block)
                current_block = []
            else:
                # If we have an empty block at the start or end
                pass
        else:
            current_block.append(line)
    if current_block:
        record_blocks.append(current_block)

    # If the text ends with %% and there's nothing after, we might have an extra empty block
    # Let's reconsider: split by %% properly
    # Actually, let's re-split more carefully
    record_blocks = []
    current_block = []
    for line in lines:
        if line == '%%':
            record_blocks.append(current_block)
            current_block = []
        else:
            current_block.append(line)
    record_blocks.append(current_block)

    # Remove trailing empty block if the text ended with %%
    if record_blocks and not record_blocks[-1] and text.endswith('%%'):
        record_blocks.pop()

    # Also handle the case where text is just "%%" -> one empty record? No, "%%" separates records.
    # "%%" alone: lines = ["%%"], so record_blocks = [[], []] after append. We should remove the trailing empty.
    # Let's check: if text == "%%", lines = ["%%"], loop: line="%%" -> record_blocks=[[]], current=[], then append [] -> [[], []].
    # We want one empty record? Actually, "%%" means one separator, so two records (both empty).
    # But if text is empty, we return [].
    # Let's handle: if text == "%%", we should get one record? No, %% separates records. So "a=1%%b=2" -> two records.
    # "%%" -> one separator, so two empty records? Hmm, let's think: "%%" splits into ["", ""]. So two empty records.
    # But the spec says "Records are separated by a line consisting exactly of %%". So %% is a separator, not a terminator.
    # So "%%" means: record1, separator, record2. Both records are empty.
    # But wait, if we have "a=1%%", that's one record followed by a separator, meaning a second empty record?
    # Let's re-read: "Records are separated by a line consisting exactly of %%". So %% is between records.
    # "a=1%%b=2" -> two records. "a=1" -> one record. "%%" -> two empty records? Or one?
    # Actually, if %% is a separator, then "%%" has one separator, so two records. Both empty.
    # Let's just process all blocks and filter out truly empty ones only if needed.
    # Actually, let's keep all blocks. An empty block is a valid record with no fields.

    records = []
    for block in record_blocks:
        record = {}
        for line in block:
            if '=' not in line:
                raise ValueError(f"Field line without '=': {line}")
            key, encoded_value = line.split('=', 1)
            value = _decode_value(encoded_value)
            record[key] = value
        records.append(record)

    return records


def _decode_value(encoded: str) -> Any:
    """Decode an encoded value string into a Python value."""
    if encoded.startswith('#'):
        # Integer: # optionally signed decimal integer
        int_str = encoded[1:]
        if not int_str:
            raise ValueError(f"Bad integer: #{encoded[1:]}")
        try:
            return int(int_str, 10)
        except ValueError:
            raise ValueError(f"Bad integer: #{encoded[1:]}")
    elif encoded.startswith('?'):
        # Boolean
        if encoded == '?true':
            return True
        elif encoded == '?false':
            return False
        else:
            raise ValueError(f"Unknown ? word: {encoded}")
    elif encoded.startswith('@'):
        # List
        rest = encoded[1:]
        if rest == '':
            return []
        items = _decode_list_items(rest)
        return items
    else:
        # String
        return _decode_string(encoded)


def _decode_list_items(rest: str) -> list[str]:
    """Decode list items from the part after @."""
    # Split by ; but respect \;
    items = []
    current = []
    i = 0
    while i < len(rest):
        ch = rest[i]
        if ch == '\\' and i + 1 < len(rest):
            next_ch = rest[i + 1]
            if next_ch == ';':
                current.append(';')
                i += 2
            elif next_ch == '\\':
                current.append('\\')
                i += 2
            elif next_ch == 'n':
                current.append('\n')
                i += 2
            else:
                raise ValueError(f"Unknown escape in list item: \\{next_ch}")
        elif ch == ';':
            items.append(''.join(current))
            current = []
            i += 1
        else:
            current.append(ch)
            i += 1
    items.append(''.join(current))
    return items


def _decode_string(encoded: str) -> str:
    """Decode a string value, handling escapes."""
    result = []
    i = 0
    while i < len(encoded):
        ch = encoded[i]
        if ch == '\\' and i + 1 < len(encoded):
            next_ch = encoded[i + 1]
            if next_ch == '\\':
                result.append('\\')
                i += 2
            elif next_ch == 'n':
                result.append('\n')
                i += 2
            elif next_ch in ('#', '?', '@'):
                # This is the extra \ that was added during dump for strings starting with #, ?, @
                # But wait, in parse, we need to handle this. The spec says:
                # "After escaping, a string value whose first character is #, ? or @ is written with one extra \ in front"
                # So during parse, if we see \# at the start, it's a literal # that was escaped.
                # But actually, the escape processing is: \\ -> \, \n -> newline, \; -> ; (in lists).
                # The extra \ before #, ?, @ is only in the encoded form for strings.
                # So during decode, \# should become #, \? should become ?, \@ should become @.
                result.append(next_ch)
                i += 2
            else:
                raise ValueError(f"Unknown escape: \\{next_ch}")
        else:
            result.append(ch)
            i += 1
    return ''.join(result)


def dump(records: list[dict]) -> str:
    """Dump a list of records into the record format text."""
    if not records:
        return ""

    parts = []
    for record in records:
        field_lines = []
        for key, value in record.items():
            encoded_value = _encode_value(value)
            field_lines.append(f"{key}={encoded_value}")
        parts.append('\n'.join(field_lines))

    return '%%\n'.join(parts)


def _encode_value(value: Any) -> str:
    """Encode a Python value into the encoded value string."""
    if isinstance(value, bool):
        return '?true' if value else '?false'
    elif isinstance(value, int):
        return f"#{value}"
    elif isinstance(value, list):
        return _encode_list(value)
    elif isinstance(value, str):
        return _encode_string(value)
    else:
        raise ValueError(f"Unknown value type: {type(value)}")


def _encode_list(items: list[str]) -> str:
    """Encode a list of strings."""
    if not items:
        return '@'
    encoded_items = [_encode_list_item(item) for item in items]
    return '@' + ';'.join(encoded_items)


def _encode_list_item(item: str) -> str:
    """Encode a single list item, handling escapes."""
    result = []
    for ch in item:
        if ch == '\\':
            result.append('\\\\')
        elif ch == ';':
            result.append('\\;')
        elif ch == '\n':
            result.append('\\n')
        else:
            result.append(ch)
    return ''.join(result)


def _encode_string(s: str) -> str:
    """Encode a string value, handling escapes and the extra \ for #, ?, @ at start."""
    # First, escape the string content
    escaped = []
    for ch in s:
        if ch == '\\':
            escaped.append('\\\\')
        elif ch == '\n':
            escaped.append('\\n')
        else:
            escaped.append(ch)
    escaped_str = ''.join(escaped)

    # Check if the first character of the original string is #, ?, or @
    # If so, we need to add an extra \ in front
    if s and s[0] in ('#', '?', '@'):
        # We need to escape the first character if it's special
        # Actually, the spec says: "a string value whose first character is #, ? or @ is written with one extra \ in front"
        # So if the first char is #, we write \# instead of #.
        # But we also need to handle escaping. Let's think:
        # The string "#x" -> first char is #, so we write \#x.
        # The string "\\#x" -> first char is \, so we write \\#x? No, the first char is \, not #.
        # Wait, the spec says "whose first character is #, ? or @". So we look at the original string's first character.
        # If s[0] is #, ?, or @, we prepend \ to the encoded string.
        # But we need to make sure the \ is not confused with escapes.
        # The canonical form: \# means literal #, \\ means literal \, \n means newline.
        # So if we prepend \, we need to escape it properly.
        # Actually, the simplest way: if s[0] in ('#', '?', '@'), we prepend '\\' to the escaped string.
        # But wait, what if the escaped string starts with something that needs escaping?
        # Let's just prepend \ and then escape the rest normally.
        # Actually, let's re-encode: if s[0] in ('#', '?', '@'), we write \ followed by the escaped first char, then the rest.
        # Hmm, let's think differently. The spec says the extra \ is only before #, ?, @.
        # So for a string "#x", we write \#x. For "\\#x", we write \\#x. For "\n", we write \n.
        # For a string starting with #, we need to ensure the # is escaped as \#.
        # Let's do: if s[0] in ('#', '?', '@'), we prepend \ to the entire escaped string.
        # But we need to make sure that the \ we prepend is not an escape character itself.
        # Actually, the canonical form uses \ as the escape character. So \# is a literal #.
        # So if we prepend \, it becomes part of the escape sequence.
        # Let's just prepend \ and see: for "#x", escaped is "#x", prepend \ -> \#x. Correct.
        # For "\\#x", escaped is "\\#x", prepend \ -> \\#x. Correct.
        # For "\n", escaped is "\n", prepend \ -> \n. Wait, that's ambiguous. \n could be newline or escaped n.
        # Hmm, let's re-read: "In strings and list items, \\ is a literal \ and \n is a newline."
        # So \n is always a newline. If we have \n in the escaped string, it's a newline.
        # If we prepend \, we get \n, which is still a newline. But what if we have a string that starts with n?
        # "n" -> escaped is "n", prepend \ -> \n, which is a newline. But the original string is "n", not newline.
        # So we need to escape the n as well? No, the spec says the extra \ is only before #, ?, @.
        # So for "n", we don't prepend \. For "#n", we prepend \, so we get \#n, which is # followed by n.
        # OK, so the rule is: if the first character of the original string is #, ?, or @, we prepend \ to the escaped string.
        # The escaped string already has \\ for \, \n for newline, etc.
        # So for "#n", escaped is "#n", prepend \ -> \#n. Correct.
        # For "\\n", escaped is "\\n", prepend \ -> \\n. Correct.
        # For "\n", escaped is "\n", but the first char is \, not #, ?, @, so no prepend. \n is newline. Correct.
        # For "#", escaped is "#", prepend \ -> \#. Correct.
        # So the rule is: if s[0] in ('#', '?', '@'), prepend \ to the escaped string.
        if s[0] in ('#', '?', '@'):
            return '\\' + escaped_str
        return escaped_str
```
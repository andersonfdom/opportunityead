"""Decode PHP scalar/array serialization as data; never instantiate objects."""


def unserialize(value):
    if not isinstance(value, str) or not value.startswith(
        ("a:", "s:", "i:", "b:", "d:", "N;")
    ):
        return value
    data = value.encode("utf-8")
    offset = 0

    def until(delimiter):
        nonlocal offset
        end = data.index(delimiter, offset)
        chunk = data[offset:end]
        offset = end + len(delimiter)
        return chunk

    def read(depth=0):
        nonlocal offset
        if depth > 30:
            raise ValueError("Serialization depth exceeded")
        kind = chr(data[offset])
        offset += 2
        if kind == "N":
            return None
        if kind in "ibd":
            raw = until(b";")
            return (
                bool(int(raw))
                if kind == "b"
                else int(raw) if kind == "i" else float(raw)
            )
        if kind == "s":
            length = int(until(b":"))
            if data[offset : offset + 1] != b'"':
                raise ValueError("Invalid string")
            offset += 1
            raw = data[offset : offset + length]
            offset += length
            if data[offset : offset + 2] != b'";':
                raise ValueError("Invalid string length")
            offset += 2
            return raw.decode("utf-8")
        if kind == "a":
            length = int(until(b":"))
            if length > 100000 or data[offset : offset + 1] != b"{":
                raise ValueError("Invalid array")
            offset += 1
            result = {}
            for _ in range(length):
                key = read(depth + 1)
                result[key] = read(depth + 1)
            if data[offset : offset + 1] != b"}":
                raise ValueError("Invalid array ending")
            offset += 1
            return result
        raise ValueError("Objects and references are not accepted")

    result = read()
    if offset != len(data):
        raise ValueError("Trailing serialized content")
    return result

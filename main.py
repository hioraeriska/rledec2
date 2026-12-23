"""Fast run-length decoder.

The input line is split apart twice with bytes.translate: once turning
digits into spaces so split() yields the run letters, once turning
letters into spaces so split() yields the count strings.  For a large
line the counts are resolved through a prebuilt lookup table instead of
int(), which is the expensive step at 100k pairs; small lines skip the
table build.  Decoded runs are accumulated into a bytearray.
"""

import os
from operator import mul

DIGITS_TO_SPACE = bytes.maketrans(b"0123456789", b"          ")
LETTERS_TO_SPACE = bytes.maketrans(
    b"abcdefghijklmnopqrstuvwxyz", b"                          "
)


def decode(data):
    letters = data.translate(DIGITS_TO_SPACE).split()
    raw_counts = data.translate(LETTERS_TO_SPACE).split()
    if len(data) < 30000:
        return b"".join(map(mul, letters, map(int, raw_counts)))
    table = {str(k).encode(): k for k in range(1, 10000)}
    out = bytearray()
    try:
        for letter, count in zip(letters, map(table.__getitem__, raw_counts)):
            out += letter * count
    except KeyError:
        # A count of 10000 or more: fall back to plain int parsing.
        out = bytearray()
        for letter, count in zip(letters, map(int, raw_counts)):
            out += letter * count
    # A bytearray writes as-is; converting to bytes would copy up to 1 MB.
    return out


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "wb") as fh:
        fh.write(decode(data))
        fh.write(b"\n")


if __name__ == "__main__":
    main()

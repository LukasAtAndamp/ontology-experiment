import sqlite3
import struct
import sys
from datetime import date
from pathlib import Path

TABLES = ["peaks", "exped", "members"]
SKIPPED_FIELD_TYPES = "M0G"


def read_dbf(path):
    data = path.read_bytes()
    nrec, hlen, rlen = struct.unpack("<IHH", data[4:12])
    fields, pos = [], 32
    while data[pos] != 0x0D:
        name = data[pos:pos + 11].split(b"\0")[0].decode("ascii")
        ftype = chr(data[pos + 11])
        length, dec = data[pos + 16], data[pos + 17]
        fields.append((name, ftype, length, dec))
        pos += 32
    cols = [f for f in fields if f[1] not in SKIPPED_FIELD_TYPES]
    rows = []
    for i in range(nrec):
        rec = data[hlen + i * rlen: hlen + (i + 1) * rlen]
        if rec[:1] == b"*":
            continue
        off, row = 1, {}
        for name, ftype, length, dec in fields:
            raw = rec[off:off + length]
            off += length
            if ftype in SKIPPED_FIELD_TYPES:
                continue
            row[name] = convert(ftype, raw, dec)
        rows.append(row)
    return cols, rows


def convert(ftype, raw, dec):
    if ftype == "C":
        s = raw.decode("cp1252").strip()
        return s or None
    if ftype in "NF":
        s = raw.decode("ascii").strip()
        if not s or s.startswith("*"):
            return None
        return float(s) if (dec or "." in s) else int(s)
    if ftype == "L":
        c = raw.decode("ascii").upper()
        return 1 if c in "TY" else 0 if c in "FN" else None
    if ftype == "D":
        s = raw.decode("ascii").strip()
        if not s or s == "00000000":
            return None
        try:
            return date(int(s[:4]), int(s[4:6]), int(s[6:8])).isoformat()
        except ValueError:
            return None
    if ftype == "I":
        return struct.unpack("<i", raw)[0]
    if ftype == "B":
        return struct.unpack("<d", raw)[0]
    if ftype == "Y":
        return struct.unpack("<q", raw)[0] / 10000
    if ftype == "T":
        jd, ms = struct.unpack("<ii", raw)
        if jd == 0:
            return None
        return date.fromordinal(jd - 1721425).isoformat()
    return raw.decode("cp1252", "replace").strip() or None


SQLTYPE = {"C": "TEXT", "N": "NUMERIC", "F": "REAL", "L": "INTEGER", "D": "TEXT",
           "I": "INTEGER", "B": "REAL", "Y": "REAL", "T": "TEXT"}


def main(src, out):
    src, out = Path(src), Path(out)
    out.unlink(missing_ok=True)
    con = sqlite3.connect(out)
    for t in TABLES:
        cols, rows = read_dbf(src / f"{t}.DBF")
        ddl = ", ".join(f"{c[0].lower()} {SQLTYPE.get(c[1], 'TEXT')}" for c in cols)
        con.execute(f"CREATE TABLE {t} ({ddl})")
        names = [c[0] for c in cols]
        con.executemany(
            f"INSERT INTO {t} VALUES ({', '.join('?' * len(names))})",
            ([r[n] for n in names] for r in rows),
        )
        print(t, len(rows), "rows,", len(cols), "columns")
    con.commit()


if __name__ == "__main__":
    main(*sys.argv[1:3])

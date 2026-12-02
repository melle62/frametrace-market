"""Check index.json the way the Frametrace window reads it, then download every listed commit
from GitHub and check its id and content hash, as the Market's Install does.

    python tools/check_index.py index.json PATH_TO_A_FRAMETRACE_CLONE
"""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    index, frametrace = Path(argv[0]), Path(argv[1])
    if not (frametrace / "frametrace" / "market.py").is_file():
        print(f"{frametrace} has no frametrace/market.py yet: nothing to check against. Skipped.")
        return 0
    sys.path.insert(0, str(frametrace))
    from frametrace import market  # from the clone given

    data = index.read_bytes()
    raw = json.loads(data)["extensions"]
    items = market.parse_index(data)
    ok = True
    if len(items) != len(raw):
        kept = {i.id for i in items}
        lost = [e.get("id", "?") for e in raw if isinstance(e, dict) and e.get("id") not in kept]
        print(f"Left out by Frametrace (a field missing or malformed): {lost or raw}")
        ok = False
    ids = [i.id for i in items]
    if len(ids) != len(set(ids)):
        print(f"An id is listed twice: {ids}")
        ok = False
    for item in items:
        with tempfile.TemporaryDirectory() as root:
            try:
                m = market.install_listing(item, root=Path(root))
            except Exception as e:  # noqa: BLE001 - report every entry, not just the first
                print(f"FAIL {item.id}: {e}")
                ok = False
                continue
        fields = {"name": m.name, "version": m.version, "games": m.games,
                  "purpose": m.purpose, "access": m.access}  # fmt: skip
        wrong = [k for k, v in fields.items() if getattr(item, k) != v]
        if wrong:
            print(f"FAIL {item.id}: {', '.join(wrong)} differ from its manifest at {item.ref}")
            ok = False
        else:
            print(f"ok   {item.id} {item.version} at {item.ref[:12]}")
    print(f"{len(items)} extension(s) listed." if ok else "The index has problems (above).")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

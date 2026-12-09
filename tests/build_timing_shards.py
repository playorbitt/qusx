"""Split existing audio alignment packs without changing a single timing or text row."""
import argparse
import gzip
import json
from collections import defaultdict
from pathlib import Path

PACKS = ("local_alhadr", "local_para")
ROOT = Path(__file__).resolve().parents[1]
DIR = "timings-v1"


def encode(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(encode(value))


def build(pack, dest):
    source = ROOT / pack / "manifest.json"
    full = json.loads(source.read_bytes())
    index = {key: val for key, val in full.items() if key != "surahs"}
    by_juz = defaultdict(list)
    target = dest / pack / DIR
    all_refs = set()
    surah_paths = []
    for n in full["surahNumbers"]:
        chapter = full["surahs"][str(n)]
        filename = target / f"surah-{n}.json"
        write(filename, chapter)
        surah_paths.append((filename, chapter))
        for row in chapter["ayahs"]:
            assert row["surah"] == n and 1 <= row["juz"] <= 30, row
            key = (row["surah"], row["ayah"])
            assert key not in all_refs, key
            all_refs.add(key)
            by_juz[row["juz"]].append(row)
    index["juzRefs"] = {}
    assert set(by_juz) == {track["juz"] for track in full["tracks"]} == set(range(1, 31))
    for n, rows in sorted(by_juz.items()):
        rows.sort(key=lambda a: (a["surah"], a["ayah"]))
        index["juzRefs"][str(n)] = [[a["surah"], a["ayah"]] for a in rows]
        filename = target / f"juz-{n}.json"
        write(filename, {"ayahs": rows})
        assert json.loads(filename.read_bytes())["ayahs"] == rows
    index_path = target / "index.json"
    write(index_path, index)
    for filename, chapter in surah_paths:
        assert json.loads(filename.read_bytes()) == chapter
    size = lambda filename: len(gzip.compress(filename.read_bytes(), mtime=0))
    old = size(source)
    first = size(index_path) + size(target / "surah-1.json")
    juz1 = size(index_path) + size(target / "juz-1.json")
    assert first < old / 5 and juz1 < old / 5
    print(f"{pack}: {len(all_refs)} exact rows; gzip {old:,} bytes full vs "
          f"{first:,} first surah / {juz1:,} Juz 1, including index")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    for pack in PACKS:
        build(pack, args.output)

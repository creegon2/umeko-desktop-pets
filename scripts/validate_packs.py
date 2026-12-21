"""Validate final ZIPs with Umeko Desktop's actual pack reader and importer."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile
import zipfile

from voice_files import relative_name, voice_names

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
ROOT = Path(__file__).resolve().parents[1]

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--desktop-source", type=Path, required=True)
    parser.add_argument('--pet-id', action='append', help='Only validate these pet IDs')
    args = parser.parse_args()
    import sys
    sys.path.insert(0, str(args.desktop_source.resolve()))
    import app.pet_packs as host
    STATES, import_pack, read_pack = host.STATES, host.import_pack, host.read_pack
    from PySide6.QtCore import QCoreApplication
    from PySide6.QtGui import QImageReader
    app = QCoreApplication([])
    catalog = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
    assert catalog.get("format") == "umeko-desktop-pets-catalog"
    assert catalog.get("version") in (1, 2)
    category_ids = {item["id"] for item in catalog.get("categories", [])}
    collection_ids = {item["id"] for item in catalog.get("collections", [])}
    for entry in catalog.get("pets", []):
        if category_ids:
            assert entry["category"] in category_ids, (entry["id"], entry["category"])
        if collection_ids and entry.get("collection"):
            assert entry["collection"] in collection_ids, (entry["id"], entry["collection"])
        assert entry.get("skinFormat") in (None, "v1", "v2"), (entry["id"], entry.get("skinFormat"))
        preview_path = ROOT / entry["preview"]
        assert preview_path.is_file(), f"Missing preview: {preview_path}"
    sums = (ROOT / "dist/SHA256SUMS").read_text(encoding="utf-8").splitlines()
    report = []
    with tempfile.TemporaryDirectory(prefix="umeko-pet-packs-") as temporary:
        destination = Path(temporary) / "imported"
        for entry in catalog["pets"]:
            if args.pet_id and entry['id'] not in args.pet_id:
                continue
            archive = ROOT / entry["download"]
            assert hashlib.sha256(archive.read_bytes()).hexdigest() == entry["sha256"]
            assert archive.stat().st_size == entry["bytes"]
            assert f"{entry['sha256']}  {entry['download'].removeprefix('dist/')}" in sums
            voice = []
            with zipfile.ZipFile(archive) as source:
                assert len(source.namelist()) == len(set(source.namelist())) <= 256
                size = sum(info.file_size for info in source.infolist())
                assert size <= 128 * 1024**2
                print(f"ZIP: {len(source.infolist())} entries, {size} bytes uncompressed")
                expected = json.loads(source.read('pet.json'))
                is_live = expected.get('version') == 2 and isinstance(expected.get('live'), dict)
                assert entry.get("skinFormat", "v2" if is_live else "v1") == ("v2" if is_live else "v1")
                if is_live:
                    live_names = {expected['live'][k] for k in ('rig', 'atlas', 'hit', 'faces') if expected['live'].get(k)}
                    assert set(source.namelist()) <= {'pet.json', 'LICENSE.txt', *live_names}
                    assert {'pet.json', *live_names} <= set(source.namelist())
                else:
                    names = set(expected['states'].values())
                    if expected.get('rareIdle'):
                        names.add(expected['rareIdle']['image'])
                    for name in names:
                        relative_name(name, {".gif", ".webp", ".png"})
                    if 'voice' in expected:
                        voice = voice_names(expected['voice'], lambda name: json.loads(source.read(name)))
                    assert set(source.namelist()) == {'pet.json', 'LICENSE.txt', *names, *voice}
            if voice:
                import inspect
                import app.pet_voice as pv
                if not pv.decoder_available():
                    raise RuntimeError("Native Ogg/Opus decoder unavailable")
                print("decoder_available() = True")
                progress = []
                if 'progress' in inspect.signature(import_pack).parameters:
                    pack = import_pack(archive, destination, progress=lambda stage, pct: progress.append(stage))
                else:
                    pack = import_pack(archive, destination)
                count = sum(name.lower().endswith('.ogg') for name in voice)
                if count:
                    if progress:
                        assert any(f'({count} / {count})' in stage for stage in progress), progress[-1:]
                    print(f"PASS Opus decode: {count}/{count}")
                with zipfile.ZipFile(archive) as source:
                    for name in voice:
                        assert (destination / pack['id'] / name).read_bytes() == source.read(name), name
                print(f"PASS imported voice files: {len(voice)}")
            else:
                pack = import_pack(archive, destination)
            assert pack["id"] == entry["id"]
            if is_live:
                checked = read_pack(destination / pack["id"], check=True)
                assert checked.get('persona') == expected.get('persona')
                assert len(checked.get('persona', '')) <= 1000
                assert checked.get('liveInfo', {}).get('layers', 0) >= 4
                report.append({"id": pack["id"], "status": "imported", "live": checked["liveInfo"]})
                print("PASS actual Umeko Live2D import:", pack["name"], pack["id"], f"({checked['liveInfo']['layers']} layers)")
                continue
            assert set(pack["states"]) == set(expected["states"])
            assert 'idle' in pack['states'] and set(pack['states']) <= set(STATES)
            checked = read_pack(destination / pack["id"])
            assert checked.get('persona') == expected.get('persona')
            assert len(checked.get('persona', '')) <= 1000
            total_frames = 0
            states = {}
            animations = dict(checked['states'])
            if checked.get('rareIdle'):
                animations['idle-rare'] = checked['rareIdle']['image']
            for state, filename in animations.items():
                reader = QImageReader(str(destination / pack["id"] / filename))
                assert reader.imageCount() >= 2 and reader.loopCount() == -1
                total_frames += reader.imageCount()
                duration = 0
                frame_hashes = set()
                for _ in range(reader.imageCount()):
                    frame = reader.read()
                    assert not frame.isNull() and frame.hasAlphaChannel()
                    corners = [(0, 0)]
                    if entry.get('legacyCategory', entry['category']) == 'characters':
                        corners += [(frame.width()-1, 0), (0, frame.height()-1), (frame.width()-1, frame.height()-1)]
                    for x, y in corners:
                        assert frame.pixelColor(x, y).alpha() <= 2, (entry['id'], filename, x, y)
                    frame_hashes.add(hashlib.sha256(bytes(frame.constBits())).digest())
                    duration += reader.nextImageDelay()
                assert len(frame_hashes) > 1, f'No actual frame changes: {filename}'
                declared = expected.get('images', {}).get(filename, {})
                if 'durationMs' in declared:
                    assert duration == declared['durationMs'], (filename, duration)
                if 'frames' in declared:
                    assert reader.imageCount() == declared['frames']
                with zipfile.ZipFile(archive) as source:
                    assert (destination / pack['id'] / filename).read_bytes() == source.read(filename)
                states[state] = {**checked["images"][filename], "durationMs": duration}
                del reader
            report.append({"id": pack["id"], "status": "imported", "states": states})
            print(f"PASS {len(states)} animations, {total_frames} frames, loop=-1, corner alpha <= 2")
            print("PASS actual Umeko import:", pack["name"], pack["id"])
    assert report, 'No matching packages were validated'
    output = ROOT / "build/validation.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

"""Package delivered Umeko animations and generate the catalog and previews."""
from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
CATEGORIES = [{"id": "animals", "name": "动物"}, {"id": "characters", "name": "人物"}]


def write_json(path: Path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def build_pack(manifest_path: Path):
    folder = manifest_path.parent
    relative_folder = folder.relative_to(ROOT / "pets")
    category = relative_folder.parts[0]
    pet = json.loads(manifest_path.read_text(encoding="utf-8"))
    is_live = pet.get("version") == 2 and isinstance(pet.get("live"), dict)

    files = {"pet.json": manifest_path.read_bytes(), "LICENSE.txt": (folder / "LICENSE.txt").read_bytes()}
    if is_live:
        for key in ("rig", "atlas", "hit", "faces"):
            rel = pet["live"].get(key)
            if not rel:
                continue
            path = folder / rel
            if rel in files or path.is_symlink() or not path.resolve().is_relative_to(folder.resolve()):
                raise ValueError(f"Expected a local live2d data file: {path}")
            files[rel] = path.read_bytes()
    else:
        names = set(pet["states"].values())
        if pet.get("rareIdle"):
            names.add(pet["rareIdle"]["image"])
        for name in names:
            path = folder / name
            if name in files or path.is_symlink() or path.resolve().parent != folder.resolve():
                raise ValueError(f"Expected a local flat animation file: {path}")
            files[name] = path.read_bytes()

    # Animal download and preview filenames use their folder slugs.
    slug = folder.name if category == "animals" else pet["id"]
    output = ROOT / "dist" / relative_folder.parent / f"umeko-pet-{slug}-{pet['packVersion']}.zip"
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w") as archive:
        for name, data in sorted(files.items()):
            entry = zipfile.ZipInfo(name, (2026, 11, 15, 0, 0, 0))
            entry.create_system = 3
            entry.compress_type = zipfile.ZIP_DEFLATED
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, data, compresslevel=9)

    preview = ROOT / "preview" / (Path(folder.name) if category == "animals" else relative_folder).with_suffix(".png")
    preview.parent.mkdir(parents=True, exist_ok=True)
    if is_live:
        if not preview.is_file():
            raise FileNotFoundError(f"Missing rendered Live2D preview image: {preview}")
        animation_rel = preview.relative_to(ROOT).as_posix()
    else:
        animation = folder / pet["states"]["idle"]
        with Image.open(animation) as image:
            image.convert("RGBA").save(preview)
        animation_rel = animation.relative_to(ROOT).as_posix()

    record = {"id": pet["id"], "name": pet["name"], "englishName": pet["englishName"], "category": category}
    if "collection" in pet:
        record["collection"] = pet["collection"]
    if is_live:
        record["format"] = "live2d"
    record.update({
        "version": pet["packVersion"], "description": pet["description"],
        "manifest": manifest_path.relative_to(ROOT).as_posix(),
        "preview": preview.relative_to(ROOT).as_posix(),
        "animation": animation_rel,
        "download": output.relative_to(ROOT).as_posix(),
        "bytes": output.stat().st_size,
        "sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
    })
    print(f"BUILT {record['download']} ({record['bytes']:,} bytes)")
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--characters-only", action="store_true", help="Keep existing animal exports unchanged")
    args = parser.parse_args()
    if args.characters_only:
        previous = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
        entries = [entry for entry in previous["pets"] if entry["category"] != "characters"]
    else:
        entries = [build_pack(path) for path in sorted((ROOT / "pets/animals").glob("**/pet.json"))]
    entries.extend(build_pack(path) for path in sorted((ROOT / "pets/characters").glob("**/pet.json")))
    write_json(ROOT / "catalog.json", {
        "format": "umeko-desktop-pets-catalog", "version": 1, "categories": CATEGORIES, "pets": entries,
    })
    (ROOT / "dist/SHA256SUMS").write_text("".join(
        f"{entry['sha256']}  {entry['download'].removeprefix('dist/')}\n" for entry in entries),
        encoding="utf-8", newline="\n",
    )


if __name__ == "__main__":
    main()

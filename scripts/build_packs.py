"""Package delivered Umeko desktop companions & main characters and generate catalog.json v2."""
from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from pathlib import Path

from PIL import Image

from voice_files import relative_name, voice_names

ROOT = Path(__file__).resolve().parents[1]

REPOSITORY_META = {
    "id": "official",
    "name": "Umeko 官方皮肤仓库",
    "englishName": "Umeko Official Skin Repository",
    "description": "Umeko Desktop 官方统一皮肤仓库，同时托管桌面伴侣（v1 帧动画 / v2 Live2D）与主角色形象包。",
}

CATEGORIES = [
    {"id": "memes", "name": "网络热梗", "englishName": "Memes"},
    {"id": "anime", "name": "动漫角色", "englishName": "Anime"},
    {"id": "animals", "name": "萌宠动物", "englishName": "Animals"},
    {"id": "original", "name": "原创形象", "englishName": "Original"},
]

COLLECTIONS = [
    {"id": "internet-memes", "category": "memes", "name": "抽象热梗", "englishName": "Internet Memes"},
    {"id": "yuexin-meow", "category": "memes", "name": "月薪喵", "englishName": "Yuexin Meow"},
    {"id": "bang-dream", "category": "anime", "name": "BanG Dream!", "englishName": "BanG Dream!"},
    {"id": "hyouka", "category": "anime", "name": "冰菓", "englishName": "Hyouka"},
    {"id": "onimai", "category": "anime", "name": "别当欧尼酱了！", "englishName": "ONIMAI"},
    {"id": "piapro", "category": "anime", "name": "初音未来", "englishName": "Piapro"},
    {"id": "cats", "category": "animals", "name": "猫猫", "englishName": "Cats"},
    {"id": "dogs", "category": "animals", "name": "狗狗", "englishName": "Dogs"},
]

COLLECTION_CATEGORY = {item["id"]: item["category"] for item in COLLECTIONS}


def write_json(path: Path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def infer_collection(legacy_category: str, pet: dict, folder: Path) -> str:
    if isinstance(pet.get("collection"), str) and pet["collection"]:
        return pet["collection"]
    if legacy_category == "animals":
        return "cats" if "cat" in pet["id"] or "ragdoll" in folder.name else "dogs"
    return "original"


def infer_category(legacy_category: str, collection: str, pet: dict) -> str:
    if isinstance(pet.get("catalogCategory"), str) and pet["catalogCategory"]:
        return pet["catalogCategory"]
    if collection in COLLECTION_CATEGORY:
        return COLLECTION_CATEGORY[collection]
    return "animals" if legacy_category == "animals" else "original"


def build_pack(manifest_path: Path, previous_by_id: dict[str, dict]):
    folder = manifest_path.parent
    relative_folder = folder.relative_to(ROOT / "pets")
    if folder.resolve() != folder or manifest_path.is_symlink():
        raise ValueError(f"Linked pack directory or manifest: {manifest_path}")
    legacy_category = relative_folder.parts[0]
    pet = json.loads(manifest_path.read_text(encoding="utf-8"))
    is_live = pet.get("version") == 2 and isinstance(pet.get("live"), dict)

    files = {}
    seen = set()
    total = 0

    def add(name):
        nonlocal total
        path = folder
        for part in name.split("/"):
            path = path / part
            if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
                raise ValueError(f"Linked pack path: {name}")
        if (not path.is_file() or not path.resolve().is_relative_to(folder.resolve())
                or name.casefold() in seen):
            raise ValueError(f"Invalid or duplicate pack file: {name}")
        total += path.stat().st_size
        if len(files) >= 256 or total > 128 * 1024**2:
            raise ValueError("Pack exceeds 256 files or 128 MiB")
        seen.add(name.casefold())
        files[name] = path.read_bytes()
        return files[name]

    add("pet.json")
    add("LICENSE.txt")
    if is_live:
        if "voice" in pet:
            raise ValueError("Voice packaging requires a v1 frame pack")
        for key in ("rig", "atlas", "hit", "faces"):
            rel = pet["live"].get(key)
            if rel:
                add(relative_name(rel, {".json", ".png", ".webp"}))
    else:
        names = set(pet["states"].values())
        if pet.get("rareIdle"):
            names.add(pet["rareIdle"]["image"])
        for name in names:
            if "/" in name:
                raise ValueError(f"Expected a flat animation file: {name}")
            add(relative_name(name, {".gif", ".webp", ".png"}))
        if "voice" in pet:
            declared = voice_names(pet["voice"], lambda name: json.loads(add(name)))
            for name in declared[1:]:
                add(name)

    # Animal download and preview filenames use their folder slugs.
    slug = folder.name if legacy_category == "animals" else pet["id"]
    output = ROOT / "dist" / relative_folder.parent / f"umeko-pet-{slug}-{pet['packVersion']}.zip"
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w") as archive:
        for name, data in sorted(files.items()):
            entry = zipfile.ZipInfo(name, (2026, 11, 15, 0, 0, 0))
            entry.create_system = 3
            entry.compress_type = zipfile.ZIP_DEFLATED
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, data, compresslevel=9)

    preview = ROOT / "preview" / (Path(folder.name) if legacy_category == "animals" else relative_folder).with_suffix(".png")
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

    prev = previous_by_id.get(pet["id"], {})
    collection = infer_collection(legacy_category, pet, folder)
    category = infer_category(legacy_category, collection, pet)
    tags = pet.get("tags") or prev.get("tags") or [pet["name"], pet["englishName"], collection]

    record = {
        "id": pet["id"],
        "kind": "pet",
        "name": prev.get("name") if is_live and prev.get("name") else pet["name"],
        "englishName": prev.get("englishName") if is_live and prev.get("englishName") else pet["englishName"],
        "category": category,
        "legacyCategory": legacy_category,
        "collection": collection,
        "skinFormat": "v2" if is_live else "v1",
        "format": "live2d" if is_live else "frames",
        "tags": list(tags),
        "version": pet["packVersion"],
        "description": pet["description"],
        "manifest": manifest_path.relative_to(ROOT).as_posix(),
        "preview": preview.relative_to(ROOT).as_posix(),
        "animation": animation_rel,
        "download": output.relative_to(ROOT).as_posix(),
        "bytes": output.stat().st_size,
        "sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
    }
    print(f"BUILT {record['download']} ({record['bytes']:,} bytes)")
    return record


def build_character_pack(manifest_path: Path):
    folder = manifest_path.parent
    relative_folder = folder.relative_to(ROOT / "main-characters")
    collection = relative_folder.parts[0] if len(relative_folder.parts) > 1 else "original"
    character = json.loads(manifest_path.read_text(encoding="utf-8"))
    char_id = character["id"]
    version = str(character.get("version") or "1.0.0")

    files: dict[str, bytes] = {}
    for file_path in sorted(folder.rglob("*")):
        if not file_path.is_file() or file_path.is_symlink():
            continue
        rel = file_path.relative_to(folder).as_posix()
        files[rel] = file_path.read_bytes()

    output = ROOT / "dist/main-characters" / collection / f"umeko-character-{char_id}-{version}.zip"
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w") as archive:
        for name, data in sorted(files.items()):
            entry = zipfile.ZipInfo(name, (2026, 11, 15, 0, 0, 0))
            entry.create_system = 3
            entry.compress_type = zipfile.ZIP_DEFLATED
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, data, compresslevel=9)

    preview = ROOT / "preview/main-characters" / collection / f"{char_id}.png"
    preview.parent.mkdir(parents=True, exist_ok=True)
    if not preview.is_file():
        source_img = folder / (character.get("avatar") or character.get("image") or "avatar.png")
        with Image.open(source_img) as image:
            image.convert("RGBA").save(preview)

    category = character.get("catalogCategory") or COLLECTION_CATEGORY.get(collection, "original")
    record = {
        "id": char_id,
        "kind": "character",
        "name": character["name"],
        "englishName": character.get("englishName") or character["name"],
        "category": category,
        "collection": collection,
        "tags": list(character.get("tags") or [character["name"], collection]),
        "version": version,
        "description": character.get("description") or character.get("tagline") or "",
        "manifest": manifest_path.relative_to(ROOT).as_posix(),
        "preview": preview.relative_to(ROOT).as_posix(),
        "download": output.relative_to(ROOT).as_posix(),
        "bytes": output.stat().st_size,
        "sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
    }
    print(f"BUILT {record['download']} ({record['bytes']:,} bytes)")
    return record


def update_selected(catalog, previous_by_id, selected):
    paths = {}
    for path in sorted((ROOT / "pets").rglob("pet.json")):
        pet_id = json.loads(path.read_bytes())["id"]
        if pet_id in selected:
            if pet_id in paths:
                raise ValueError(f"Duplicate pet ID: {pet_id}")
            paths[pet_id] = path
    if selected - paths.keys():
        raise ValueError(f"Unknown pets: {sorted(selected - paths.keys())}")

    sums = ROOT / "dist/SHA256SUMS"
    lines = sums.read_text(encoding="utf-8").splitlines(keepends=True)
    for pet_id, path in paths.items():
        entry = build_pack(path, previous_by_id)
        old = previous_by_id.get(pet_id)
        if old:
            old_name = old["download"].removeprefix("dist/")
            lines = [line for line in lines if line[66:].rstrip() != old_name]
        previous_by_id[pet_id] = entry
        lines.append(f"{entry['sha256']}  {entry['download'].removeprefix('dist/')}\n")
    catalog["pets"] = list(previous_by_id.values())
    write_json(ROOT / "catalog.json", catalog)
    sums.write_text("".join(lines), encoding="utf-8", newline="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--pet-id", action="append", help="Build only this pet (repeatable)")
    selection.add_argument("--characters-only", action="store_true", help="Keep existing animal exports unchanged")
    args = parser.parse_args()
    previous = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
    previous_by_id = {entry["id"]: entry for entry in previous.get("pets", [])}
    if args.pet_id:
        update_selected(previous, previous_by_id, set(args.pet_id))
        return
    if args.characters_only:
        entries = [entry for entry in previous.get("pets", []) if entry.get("legacyCategory", entry["category"]) != "characters"]
    else:
        entries = [build_pack(path, previous_by_id) for path in sorted((ROOT / "pets/animals").glob("**/pet.json"))]
    entries.extend(build_pack(path, previous_by_id) for path in sorted((ROOT / "pets/characters").glob("**/pet.json")))

    main_char_root = ROOT / "main-characters"
    main_characters = (
        [build_character_pack(path) for path in sorted(main_char_root.glob("**/manifest.json"))]
        if main_char_root.is_dir()
        else list(previous.get("mainCharacters", []))
    )

    write_json(ROOT / "catalog.json", {
        "format": "umeko-desktop-pets-catalog",
        "version": 2,
        "repository": REPOSITORY_META,
        "categories": CATEGORIES,
        "collections": COLLECTIONS,
        "pets": entries,
        "mainCharacters": main_characters,
    })
    checksum_entries = [*entries, *main_characters]
    (ROOT / "dist/SHA256SUMS").write_text(
        "".join(f"{entry['sha256']}  {entry['download'].removeprefix('dist/')}\n" for entry in checksum_entries),
        encoding="utf-8",
        newline="\n",
    )


if __name__ == "__main__":
    main()

"""Resolve data-only voice declarations in a source directory or ZIP."""
from pathlib import PurePosixPath, PureWindowsPath


def relative_name(name, extensions):
    if (not isinstance(name, str) or "\\" in name or ":" in name or "\x00" in name
            or PureWindowsPath(name).drive
            or any(not part or part.endswith((" ", ".")) for part in name.split("/"))
            or PurePosixPath(name).suffix.lower() not in extensions):
        raise ValueError(f"Invalid pack path: {name!r}")
    return name


def voice_names(spec, read_manifest):
    if (not isinstance(spec, dict) or spec.get("format") != "umeko-pet-voice"
            or type(spec.get("version")) is not int or spec["version"] != 1
            or spec.get("fallback", "default") != "default"):
        raise ValueError("Invalid voice declaration")
    manifest = relative_name(spec.get("manifest"), {".json"})
    items = read_manifest(manifest).get("items")
    if not isinstance(items, list) or not 1 <= len(items) <= 254:
        raise ValueError("Invalid voice items")
    names = [manifest]
    ids = set()
    for item in items:
        clip = relative_name(item.get("file"), {".ogg", ".wav"})
        if not item.get("id") or item["id"] in ids:
            raise ValueError("Missing or duplicate voice ID")
        ids.add(item["id"])
        names.append(str(PurePosixPath(manifest).parent / clip))
    if len(set(map(str.casefold, names))) != len(names):
        raise ValueError("Duplicate voice file")
    return names

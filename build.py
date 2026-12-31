"""Validate the installable layout and produce a deterministic, runtime-only ZIP."""
import hashlib
import json
from pathlib import Path
import re
from runpy import run_path
import struct
import zipfile

import yaml


ROOT = Path(__file__).resolve().parent
PKG = ROOT / "custom_components" / "nanning_gas"
FILES = {
    "__init__.py", "alerts.py", "api.py", "button.py", "config_flow.py",
    "const.py", "coordinator.py", "language.py", "metrics.py", "sensor.py",
    "strings.json", "manifest.json", "translations/en.json",
    "translations/zh-Hans.json", "brand/icon.png", "brand/icon@2x.png",
}


def load(path):
    return json.loads(path.read_text("utf-8"))


def leaves(obj, prefix=""):
    for key, val in obj.items():
        name = f"{prefix}.{key}"
        if isinstance(val, dict):
            yield from leaves(val, name)
        else:
            assert isinstance(val, str) and val.strip(), name
            yield name


def verify():
    assert [d for d in PKG.parent.iterdir() if d.is_dir() and not d.name.startswith(".")] == [PKG]
    manifest = load(PKG / "manifest.json")
    assert manifest["domain"] == PKG.name and manifest["config_flow"]
    assert all(manifest[k] for k in ("documentation", "issue_tracker", "name", "codeowners"))
    assert list(manifest) == ["domain", "name", *sorted(manifest.keys() - {"domain", "name"})]
    assert manifest["categories"] == ["energy.meters_monitoring"]
    hacs = load(ROOT / "hacs.json")
    assert hacs["homeassistant"] == "2026.2.3" and hacs["country"] == "CN"
    version = manifest["version"]
    assert re.fullmatch(r"\d+\.\d+\.\d+", version)
    for name in FILES:
        f = PKG / name
        assert f.is_file() and not f.is_symlink() and f.resolve().is_relative_to(PKG)
        if name.endswith(".py"):
            compile(f.read_bytes(), name, "exec")
        if name.endswith(".png"):
            data = f.read_bytes()
            assert data[:8] == b"\x89PNG\r\n\x1a\n"
            assert struct.unpack(">II", data[16:24]) == ((512, 512) if "@2x" in name else (256, 256))
    assert run_path(str(PKG / "const.py"))["VERSION"] == version
    en = load(PKG / "translations/en.json")
    zh = load(PKG / "translations/zh-Hans.json")
    assert en == load(PKG / "strings.json") and en != zh
    assert set(leaves(en)) == set(leaves(zh))
    for lang in ("en", "zh-Hans"):
        example = (ROOT / "examples" / f"dashboard.{lang}.yaml").read_text("utf-8")
        assert yaml.safe_load(example)["views"] and "nanning_gas_example_" in example
    for doc in [*ROOT.glob("*.md"), *ROOT.glob("docs/*.md")]:
        for path in re.findall(r'\]\(([^)]+)\)|src="([^"]+)"', doc.read_text("utf-8")):
            link = (path[0] or path[1]).split("#")[0]
            if link and not link.startswith("https://"):
                assert (doc.parent / link).is_file(), (doc.name, link)
    return version


def main():
    version = verify()
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    target = dist / f"nanning_gas-{version}.zip"
    with zipfile.ZipFile(target, "w") as archive:
        for name in sorted(FILES):
            item = zipfile.ZipInfo("custom_components/nanning_gas/" + name)
            item.create_system = 3
            item.external_attr = 0o100644 << 16
            item.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(item, (PKG / name).read_bytes())
    with zipfile.ZipFile(target) as archive:
        assert archive.testzip() is None and len(archive.infolist()) == len(FILES)
        for item in archive.namelist():
            assert archive.read(item) == (ROOT / item).read_bytes()
    line = f"{hashlib.sha256(target.read_bytes()).hexdigest()}  {target.name}"
    (dist / "SHA256SUMS.txt").write_text(line + "\n", encoding="ascii", newline="\n")
    print(line)


if __name__ == "__main__":
    main()

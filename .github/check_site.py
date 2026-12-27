"""Checks the built documentation: required content, order of the chapters, images and internal links.

Usage: python3 .github/check_site.py out
"""
import re
import sys
from html import unescape
from pathlib import Path
from urllib.parse import unquote

MIN_IMAGES = 40


def read_declared_version() -> str:
    readme = (Path(__file__).resolve().parent.parent / "README.adoc").read_text(encoding="utf-8")
    match = re.search(r"^:mylibrelab-version:\s*(\S+)", readme, re.MULTILINE)
    if not match:
        raise RuntimeError("Missing :mylibrelab-version: attribute in README.adoc")
    return match.group(1)


VERSION = read_declared_version()

REQUIRED = [
    "MyLibreLab User Documentation and Tutorials",
    f"MyLibreLab-{VERSION}-windows-x64.exe",
    f"MyLibreLab-{VERSION}-linux-x86_64",
    f"MyLibreLab-{VERSION}-macos-arm64",
    "alternative to LabVIEW",
    "not affiliated",
    "CHC-102WR",
    "CHA-102WR",
    "PyVSM",
]

# The general chapters and tutorials have to come before the ones about hardware and HMI.
ORDER = ["Download", "ComingFromLabVIEW", "UserGuide", "ElementLibrary", "GeneralTutorials",
         "HardwareTutorials", "HMITutorials", "FAQ"]


def main(out: Path) -> int:
    html = (out / "index.html").read_text(encoding="utf-8")
    errors = [f"missing text: {text}" for text in REQUIRED if text not in html]

    ids = re.findall(r'\sid="([^"]+)"', html)
    errors += [f"duplicate id: {i}" for i in sorted({i for i in ids if ids.count(i) > 1})]
    links = {unquote(unescape(href)) for href in re.findall(r'href="#([^"]+)"', html)}
    errors += [f"broken internal link: #{link}" for link in sorted(links - set(ids))]

    missing = [i for i in ORDER if i not in ids]
    errors += [f"missing chapter: {i}" for i in missing]
    if not missing:
        positions = [ids.index(i) for i in ORDER]
        if positions != sorted(positions):
            errors.append(f"wrong order of the chapters, expected {ORDER}")

    images = [unquote(unescape(src)) for src in re.findall(r'<img[^>]+src="([^"]+)"', html)]
    if len(images) < MIN_IMAGES:
        errors.append(f"expected at least {MIN_IMAGES} images, found {len(images)}")
    local = [src for src in images if not src.startswith(("http://", "https://", "data:"))]
    errors += [f"missing image: {src}" for src in local if not (out / src).is_file()]

    for error in errors:
        print(f"ERROR: {error}")
    if not errors:
        print(f"VERIFIED {out / 'index.html'} ({len(html)} characters, {len(images)} images, {len(links)} internal links)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))

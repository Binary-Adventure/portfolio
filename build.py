"""Build the bilingual portfolio site from templates and data/profiles.json.

Usage: python build.py [--check]
  --check  validate data, rebuild, and verify local links, anchors and assets on both pages.
"""

from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "profiles.json"
BASE_URL = "https://binary-adventure.github.io/portfolio/"
PLACEHOLDER = "<!-- PROFILES -->"
ASSET_MARK = "{{ASSETS}}"
PAGES = {
    "en": {"template": ROOT / "src" / "index.en.html", "out": ROOT / "index.html", "assets": ""},
    "ru": {"template": ROOT / "src" / "index.ru.html", "out": ROOT / "ru" / "index.html", "assets": "../"},
}
LOCALES = tuple(PAGES)


def _nonempty_str(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def localized(value: object, field: str, index: int) -> dict[str, str]:
    if isinstance(value, str) and value.strip():
        return {lang: value for lang in LOCALES}
    if isinstance(value, dict):
        out = {}
        for lang in LOCALES:
            if not _nonempty_str(value.get(lang)):
                raise ValueError(f"profile #{index}: '{field}.{lang}' must be a non-empty string")
            out[lang] = value[lang]
        return out
    raise ValueError(f"profile #{index}: '{field}' must be a string or an object with en/ru")


def load_profiles(path: Path = DATA) -> list[dict[str, object]]:
    profiles = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(profiles, list) or not profiles:
        raise ValueError("profiles.json must be a non-empty list")
    seen_urls: set[str] = set()
    for i, item in enumerate(profiles):
        if not isinstance(item, dict):
            raise ValueError(f"profile #{i} must be an object")
        if not _nonempty_str(item.get("platform")):
            raise ValueError(f"profile #{i}: 'platform' must be a non-empty string")
        parsed = urlparse(item.get("url", ""))
        if parsed.scheme != "https" or not parsed.netloc:
            raise ValueError(f"profile #{i}: url must be an https:// link")
        if item["url"] in seen_urls:
            raise ValueError(f"duplicate profile url: {item['url']}")
        seen_urls.add(item["url"])
        for field in ("handle", "description", "cta"):
            if field not in item:
                raise ValueError(f"profile #{i}: missing '{field}'")
            localized(item[field], field, i)
    return profiles


def render_profiles(profiles: list[dict[str, object]], lang: str) -> str:
    cards = []
    for p in profiles:
        handle = localized(p["handle"], "handle", 0)[lang]
        description = localized(p["description"], "description", 0)[lang]
        cta = localized(p["cta"], "cta", 0)[lang]
        cards.append(
            '          <a class="profile-card" href="{url}" target="_blank" rel="noopener noreferrer">\n'
            '            <span class="profile-platform">{platform}</span>\n'
            '            <span class="profile-handle">{handle}</span>\n'
            '            <p>{description}</p>\n'
            '            <span class="profile-cta">{cta} <span class="arrow" aria-hidden="true">↗</span></span>\n'
            '          </a>'.format(
                url=html.escape(p["url"], quote=True),
                platform=html.escape(p["platform"]),
                handle=html.escape(handle),
                description=html.escape(description),
                cta=html.escape(cta),
            )
        )
    return "\n".join(cards)


def build() -> None:
    profiles = load_profiles()
    for lang, page in PAGES.items():
        template = page["template"].read_text(encoding="utf-8")
        if template.count(PLACEHOLDER) != 1:
            raise ValueError(f"{page['template'].name}: needs {PLACEHOLDER} exactly once")
        if ASSET_MARK not in template:
            raise ValueError(f"{page['template'].name}: needs {ASSET_MARK} asset prefix")
        out = template.replace(PLACEHOLDER, render_profiles(profiles, lang)).replace(ASSET_MARK, page["assets"])
        page["out"].parent.mkdir(parents=True, exist_ok=True)
        page["out"].write_text(out, encoding="utf-8", newline="\n")


def check() -> None:
    profiles = load_profiles()
    total_refs = 0
    for lang, page in PAGES.items():
        out = page["out"]
        text = out.read_text(encoding="utf-8")
        assert f'<html lang="{lang}">' in text, f"{out}: wrong lang attribute"
        ids = set(re.findall(r'\bid="([^"]+)"', text))
        hrefs = re.findall(r'\b(?:href|src)="([^"]+)"', text)
        assert hrefs, f"{out}: no links found"
        missing: list[str] = []
        for ref in hrefs:
            if ref.startswith("#"):
                if ref[1:] not in ids:
                    missing.append(f"anchor {ref}")
            elif re.match(r"^https?://", ref):
                continue
            else:
                target = (out.parent / ref.split("#", 1)[0]).resolve()
                if ref.endswith("/"):
                    target = target / "index.html"
                if not target.is_file():
                    missing.append(f"file {ref}")
        if missing:
            raise AssertionError(f"{out.name}: broken local references: " + ", ".join(missing))
        for p in profiles:
            if p["url"] not in text:
                raise AssertionError(f"{out.name}: missing profile card for {p['platform']}")
        if lang == "en" and re.search(r"[А-Яа-яЁё]", text):
            # The Russian language switch link is the only allowed Cyrillic-free case; flag any stray Russian copy.
            raise AssertionError("index.html (EN) must not contain Cyrillic text")
        total_refs += len(hrefs)
        print(f"OK: {lang} -> {out.relative_to(ROOT)} ({len(profiles)} profiles, {len(hrefs)} refs)")
    print(f"OK: checked {total_refs} refs across {len(PAGES)} pages")


def main() -> int:
    build()
    if "--check" in sys.argv:
        check()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

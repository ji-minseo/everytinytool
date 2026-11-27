#!/usr/bin/env python3
"""Show the existing image tool tabs on both unified homepage languages.

Extract the actual tab list from the generated tool pages; keep link labels,
order and destinations synchronized without maintaining a second list.
"""
from __future__ import annotations

from pathlib import Path
import re
import sys
from urllib.parse import urljoin, urlsplit

def install(root: Path) -> None:
    root = root.resolve()
    for language, homepage, reference in (
        ("en", root / "index.html", root / "compress-image" / "index.html"),
        ("ko", root / "ko" / "index.html", root / "ko" / "compress-image" / "index.html"),
    ):
        source = reference.read_text("utf-8")
        match = re.search(r'<nav class="tool-tabs"[^>]*>[\s\S]*?</nav>', source)
        if not match:
            raise ValueError(f"Tool tabs missing from reference: {reference}")
        tabs = match.group(0)
        tabs = re.sub(r'\s+aria-current="page"', "", tabs)
        tabs = re.sub(r'class="tool-tab active"', 'class="tool-tab"', tabs)
        # Link paths in the tool page are relative to its directory.
        origin = "https://everytinytool.com"
        base = origin + ("/compress-image/" if language == "en" else "/ko/compress-image/")
        def absolute_href(m):
            final = urljoin(base, m.group(1))
            if urlsplit(final).netloc != "everytinytool.com":
                raise ValueError(f"Unexpected external tab destination: {final}")
            return 'href="' + urlsplit(final).path + '"'
        tabs = re.sub(r'href="([^"]+)"', absolute_href, tabs)
        tabs = tabs.replace(
            'aria-label="Quick image tool switcher"',
            'aria-label="' + ("Quick image tools" if language == "en" else "이미지 도구 바로가기") + '"',
            1,
        )
        html = homepage.read_text("utf-8")
        if '<nav class="tool-tabs"' in html:
            raise ValueError(f"Homepage already contains tool tabs: {homepage}")
        html, replaced = re.subn(r"(</header>)", lambda m: m.group(1) + "\n" + tabs, html, count=1)
        if replaced != 1:
            raise ValueError(f"Homepage header missing: {homepage}")
        # 17 actual tool destinations must be present.
        if tabs.count('class="tool-tab"') != 17:
            raise ValueError(f"Expected 17 tool links: {homepage}")
        homepage.write_text(html, "utf-8")
        print(f"Added 17 tool shortcuts to {homepage.relative_to(root)}")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: install_home_tool_tabs.py <staged-site>")
    install(Path(sys.argv[1]))

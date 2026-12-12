#!/usr/bin/env python3
import re
from html.parser import HTMLParser
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SKIP = ("http://", "https://", "data:", "#")


class Assets(HTMLParser):
    def __init__(self):
        super().__init__()
        self.items, self.scripts, self.links = [], [], []
        self.head_end = self.body_end = None

    def record(self, tag, attrs):
        values = {name.lower(): value or "" for name, value in attrs}
        if tag == "script":
            self.scripts.append((self.getpos()[0], values))
        if tag == "link":
            self.links.append((self.getpos()[0], values))
        for name in ("src", "href"):
            value = values.get(name, "").strip()
            if value and not value.startswith(SKIP):
                self.items.append(value.split("?", 1)[0].split("#", 1)[0])

    handle_starttag = record
    handle_startendtag = record

    def handle_endtag(self, tag):
        if tag == "head":
            self.head_end = self.getpos()[0]
        if tag == "body":
            self.body_end = self.getpos()[0]


def require(condition, message):
    if not condition:
        print(f"Frontend asset check FAILED: {message}")
        raise SystemExit(1)


def covered(relative, mappings):
    for mapping in mappings:
        source = mapping.split(";", 1)[0]
        if relative == source or relative.startswith(f"{source}/"):
            return True
    return False


def main():
    parser = Assets()
    parser.feed((ROOT / "index.html").read_text(encoding="utf-8"))
    scripts = [values.get("src", "") for _, values in parser.scripts]
    js_files = {
        p.relative_to(ROOT).as_posix()
        for p in (ROOT / "js").glob("*.js")
    }
    script_count = len(js_files)

    for relative in parser.items:
        require((ROOT / relative).is_file(), f"missing asset: {relative}")

    require(len(scripts) == script_count,
            f"expected {script_count} scripts, found {len(scripts)}")
    require(scripts == sorted(scripts), "scripts are out of order")
    require(
        [name[3:5] for name in scripts]
        == [f"{i:02d}" for i in range(1, script_count + 1)],
        f"script numbering is not 01 through {script_count:02d}",
    )
    for line, values in parser.scripts:
        require(line < parser.body_end, "script is outside body")
        require(not ({"type", "defer", "async"} & set(values)),
                "script has type/defer/async")

    styles = [line for line, values in parser.links
              if values.get("rel") == "stylesheet"
              and values.get("href") == "styles.css"]
    require(styles and styles[0] < parser.head_end, "styles.css is not in head")
    require("assets/player-avatar.png" in parser.items, "avatar is not referenced")

    require(
        js_files == set(scripts),
        "script references do not match js files: "
        f"missing={sorted(js_files - set(scripts))}, "
        f"unreferenced={sorted(set(scripts) - js_files)}",
    )

    release = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
    mappings = set(re.findall(r'--add-data\s+"([^"]+)"', release))
    required = {"index.html;.", "styles.css;.", "js;js",
                "assets/player-avatar.png;assets"}
    require(not (required - mappings), f"missing release mappings: {required - mappings}")
    require("script.js;." not in release, "release.yml still packages script.js")
    for relative in parser.items:
        require(covered(relative, mappings), f"not packaged: {relative}")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    require('--add-data "js;js"' in readme, "README does not package js;js")
    print("\n".join(f"OK {name}" for name in scripts))
    print(
        f"Frontend asset check passed: "
        f"{len(scripts)} scripts, {len(parser.items)} assets"
    )


if __name__ == "__main__":
    main()

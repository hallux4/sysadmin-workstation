"""Build the standalone HelpMe reference from a validated catalog."""

import argparse
import json
import re
from html import escape
from pathlib import Path

if __package__:
    from .validate_catalog import validate_catalog
else:
    from validate_catalog import validate_catalog


TEMPLATE = Path(__file__).with_name("reference.html")
PLACEHOLDERS = re.compile(r"__COUNT__|__CARDS__")


def render_list(title, values, *, code=False):
    if not values:
        return ""
    items = []
    for value in values:
        text = escape(value)
        if code:
            text = f"<code>{text}</code>"
        items.append(f"<li>{text}</li>")
    return f"<h3>{title}</h3><ul>{''.join(items)}</ul>"


def render_entry(entry):
    entry_id = escape(entry["id"])
    platform = escape(entry["platform"])
    name = escape(entry["name"])
    summary = escape(entry["description"])
    category = escape(entry["category"])
    kind = escape(entry["type"])
    syntax = escape(entry["syntax"])
    paragraphs = "".join(
        f"<p>{escape(paragraph)}</p>"
        for paragraph in entry["detailed_description"].split("\n\n")
    )
    return (
        f'<details id="{entry_id}" data-platform="{platform}">'
        f'<summary><span class="command"><code>{name}</code>'
        f'<span class="description">{summary}</span></span>'
        f'<span class="metadata"><span class="platform">{platform}</span>'
        f'<span>{category}</span></span></summary>'
        f'<div class="body"><p class="kind">{kind}</p>'
        f'<h3>What it does</h3>{paragraphs}'
        f'<h3>Syntax</h3><pre><code>{syntax}</code></pre>'
        f'{render_list("Examples", entry["examples"], code=True)}'
        f'{render_list("Notes", entry["notes"])}</div></details>'
    )


def render_catalog(catalog):
    validate_catalog(catalog)
    entries = sorted(
        catalog["entries"],
        key=lambda entry: (entry["name"].casefold(), entry["platform"], entry["id"]),
    )
    values = {
        "__COUNT__": str(len(entries)),
        "__CARDS__": "\n".join(render_entry(entry) for entry in entries),
    }
    template = TEMPLATE.read_text(encoding="utf-8")
    return PLACEHOLDERS.sub(lambda match: values[match.group()], template)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    try:
        if args.catalog.resolve() == args.output.resolve():
            raise ValueError("The output must be separate from the catalog")
        catalog = json.loads(args.catalog.read_text(encoding="utf-8"))
        page = render_catalog(catalog)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(page, encoding="utf-8", newline="\n")
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(f"Built {args.output} with {len(catalog['entries'])} commands.")


if __name__ == "__main__":
    main()

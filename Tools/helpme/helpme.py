#!/usr/bin/env python3

"""Cross-platform interactive SysAdmin command reference."""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


VERSION = "0.1.0"

ROOT = Path(__file__).resolve().parents[2]
DATABASE = ROOT / "Documentation" / "commands.json"


def load_entries():
    with DATABASE.open(encoding="utf-8-sig") as file:
        data = json.load(file)

    if data.get("schema_version") != 1:
        raise ValueError("Unsupported database schema version.")

    return data["entries"]


def render_entry(entry):
    lines = [
        entry["name"],
        "=" * len(entry["name"]),
        "",
        f"Platform : {entry['platform']}",
        f"Category : {entry['category']}",
        f"Type     : {entry['type']}",
        "",
        "DESCRIPTION",
        entry["description"],
    ]

    detailed_description = entry.get("detailed_description")
    if detailed_description:
        lines.extend(["", detailed_description])

    lines += [
        "",
        "SYNTAX",
        entry["syntax"],
        "",
        "EXAMPLES",
    ]

    for example in entry.get("examples", []):
        lines.append(f"  {example}")

    notes = entry.get("notes", [])

    if notes:
        lines.extend(["", "NOTES"])

        if isinstance(notes, str):
            notes = [notes]

        for note in notes:
            lines.append(f"  - {note}")

    return "\n".join(lines)


def list_entries(entries):
    print(f"{'COMMAND':<22} {'PLATFORM':<12} CATEGORY")
    print("-" * 60)

    for entry in entries:
        print(
            f"{entry['name']:<22} "
            f"{entry['platform']:<12} "
            f"{entry['category']}"
        )

    print(f"\n{len(entries)} command(s)")


def interactive_search(entries, query="", output=None):
    if not shutil.which("fzf"):
        raise RuntimeError("fzf was not found in PATH.")

    if not shutil.which("bat"):
        raise RuntimeError("bat was not found in PATH.")

    with tempfile.TemporaryDirectory(
        prefix="helpme-"
    ) as directory:

        preview_dir = Path(directory)
        rows = []

        for index, entry in enumerate(entries):
            preview_file = preview_dir / str(index)

            preview_file.write_text(
                render_entry(entry),
                encoding="utf-8"
            )

            rows.append(
                "\t".join([
                    str(index),
                    entry["name"],
                    entry["platform"],
                    entry["category"],
                    entry["description"].replace("\n", " "),
                ])
            )

        env = os.environ.copy()

        env["HELPME_PREVIEW_DIR"] = directory

        env.pop("FZF_DEFAULT_OPTS", None)
        env.pop("FZF_DEFAULT_OPTS_FILE", None)

        if os.name == "nt":
            env["SHELL"] = env.get(
                "COMSPEC", "cmd.exe"
            )

            preview = (
                'bat --color=always --paging=never '
                '--style=plain '
                '{1}'
            )
        else:
            env["SHELL"] = "/bin/sh"

            preview = (
                'bat --color=always --paging=never '
                '--style=plain '
                '{1}'
            )

        command = [
            "fzf",
            "--height=90%",
            "--layout=reverse",
            "--border",
            "--info=inline",
            "--delimiter=\t",
            "--with-nth=2..",
            "--prompt=HelpMe > ",
            "--header=Enter: Details | Esc: Exit",
            "--preview", preview,
            "--preview-window=right:55%:wrap",
            "--query", query,
        ]

        result = subprocess.run(
            command,
            input="\n".join(rows),
            stdout=subprocess.PIPE,
            encoding="utf-8",
            env=env,
            cwd=directory,
        )

        if result.returncode in (1, 130):
            return 0

        if result.returncode != 0:
            return result.returncode

        selection = result.stdout.strip()

        if selection:
            index = int(selection.split("\t", 1)[0])
            documentation = render_entry(entries[index])

            if output:
                Path(output).write_text(
                    documentation,
                    encoding="utf-8"
                )
            else:
                print(documentation)

    return 0


def main():
    parser = argparse.ArgumentParser(
        description="Interactive SysAdmin command reference"
    )

    parser.add_argument("query", nargs="*")

    parser.add_argument(
        "--platform",
        choices=["all", "powershell", "bash", "vim"],
        default="all",
    )

    parser.add_argument(
        "--list",
        action="store_true",
        help="List commands without opening FZF",
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"HelpMe {VERSION}",
    )

    parser.add_argument(
        "--output",
        type=Path,
        help="Write selected documentation to a file",
    )

    args = parser.parse_args()
    query = " ".join(args.query)

    entries = load_entries()

    if args.platform != "all":
        entries = [
            entry for entry in entries
            if entry["platform"].lower() == args.platform
        ]

    entries.sort(
        key=lambda entry: (
            entry["platform"],
            entry["category"],
            entry["name"],
        )
    )

    if args.list:
        if query:
            entries = [
                entry for entry in entries
                if query.casefold() in
                json.dumps(entry).casefold()
            ]

        list_entries(entries)
        return 0

    return interactive_search(entries, query, args.output)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)
    except (OSError, ValueError, RuntimeError, KeyError) as error:
        print(f"HelpMe: {error}", file=sys.stderr)
        sys.exit(1)

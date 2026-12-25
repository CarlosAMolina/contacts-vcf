"""Convert contacts exported with contacts-json-schema to vCard 3.0."""

import argparse
import json
from pathlib import Path


def escape_text(value):
    """Escape a vCard TEXT value."""
    return (value.replace("\\", "\\\\")
        .replace("\r\n", "\n").replace("\r", "\n")
        .replace("\n", "\\n").replace(";", "\\;").replace(",", "\\,"))


def fold_line(line):
    """Fold a content line at 75 UTF-8 octets without splitting characters."""
    lines = []
    part = ""
    size = 0
    for char in line:
        char_size = len(char.encode("utf-8"))
        if size + char_size > 75:
            lines.append(part)
            part = " "
            size = 1
        part += char
        size += char_size
    lines.append(part)
    return "\r\n".join(lines)


def convert_contacts(data):
    """Return vCards for a schema-shaped contacts object as a UTF-8 string."""
    lines = []
    for contact in data["contacts"]:
        name = " ".join(part for part in (contact["name"], contact.get("surname")) if part)
        nicknames = contact.get("nicknames") or []
        if nicknames:
            name += " (" + ", ".join(nicknames) + ")"
        phones = contact.get("phones") or []
        for phone in phones or [None]:
            display_name = name
            if len(phones) > 1 and phone.get("description"):
                display_name += " " + phone["description"]
            escaped_name = escape_text(display_name)
            card = ["BEGIN:VCARD", "VERSION:3.0", "FN:" + escaped_name,
                    "N:;" + escaped_name + ";;;"]
            if phone is not None:
                card.append("TEL:" + escape_text(phone["number"]))
            card.append("END:VCARD")
            lines.extend(fold_line(line) for line in card)
    return "\r\n".join(lines) + ("\r\n" if lines else "")


def main():
    parser = argparse.ArgumentParser(description="Convert contacts JSON to an Android-importable vCard file.")
    parser.add_argument("input", type=Path, help="contacts JSON file")
    parser.add_argument("output", type=Path, help="output .vcf file")
    args = parser.parse_args()
    with args.input.open(encoding="utf-8") as source:
        data = json.load(source)
    result = convert_contacts(data)
    with args.output.open("w", encoding="utf-8", newline="") as destination:
        destination.write(result)


if __name__ == "__main__":
    main()

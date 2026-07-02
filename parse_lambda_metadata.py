#!/usr/bin/env python3
import argparse
import html
import json
import re
import sys
import xml.etree.ElementTree as ET


KNOWN_KEYS = [
    "AWS_LAMBDA_FUNCTION_VERSION",
    "AWS_SESSION_TOKEN",
    "LD_LIBRARY_PATH",
    "LAMBDA_TASK_ROOT",
    "AWS_LAMBDA_LOG_GROUP_NAME",
    "AWS_LAMBDA_LOG_STREAM_NAME",
    "AWS_LAMBDA_RUNTIME_API",
    "AWS_EXECUTION_ENV",
    "AWS_LAMBDA_FUNCTION_NAME",
    "AWS_XRAY_DAEMON_ADDRESS",
    "PATH",
    "AWS_DEFAULT_REGION",
    "PWD",
    "AWS_LAMBDA_METADATA_TOKEN",
    "AWS_SECRET_ACCESS_KEY",
    "LANG",
    "LAMBDA_RUNTIME_DIR",
    "AWS_LAMBDA_INITIALIZATION_TYPE",
    "AWS_REGION",
    "TZ",
    "AWS_ACCESS_KEY_ID",
    "SHLVL",
    "_AWS_XRAY_DAEMON_ADDRESS",
    "_AWS_XRAY_DAEMON_PORT",
    "AWS_XRAY_CONTEXT_MISSING",
    "_HANDLER",
    "AWS_LAMBDA_FUNCTION_MEMORY_SIZE",
    "AWS_LAMBDA_METADATA_API",
]

SECRET_WORDS = [
    "SECRET",
    "SESSION_TOKEN",
    "ACCESS_KEY",
    "METADATA_TOKEN",
]


def extract_text(raw: str) -> str:
    """
    Extract text from SVG/XML.
    If XML parsing fails, remove tags manually.
    """
    raw = raw.strip()

    try:
        root = ET.fromstring(raw)
        text = "".join(root.itertext())
    except ET.ParseError:
        text = re.sub(r"<[^>]+>", "", raw)

    return html.unescape(text).strip()


def find_key_positions(text: str):
    matches = []

    for key in KNOWN_KEYS:
        pattern = re.escape(key) + r"="
        for match in re.finditer(pattern, text):
            matches.append({
                "start": match.start(),
                "end": match.end(),
                "key": key,
            })

    matches.sort(key=lambda x: (x["start"], -(x["end"] - x["start"])))

    # Remove matches that are inside another key name, e.g. PATH inside LD_LIBRARY_PATH
    cleaned = []
    for m in matches:
        inside_existing_key = False

        for existing in cleaned:
            if existing["start"] <= m["start"] < existing["end"]:
                inside_existing_key = True
                break

        if not inside_existing_key:
            cleaned.append(m)

    return cleaned


def parse_env(text: str) -> dict:
    positions = find_key_positions(text)

    result = {}

    for i, item in enumerate(positions):
        key = item["key"]
        value_start = item["end"]
        value_end = positions[i + 1]["start"] if i + 1 < len(positions) else len(text)

        value = text[value_start:value_end].strip()
        result[key] = value

    return result


def should_redact(key: str) -> bool:
    upper_key = key.upper()
    return any(word in upper_key for word in SECRET_WORDS)


def redact_value(value: str) -> str:
    if not value:
        return ""

    if len(value) <= 10:
        return "<redacted>"

    return f"{value[:4]}...{value[-4:]} <redacted, {len(value)} chars>"


def print_table(data: dict, redact: bool = True):
    if not data:
        print("No metadata keys found.")
        return

    key_width = max(len(k) for k in data.keys())

    print("=" * (key_width + 60))
    print(f"{'KEY'.ljust(key_width)}  VALUE")
    print("=" * (key_width + 60))

    for key, value in data.items():
        display_value = redact_value(value) if redact and should_redact(key) else value
        print(f"{key.ljust(key_width)}  {display_value}")


def print_env(data: dict, redact: bool = True):
    for key, value in data.items():
        display_value = redact_value(value) if redact and should_redact(key) else value
        print(f"{key}={display_value}")


def main():
    parser = argparse.ArgumentParser(
        description="Parse concatenated AWS Lambda/SVG metadata into readable format."
    )

    parser.add_argument(
        "file",
        nargs="?",
        help="Input SVG/text file. If not provided, stdin will be used."
    )

    parser.add_argument(
        "--format",
        choices=["table", "json", "env"],
        default="table",
        help="Output format. Default: table"
    )

    parser.add_argument(
        "--show-secrets",
        action="store_true",
        help="Show secret/token values instead of redacting them."
    )

    args = parser.parse_args()

    if args.file:
        with open(args.file, "r", encoding="utf-8") as f:
            raw = f.read()
    else:
        raw = sys.stdin.read()

    text = extract_text(raw)
    data = parse_env(text)

    redact = not args.show_secrets

    if args.format == "json":
        output = {}

        for key, value in data.items():
            output[key] = redact_value(value) if redact and should_redact(key) else value

        print(json.dumps(output, indent=4))
    elif args.format == "env":
        print_env(data, redact=redact)
    else:
        print_table(data, redact=redact)


if __name__ == "__main__":
    main()

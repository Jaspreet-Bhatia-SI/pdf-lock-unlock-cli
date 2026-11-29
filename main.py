#!/usr/bin/env python3
"""PDF Lock & Unlock CLI using pypdf (supports CLI subcommands and interactive mode)."""

from __future__ import annotations

import argparse
import getpass
import sys
from pathlib import Path
from pypdf import PdfReader, PdfWriter


def lock_pdf(pdf_path: Path, password: str, output_path: Path | None = None) -> None:
    if not pdf_path.is_file():
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")
    reader = PdfReader(str(pdf_path))
    if reader.is_encrypted:
        raise ValueError(f"PDF '{pdf_path}' is already encrypted.")
    writer = PdfWriter()
    writer.append(reader)
    writer.encrypt(password)
    dest = output_path or pdf_path
    with open(dest, "wb") as handle:
        writer.write(handle)
    print(f"PDF '{dest}' has been locked successfully.")


def unlock_pdf(pdf_path: Path, password: str, output_path: Path | None = None) -> None:
    if not pdf_path.is_file():
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")
    reader = PdfReader(str(pdf_path))
    if not reader.is_encrypted:
        print(f"PDF '{pdf_path}' is not encrypted.")
        return
    result = reader.decrypt(password)
    if result == 0:
        raise ValueError("Incorrect password for PDF.")
    writer = PdfWriter()
    writer.append(reader)
    dest = output_path or pdf_path
    with open(dest, "wb") as handle:
        writer.write(handle)
    print(f"PDF '{dest}' has been unlocked successfully.")


def interactive_mode() -> int:
    try:
        count = int(input("How many PDFs to Lock or Unlock?\n").strip())
    except ValueError:
        print("Invalid number.", file=sys.stderr)
        return 1
    for _ in range(count):
        pdf_path = Path(input("Enter the path to the PDF: ").strip().strip('"').strip("'"))
        password = getpass.getpass("Enter the password: ")
        choice = input("Choose an option:\n1. Lock (L)\n2. Unlock (U)\n").strip().upper()
        try:
            if choice in {"1", "L"}:
                lock_pdf(pdf_path, password)
            elif choice in {"2", "U"}:
                unlock_pdf(pdf_path, password)
            else:
                print("Invalid option.", file=sys.stderr)
        except Exception as exc:
            print(f"Error: {exc}", file=sys.stderr)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Encrypt or decrypt PDF files via CLI")
    sub = parser.add_subparsers(dest="action")
    for name, help_text in [("lock", "Password-protect a PDF"), ("unlock", "Remove password protection from a PDF")]:
        p = sub.add_parser(name, help=help_text)
        p.add_argument("pdf", type=Path, help="Input PDF path")
        p.add_argument("-p", "--password", help="Password (prompts securely if omitted)")
        p.add_argument("-o", "--output", type=Path, help="Optional output PDF path (default: overwrite input)")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    if not args.action:
        return interactive_mode()
    password = args.password if args.password is not None else getpass.getpass("Password: ")
    try:
        if args.action == "lock":
            lock_pdf(args.pdf, password, args.output)
        else:
            unlock_pdf(args.pdf, password, args.output)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

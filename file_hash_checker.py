#!/usr/bin/env python3
"""Verify a file's checksum locally — offline, no dependencies, EN/AR.

Compute MD5 / SHA-1 / SHA-256 / SHA-512 for a file or text, and check it
against an expected hash (the one a download page publishes) without
uploading the file anywhere.
"""
import argparse
import hashlib
import hmac
import sys
from pathlib import Path

ALGORITHMS = ("md5", "sha1", "sha256", "sha512")
_CHUNK = 1024 * 1024

MESSAGES = {
    "en": {
        "match": "MATCH — the hash is exactly the expected one. The file is unchanged.",
        "mismatch": "MISMATCH — the hash differs from the expected one. Do not trust this file: it may be corrupted or tampered with.",
        "weak": "Note: MD5/SHA-1 are weak against deliberate tampering. Prefer SHA-256 when the publisher offers it.",
        "missing": "error: file not found: {path}",
    },
    "ar": {
        "match": "مطابق — البصمة هي المتوقعة بالضبط. الملف سليم ولم يتغيّر.",
        "mismatch": "غير مطابق — البصمة مختلفة عن المتوقعة. لا تثق بهذا الملف: قد يكون تالفًا أو مُتلاعبًا به.",
        "weak": "ملحوظة: MD5 وSHA-1 ضعيفان أمام التلاعب المتعمّد. فضّل SHA-256 متى وفّره الناشر.",
        "missing": "خطأ: الملف غير موجود: {path}",
    },
}


def hash_bytes(data: bytes, algorithm: str = "sha256") -> str:
    if algorithm not in ALGORITHMS:
        raise ValueError(f"unsupported algorithm: {algorithm}")
    return hashlib.new(algorithm, data).hexdigest()


def hash_file(path, algorithm: str = "sha256") -> str:
    """Hash a file in chunks, so large files never load fully into memory."""
    if algorithm not in ALGORITHMS:
        raise ValueError(f"unsupported algorithm: {algorithm}")
    digest = hashlib.new(algorithm)
    with open(path, "rb") as handle:
        while chunk := handle.read(_CHUNK):
            digest.update(chunk)
    return digest.hexdigest()


def normalize_expected(value: str) -> str:
    """Accept hashes pasted with spaces, colons, 0x prefix or uppercase."""
    cleaned = value.strip().lower().replace(" ", "").replace(":", "").replace("-", "")
    if cleaned.startswith("0x"):
        cleaned = cleaned[2:]
    return cleaned


def guess_algorithm(expected: str):
    """Guess the algorithm from a hex hash length, or return None."""
    lengths = {32: "md5", 40: "sha1", 64: "sha256", 128: "sha512"}
    return lengths.get(len(normalize_expected(expected)))


def verify(actual: str, expected: str) -> bool:
    return hmac.compare_digest(normalize_expected(actual), normalize_expected(expected))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Verify a file checksum offline (MD5/SHA-1/SHA-256/SHA-512). EN/AR."
    )
    parser.add_argument("path", nargs="?", help="file to hash")
    parser.add_argument("-a", "--algorithm", choices=ALGORITHMS, default=None,
                        help="hash algorithm (default: sha256, or guessed from --expected)")
    parser.add_argument("-e", "--expected", help="expected hash from the publisher; exit 0 only if it matches")
    parser.add_argument("--text", help="hash this text (UTF-8) instead of a file")
    parser.add_argument("--lang", choices=("en", "ar"), default="en")
    args = parser.parse_args(argv)
    msg = MESSAGES[args.lang]

    if bool(args.path) == bool(args.text is not None):
        parser.error("give exactly one of: a file path, or --text")

    algorithm = args.algorithm
    if algorithm is None and args.expected:
        algorithm = guess_algorithm(args.expected)
    algorithm = algorithm or "sha256"

    if args.text is not None:
        actual = hash_bytes(args.text.encode("utf-8"), algorithm)
        label = "text"
    else:
        if not Path(args.path).is_file():
            print(msg["missing"].format(path=args.path), file=sys.stderr)
            return 2
        actual = hash_file(args.path, algorithm)
        label = args.path

    print(f"{algorithm}  {actual}  {label}")
    if algorithm in ("md5", "sha1"):
        print(msg["weak"])

    if args.expected:
        ok = verify(actual, args.expected)
        print(msg["match"] if ok else msg["mismatch"])
        return 0 if ok else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from file_hash_checker import guess_algorithm, hash_bytes, hash_file, main, normalize_expected, verify


def test_known_sha256():
    assert hash_bytes(b"hello world") == hashlib.sha256(b"hello world").hexdigest()


def test_all_algorithms():
    for algo in ("md5", "sha1", "sha256", "sha512"):
        assert hash_bytes(b"abc", algo) == hashlib.new(algo, b"abc").hexdigest()


def test_hash_file_matches_bytes(tmp_path):
    data = b"x" * (2 * 1024 * 1024 + 5)  # spans chunks
    p = tmp_path / "big.bin"
    p.write_bytes(data)
    assert hash_file(p) == hashlib.sha256(data).hexdigest()


def test_normalize_and_verify():
    expected = hashlib.sha256(b"hi").hexdigest()
    messy = "0x" + expected.upper()[:16] + ":" + expected.upper()[16:]
    assert normalize_expected(messy) == expected
    assert verify(expected, messy)
    assert not verify(expected, "0" * 64)


def test_guess_algorithm():
    assert guess_algorithm("a" * 32) == "md5"
    assert guess_algorithm("a" * 40) == "sha1"
    assert guess_algorithm("a" * 64) == "sha256"
    assert guess_algorithm("a" * 128) == "sha512"
    assert guess_algorithm("abc") is None


def test_cli_match_and_mismatch(tmp_path, capsys):
    p = tmp_path / "f.txt"
    p.write_text("hello", encoding="utf-8")
    good = hashlib.sha256(b"hello").hexdigest()
    assert main([str(p), "--expected", good]) == 0
    assert "MATCH" in capsys.readouterr().out
    assert main([str(p), "--expected", "0" * 64]) == 1
    assert "MISMATCH" in capsys.readouterr().out


def test_cli_text_arabic_and_missing(tmp_path, capsys):
    assert main(["--text", "مرحبا", "--lang", "ar"]) == 0
    assert main([str(tmp_path / "nope.bin")]) == 2

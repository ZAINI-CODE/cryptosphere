"""File fingerprints must cover the bytes on disk, including nulls."""

import hashlib
import pytest
from ciphers.hashes import file_digest
from cli import main


@pytest.mark.parametrize("data", [b"", b"abc", bytes(range(256)) * 9000])
@pytest.mark.parametrize("algorithm", ["sha256", "sha512", "sha3_256"])
def test_binary(tmp_path, data, algorithm):
    path = tmp_path / "test file.bin"
    path.write_bytes(data)
    assert file_digest(path, algorithm) == hashlib.new(algorithm, data).hexdigest()


def test_cli(tmp_path, capsys):
    path = tmp_path / "test file.bin"
    path.write_bytes(b"abc")
    digest = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    args = ["checksum", str(path)]
    assert main(args) == 0
    assert capsys.readouterr().out.strip() == digest
    assert main(args + ["--expect", digest.upper()]) == 0
    path.write_bytes(b"abc\n")
    assert main(args + ["--expect", digest]) == 1
    assert main(args + ["--expect", "123"]) == 2
    assert main(["checksum", str(tmp_path / "missing")]) == 2
    with pytest.raises(ValueError):
        file_digest(path, "md5")

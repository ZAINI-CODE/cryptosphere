"""Hash utilities — computing and identifying common hash types."""

import hashlib
import re
from typing import Dict, List, Tuple


SUPPORTED_HASHES = ("md5", "sha1", "sha224", "sha256", "sha384", "sha512")


def compute_hashes(text: str, algorithms: Tuple[str, ...] = SUPPORTED_HASHES) -> Dict[str, str]:
    """Compute the requested hashes over a UTF-8 string."""
    data = text.encode("utf-8")
    return {algo: hashlib.new(algo, data).hexdigest() for algo in dict.fromkeys(algorithms)}


# Hash identification by length + character set.
# Patterns are intentionally simple; a CTF helper, not a forensic tool.
_HASH_PATTERNS: List[Tuple[str, re.Pattern]] = [
    ("MD5",      re.compile(r"^[a-f0-9]{32}$",  re.IGNORECASE)),
    ("SHA-1",    re.compile(r"^[a-f0-9]{40}$",  re.IGNORECASE)),
    ("SHA-224",  re.compile(r"^[a-f0-9]{56}$",  re.IGNORECASE)),
    ("SHA-256",  re.compile(r"^[a-f0-9]{64}$",  re.IGNORECASE)),
    ("SHA-384",  re.compile(r"^[a-f0-9]{96}$",  re.IGNORECASE)),
    ("SHA-512",  re.compile(r"^[a-f0-9]{128}$", re.IGNORECASE)),
    ("NTLM",     re.compile(r"^[a-f0-9]{32}$",  re.IGNORECASE)),  # same length as MD5
    ("bcrypt",   re.compile(r"^\$2[aby]\$\d{2}\$[./A-Za-z0-9]{53}$")),
    ("MySQL 5+", re.compile(r"^\*[A-F0-9]{40}$")),
]


def identify_hash(value: str) -> List[str]:
    """
    Return a list of plausible hash algorithms for the given string.
    Multiple matches are common (e.g. MD5 and NTLM both look like 32 hex chars).
    """
    value = value.strip()
    if not value:
        return []
    return [name for name, pat in _HASH_PATTERNS if pat.match(value)]

FILE_ALGORITHMS = ("sha256", "sha512", "sha3_256")


def file_digest(path, algorithm: str = "sha256") -> str:
    """Hash a regular file in bounded chunks without decoding its contents."""
    from pathlib import Path
    from stat import S_ISREG

    if algorithm not in FILE_ALGORITHMS:
        raise ValueError("Unsupported file digest")
    source = Path(path)
    info = source.stat()
    if not S_ISREG(info.st_mode):
        raise OSError("Expected a readable file")
    digest = hashlib.new(algorithm)
    buffer = memoryview(bytearray(min(1024 * 1024, max(8192, info.st_size))))
    with source.open("rb", buffering=0) as stream:
        while count := stream.readinto(buffer):
            digest.update(buffer[:count])
    return digest.hexdigest()

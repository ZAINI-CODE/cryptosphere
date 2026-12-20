#!/usr/bin/env python3
"""
CryptoSphere command line.

Examples:
  python cli.py list
  python cli.py encrypt caesar "hello world" --key 3
  python cli.py decrypt caesar "khoor zruog" --key 3
  python cli.py decrypt base64 "aGVsbG8="
  python cli.py checksum report.pdf
  python cli.py hash "practice"
  python cli.py identify-hash "5f4dcc3b5aa765d61d8327deb882cf99"
  python cli.py freq "Lorem ipsum dolor sit amet..."
  python cli.py brute caesar "khoor zruog"
  python cli.py brute xor "1c0111001f010100061a024b53535009181c"
  python cli.py auto "Uryyb, jbeyq!"
  python cli.py rsa-gen --bits 2048
"""

import argparse
import json
import sys

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from ciphers import CIPHERS, get_cipher, list_ciphers
from ciphers.hashes import compute_hashes, identify_hash, SUPPORTED_HASHES
from ciphers.rsa import RSACipher
from ctf_tools import (
    auto_solve,
    brute_force_caesar,
    brute_force_xor_single_byte,
    detect_cipher,
    letter_frequencies,
    ENGLISH_FREQ,
)


console = Console()


# ---------- Command handlers ----------

def cmd_list(args):
    table = Table(title="Available ciphers", show_lines=False)
    table.add_column("Name", style="cyan", no_wrap=True)
    table.add_column("Requires key", style="magenta")
    table.add_column("Description", style="white")
    for name, description, requires_key in list_ciphers():
        table.add_row(name, "yes" if requires_key else "no", description)
    console.print(table)


def cmd_encrypt(args):
    cipher = get_cipher(args.cipher)
    if cipher.requires_key and args.key is None:
        console.print(f"[red]Cipher {args.cipher!r} requires --key[/red]")
        sys.exit(2)
    key = _coerce_key(args.cipher, args.key)
    result = cipher.encrypt(args.text, key)
    console.print(Panel(result, title=f"Encrypted ({args.cipher})", border_style="green"))


def cmd_decrypt(args):
    cipher = get_cipher(args.cipher)
    if cipher.requires_key and args.key is None:
        console.print(f"[red]Cipher {args.cipher!r} requires --key[/red]")
        sys.exit(2)
    key = _coerce_key(args.cipher, args.key)
    result = cipher.decrypt(args.text, key)
    console.print(Panel(result, title=f"Decrypted ({args.cipher})", border_style="green"))


def cmd_checksum(args):
    """Use plain output so shell scripts receive the full digest on one line."""
    import hmac
    import sys
    from ciphers.hashes import file_digest

    try:
        actual = file_digest(args.path, args.algorithm)
    except OSError as exc:
        print(f"Cannot read input file: {exc}", file=sys.stderr)
        return 2
    if args.expect is None:
        print(actual)
        return 0
    expected = args.expect.strip().lower()
    if len(expected) != len(actual) or any(c not in "0123456789abcdef" for c in expected):
        print(f"Expected {len(actual)} hexadecimal digits", file=sys.stderr)
        return 2
    matches = hmac.compare_digest(actual, expected)
    print("Match" if matches else "Mismatch")
    return 0 if matches else 1

def cmd_hash(args):
    hashes = compute_hashes(args.text, tuple(args.algorithms) if args.algorithms else SUPPORTED_HASHES)
    table = Table(title="Hashes")
    table.add_column("Algorithm", style="cyan")
    table.add_column("Digest", style="white")
    for algo, digest in hashes.items():
        table.add_row(algo, digest)
    console.print(table)


def cmd_identify_hash(args):
    candidates = identify_hash(args.value)
    if not candidates:
        console.print("[yellow]No matching hash format found.[/yellow]")
        return
    console.print(Panel("\n".join(f"• {c}" for c in candidates),
                        title="Possible hash types", border_style="cyan"))


def cmd_freq(args):
    freqs = letter_frequencies(args.text)
    table = Table(title="Letter frequency analysis (%)")
    table.add_column("Letter", style="cyan")
    table.add_column("Observed", style="white", justify="right")
    table.add_column("English (ref)", style="dim", justify="right")
    table.add_column("Bar", style="green")
    for letter in ENGLISH_FREQ:
        observed = freqs[letter]
        bar = "█" * int(observed)
        table.add_row(letter, f"{observed:5.2f}", f"{ENGLISH_FREQ[letter]:5.2f}", bar)
    console.print(table)


def cmd_brute(args):
    if args.cipher == "caesar":
        results = brute_force_caesar(args.text, top_n=args.top)
        table = Table(title="Caesar brute-force — top candidates (lower score = more English)")
        table.add_column("Shift", style="cyan", justify="right")
        table.add_column("Score", style="magenta", justify="right")
        table.add_column("Plaintext", style="white")
        for shift, plaintext, score in results:
            table.add_row(str(shift), f"{score:.1f}", plaintext)
        console.print(table)
    elif args.cipher == "xor":
        results = brute_force_xor_single_byte(args.text, top_n=args.top)
        table = Table(title="Single-byte XOR brute-force — top candidates")
        table.add_column("Key", style="cyan", justify="right")
        table.add_column("Score", style="magenta", justify="right")
        table.add_column("Plaintext", style="white")
        for key_byte, plaintext, score in results:
            table.add_row(f"0x{key_byte:02x}", f"{score:.1f}", plaintext)
        console.print(table)
    else:
        console.print(f"[red]Brute-force not implemented for {args.cipher!r}[/red]")
        sys.exit(2)


def cmd_auto(args):
    console.print("[cyan]Running detector...[/cyan]")
    guesses = detect_cipher(args.text)
    if guesses:
        table = Table(title="Cipher detection — guesses")
        table.add_column("Cipher", style="cyan")
        table.add_column("Confidence", style="magenta", justify="right")
        table.add_column("Reason", style="white")
        for name, conf, reason in guesses:
            table.add_row(name, f"{conf:.0%}", reason)
        console.print(table)
    else:
        console.print("[yellow]Detector found no clear matches.[/yellow]")

    console.print("\n[cyan]Auto-solving...[/cyan]")
    solutions = auto_solve(args.text, max_results=args.top)
    if not solutions:
        console.print("[yellow]No candidate solutions found.[/yellow]")
        return

    table = Table(title="Top candidate plaintexts")
    table.add_column("Cipher", style="cyan")
    table.add_column("Key", style="dim")
    table.add_column("Score", style="magenta", justify="right")
    table.add_column("Plaintext", style="white")
    for sol in solutions:
        plaintext = sol["plaintext"] if sol["plaintext"] is not None else "(failed)"
        score = sol["score"]
        score_str = f"{score:.1f}" if score != float("inf") else "∞"
        # Truncate very long plaintexts for display
        if len(plaintext) > 80:
            plaintext = plaintext[:77] + "..."
        table.add_row(sol["cipher"], str(sol["key"] or ""), score_str, plaintext)
    console.print(table)


def cmd_rsa_gen(args):
    rsa = RSACipher()
    console.print(f"[cyan]Generating {args.bits}-bit RSA key pair...[/cyan]")
    pub, priv = rsa.generate_keys(args.bits, args.exponent)
    console.print(Panel(pub, title="Public key", border_style="green"))
    console.print(Panel(priv, title="Private key", border_style="red"))


# ---------- Helpers ----------

def _coerce_key(cipher_name: str, key_str):
    """Convert key from string form into the type each cipher expects."""
    if key_str is None:
        return None
    if cipher_name == "caesar":
        try:
            return int(key_str)
        except ValueError:
            console.print(f"[red]Caesar key must be an integer, got {key_str!r}[/red]")
            sys.exit(2)
    return key_str


# ---------- Argparse wiring ----------

def build_parser():
    parser = argparse.ArgumentParser(
        prog="cryptosphere",
        description="CryptoSphere classroom tools and file verification.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="List available ciphers")

    p_enc = sub.add_parser("encrypt", help="Encrypt text with a chosen cipher")
    p_enc.add_argument("cipher", choices=sorted(CIPHERS))
    p_enc.add_argument("text")
    p_enc.add_argument("--key", help="Cipher key (required for most ciphers)")

    p_dec = sub.add_parser("decrypt", help="Decrypt text with a chosen cipher")
    p_dec.add_argument("cipher", choices=sorted(CIPHERS))
    p_dec.add_argument("text")
    p_dec.add_argument("--key", help="Cipher key (required for most ciphers)")

    from ciphers.hashes import FILE_ALGORITHMS

    checksum = sub.add_parser("checksum", help="Print or verify a file digest")
    checksum.add_argument("path", help="Path to the file")
    checksum.add_argument("--algorithm", choices=FILE_ALGORITHMS, default="sha256")
    checksum.add_argument("--expect", help="Trusted hexadecimal digest to compare")

    p_hash = sub.add_parser("hash", help="Compute common hashes of a string")
    p_hash.add_argument("text")
    p_hash.add_argument("--algorithms", nargs="*", help="Subset of algorithms to compute")

    p_id = sub.add_parser("identify-hash", help="Identify likely hash algorithm by format")
    p_id.add_argument("value")

    p_freq = sub.add_parser("freq", help="Letter-frequency analysis vs. English")
    p_freq.add_argument("text")

    p_brute = sub.add_parser("brute", help="Brute-force a small-keyspace cipher")
    p_brute.add_argument("cipher", choices=["caesar", "xor"])
    p_brute.add_argument("text")
    p_brute.add_argument("--top", type=int, default=5)

    p_auto = sub.add_parser("auto", help="Auto-detect cipher and try to solve it")
    p_auto.add_argument("text")
    p_auto.add_argument("--top", type=int, default=5)

    p_rsa = sub.add_parser("rsa-gen", help="Generate an RSA key pair")
    p_rsa.add_argument("--bits", type=int, default=2048, choices=[1024, 2048, 4096])
    p_rsa.add_argument("--exponent", type=int, default=65537)

    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    handlers = {
        "list": cmd_list,
        "encrypt": cmd_encrypt,
        "decrypt": cmd_decrypt,
        "checksum": cmd_checksum,
        "hash": cmd_hash,
        "identify-hash": cmd_identify_hash,
        "freq": cmd_freq,
        "brute": cmd_brute,
        "auto": cmd_auto,
        "rsa-gen": cmd_rsa_gen,
    }
    return handlers[args.command](args)


if __name__ == "__main__":
    raise SystemExit(main())

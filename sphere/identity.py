"""Ephemeral, stateless public-key operations. No server key store."""

import secrets, hashlib
from datetime import datetime, timezone, timedelta
from cryptography import x509
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization as ser
from cryptography.hazmat.primitives.asymmetric import rsa, ec, dsa, padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from .core import register, result, check, b64, raw, integer, MOD, LEG, ED, TEXT

sha = hashes.SHA256()
oaep = padding.OAEP(padding.MGF1(sha), sha, None)
pss = padding.PSS(padding.MGF1(sha), salt_length=32)


def generate(kind):
    if kind.startswith("RSA") or kind == "Hybrid":
        return rsa.generate_private_key(65537, 2048)
    if kind == "DSA":
        return dsa.generate_private_key(2048)
    return ec.generate_private_key(ec.SECP256R1())


def public(k):
    return k.public_bytes(
        ser.Encoding.PEM, ser.PublicFormat.SubjectPublicKeyInfo
    ).decode()


def private(k):
    return k.private_bytes(
        ser.Encoding.PEM, ser.PrivateFormat.PKCS8, ser.NoEncryption()
    ).decode()


def readkey(s, kind, priv=False):
    check(0 < len(s) < 4500 and s.isascii(), "Generate or paste a PEM key.")
    k = (
        ser.load_pem_private_key(s.encode(), None)
        if priv
        else ser.load_pem_public_key(s.encode())
    )
    pub = k.public_key() if priv else k
    if kind.startswith("RSA") or kind == "Hybrid":
        ok = (
            isinstance(pub, rsa.RSAPublicKey)
            and pub.key_size in (2048, 3072, 4096)
            and pub.public_numbers().e == 65537
        )
    elif kind == "DSA":
        ok = isinstance(pub, dsa.DSAPublicKey) and pub.key_size == 2048
    else:
        ok = isinstance(pub, ec.EllipticCurvePublicKey) and isinstance(
            pub.curve, ec.SECP256R1
        )
    check(ok, "Key type or size does not match.")
    return k


def asymmetric(name, action, text, **p):
    msg = text.encode()
    if action == "Generate keys":
        k = generate(name)
        pub = public(k.public_key())
        return result(
            pub,
            f"{k.key_size} bits · private key in the form only",
            **{"public key": pub, "private key": private(k)},
        )
    if action in ("Encrypt", "Verify"):
        key = readkey(p["public key"], name)
    else:
        key = readkey(p["private key"], name, True)
    if action == "Encrypt":
        if name == "Hybrid":
            k = secrets.token_bytes(32)
            iv = secrets.token_bytes(12)
            out = key.encrypt(k, oaep) + iv + AESGCM(k).encrypt(iv, msg, None)
        else:
            check(
                len(msg) <= key.key_size // 8 - 66, "Message too long. Choose Hybrid."
            )
            out = key.encrypt(msg, oaep)
        return result(b64(out), f"{len(msg)} bytes → {name} → {len(out)} bytes")
    if action == "Decrypt":
        data = raw(text)
        n = key.key_size // 8
        k = key.decrypt(data[:n] if name == "Hybrid" else data, oaep)
        out = (
            AESGCM(k).decrypt(data[n : n + 12], data[n + 12 :], None)
            if name == "Hybrid"
            else k
        )
        return result(out.decode(), f"{len(data)} bytes → {len(out)} bytes")
    params = {"RSA-PSS": (pss, sha), "DSA": (sha,), "ECDSA": (ec.ECDSA(sha),)}[name]
    step = "SHA-256 · " + hashlib.sha256(msg).hexdigest()
    if action == "Sign":
        sig = b64(key.sign(msg, *params))
        return result(sig, step, f"Sign with {name}", signature=sig)
    try:
        key.verify(raw(p["signature"]), msg, *params)
    except InvalidSignature:
        return result("Invalid signature", step)
    return result("Verified", step, "Public key matches signature and message")


for name in ["RSA-OAEP", "Hybrid", "RSA-PSS", "ECDSA", "DSA"]:
    sign = name not in ("RSA-OAEP", "Hybrid")
    f = {
        "action": ["Generate keys"]
        + (["Sign", "Verify"] if sign else ["Encrypt", "Decrypt"]),
        "text": TEXT,
        "public key": "",
        "private key": "",
    }
    if sign:
        f["signature"] = ""
    register(
        "Signatures" if sign else "Asymmetric",
        name,
        {
            "Hybrid": "Wrap a fresh AES-GCM key with RSA-OAEP. Base64 contains wrapped key, nonce and authenticated data.",
            "RSA-OAEP": "Encrypt up to 190 bytes with the generated RSA-2048 key.",
        }.get(
            name,
            "Sign with the private key. Change the text and verify with the public key. Signing leaves the message readable.",
        ),
        f,
        asymmetric,
        LEG if name == "DSA" else MOD,
    )


def ecdh(name):
    a, b = generate(name), generate(name)
    x = a.exchange(ec.ECDH(), b.public_key())
    y = b.exchange(ec.ECDH(), a.public_key())
    return result(
        f"Agreement = {x==y}",
        public(a.public_key()),
        public(b.public_key()),
        "Shared value fingerprint · " + hashlib.sha256(x).hexdigest(),
    )


register(
    "Elliptic curves",
    "ECDH",
    "Generate two independent P-256 key pairs and compare both shared values. A protocol also needs peer authentication and key derivation.",
    {},
    ecdh,
    MOD,
)


def lamport(name, action, text, signature, **p):
    h = lambda x: hashlib.sha256(x).digest()
    bits = f"{int.from_bytes(h(text.encode()),'big'):0256b}"
    if action == "Sign":
        secrets_list = [secrets.token_bytes(32) for _ in range(512)]
        pub = b64(b"".join(map(h, secrets_list)))
        sig = b64(b"".join(secrets_list[i * 2 + int(b)] for i, b in enumerate(bits)))
        return result(
            sig,
            "512 fresh secrets → 512 hashes",
            "256 digest bits select 256 secrets. Pair discarded.",
            signature=sig,
            **{"public key": pub},
        )
    pub = raw(p["public key"])
    s = raw(signature)
    check(
        len(pub) == 16384 and len(s) == 8192,
        "Expected Lamport public key and signature.",
    )
    ok = all(
        h(s[i * 32 : i * 32 + 32]) == pub[j : j + 32]
        for i, b in enumerate(bits)
        for j in [(i * 2 + int(b)) * 32]
    )
    return result(
        "Verified" if ok else "Invalid signature",
        "Compare hashes at digest-selected positions.",
    )


register(
    "Signatures",
    "Lamport",
    "Each signature consumes a fresh key pair. Never reuse one-time keys.",
    {"action": ["Sign", "Verify"], "text": TEXT, "signature": "", "public key": ""},
    lamport,
)


def pem(obj):
    return obj.public_bytes(ser.Encoding.PEM).decode()


def constraints(ca):
    return x509.BasicConstraints(ca=ca, path_length=1 if ca else None)


def issue(subject, issuer, pub, key, days, ca, now):
    return (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(issuer)
        .public_key(pub)
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - timedelta(minutes=1))
        .not_valid_after(now + timedelta(days=days))
        .add_extension(constraints(ca), True)
        .add_extension(
            x509.KeyUsage(True, False, False, False, False, ca, ca, None, None), True
        )
        .sign(key, sha)
    )


def pki(name, action, kind, subject, days, certificate, csr, crl, **p):
    now = datetime.now(timezone.utc)
    if action in ("Create CA", "Create CSR", "Self-sign"):
        check(0 < len(subject.strip()) <= 64, "Use a common name of 1–64 characters.")
        dn = x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME, subject)])
        k = generate(kind)
        if action == "Create CSR":
            req = x509.CertificateSigningRequestBuilder().subject_name(dn).sign(k, sha)
            return result(
                pem(req),
                "Applicant → signed request",
                csr=pem(req),
                **{"leaf key": private(k)},
            )
        ca = action == "Create CA"
        cert = issue(dn, dn, k.public_key(), k, integer(days, 1, 3650), ca, now)
        fill = (
            {
                "intermediate": "",
                "intermediate key": "",
                "root crl": "",
                "authority": pem(cert),
                "authority key": private(k),
                "crl": "",
                "certificate": "",
            }
            if ca
            else {"certificate": pem(cert), "leaf key": private(k)}
        )
        return result(pem(cert), f"Self-signed · {subject}", **fill)
    if action not in ("Issue", "Create intermediate", "Revoke intermediate"):
        c = x509.load_pem_x509_certificate(certificate.encode())
        info = [
            f"Fingerprint SHA-256 · {c.fingerprint(sha).hex()}",
            f"Subject · {c.subject.rfc4514_string()}",
            f"Issuer · {c.issuer.rfc4514_string()}",
            f"Serial · {c.serial_number}",
            f"{c.not_valid_before_utc} → {c.not_valid_after_utc}",
            f"Within dates · {c.not_valid_before_utc<=now<=c.not_valid_after_utc}",
        ]
        if action == "Inspect":
            return result("\n".join(info), *info)
    root = x509.load_pem_x509_certificate(p["authority"].encode())
    root.verify_directly_issued_by(root)
    check(
        root.extensions.get_extension_for_class(x509.BasicConstraints).value.ca
        and root.extensions.get_extension_for_class(x509.KeyUsage).value.key_cert_sign
        and root.not_valid_before_utc <= now <= root.not_valid_after_utc,
        "Invalid teaching root.",
    )
    signer = "authority key"
    path = [root.subject.rfc4514_string()]
    if action == "Revoke intermediate":
        check(bool(p["intermediate"]), "Select an intermediate.")
        c = x509.load_pem_x509_certificate(p["intermediate"].encode())
        crl = p["root crl"]
    elif p["intermediate"] and action != "Create intermediate":
        mid = x509.load_pem_x509_certificate(p["intermediate"].encode())
        mid.verify_directly_issued_by(root)
        check(
            root.extensions.get_extension_for_class(
                x509.BasicConstraints
            ).value.path_length
            != 0,
            "Root disallows intermediate issuers.",
        )
        check(
            mid.extensions.get_extension_for_class(x509.BasicConstraints).value.ca
            and mid.extensions.get_extension_for_class(
                x509.KeyUsage
            ).value.key_cert_sign
            and mid.not_valid_before_utc <= now <= mid.not_valid_after_utc,
            "Invalid intermediate CA.",
        )
        if p["root crl"]:
            rev = x509.load_pem_x509_crl(p["root crl"].encode())
            check(
                rev.issuer == root.subject
                and rev.is_signature_valid(root.public_key())
                and rev.last_update_utc <= now <= rev.next_update_utc,
                "Invalid root CRL.",
            )
            check(
                rev.get_revoked_certificate_by_serial_number(mid.serial_number) is None,
                "Intermediate revoked.",
            )
        path.append(mid.subject.rfc4514_string())
        signer = "intermediate key"
        root = mid
    if action != "Validate":
        k = readkey(
            p[signer],
            "RSA" if isinstance(root.public_key(), rsa.RSAPublicKey) else "ECC",
            True,
        )
        check(
            public(k.public_key()) == public(root.public_key()),
            "Authority key mismatch.",
        )
    if action == "Create intermediate":
        check(
            root.extensions.get_extension_for_class(
                x509.BasicConstraints
            ).value.path_length
            != 0,
            "Root disallows intermediate issuers.",
        )
        check(0 < len(subject.strip()) <= 64, "Enter a short CA name.")
        dn = x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME, subject)])
        check(dn != root.subject, "Use a distinct issuer name.")
        child = generate(kind)
        days = integer(days, 1, 3650)
        check(
            now + timedelta(days=days) <= root.not_valid_after_utc,
            "Shorten the intermediate lifetime.",
        )
        mid = issue(dn, root.subject, child.public_key(), k, days, True, now)
        return result(
            pem(mid),
            path[0] + " → " + dn.rfc4514_string(),
            intermediate=pem(mid),
            certificate="",
            crl="",
            **{"intermediate key": private(child)},
        )
    if action == "Issue":
        req = x509.load_pem_x509_csr(csr.encode())
        check(req.is_signature_valid, "Invalid request signature.")
        days = integer(days, 1, 3650)
        check(
            now + timedelta(days=days)
            <= root.not_valid_after_utc + timedelta(seconds=1),
            "Use fewer days than the remaining CA lifetime.",
        )
        cert = issue(req.subject, root.subject, req.public_key(), k, days, False, now)
        return result(
            pem(cert),
            f"{root.subject.rfc4514_string()} → {req.subject.rfc4514_string()}",
            certificate=pem(cert),
        )
    c.verify_directly_issued_by(root)
    check(
        c.extensions.get_extension_for_class(x509.BasicConstraints).value.ca
        == (action == "Revoke intermediate"),
        "Use an issued leaf.",
    )
    old = []
    if crl:
        rev = x509.load_pem_x509_crl(crl.encode())
        check(
            rev.issuer == root.subject
            and rev.is_signature_valid(root.public_key())
            and rev.last_update_utc <= now <= rev.next_update_utc,
            "Invalid or stale CRL.",
        )
        old = list(rev)
    revoked = any(r.serial_number == c.serial_number for r in old)
    if action in ("Revoke", "Revoke intermediate"):
        check(
            root.extensions.get_extension_for_class(x509.KeyUsage).value.crl_sign,
            "Issuer cannot sign CRLs.",
        )
        check(not revoked, "Already revoked.")
        builder = (
            x509.CertificateRevocationListBuilder()
            .issuer_name(root.subject)
            .last_update(now)
            .next_update(now + timedelta(days=7))
        )
        for item in old:
            builder = builder.add_revoked_certificate(item)
        item = (
            x509.RevokedCertificateBuilder()
            .serial_number(c.serial_number)
            .revocation_date(now)
            .build()
        )
        out = pem(builder.add_revoked_certificate(item).sign(k, sha))
        return result(
            out,
            "Signed CRL · valid for 7 days",
            **{"root crl" if action == "Revoke intermediate" else "crl": out},
        )
    check(
        c.not_valid_before_utc <= now <= c.not_valid_after_utc,
        "Outside validity period.",
    )
    return result(
        (
            "Revoked"
            if revoked
            else "Signature and dates valid · "
            + ("not listed on supplied CRL" if crl else "revocation unknown")
        ),
        *info,
        " → ".join(path + [c.subject.rfc4514_string()]),
        (
            "Intermediate status unknown"
            if len(path) > 1 and not p["root crl"]
            else "Check supplied CRLs for freshness"
        ),
    )


register(
    "Certificates",
    "X.509",
    "Create a teaching root and optionally an intermediate with a shorter lifetime. Create a CA, create a CSR, then issue with a shorter lifetime. Trust only your own test CA. No browser trust changes.",
    {
        "action": [
            "Create CA",
            "Create intermediate",
            "Revoke intermediate",
            "Self-sign",
            "Create CSR",
            "Issue",
            "Inspect",
            "Validate",
            "Revoke",
        ],
        "kind": ["P-256", "RSA"],
        "subject": "Lab Authority",
        "days": "365",
        "authority": "",
        "authority key": "",
        "intermediate": "",
        "intermediate key": "",
        "root crl": "",
        "leaf key": "",
        "csr": "",
        "certificate": "",
        "crl": "",
    },
    pki,
    ED,
)

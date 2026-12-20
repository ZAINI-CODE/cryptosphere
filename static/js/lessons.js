const lessons = [
  [
    "Classical",
    "Letter shifts",
    "A = 0, so E(x) = (x + k) mod 26. Keeping punctuation unchanged makes a shift easy to follow but preserves language structure. Use only for historical examples.",
    "Caesar",
    "Set k to 3. XYZ wraps to ABC. Compare it with the repeating shifts of Vigenère.",
    "Shannon, Communication Theory of Secrecy Systems",
  ],
  [
    "Streams",
    "Bytes and generator state",
    "A stream combines bytes as C = P XOR K. The same mask reverses the operation. A seeded classroom generator is reproducible. Secret keys need unpredictable randomness.",
    "LCG",
    "Try seed 7 twice, then change it to 8. Compare with Secure random. A different output alone cannot prove security.",
    "NIST SP 800-90A",
  ],
  [
    "Block ciphers",
    "Read a block trace",
    "AES stores four columns of bytes. SubBytes replaces bytes, ShiftRows moves them, MixColumns combines each column and AddRoundKey applies XOR. The final round skips mixing.",
    "AES-128",
    "Encrypt sixteen ASCII characters in CBC. Inspect round 1 and the last round. Decrypt with Use output and compare inverse steps. CBC needs separate authentication.",
    "FIPS 197, sections 5.1–5.3",
  ],
  [
    "Block ciphers",
    "Follow a Feistel round",
    "DES splits a permuted block into halves. The new left is the old right. The new right is L XOR F(R,K). F expands 32 bits, mixes in a subkey, substitutes eight groups and permutes the result.",
    "DES",
    "Choose ECB for one historical example. Compare the right half of round 1 to the left of round 2. Use authenticated encryption for modern messages.",
    "FIPS 46-3, withdrawn",
  ],
  [
    "Hashing & HMAC",
    "Check a release artifact",
    "A digest can confirm that downloaded bytes match a trusted reference. A shared-key tag additionally ties the bytes to a key holder. Both holders can generate that tag.",
    "SHA-256",
    "Hash abc, copy its digest into Expected and append a space to the input. Observe the mismatch.",
    "FIPS 180-4 and RFC 2104",
  ],
  [
    "Blockchain",
    "Validate a linked record",
    "Every block commits to a previous digest. A zero hex digit has probability 1/16 under a uniform hash model. Expected trials grow as 16 to the power of difficulty.",
    "Proof of work",
    "Mine two entries. Change entry 1 and inspect the first invalid link. Consensus also requires rules for choosing a branch.",
    "Bitcoin white paper, sections 3–5",
  ],
  [
    "Key distribution",
    "Compare shared values",
    "Alice sends gᵃ and Bob sends gᵇ modulo p. Each raises the received value to a private exponent. Equality follows from ab = ba. The arithmetic alone cannot identify a peer.",
    "Diffie-Hellman",
    "Use the small default group. Compare the two calculations, then open ECDH for an example using P-256.",
    "NIST SP 800-56A",
  ],
  [
    "Mathematics",
    "Find an inverse",
    "The extended Euclidean algorithm writes ax + my = gcd(a,m). When the gcd is 1, x is the inverse of a modulo m.",
    "Modular inverse",
    "17 × 19 = 323 ≡ 1 mod 23. Try 6 mod 9 and explain why the inverse is undefined.",
    "Handbook of Applied Cryptography, chapter 2",
  ],
  [
    "Asymmetric",
    "From integers to messages",
    "RSA uses modular exponentiation. Raw integers do not provide secure message encoding. OAEP adds randomized encoding and hybrid encryption lets a short wrapped key protect a larger payload.",
    "Textbook RSA",
    "Encrypt 65 with the defaults and recover it. Compare the accepted input size in RSA-OAEP and Hybrid.",
    "RFC 8017",
  ],
  [
    "Asymmetric",
    "Fresh ElGamal exponents",
    "The public value h = gᵃ mod p combines with a fresh exponent r. The two transmitted residues are gʳ and m × hʳ modulo p.",
    "ElGamal",
    "Encrypt 12. Use output to decrypt with the same secret. The small group illustrates arithmetic only.",
    "Handbook of Applied Cryptography, chapter 8",
  ],
  [
    "Elliptic curves",
    "Add discrete points",
    "The finite grid contains solutions to y² = x³ + ax + b modulo p. Opposite points add to the point at infinity. Continuous curves use a different number system.",
    "Finite field",
    "With the defaults add 5,1 to 5,16. Then double 5,1. Compare the selected point and the identity.",
    "SEC 1, section 2",
  ],
  [
    "Signatures",
    "Authenticate a message",
    "A private signing key produces a signature. Verification uses a trusted public key. Signatures leave the message readable. Evidence of authorship depends on identity binding and key custody.",
    "ECDSA",
    "Generate keys, sign and verify. Edit the message and verify again. Lamport generates a new key each time because its keys are single-use.",
    "FIPS 186-5",
  ],
  [
    "Certificates",
    "Build a chain of trust",
    "A root delegates signing authority to an intermediate. A leaf binds a subject to a key. Check dates, issuer signatures and current revocation information at every level.",
    "X.509",
    "Create a 365-day root, a 90-day intermediate with another name and a CSR. Issue a 7-day leaf. Validate, revoke the intermediate and validate again. Missing CRLs leave revocation unresolved.",
    "RFC 5280, section 6",
  ],
  [
    "Performance",
    "Read a timing distribution",
    "The median resists occasional slow runs. Throughput divides payload bytes by elapsed seconds and by 1,048,576 for MiB/s. Timing an operation does not establish its security.",
    "Benchmark",
    "Compare hashes on 1 KiB and 64 KiB with five runs each. Keep key generation separate and compare like operations.",
    "Python time.perf_counter_ns",
  ],
  [
    "Experiments",
    "Check authentication failures",
    "Authenticated decryption verifies a tag before releasing bytes. Reject failures without using partial plaintext.",
    "Tag verification",
    "Run the exercise and compare the original and modified tag outcomes.",
    "NIST SP 800-38D",
  ],
];
export function teach(box, link, card) {
  const area = document.createElement("div");
  area.innerHTML =
    '<h2>Guided exercises</h2><label>Topic<select id="topic"><option>All topics</option>' +
    [...new Set(lessons.map((x) => x[0]))]
      .map((x) => "<option>" + x + "</option>")
      .join("") +
    '</select></label><div id="guided"></div><h2>Practice a defensive decision</h2><div id="quiz"></div><h2>Reference library</h2>';
  box.querySelector("#find").after(area);
  const topic = area.querySelector("#topic");
  topic.onchange = () => {
    area.querySelector("#guided").innerHTML = lessons
      .filter((x) => !topic.selectedIndex || x[0] === topic.value)
      .map(([group, title, body, lab, task, ref]) =>
        card(
          group + " · " + title,
          body +
            "<br><br><b>Try it</b> " +
            task +
            "<br>" +
            link(lab, "Open " + lab) +
            "<br><small>" +
            ref +
            "</small>",
        ),
      )
      .join("");
    box.querySelector("#find").dispatchEvent(new Event("input"));
  };
  topic.onchange();
  const questions = [
    [
      "A file has mode 640. Can another group member write it?",
      false,
      "Group permission 4 allows reading. Writing requires bit 2.",
    ],
    [
      "A reviewer role can read reports. Can it grant administrator access?",
      false,
      "Granting access requires a separate permission. Apply least privilege.",
    ],
    [
      "A firewall allows inbound TCP 443 only. Does a new TCP connection to 22 pass?",
      false,
      "The default deny rule blocks other destination ports.",
    ],
    [
      "A synthetic trace shows a new connection to 443 followed by a TLS handshake. Is that consistent with HTTPS?",
      true,
      "The sequence is consistent, though a port number alone cannot identify the application.",
    ],
  ];
  for (const [q, yes, reason] of questions) {
    const row = document.createElement("article");
    row.className = "panel";
    row.textContent = q;
    const answer = document.createElement("p");
    answer.setAttribute("role", "status");
    for (const v of [true, false]) {
      let b = document.createElement("button");
      b.textContent = v ? "Yes" : "No";
      b.onclick = () =>
        (answer.textContent =
          (v === yes ? "Correct. " : "Try again. ") + reason);
      row.append(b);
    }
    row.append(answer);
    area.querySelector("#quiz").append(row);
  }
}

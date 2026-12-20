# Security and privacy

Use practice inputs only. Requests include plaintext, practice keys and certificate material. The server handles these in memory. No secure memory erasure is promised. The operation log stores only identifiers, selected action, byte count, duration, execution status, time and benchmark metrics. Local preferences live in browser storage. A signed cookie scopes records. Keep instance/session.key private. Losing the cookie or replacing the key prevents access to previous history.

Educational and legacy modes are unsuitable for sensitive information. Avoid MD5, SHA-1, DES, Triple DES, RC4, raw textbook arithmetic and unauthenticated modes for modern protection. Never install a lab root in your system trust store. Downloaded keys are unencrypted. Report issues privately to the project maintainer with synthetic examples only.

// Retain only canonical public PEM in this tab. Reopening a certificate never establishes trust.
export function inventory(form, api, download, notice) {
  const box = document.createElement("div");
  box.className = "shelf";
  form.after(box);
  const get = (k) => form.elements.namedItem(k);
  const records = JSON.parse(sessionStorage.getItem("certificates") || "[]");
  const persist = () => {
    sessionStorage.setItem("certificates", JSON.stringify(records));
    render();
  };
  function render() {
    box.innerHTML =
      "<h3>Certificate inventory</h3><p>Public records stay in this tab. Loading a certificate clears the associated key. Import a matching practice key separately to sign.</p>";
    const clear = document.createElement("button");
    clear.textContent = "Clear inventory";
    clear.onclick = () => {
      records.length = 0;
      persist();
    };
    box.append(clear);
    records.forEach((r, i) => {
      const row = document.createElement("article"),
        label = document.createElement("b");
      label.textContent = r.slot + " · " + r.title;
      row.append(label, document.createElement("br"));
      const info = document.createElement("p");
      info.textContent = r.status || "Status unknown";
      row.append(info);
      function btn(text, fn) {
        const el = document.createElement("button");
        el.textContent = text;
        el.onclick = fn;
        row.append(el);
      }
      btn("Load", () => {
        if (r.slot === "authority")
          for (const k of [
            "intermediate",
            "intermediate key",
            "crl",
            "root crl",
          ])
            get(k).value = "";
        if (r.slot === "intermediate") get("crl").value = "";
        const key = get(
          r.slot === "certificate" ? "leaf key" : r.slot + " key",
        );
        if (key) key.value = "";
        get(r.slot).value = r.pem;
        get("action").value = r.slot === "certificate" ? "Inspect" : "Validate";
        form.onchange();
        notice("Loaded " + r.slot);
      });
      btn("PEM", () => download(r.pem, r.slot + ".pem"));
      btn("Remove", () => {
        records.splice(i, 1);
        persist();
      });
      box.append(row);
    });
  }
  for (const k of [
    "authority",
    "intermediate",
    "certificate",
    "authority key",
    "intermediate key",
    "leaf key",
    "csr",
    "crl",
    "root crl",
  ]) {
    const input = document.createElement("input");
    input.type = "file";
    input.accept = ".pem,.crt,.csr,.key,.crl";
    input.setAttribute("aria-label", "Import " + k);
    input.onchange = async () => {
      const f = input.files[0];
      if (!f) return;
      if (f.size > 65536) return notice("PEM limit is 64 KiB");
      get(k).value = await f.text();
      input.value = "";
      notice("Imported " + k);
    };
    get(k).parentElement.after(input);
  }
  render();
  return async (r, p) => {
    const slot = {
      "Create CA": "authority",
      "Create intermediate": "intermediate",
      "Self-sign": "certificate",
      Issue: "certificate",
      Inspect: "certificate",
      Revoke: "crl",
      "Revoke intermediate": "root crl",
    }[p.action];
    if (slot) {
      const pem = (
        p.action === "Inspect" ? p.certificate : r.fill[slot]
      ).trim();
      const type = slot.endsWith("crl") ? "X509 CRL" : "CERTIFICATE";
      const pattern = new RegExp(
        "^-----BEGIN " +
          type +
          "-----[A-Za-z0-9+/=\\r\\n]+-----END " +
          type +
          "-----$",
      );
      if (!pattern.test(pem) || records.some((x) => x.pem === pem)) return;
      const title =
        type === "CERTIFICATE"
          ? (
              await api("run", {
                name: "X.509",
                params: { action: "Inspect", certificate: pem },
                save: false,
              })
            ).steps
              .slice(1, 4)
              .join(" · ")
          : new Date().toLocaleString();
      records.unshift({ slot, pem, title });
      records.splice(32);
    }
    if (["Validate", "Revoke"].includes(p.action))
      for (const record of records)
        if (record.pem === p.certificate.trim())
          record.status =
            "Last check · " + (p.action === "Revoke" ? "Revoked" : r.output);
    persist();
  };
}

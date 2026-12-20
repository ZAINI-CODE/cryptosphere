export function rounds(host, { frames, mode }) {
  const box = document.createElement("section");
  box.className = "rounds";
  const aes = frames[0]["Expanded key"] !== undefined;
  const note = {
    ECB: "First data block, including padding where required.",
    CBC: "Encryption starts after XOR with the IV. Decryption ends before the IV XOR.",
    CTR: "The nonce and first counter produce a mask for both directions.",
    GCM: "The first payload counter is the nonce followed by 00000002. This trace excludes tag calculation.",
    OFB: "Encrypt the IV to produce the first mask.",
    CFB: "Encrypt the IV to produce the first mask.",
  };
  box.innerHTML = `<small>${mode} · first block</small><h3>${aes ? "AES state" : "DES Feistel network"}</h3><p>${note[mode]} ${aes ? "Read bytes down each column. The expanded key is the round key used in AddRoundKey." : "Each S-box produces one hex digit. The next right half is the old left half XOR P."} Practice keys are visible.</p>
 <div class="row"><button aria-label="Previous round">←</button><select aria-label="Choose round">${frames.map((f, i) => '<option value="' + i + '">' + (!aes && i === 0 ? "Initial permutation" : !aes && i === 17 ? "Final permutation" : "Round " + f.round) + "</option>").join("")}</select><button aria-label="Next round">→</button></div><div class="stages"></div>`;
  host.querySelector("h3").before(box);
  const select = box.querySelector("select"),
    [prev, next] = box.querySelectorAll("button");
  function render() {
    const i = select.selectedIndex;
    prev.disabled = i === 0;
    next.disabled = i === frames.length - 1;
    let prior = "";
    box.querySelector(".stages").innerHTML = Object.entries(frames[i])
      .slice(1)
      .map(([label, value]) => {
        const bytes = value.match(/../g);
        const html = aes
          ? '<div class="matrix">' +
            bytes
              .map((_, j) => {
                const k = (j % 4) * 4 + Math.floor(j / 4);
                return (
                  '<code class="' +
                  (prior && prior.slice(k * 2, k * 2 + 2) !== bytes[k]
                    ? "changed"
                    : "") +
                  '">' +
                  bytes[k] +
                  "</code>"
                );
              })
              .join("") +
            "</div>"
          : "<code>" + value + "</code>";
        if (label !== "Expanded key") prior = value;
        return "<div><b>" + label + "</b>" + html + "</div>";
      })
      .join("");
  }
  prev.onclick = () => {
    select.selectedIndex--;
    render();
  };
  next.onclick = () => {
    select.selectedIndex++;
    render();
  };
  select.onchange = render;
  render();
}

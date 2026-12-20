const pref = JSON.parse(localStorage.getItem("sphere") || "{}");
function apply() {
  document.documentElement.dataset.theme = pref.theme || "dark";
  document.documentElement.classList.toggle("still", !!pref.still);
}
apply();
window.onstorage = (e) => {
  if (e.key === "sphere") {
    Object.assign(pref, JSON.parse(e.newValue || "{}"));
    apply();
  }
};

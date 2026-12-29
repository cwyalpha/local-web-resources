// Inline this inside a <script data-editor> after #page-state, before app initialization.
// Snapshot the authored DOM once, never serialize live chart canvases or editor controls.
window.saveEditedHTML = (() => {
  const source = document.documentElement.cloneNode(true);
  source.querySelectorAll("[data-editor]").forEach(node => node.remove());
  const state = source.querySelector('script#page-state[type="application/json"]');
  if (!state) throw Error("Missing JSON #page-state");
  const title = source.querySelector("title");
  return (value, name = "edited.html") => {
    const data = JSON.stringify(value);
    if (data === undefined) throw Error("Missing state");
    state.textContent = data.replaceAll("<", "\\u003c");
    if (title && typeof value?.title === "string") title.textContent = value.title;
    const html = "<!doctype html>\n" + source.outerHTML;
    const url = URL.createObjectURL(new Blob([html], { type: "text/html;charset=utf-8" }));
    const a = document.createElement("a");
    a.download = name.replace(/[\\/:*?"<>|]/g, "_").replace(/\.html?$/i, "") + ".html";
    a.href = url;
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 30000);
  };
})();

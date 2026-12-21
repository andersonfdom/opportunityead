import { renderToString } from "react-dom/server";
import { App } from "./App";
import { loadBootstrap } from "./services/bootstrap";
import { buildMetadata } from "./services/seo";
export { loadBootstrap };
export { apiBase } from "./services/api";
import type { Bootstrap } from "./types";

function escaped(value: string) {
  return value.replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ]!,
  );
}

const json = (value: unknown) =>
  JSON.stringify(value)
    .replace(/</g, "\\u003c")
    .replace(/\u2028/g, "\\u2028")
    .replace(/\u2029/g, "\\u2029");

export function render(data: Bootstrap, origin: string) {
  const metadata = buildMetadata(data, origin);
  const head = `<title>${escaped(metadata.title + " — " + data.site.name)}</title><meta name="description" content="${escaped(metadata.description)}"><link rel="canonical" href="${escaped(metadata.canonical)}"><meta name="robots" content="${metadata.noindex ? "noindex,follow" : "index,follow"}"><meta property="og:title" content="${escaped(metadata.title)}"><meta property="og:description" content="${escaped(metadata.description)}"><meta property="og:url" content="${escaped(metadata.canonical)}"><meta property="og:type" content="${data.course ? "product" : "website"}">`;
  return {
    head:
      head +
      (metadata.structured
        ? '<script type="application/ld+json" data-opportunity-schema="true">' +
          json(metadata.structured) +
          "</script>"
        : ""),
    html: renderToString(<App data={data} />),
    bootstrap: "<script>window.__OPPORTUNITY__=" + json(data) + "</script>",
  };
}

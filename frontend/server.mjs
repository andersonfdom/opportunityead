/** Server-rendered React. Public data comes exclusively from the FastAPI service. */
import http from "node:http";
import https from "node:https";
import { createHmac } from "node:crypto";
import { isIP } from "node:net";
import { readFile, stat } from "node:fs/promises";
import { createReadStream, existsSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { loadEnvFile } from "node:process";
try {
  const preferred =
    process.env.OPPORTUNITY_ENV_FILE ||
    fileURLToPath(new URL("../backend/opportunityead.env", import.meta.url));
  loadEnvFile(
    existsSync(preferred)
      ? preferred
      : fileURLToPath(new URL("../.env", import.meta.url)),
  );
} catch (error) {
  if (error.code !== "ENOENT") throw error;
}
const root = fileURLToPath(new URL("./dist", import.meta.url));
const publicOrigin = process.env.PUBLIC_URL || "http://localhost:5173";
const port = Number(process.env.PORT || process.env.FRONTEND_PORT || 5173);
const { loadBootstrap, render } = await import("./dist/server/entry-server.js");
const internalOrigin = process.env.API_INTERNAL_URL || "http://127.0.0.1:8000";
const apiUrl = new URL("/api", internalOrigin).href.replace(/\/+$/, "");
const apiOrigin = new URL(apiUrl).origin;
const template = await readFile(path.join(root, "index.html"), "utf8");
const mime = {
  ".js": "text/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".png": "image/png",
  ".webp": "image/webp",
  ".svg": "image/svg+xml",
  ".ico": "image/x-icon",
  ".pdf": "application/pdf",
  ".mp4": "video/mp4",
  ".webm": "video/webm",
  ".woff2": "font/woff2",
};
function send(res, status, body, type = "text/html; charset=utf-8") {
  res.writeHead(status, {
    "Content-Type": type,
    "Cache-Control": "no-store",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "X-Frame-Options": "SAMEORIGIN",
  });
  res.end(body);
}
function redirect(res, to) {
  res.writeHead(301, { Location: to });
  res.end();
}
async function proxy(req, res, url) {
  const apiPath = ["/robots.txt", "/sitemap.xml"].includes(url.pathname)
    ? "/api" + url.pathname
    : url.pathname;
  const target = new URL(apiPath + url.search, apiOrigin);
  const headers = { ...req.headers, host: target.host };
  for (const key of [
    "forwarded",
    "x-forwarded-for",
    "x-forwarded-host",
    "x-forwarded-proto",
    "x-oe-client",
    "x-oe-client-signature",
  ])
    delete headers[key];
  let client = (req.socket.remoteAddress || "").replace(/^::ffff:/, "");
  const trusted = (process.env.TRUSTED_PROXY_IPS || "")
    .split(",")
    .map((v) => v.trim());
  const real = String(req.headers["x-real-ip"] || "");
  if (trusted.includes(client) && isIP(real)) client = real;
  if (isIP(client) && process.env.APP_SECRET) {
    headers["x-oe-client"] = client;
    headers["x-oe-client-signature"] = createHmac(
      "sha256",
      process.env.APP_SECRET,
    )
      .update("client:" + client)
      .digest("hex");
  }
  delete headers["x-real-ip"];
  const transport = target.protocol === "https:" ? https : http;
  const request = transport.request(
    target,
    { method: req.method, headers },
    (response) => {
      response.on("error", () => res.destroy());
      response.on("aborted", () => res.destroy());
      res.writeHead(response.statusCode, response.headers);
      response.pipe(res);
    },
  );
  request.setTimeout(30000, () => request.destroy(new Error("API timeout")));
  request.on("error", () => {
    if (!res.headersSent)
      send(
        res,
        503,
        '{"detail":"Serviço temporariamente indisponível."}',
        "application/json",
      );
    else res.end();
  });
  req.on("aborted", () => request.destroy());
  req.pipe(request);
}
const server = http.createServer(async (req, res) => {
  try {
    const url = new URL(req.url, publicOrigin);
    const pathname = decodeURIComponent(url.pathname);
    if (
      pathname === "/api" ||
      pathname.startsWith("/api/") ||
      ["/robots.txt", "/sitemap.xml"].includes(pathname)
    )
      return proxy(req, res, url);
    if (!["GET", "HEAD"].includes(req.method)) {
      send(res, 405, "Método não permitido.");
      return;
    }
    if (
      pathname.startsWith("/assets/") ||
      pathname.startsWith("/media/") ||
      pathname.startsWith("/theme/")
    ) {
      const isMedia = pathname.startsWith("/media/");
      const allowedRoot = isMedia
        ? path.resolve(
            process.env.MEDIA_DIR ||
              fileURLToPath(new URL("./public/media", import.meta.url)),
          )
        : path.join(root, pathname.split("/")[1]);
      const file = path.resolve(
        allowedRoot,
        pathname.split("/").slice(2).join("/"),
      );
      if (!file.startsWith(allowedRoot + path.sep)) {
        send(res, 404, "Arquivo não encontrado.");
        return;
      }
      try {
        const info = await stat(file);
        if (!info.isFile()) throw Error();
        res.writeHead(200, {
          "Content-Type":
            mime[path.extname(file)] || "application/octet-stream",
          "Content-Length": info.size,
          "X-Content-Type-Options": "nosniff",
          "Cache-Control": "public, max-age=3600",
        });
        if (req.method === "HEAD") res.end();
        else createReadStream(file).pipe(res);
      } catch {
        send(res, 404, "Arquivo não encontrado.");
      }
      return;
    }
    let legacyMissing = false;
    if (/^\/curso\/[^/]+\/$/.test(pathname)) {
      redirect(res, pathname.replace(/^\/curso\//, "/produto/"));
      return;
    }
    if (pathname === "/wp-login.php") {
      redirect(
        res,
        "/minha-conta/" +
          (url.searchParams.get("action") === "lostpassword"
            ? "?action=lostpassword"
            : ""),
      );
      return;
    }
    if (pathname === "/wp-admin" || pathname.startsWith("/wp-admin/")) {
      redirect(res, "/administracao/");
      return;
    }
    const legacy = url.searchParams.get("page_id") || url.searchParams.get("p");
    if (legacy && /^\d+$/.test(legacy)) {
      const response = await fetch(apiUrl + "/resolve?legacy_id=" + legacy);
      if (response.ok) {
        const value = await response.json();
        redirect(res, value.path);
        return;
      } else if (response.status === 404 || response.status === 422)
        legacyMissing = true;
      else throw Error("Legacy lookup unavailable");
    }
    if (url.searchParams.get("post_type") === "product") {
      redirect(res, "/cursos/");
      return;
    }
    const slug = url.searchParams.get("product");
    if (slug && /^[a-zA-Z0-9%-]+$/.test(slug)) {
      redirect(res, "/produto/" + slug + "/");
      return;
    }
    const category = url.searchParams.get("product_cat");
    if (category && /^[a-zA-Z0-9%-]+$/.test(category)) {
      redirect(res, "/categoria-curso/" + category + "/");
      return;
    }
    for (const [key, base] of [
      ["product_tag", "product-tag"],
      ["category_name", "category"],
      ["tag", "tag"],
    ]) {
      const value = url.searchParams.get(key);
      if (value && /^[a-zA-Z0-9%-]+$/.test(value)) {
        redirect(res, "/" + base + "/" + value + "/");
        return;
      }
    }
    const categoryId = url.searchParams.get("cat");
    if (categoryId && /^\d+$/.test(categoryId)) {
      const response = await fetch(apiUrl + "/categories");
      if (!response.ok) throw Error("Category lookup unavailable");
      const term = (await response.json()).find(
        (v) => v.kind === "category" && v.legacy_id === Number(categoryId),
      );
      if (term) {
        redirect(res, "/category/" + term.slug + "/");
        return;
      }
      legacyMissing = true;
    }
    if (!pathname.endsWith("/") && !path.extname(pathname)) {
      redirect(res, pathname + "/" + url.search);
      return;
    }
    const data = await loadBootstrap(pathname, url.search, apiUrl);
    if (legacyMissing) data.notFound = true;
    const rendered = render(data, publicOrigin);
    const html = template
      .replace(/<title>.*?<\/title>/, "")
      .replace("</head>", rendered.head + "</head>")
      .replace(
        '<div id="root"></div>',
        '<div id="root">' + rendered.html + "</div>" + rendered.bootstrap,
      );
    send(res, data.notFound ? 404 : 200, req.method === "HEAD" ? "" : html);
  } catch (error) {
    console.error("frontend_request_failed", error.name);
    send(
      res,
      503,
      '<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>Opportunity EAD</title><main><h1>Opportunity EAD</h1><p>Serviço temporariamente indisponível. Tente novamente em instantes.</p></main></html>',
    );
  }
});
server.listen(port, "127.0.0.1", () =>
  console.log("Opportunity EAD SSR: http://localhost:" + port),
);

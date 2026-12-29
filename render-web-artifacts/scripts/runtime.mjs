import { createReadStream, existsSync, statSync } from "node:fs";
import http from "node:http";
import path from "node:path";

export function browserPath(chromium) {
  if (process.env.BROWSER_PATH) return process.env.BROWSER_PATH;
  if (existsSync(chromium.executablePath())) return undefined;
  return [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/usr/bin/chromium", "/usr/bin/google-chrome",
    "C:/Program Files/Google/Chrome/Application/chrome.exe",
  ].find(p => existsSync(p));
}

export const DYNAMIC_PATH = "/__render_document__.html";
const MIME_TYPES = new Map([
  [".html", "text/html; charset=utf-8"],
  [".htm", "text/html; charset=utf-8"],
  [".css", "text/css; charset=utf-8"],
  [".js", "text/javascript; charset=utf-8"],
  [".mjs", "text/javascript; charset=utf-8"],
  [".json", "application/json; charset=utf-8"],
  [".svg", "image/svg+xml"],
  [".png", "image/png"],
  [".jpg", "image/jpeg"],
  [".jpeg", "image/jpeg"],
  [".gif", "image/gif"],
  [".avif", "image/avif"],
  [".glb", "model/gltf-binary"],
  [".gltf", "model/gltf+json"],
  [".webp", "image/webp"],
  [".ico", "image/x-icon"],
  [".woff", "font/woff"],
  [".woff2", "font/woff2"],
  [".ttf", "font/ttf"],
  [".otf", "font/otf"],
  [".wasm", "application/wasm"],
  [".pdf", "application/pdf"],
  [".map", "application/json; charset=utf-8"],
]);

export function createStaticServer(root, dynamicHtml) {
  const resolvedRoot = path.resolve(root);
  const rootPrefix = resolvedRoot.endsWith(path.sep) ? resolvedRoot : `${resolvedRoot}${path.sep}`;
  const server = http.createServer((request, response) => {
    try {
      const requestUrl = new URL(request.url ?? "/", "http://127.0.0.1");
      if (requestUrl.pathname === DYNAMIC_PATH && dynamicHtml !== undefined) {
        response.writeHead(200, {
          "Content-Type": "text/html; charset=utf-8",
          "Cache-Control": "no-store",
        });
        response.end(request.method === "HEAD" ? undefined : dynamicHtml);
        return;
      }

      let decoded;
      try {
        decoded = decodeURIComponent(requestUrl.pathname);
      } catch {
        response.writeHead(400);
        response.end("Bad request");
        return;
      }
      let candidate = path.resolve(resolvedRoot, `.${decoded}`);
      if (candidate !== resolvedRoot && !candidate.startsWith(rootPrefix)) {
        response.writeHead(403);
        response.end("Forbidden");
        return;
      }
      if (existsSync(candidate) && statSync(candidate).isDirectory()) {
        candidate = path.join(candidate, "index.html");
      }
      if (decoded === "/favicon.ico" && !existsSync(candidate)) {
        response.writeHead(204);
        response.end();
        return;
      }
      if (!existsSync(candidate) || !statSync(candidate).isFile()) {
        response.writeHead(404);
        response.end("Not found");
        return;
      }

      const contentType = MIME_TYPES.get(path.extname(candidate).toLowerCase())
        ?? "application/octet-stream";
      response.writeHead(200, {
        "Content-Type": contentType,
        "Cache-Control": "no-store",
      });
      if (request.method === "HEAD") response.end();
      else createReadStream(candidate).pipe(response);
    } catch (error) {
      response.writeHead(500);
      response.end(error.message);
    }
  });

  return new Promise((resolve, reject) => {
    server.once("error", reject);
    server.listen(0, "127.0.0.1", () => {
      const address = server.address();
      resolve({ server, origin: `http://127.0.0.1:${address.port}` });
    });
  });
}

export async function closeServer(server) {
  if (!server) return;
  await new Promise((resolve) => server.close(resolve));
}

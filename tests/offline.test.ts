import { readFileSync } from "node:fs";
import { runInNewContext } from "node:vm";
import { describe, expect, it } from "vitest";

// public/sw.js run on its own, with a cache and a network made of plain maps.
const root = new URL("..", import.meta.url).pathname;
const ORIGIN = "https://kidtropy.test";
type Reply = { type: string; body: string };

function worker(net: Record<string, Reply>) {
  const kept = new Map<string, string>();
  const on: Record<string, (e: unknown) => void> = {};
  const path = (r: string | { url: string }) => new URL(typeof r === "string" ? r : r.url, ORIGIN).pathname;
  // As the site answers: a file that is not there gets the page, and "200 OK".
  const fetch = async (r: string | { url: string }) => {
    const { type, body } = net[path(r)] ?? { type: "text/html; charset=utf-8", body: "the page" };
    return new Response(body, { headers: { "content-type": type } });
  };
  const put = async (r: string | { url: string }, res: Response) => void kept.set(path(r), await res.text());
  const cache = { put, add: async (r: string | { url: string }) => put(r, await fetch(r)) };
  const caches = {
    open: async () => cache,
    keys: async () => [],
    match: async (r: string | { url: string }) => (kept.has(path(r)) ? new Response(kept.get(path(r))) : undefined),
  };
  class Request {
    url: string;
    constructor(p: string) {
      this.url = new URL(p, ORIGIN).href;
    }
  }
  const self = { addEventListener: (n: string, f: (e: unknown) => void) => (on[n] = f), skipWaiting() {}, clients: { claim() {} } };
  runInNewContext(readFileSync(root + "public/sw.js", "utf8"), { self, caches, fetch, Request, Response, URL, location: { origin: ORIGIN } });
  const wait = async (name: string, event: object) => {
    let work: Promise<Response | void> = Promise.resolve();
    const take = (p: Promise<Response | void>) => void (work = p);
    on[name]?.({ ...event, waitUntil: take, respondWith: take });
    const out = await work;
    await new Promise((r) => setTimeout(r, 5));
    return out;
  };
  return { kept, install: () => wait("install", {}), get: (p: string) => wait("fetch", { request: { url: ORIGIN + p, method: "GET", mode: "no-cors" } }) };
}

describe("the service worker, while an update is going live", () => {
  const list = { type: "application/json", body: '["/","/clay/hat.webp","/clay/late.webp"]' };
  const page = { type: "text/html", body: "the page" };
  const hat = { type: "image/webp", body: "a hat" };

  it("keeps the page and the pictures that are there, and never the page in a picture's place", async () => {
    const w = worker({ "/": page, "/precache.json": list, "/clay/hat.webp": hat });
    await w.install();
    expect(Object.fromEntries(w.kept)).toEqual({ "/": "the page", "/clay/hat.webp": "a hat" });
  });

  it("asks again for a picture that was missing, and keeps it once it is there", async () => {
    const net: Record<string, Reply> = { "/": page };
    const w = worker(net);
    await w.get("/clay/late.webp");
    expect(w.kept.has("/clay/late.webp")).toBe(false);
    net["/clay/late.webp"] = { type: "image/webp", body: "a late one" };
    await w.get("/clay/late.webp");
    expect(w.kept.get("/clay/late.webp")).toBe("a late one");
  });
});

describe("what parents are promised", () => {
  it("the page tells Cloudflare to add nothing to it, its visitor counting included", () => {
    expect(readFileSync(root + "public/_headers", "utf8")).toMatch(/^\/\n {2}Cache-Control: public,.*no-transform$/m);
  });
});

"use strict";
// Service Worker: hält nur die App-Hülle vor. API-Daten werden NIE zwischengespeichert –
// ist der PC aus, zeigt die App „Bot ruht“ statt alter Zahlen.
const CACHE = "memebot-shell-v1";
const SHELL = ["/m/", "/m/static/app.css", "/m/static/app.js", "/manifest.webmanifest", "/m/static/icon-192.png"];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
    .then(() => self.clients.claim()));
});
self.addEventListener("fetch", (e) => {
  const url = new URL(e.request.url);
  if (e.request.method !== "GET" || url.origin !== location.origin || url.pathname.startsWith("/api/")) return;
  // Netz zuerst (Updates kommen sofort an), Hülle aus dem Cache nur, wenn der PC nicht erreichbar ist.
  e.respondWith(fetch(e.request).catch(() => caches.match(e.request).then((r) => r || caches.match("/m/"))));
});

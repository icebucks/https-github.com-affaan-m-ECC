// node run.js job.json  -> renders every frame of the job (skips existing files). job = {frames:[{set,state,cam,out,ao?}]}
const fs = require("fs"), path = require("path");
const { chromium } = require(require("child_process").execSync("npm root -g").toString().trim() + "/playwright");
const ROOT = __dirname;
const MIME = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json" };
(async () => {
  const job = JSON.parse(fs.readFileSync(process.argv[2]));
  const todo = job.frames.filter((f) => !fs.existsSync(f.out));
  console.log(`frames: ${job.frames.length}, to render: ${todo.length}`);
  if (!todo.length) return;
  const b = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on("console", (m) => { if (m.type() === "error") console.log("[page]", m.text()); });
  p.on("pageerror", (e) => console.log("[pageerror]", e.message));
  await p.route("http://local/**", (route) => {
    const f = path.join(ROOT, decodeURIComponent(new URL(route.request().url()).pathname));
    if (!fs.existsSync(f)) return route.fulfill({ status: 404, body: "" });
    route.fulfill({ status: 200, body: fs.readFileSync(f), headers: { "content-type": MIME[path.extname(f)] || "application/octet-stream" } });
  });
  await p.goto("http://local/index.html");
  await p.waitForFunction(() => window.ready === true, null, { timeout: 120000 });
  const t0 = Date.now(); let n = 0;
  for (const f of todo) {
    const url = await p.evaluate((f) => window.stage.frame(f), f);
    fs.mkdirSync(path.dirname(f.out), { recursive: true });
    fs.writeFileSync(f.out, Buffer.from(url.split(",")[1], "base64"));
    if (++n % 50 === 0) console.log(`${n}/${todo.length}  ${((Date.now() - t0) / n / 1000).toFixed(2)} s/frame`);
  }
  console.log(`done ${n} frames, ${((Date.now() - t0) / Math.max(1, n) / 1000).toFixed(2)} s/frame`);
  await b.close();
})();

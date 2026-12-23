#!/usr/bin/env node
/*
 * Record the profile's GIFs from the live sites, or cut them from a project's
 * own committed recording.
 *
 *   node tools/record_loops.mjs                 record every loop
 *   node tools/record_loops.mjs chord-press     record the named loops
 *   node tools/record_loops.mjs --list          name them
 *
 * AT=http://localhost:5173/... records one loop from a local copy of its site.
 *
 * Everything on screen is the running site. The script presses the same
 * controls a visitor would. The one thing it adds is a pointer, because a
 * headless browser does not draw one. Nothing is mocked, retouched or sped up;
 * docs/profile-maintenance.md records what each loop shows and when.
 *
 * Development only: needs Playwright with Chromium, ffmpeg and gifsicle on the
 * path. NODE_PATH="$(npm root -g)" finds a global Playwright.
 */
import { execFile } from "node:child_process";
import { mkdtemp, mkdir, rm, stat, writeFile } from "node:fs/promises";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { promisify } from "node:util";

const run = promisify(execFile);
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const OUT = path.join(ROOT, "assets", "motion");
const FPS = 10;
const log = (message) => process.env.VERBOSE && console.error(message);
const sleep = (ms) => new Promise((done) => setTimeout(done, ms));

const POINTER = `
  <svg xmlns="http://www.w3.org/2000/svg" width="26" height="26" viewBox="0 0 26 26">
    <path d="M5 2.5v18l4.7-4.3 3 6.9 3.3-1.4-3-6.8 6.5-.5z" fill="#fff" stroke="#111"
      stroke-width="1.6" stroke-linejoin="round"/>
  </svg>`;

/** Stop the page's clock. The margin covers a main thread busy with 3D. */
const freeze = async (page) =>
  page.clock.pauseAt(await page.evaluate(() => Date.now() + 60_000));

/** Drives one page and keeps timestamped frames of it. */
class Take {
  constructor(page, dir, { stepped = false } = {}) {
    Object.assign(this, { page, dir, stepped, frames: [], cuts: [], x: 0, y: 0, clock: 0 });
  }

  async placePointer(x, y) {
    Object.assign(this, { x, y });
    await this.page.evaluate(({ svg, x, y }) => {
      const el = document.createElement("div");
      el.id = "take-pointer";
      el.innerHTML = svg;
      el.style.cssText =
        "position:fixed;left:0;top:0;z-index:2147483647;pointer-events:none;" +
        "filter:drop-shadow(0 1px 2px rgba(0,0,0,.45))";
      document.documentElement.append(el);
      window.__point = (px, py, down) => {
        el.style.transform = `translate(${px - 5}px,${py - 2}px) scale(${down ? 0.82 : 1})`;
      };
      window.__point(x, y, false);
    }, { svg: POINTER, x, y });
    await this.page.mouse.move(x, y);
  }

  /** One frame. A stepped take advances the page's own clock by exactly a frame. */
  async shoot() {
    if (this.stepped) await this.page.clock.fastForward(1000 / FPS);
    const at = this.stepped ? (this.clock += 1000 / FPS) : performance.now();
    const file = path.join(this.dir, `${String(this.frames.length).padStart(4, "0")}.png`);
    await this.page.screenshot({ path: file, timeout: 60_000 });
    this.frames.push({ file, at });
    if (this.frames.length % 10 === 0) log(`${this.frames.length} frames`);
  }

  /**
   * Stop filming a stepped page, let it run on real time until something is
   * ready, then step `settle` seconds more so that a moving camera arrives.
   * What follows is a new scene, with its own palette.
   */
  async cut(ready, settle = 0) {
    await this.page.clock.resume();
    await ready();
    await freeze(this.page);
    for (let i = 0; i < settle * FPS; i += 1) await this.page.clock.fastForward(1000 / FPS);
    this.cuts.push(this.frames.length);
    log("cut");
  }

  async hold(seconds) {
    const n = Math.round(seconds * FPS);
    const start = performance.now();
    for (let i = 0; i < n; i += 1) {
      if (!this.stepped) {
        const behind = performance.now() - start;
        if (behind > seconds * 1000) return;
        await sleep(Math.max(0, (i * 1000) / FPS - behind));
      }
      await this.shoot();
    }
  }

  async glide(x, y, seconds = 0.7) {
    const from = { x: this.x, y: this.y };
    const n = Math.max(2, Math.round(seconds * FPS));
    for (let i = 1; i <= n; i += 1) {
      const t = i / n;
      const ease = t < 0.5 ? 2 * t * t : 1 - (-2 * t + 2) ** 2 / 2;
      this.x = from.x + (x - from.x) * ease;
      this.y = from.y + (y - from.y) * ease;
      await this.page.mouse.move(this.x, this.y);
      await this.page.evaluate(([px, py]) => window.__point(px, py, false), [this.x, this.y]);
      await this.shoot();
    }
  }

  async press(down) {
    await this.page.evaluate(([x, y, d]) => window.__point(x, y, d), [this.x, this.y, down]);
    await (down ? this.page.mouse.down() : this.page.mouse.up());
  }

  async glideTo(locator, seconds) {
    const box = await locator.boundingBox();
    await this.glide(box.x + box.width / 2, box.y + box.height / 2, seconds);
  }

  async click(locator, seconds) {
    await this.glideTo(locator, seconds);
    await this.press(true);
    await this.shoot();
    await this.press(false);
    await this.shoot();
  }
}

/**
 * Load a site, and start again on a new page if part of it was cut off. A site
 * that asks a scripted browser to prove itself has said no: stop, and record
 * a local copy with AT= instead.
 */
async function open(browser, url, { viewport, ready, stepped }) {
  for (let attempt = 1; attempt <= 6; attempt += 1) {
    const page = await browser.newPage({ viewport });
    if (stepped) await page.clock.install();
    let broken = 0;
    let refused = false;
    page.on("response", (r) => {
      if (r.headers()["x-vercel-mitigated"]) refused = true;
    });
    page.on("requestfailed", (r) => {
      if (["script", "stylesheet"].includes(r.resourceType())) broken += 1;
    });
    const there = await page.goto(url, { waitUntil: "load", timeout: 30_000 })
      .then(() => page.getByText(ready).first().waitFor({ state: "attached", timeout: 10_000 }))
      .then(() => sleep(500))
      .then(() => true, () => false);
    if (refused) throw new Error(`${url} refuses scripted browsers; record a local copy with AT=`);
    if (there && !broken) return page;
    log(`attempt ${attempt} was incomplete (${broken} files cut off); trying a new page`);
    await page.close();
  }
  throw new Error(`${url} did not load completely`);
}

const topAt = (page, selector, text, offset) =>
  page.evaluate(([s, t, o]) => {
    const el = [...document.querySelectorAll(s)].find((e) => e.textContent.includes(t));
    window.scrollTo({ top: el.getBoundingClientRect().top + window.scrollY - o, behavior: "instant" });
  }, [selector, text, offset]);

const PINE_GAP = "https://raw.githubusercontent.com/topherchris420/satellite-vision-scape";

export const LOOPS = {
  /* Cut from the project's committed recordings. */
  "pine-gap-mustang": {
    source: `${PINE_GAP}/69ff74288c3dbdee3a447fd6062a270b316a6ae3/docs/media/mustang-drive.mp4`,
    from: 9.5, seconds: 6.5, width: 640, colors: 112, lossy: 120, denoise: "3:2.2:6:4.5",
  },
  "pine-gap-crash": {
    source: `${PINE_GAP}/188e419c309a6d47ae1f16c6640e4a29a9efc57b/docs/media/proving/crash.mp4`,
    from: 5.4, seconds: 5.1, width: 560, colors: 96, lossy: 90, denoise: "2:1.5:4:3",
  },

  /* Recorded on the live sites. */
  // The studio dims itself mid-take on a slow machine, so ask for its light tier.
  "chord-press": {
    url: "https://mitpress.vercel.app/studio?tier=low", ready: "Play the Chord Press",
    viewport: { width: 1040, height: 650 }, width: 720, colors: 160, lossy: 80, denoise: "1:1:10:8",
    stepped: true,
    async take(t, page) {
      const button = (name) => page.locator("button", { hasText: name }).first();
      await t.placePointer(330, 560);
      await t.hold(1);
      await t.click(button("Play the Chord Press"));
      await t.cut(() => button("Pull a print").waitFor({ timeout: 60_000 }), 6);
      await t.hold(0.8);
      for (const note of ["E4", "G4", "C5"]) await t.click(button(note), 0.5);
      await t.hold(4);
    },
  },
  "humantouch-keep-may": {
    url: "https://ciaochris-humantouch.hf.space/?example=may", ready: "Keep original",
    viewport: { width: 960, height: 600 }, width: 800, colors: 96, lossy: 30, settle: 4000,
    async take(t, page) {
      await topAt(page, "h1", "A note to a customer", 16);
      await t.placePointer(470, 470);
      await t.hold(1.6);
      await t.click(page.locator("button", { hasText: "Keep original" }).first(), 1);
      await t.hold(1.6);
      await t.click(page.locator("button", { hasText: /^Final$/ }).first(), 1);
      await t.hold(2.4);
    },
  },
  "mannahatta-one-storm": {
    url: "https://phaseroot.vercel.app/", ready: "Change one thing",
    viewport: { width: 960, height: 560 }, width: 800, colors: 160, lossy: 40, settle: 3000,
    async take(t, page) {
      const share = page.locator("input[type=range]").first();
      await share.waitFor();
      await topAt(page, "h2", "Change one thing", 95);
      await sleep(1500);
      const track = await share.boundingBox();
      const y = track.y + track.height / 2;
      const at = (value) => track.x + 8 + ((value - 1) / 14) * (track.width - 16);
      await t.placePointer(420, 470);
      await t.hold(1);
      await t.glide(at(6), y, 0.8);
      await t.press(true);
      await t.glide(at(12), y, 1.4);
      await t.press(false);
      await t.hold(1.4);
      await t.click(page.locator("label", { hasText: "Permeable paving" }).first(), 0.9);
      await t.hold(2.4);
    },
  },
  "lop-nur-equal-meals": {
    url: "https://lop-nur-twin.vercel.app/collision-lab#study", ready: "83 → 83",
    viewport: { width: 960, height: 740 }, width: 800, colors: 64, lossy: 20, settle: 3000,
    async take(t, page) {
      const compare = page.locator("select").filter({ hasText: "Meals" });
      await compare.selectOption("meals");
      await topAt(page, "label", "Compare", 34);
      await sleep(800);
      await t.placePointer(560, 480);
      await t.hold(0.6);
      await t.glideTo(page.locator("tr", { hasText: "83 → 83" }).locator("td").nth(3), 0.9);
      await t.hold(1.6);
      await t.glideTo(compare, 0.9);
      // A headless browser cannot draw the native menu, so the choice is made for it.
      await compare.selectOption("insideS");
      await t.hold(0.9);
      await t.glideTo(page.locator("tr", { hasText: "83 → 83" }).locator("td").nth(1), 0.9);
      await t.hold(2.4);
    },
  },
  "ghostwheel-refusal": {
    url: "https://ghostwheel-one.vercel.app/", ready: "Open simulator",
    viewport: { width: 960, height: 760 }, width: 800, colors: 160, lossy: 30, settle: 2000,
    async take(t, page) {
      const button = (name) => page.locator("button", { hasText: name }).first();
      await button("Open simulator").click();
      await button("Enable controls").click();
      await page.getByLabel("Hide first-run walkthrough").click();
      await topAt(page, "h2", "Live simulation", 24);
      for (let i = 0; i < 12; i += 1) await page.getByLabel("Zoom in").click();
      const dismiss = page.getByLabel("Dismiss notification").first();
      if (await dismiss.isVisible()) await dismiss.click();
      await sleep(400);
      await t.placePointer(560, 640);
      await t.hold(0.4);
      await t.glideTo(button("Accelerate"), 0.5);
      await t.press(true);
      await t.hold(1.6);
      await page.keyboard.down("d");
      await t.hold(1.2);
      await page.keyboard.up("d");
      await t.hold(0.6);
      await t.press(false);
      await t.click(button("Run scenario"), 0.9);
      await t.hold(1.2);
      await t.click(dismiss, 0.7);
      await t.hold(2.4);
    },
  },
  "dna-fault-line": {
    url: "https://arpa-h.vercel.app/", ready: "Hear one base change",
    viewport: { width: 960, height: 700 }, width: 800, colors: 128, lossy: 40, settle: 3000,
    async take(t, page) {
      await page.locator("button", { hasText: "Hear one base change" }).first().click();
      await sleep(6000); // let the notice clear
      await topAt(page, "button", "Stop listening", 70);
      await sleep(600);
      await t.placePointer(560, 440);
      await t.hold(3);
      await t.click(page.locator("button", { hasText: "The letters" }).first(), 0.8);
      await t.hold(3.2);
    },
  },
};

/** One GIF from one or more scenes. Each input is a list of ffmpeg arguments. */
async function encode(inputs, name, { width, colors, lossy, denoise }) {
  const clean = denoise ? `,hqdn3d=${denoise}` : "";
  const filter =
    `fps=${FPS},scale=${width}:-2:flags=lanczos${clean},split[a][b];` +
    `[a]palettegen=max_colors=${colors}:stats_mode=full[p];` +
    "[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle";
  const dir = await mkdtemp(path.join(tmpdir(), "loop-"));
  const scenes = [];
  for (const args of inputs) {
    const scene = path.join(dir, `${scenes.length}.gif`);
    await run("ffmpeg", ["-v", "error", "-y", ...args, "-filter_complex", filter, scene]);
    scenes.push(scene);
  }
  await mkdir(OUT, { recursive: true });
  const target = path.join(OUT, `${name}.gif`);
  await run("gifsicle", ["-O3", `--lossy=${lossy}`, "--loopcount=forever", ...scenes, "-o", target])
    .catch((error) => {
      if (error.code !== 1) throw error; // gifsicle exits 1 for warnings
    });
  await rm(dir, { recursive: true, force: true });
  console.log(`${name}.gif  ${Math.round((await stat(target)).size / 1024)} KB`);
}

async function cut(name, loop) {
  const args = ["-ss", String(loop.from), "-t", String(loop.seconds), "-i", loop.source];
  await encode([args], name, loop);
}

async function record(name, loop, chromium) {
  const dir = await mkdtemp(path.join(tmpdir(), `take-${name}-`));
  const browser = await chromium.launch({
    args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
      "--ignore-gpu-blocklist", "--mute-audio"],
  });
  try {
    const page = await open(browser, process.env.AT ?? loop.url, loop);
    await sleep(loop.settle ?? 6000);
    log("loaded");
    const take = new Take(page, dir, loop);
    if (loop.stepped) await freeze(page);
    await loop.take(take, page);
    const starts = [0, ...take.cuts];
    const scenes = [];
    for (const [n, start] of starts.entries()) {
      const frames = take.frames.slice(start, starts[n + 1]);
      const seconds = (i) => (i + 1 < frames.length ? frames[i + 1].at - frames[i].at : 1000 / FPS) / 1000;
      const list = frames.map(({ file }, i) => `file '${file}'\nduration ${seconds(i).toFixed(4)}`);
      const script = path.join(dir, `scene-${n}.txt`);
      await writeFile(script, `${list.join("\n")}\nfile '${frames.at(-1).file}'\n`);
      scenes.push(["-f", "concat", "-safe", "0", "-i", script]);
    }
    await encode(scenes, name, loop);
  } finally {
    await browser.close();
    if (!process.env.KEEP_FRAMES) await rm(dir, { recursive: true, force: true });
  }
}

const wanted = process.argv.slice(2);
if (wanted.includes("--list")) {
  console.log(Object.keys(LOOPS).join("\n"));
} else {
  const unknown = wanted.filter((name) => !LOOPS[name]);
  if (unknown.length) throw new Error(`Unknown loop: ${unknown.join(", ")}`);
  const names = wanted.length ? wanted : Object.keys(LOOPS);
  const chromium = names.some((name) => LOOPS[name].url)
    ? createRequire(import.meta.url)("playwright").chromium
    : null;
  for (const name of names) {
    await (LOOPS[name].source ? cut(name, LOOPS[name]) : record(name, LOOPS[name], chromium));
  }
}

#!/usr/bin/env node
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";

const [, , inputJsonPath, outputDir] = process.argv;

if (!inputJsonPath || !outputDir) {
  console.error("Usage: node render.mjs <slides.json> <output_dir>");
  process.exit(1);
}

const { chromium } = await import("playwright");
const deck = JSON.parse(fs.readFileSync(inputJsonPath, "utf8"));
const brand = deck.brand || {};
const slides = deck.slides || [];
const total = slides.length;

fs.mkdirSync(outputDir, { recursive: true });

const templatePath = path.resolve(
  path.dirname(new URL(import.meta.url).pathname),
  "template.html"
);
const templateUrl = pathToFileURL(templatePath).href;

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1080, height: 1350 } });

for (let i = 0; i < slides.length; i++) {
  const slide = slides[i];
  const slideNum = slide.index ?? i + 1;
  await page.goto(templateUrl, { waitUntil: "load" });

  let screenshotDataUrl = "";
  if (slide.screenshot_path && fs.existsSync(slide.screenshot_path)) {
    const ext = path.extname(slide.screenshot_path).slice(1) || "png";
    const b64 = fs.readFileSync(slide.screenshot_path).toString("base64");
    screenshotDataUrl = `data:image/${ext};base64,${b64}`;
  }

  await page.evaluate(
    ({ brand, slide, slideNum, total, screenshotDataUrl }) => {
      const root = document.documentElement;
      if (brand.primary_teal) root.style.setProperty("--primary", brand.primary_teal);
      if (brand.accent_green) root.style.setProperty("--accent", brand.accent_green);
      if (brand.warm_amber) root.style.setProperty("--amber", brand.warm_amber);
      if (brand.warm_bg) root.style.setProperty("--bg", brand.warm_bg);

      document.getElementById("tag").textContent = slide.tag || "GUIDE";
      document.getElementById("counter").textContent = `${slideNum} / ${total}`;
      document.getElementById("headline").textContent = slide.headline || "";
      document.getElementById("body").textContent = slide.body || "";
      document.getElementById("brand").textContent = brand.name || "MemoCare";
      document.getElementById("footer").textContent = slide.footer || "Swipe ->";

      const visual = document.getElementById("visual");
      const img = document.getElementById("screenshot");
      if (screenshotDataUrl) {
        img.src = screenshotDataUrl;
      } else {
        visual.style.display = "none";
      }
    },
    { brand, slide, slideNum, total, screenshotDataUrl }
  );

  const outFile = path.join(outputDir, `slide_${slideNum}.png`);
  await page.screenshot({ path: outFile });
  console.log(`Rendered ${outFile}`);
}

await browser.close();

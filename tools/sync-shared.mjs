#!/usr/bin/env node
// 共通部品(ヘッダー・フッター・名前の文字)の見本を、原本から写す。
//   node tools/sync-shared.mjs          … 写す
//   node tools/sync-shared.mjs --check  … 写さず、ずれを報告する(ずれがあれば失敗)
// どちらも、マークの SVG(原本はこのリポジトリ)と corporate の写しが同じ形かも確かめる。
// 原本は corporate リポジトリの shared/。このリポジトリの隣に corporate と finscope を置いて実行する。
// 部品を直すときは corporate を直し、`npm run shared` で各サイトへ配ってから、ここで写す。
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const corporate = join(root, "../corporate");
const chromeOf = (repo) => join(root, "..", repo, "src/sakuolia/chrome.js");
const check = process.argv.includes("--check");

for (const f of [join(corporate, "shared/chrome.css"), chromeOf("corporate"), chromeOf("finscope")]) {
  if (!existsSync(f)) {
    console.error(`✗ 原本がありません: ${f}\n  corporate と finscope を、このリポジトリの隣に置いてください。`);
    process.exit(1);
  }
}

const shared = (f) => readFileSync(join(corporate, "shared", f), "utf8");
// ビルド済みの部品。package.json の type に左右されないよう、data: で読む
const load = async (repo) => import(`data:text/javascript,${encodeURIComponent(readFileSync(chromeOf(repo), "utf8"))}`);
const www = await load("corporate");
const finscope = await load("finscope");
const { WORKS, OTHERS } = await import(pathToFileURL(join(corporate, "shared/works.mjs")).href);

const NOTE = "corporate リポジトリの shared/ の写し。直接直さず、node tools/sync-shared.mjs で写し直すこと。";
const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/"/g, "&quot;");
const colored = (f, color) => shared(`logo/${f}.svg`).replaceAll("currentColor", color);

const files = {
  "shared/chrome.css": `/* ${NOTE} */\n${shared("chrome.css")}`,
  // <img> で置けるよう、色を決めた版にする。明面は共通ヘッダーと同じ朔の夜の紺、夜面は白
  "sakuolia-wordmark-navy.svg": colored("wordmark", "#002244"),
  "sakuolia-wordmark-white.svg": colored("wordmark", "#FFFFFF"),
};

const html = {
  header: `<header class="sk-bar"><div class="sk-bar-in"><a class="sk-brand" href="#top">${www.MARK}${www.NAME}</a>${finscope.MENU.replace(' aria-current="true"', "")}</div></header>`,
  footer: www.FOOTER,
  names: [{ id: "www", name: "SAKUOLIA" }, ...WORKS, ...OTHERS]
    .filter((w) => existsSync(join(corporate, `shared/logo/name-${w.id}.svg`)))
    .map((w) => `<li>${shared(`logo/name-${w.id}.svg`).trim().replace("<svg", `<svg class="sk-name" role="img" aria-label="${esc(w.name)}"`)}</li>`)
    .join("\n"),
};

const page = join(root, "design-system.html");
let next = readFileSync(page, "utf8");
for (const [name, body] of Object.entries(html)) {
  const re = new RegExp(`(<!-- shared:${name} -->)[\\s\\S]*?(<!-- /shared:${name} -->)`);
  if (!re.test(next)) throw new Error(`design-system.html に <!-- shared:${name} --> の目印がありません`);
  next = next.replace(re, (_, a, b) => `${a}\n${body}\n${b}`);
}
files["design-system.html"] = next;

// マークの原本はこのリポジトリ。corporate に置いた写しと、形(path)が同じかを確かめる。違えば人が直す
const shape = (text) => text.match(/ d="([^"]+)"/)?.[1];
const marks = { "sakuolia-moon": "src/moon.js", "sakuolia-moon-small": "shared/logo/moon.svg", "sakuolia-moon-tiny": "shared/logo/moon-tiny.svg" };
let differ = 0;
for (const [name, copy] of Object.entries(marks)) {
  const [navy, white, there] = [join(root, `${name}-navy.svg`), join(root, `${name}-white.svg`), join(corporate, copy)].map((f) => shape(readFileSync(f, "utf8")));
  if (navy && navy === white && navy === there) continue;
  differ++;
  console.error(`✗ マークの形が違います: ${name}-navy.svg / ${name}-white.svg / corporate の ${copy}`);
}

let stale = 0;
for (const [file, content] of Object.entries(files)) {
  const path = join(root, file);
  if (existsSync(path) && readFileSync(path, "utf8") === content) continue;
  stale++;
  console.log(`${check ? "ずれ" : "更新"}: ${file}`);
  if (check) continue;
  mkdirSync(dirname(path), { recursive: true });
  writeFileSync(path, content);
}
if (!stale && !differ) console.log("すべて最新です");
if (differ || (check && stale)) process.exit(1);

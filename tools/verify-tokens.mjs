#!/usr/bin/env node
// ================================================================
// SAKUOLIA tools/verify-tokens.mjs  v2.0
//
// tokens.css と tokens.json が同一の値を持つことを機械検証する。
// 依存パッケージなし（Node標準機能のみ）。
// 実行: node tools/verify-tokens.mjs   （リポジトリルートから）
// 終了コード: 成功 0 / 失敗 1
// ================================================================

import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import path from "node:path";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, "..");

const CSS_PATH = path.join(ROOT, "tokens.css");
const JSON_PATH = path.join(ROOT, "tokens.json");

let failures = 0;
let checks = 0;
const sections = []; // { title, results: [{ ok, label, detail }] }

function section(title) {
  const s = { title, results: [] };
  sections.push(s);
  return {
    check(label, ok, detail) {
      checks++;
      if (!ok) failures++;
      s.results.push({ ok, label, detail });
    },
  };
}

// ----------------------------------------------------------------
// 1. tokens.css の読み込みとカスタムプロパティ抽出
// ----------------------------------------------------------------
const cssRaw = readFileSync(CSS_PATH, "utf8");
const cssNoComments = cssRaw.replace(/\/\*[\s\S]*?\*\//g, "");

function extractProps(blockText) {
  const props = {};
  const re = /--([a-zA-Z0-9-]+)\s*:\s*([^;]+);/g;
  let m;
  while ((m = re.exec(blockText))) {
    props[m[1]] = m[2].trim();
  }
  return props;
}

function extractBlock(text, startRe) {
  const m = startRe.exec(text);
  if (!m) return null;
  return m[1];
}

const rootBlockText = extractBlock(cssNoComments, /:root\s*\{([^}]*)\}/);
if (!rootBlockText) {
  console.error("✗ tokens.css: :root ブロックが見つかりません。");
  process.exit(1);
}
const rootProps = extractProps(rootBlockText);

const nightBlockText = extractBlock(
  cssNoComments,
  /\[data-theme="night"\][^{]*\{([^}]*)\}/
);
if (!nightBlockText) {
  console.error('✗ tokens.css: [data-theme="night"] ブロックが見つかりません。');
  process.exit(1);
}
const nightOverrideProps = extractProps(nightBlockText);

const productProps = {}; // productName -> { accent: rawValue }
{
  const re = /\[data-product="([a-zA-Z0-9_-]+)"\]\s*\{([^}]*)\}/g;
  let m;
  while ((m = re.exec(cssNoComments))) {
    productProps[m[1]] = extractProps(m[2]);
  }
}

// var(--x) 参照を再帰的に解決する
function resolveCssValue(value, scope, depth = 0) {
  if (depth > 12) return value;
  return value.replace(/var\(--([a-zA-Z0-9-]+)\)/g, (whole, name) => {
    if (!(name in scope)) return whole;
    return resolveCssValue(scope[name], scope, depth + 1);
  });
}

const lightScope = { ...rootProps };
const nightScope = { ...rootProps, ...nightOverrideProps };

function cssLight(name) {
  if (!(name in lightScope)) return undefined;
  return resolveCssValue(lightScope[name], lightScope).trim();
}
function cssNight(name) {
  if (!(name in nightScope)) return undefined;
  return resolveCssValue(nightScope[name], nightScope).trim();
}
function cssProduct(product, name) {
  const p = productProps[product];
  if (!p || !(name in p)) return undefined;
  return resolveCssValue(p[name], lightScope).trim();
}

// ----------------------------------------------------------------
// 2. tokens.json の読み込みとエイリアス解決
// ----------------------------------------------------------------
const jsonRaw = readFileSync(JSON_PATH, "utf8");
const tokens = JSON.parse(jsonRaw);

function getNode(pathStr) {
  const parts = pathStr.split(".");
  let node = tokens;
  for (const p of parts) {
    if (node == null) return undefined;
    node = node[p];
  }
  return node;
}

function resolveAlias(value, depth = 0) {
  if (depth > 12) throw new Error("エイリアス解決が深すぎます: " + value);
  if (typeof value === "string") {
    const m = value.match(/^\{([^}]+)\}$/);
    if (m) {
      const node = getNode(m[1]);
      if (node === undefined || node.$value === undefined) {
        throw new Error("未解決のエイリアス: " + value);
      }
      return resolveAlias(node.$value, depth + 1);
    }
  }
  return value;
}

function jsonValue(pathStr) {
  const node = getNode(pathStr);
  if (node === undefined || node.$value === undefined) {
    return undefined;
  }
  return resolveAlias(node.$value);
}

// ----------------------------------------------------------------
// 3. 比較ユーティリティ
// ----------------------------------------------------------------
function normSpace(s) {
  return String(s).replace(/\s+/g, " ").trim();
}

function strEq(a, b) {
  return normSpace(a) === normSpace(b);
}

function numEq(a, b, eps = 1e-6) {
  return Math.abs(Number(a) - Number(b)) < eps;
}

function parseFontStack(cssValue) {
  return cssValue
    .split(",")
    .map((s) => s.trim())
    .map((s) => s.replace(/^["']|["']$/g, ""));
}

function arrEq(a, b) {
  if (a.length !== b.length) return false;
  return a.every((v, i) => v === b[i]);
}

function parseCubicBezier(cssValue) {
  const m = cssValue.match(/cubic-bezier\(([^)]+)\)/);
  if (!m) return null;
  return m[1].split(",").map((s) => parseFloat(s.trim()));
}

function numArrEq(a, b, eps = 1e-6) {
  if (!a || !b || a.length !== b.length) return false;
  return a.every((v, i) => Math.abs(v - b[i]) < eps);
}

function normLen(v) {
  return /^0(px|em|rem|%)?$/.test(String(v).trim()) ? "0" : String(v).trim();
}

function composeShadow(shadowObj) {
  const parts = [normLen(shadowObj.offsetX), normLen(shadowObj.offsetY), normLen(shadowObj.blur)];
  if (shadowObj.spread && normLen(shadowObj.spread) !== "0") {
    parts.push(normLen(shadowObj.spread));
  }
  parts.push(shadowObj.color);
  return normSpace(parts.join(" "));
}

// ----------------------------------------------------------------
// 4. カラー・タイポグラフィ等の同値性検証
// ----------------------------------------------------------------

// --- (A) ブランドパレット8色 ---
{
  const s = section("(A) ブランドパレット 8色");
  const brand = [
    "saku-night",
    "shinya",
    "tsukikage",
    "moon-silver",
    "gekko",
    "getsurin",
    "hagane",
    "yakikomi",
  ];
  for (const name of brand) {
    const cssV = cssLight(name);
    const jsonV = jsonValue(`color.brand.${name}`);
    s.check(
      `--${name} / color.brand.${name}`,
      strEq(cssV, jsonV),
      `css=${cssV} json=${jsonV}`
    );
  }
}

// --- (B) 支色6色 ---
{
  const s = section("(B) 支色 6色");
  const support = ["yoizumi", "hakubo", "tangetsu", "geppaku", "usuzuki", "yoiyami"];
  for (const name of support) {
    const cssV = cssLight(name);
    const jsonV = jsonValue(`color.support.${name}`);
    s.check(
      `--${name} / color.support.${name}`,
      strEq(cssV, jsonV),
      `css=${cssV} json=${jsonV}`
    );
  }
}

// --- (B2) 実装色9色 ---
{
  const s = section("(B2) 実装色 9色");
  for (const name of ["yofuke", "ai", "furugane", "akarigane", "hibi", "kogashi", "tokiwa", "wakaba", "kinari"]) {
    const cssV = cssLight(name);
    const jsonV = jsonValue(`color.site.${name}`);
    s.check(`--${name} / color.site.${name}`, strEq(cssV, jsonV), `css=${cssV} json=${jsonV}`);
  }
}

// --- (C) セマンティック（明面） ---
{
  const s = section("(C) セマンティックトークン（明面 light）");
  const map = {
    bg: "bg",
    surface: "surface",
    text: "text",
    "text-muted": "text-muted",
    line: "line",
    link: "link",
    accent: "accent",
    "accent-text": "accent-text",
    "focus-ring-color": "focus-ring",
  };
  for (const [cssName, jsonKey] of Object.entries(map)) {
    const cssV = cssLight(cssName);
    const jsonV = jsonValue(`color.semantic.light.${jsonKey}`);
    s.check(
      `--${cssName} / color.semantic.light.${jsonKey}`,
      strEq(cssV, jsonV),
      `css=${cssV} json=${jsonV}`
    );
  }
}

// --- (D) セマンティック（夜面上書き） ---
{
  const s = section("(D) セマンティックトークン（夜面 night 上書き）");
  const map = {
    bg: "bg",
    surface: "surface",
    text: "text",
    "text-muted": "text-muted",
    line: "line",
    link: "link",
    "accent-text": "accent-text",
    "focus-ring-color": "focus-ring",
  };
  for (const [cssName, jsonKey] of Object.entries(map)) {
    const cssV = cssNight(cssName);
    const jsonV = jsonValue(`color.semantic.night.${jsonKey}`);
    s.check(
      `--${cssName} / color.semantic.night.${jsonKey}`,
      strEq(cssV, jsonV),
      `css=${cssV} json=${jsonV}`
    );
  }
}

// --- (E) プロダクトアクセント（装飾・明面・夜面） ---
{
  const s = section("(E) プロダクトアクセント 5サイト×3");
  const products = ["corporate", "photograph", "finscope", "hizuke", "zenith"];
  const names = { accent: "product-accent", "accent-on-light": "product-accent-on-light", "accent-on-night": "product-accent-on-night" };
  for (const p of products) {
    for (const [cssName, jsonKey] of Object.entries(names)) {
      const cssV = cssProduct(p, cssName);
      const jsonV = jsonValue(`color.${jsonKey}.${p}`);
      s.check(
        `[data-product="${p}"] --${cssName} / color.${jsonKey}.${p}`,
        cssV !== undefined && strEq(cssV, jsonV),
        `css=${cssV} json=${jsonV}`
      );
    }
    // 文字に使う色なので、明面は白地、夜面は夜面のカード地で AA を満たすこと
    const onLight = contrastRatio(cssProduct(p, "accent-on-light"), cssLight("surface"));
    const onNight = contrastRatio(cssProduct(p, "accent-on-night"), cssNight("surface"));
    s.check(`${p}: --accent-on-light が白地で 4.5:1 以上`, onLight >= 4.5, `実測 ${onLight.toFixed(2)}:1`);
    s.check(`${p}: --accent-on-night が夜面のカード地で 4.5:1 以上`, onNight >= 4.5, `実測 ${onNight.toFixed(2)}:1`);
  }
}

// --- (F) 書体スタック ---
{
  const s = section("(F) 書体スタック（font.family）");
  const map = {
    "font-display": "display",
    "font-body": "body",
    "font-data": "data",
    "font-logotype": "logotype",
    "font-text": "text",
    "font-ui": "ui",
  };
  for (const [cssName, jsonKey] of Object.entries(map)) {
    const cssV = cssLight(cssName);
    const cssArr = parseFontStack(cssV);
    const jsonArr = jsonValue(`font.family.${jsonKey}`);
    s.check(
      `--${cssName} / font.family.${jsonKey}`,
      arrEq(cssArr, jsonArr),
      `css=${JSON.stringify(cssArr)} json=${JSON.stringify(jsonArr)}`
    );
  }
}

// --- (G) 字間 tracking（3） ---
{
  const s = section("(G) 字間（font.tracking）");
  const map = {
    "tracking-brand": "brand",
    "tracking-wide": "wide",
    "tracking-display": "display",
  };
  for (const [cssName, jsonKey] of Object.entries(map)) {
    const cssV = cssLight(cssName);
    const jsonV = jsonValue(`font.tracking.${jsonKey}`);
    s.check(
      `--${cssName} / font.tracking.${jsonKey}`,
      strEq(cssV, jsonV),
      `css=${cssV} json=${jsonV}`
    );
  }
}

// --- (H) 行間 leading（2） ---
{
  const s = section("(H) 行間（font.leading）");
  const map = { "leading-body": "body", "leading-tight": "tight" };
  for (const [cssName, jsonKey] of Object.entries(map)) {
    const cssV = cssLight(cssName);
    const jsonV = jsonValue(`font.leading.${jsonKey}`);
    s.check(
      `--${cssName} / font.leading.${jsonKey}`,
      numEq(parseFloat(cssV), jsonV),
      `css=${cssV} json=${jsonV}`
    );
  }
}

// --- (I) タイプスケール 2xs..4xl（9） ---
{
  const s = section("(I) タイプスケール（font.scale 2xs..4xl）");
  const scales = ["2xs", "xs", "sm", "md", "lg", "xl", "2xl", "3xl", "4xl"];
  for (const name of scales) {
    const cssV = cssLight(`fs-${name}`);
    const jsonV = jsonValue(`font.scale.${name}`);
    s.check(`--fs-${name} / font.scale.${name}`, strEq(cssV, jsonV), `css=${cssV} json=${jsonV}`);
  }
}

// --- (J) fs-display の clamp() 分解 vs display-min/max/vw ---
{
  const s = section("(J) 流動タイプスケール（--fs-display の clamp() 分解）");
  const cssV = cssLight("fs-display");
  const m = cssV.match(/clamp\(\s*([^,]+),\s*([^,]+),\s*([^)]+)\)/);
  if (!m) {
    s.check("--fs-display の clamp() 解析", false, `css=${cssV} が clamp() 形式ではありません`);
  } else {
    const [, minPart, vwPart, maxPart] = m.map((x) => x.trim());
    const jsonMin = jsonValue("font.scale.display-min");
    const jsonMax = jsonValue("font.scale.display-max");
    const jsonVw = jsonValue("font.scale.display-vw");
    const vwNum = parseFloat(vwPart.replace(/vw$/, ""));
    s.check(
      "clamp() 最小値 / font.scale.display-min",
      strEq(minPart, jsonMin),
      `css=${minPart} json=${jsonMin}`
    );
    s.check(
      "clamp() 最大値 / font.scale.display-max",
      strEq(maxPart, jsonMax),
      `css=${maxPart} json=${jsonMax}`
    );
    s.check(
      "clamp() 流動項係数(vw) / font.scale.display-vw",
      numEq(vwNum, jsonVw),
      `css=${vwNum} json=${jsonVw}`
    );
  }
}

// --- (K) スペース 1..8 + 幅・高さ（11） ---
{
  const s = section("(K) スペース（space 1..8 + container）");
  for (let i = 1; i <= 8; i++) {
    const cssV = cssLight(`sp-${i}`);
    const jsonV = jsonValue(`space.${i}`);
    s.check(`--sp-${i} / space.${i}`, strEq(cssV, jsonV), `css=${cssV} json=${jsonV}`);
  }
  for (const name of ["container", "container-wide", "header-h"]) {
    const cssV = cssLight(name);
    const jsonV = jsonValue(`space.${name}`);
    s.check(`--${name} / space.${name}`, strEq(cssV, jsonV), `css=${cssV} json=${jsonV}`);
  }
}

// --- (L) 角丸（radius）3 ---
{
  const s = section("(L) 角丸（radius）");
  const map = { radius: "default", "radius-lg": "lg", "radius-pill": "pill" };
  for (const [cssName, jsonKey] of Object.entries(map)) {
    const cssV = cssLight(cssName);
    const jsonV = jsonValue(`radius.${jsonKey}`);
    s.check(`--${cssName} / radius.${jsonKey}`, strEq(cssV, jsonV), `css=${cssV} json=${jsonV}`);
  }
}

// --- (M) モーション時間（duration）3 ---
{
  const s = section("(M) モーション時間（motion.duration）");
  const map = { "dur-fast": "duration-fast", dur: "duration", "dur-slow": "duration-slow" };
  for (const [cssName, jsonKey] of Object.entries(map)) {
    const cssV = cssLight(cssName);
    const jsonV = jsonValue(`motion.${jsonKey}`);
    s.check(`--${cssName} / motion.${jsonKey}`, strEq(cssV, jsonV), `css=${cssV} json=${jsonV}`);
  }
}

// --- (N) イージング cubic-bezier ---
{
  const s = section("(N) イージング（motion.ease）");
  const cssV = cssLight("ease");
  const cssArr = parseCubicBezier(cssV);
  const jsonArr = jsonValue("motion.ease");
  s.check(
    "--ease / motion.ease",
    numArrEq(cssArr, jsonArr),
    `css=${JSON.stringify(cssArr)} json=${JSON.stringify(jsonArr)}`
  );
}

// --- (O) シャドウ moon/night ---
{
  const s = section("(O) シャドウ（shadow.moon / shadow.night）");
  const map = { "shadow-moon": "moon", "shadow-night": "night" };
  for (const [cssName, jsonKey] of Object.entries(map)) {
    const cssV = normSpace(cssLight(cssName));
    const jsonObj = getNode(`shadow.${jsonKey}`).$value;
    const composed = composeShadow(jsonObj);
    s.check(`--${cssName} / shadow.${jsonKey}`, strEq(cssV, composed), `css=${cssV} json合成=${composed}`);
  }
}

// ----------------------------------------------------------------
// 5. WCAG コントラスト検証（実測値のハードコード表）
// ----------------------------------------------------------------
function hexToRgb(hex) {
  const h = hex.replace("#", "");
  const full = h.length === 3 ? h.split("").map((c) => c + c).join("") : h;
  const n = parseInt(full, 16);
  return { r: (n >> 16) & 255, g: (n >> 8) & 255, b: n & 255 };
}

function relLuminance({ r, g, b }) {
  const chan = (c) => {
    const cs = c / 255;
    return cs <= 0.03928 ? cs / 12.92 : Math.pow((cs + 0.055) / 1.055, 2.4);
  };
  const R = chan(r);
  const G = chan(g);
  const B = chan(b);
  return 0.2126 * R + 0.7152 * G + 0.0722 * B;
}

function contrastRatio(hex1, hex2) {
  const L1 = relLuminance(hexToRgb(hex1));
  const L2 = relLuminance(hexToRgb(hex2));
  const [lighter, darker] = L1 >= L2 ? [L1, L2] : [L2, L1];
  return (lighter + 0.05) / (darker + 0.05);
}

{
  const s = section("(P) WCAG コントラスト — テキスト");
  const pairs = [
    ["#1B2233", "#FFFFFF", 7],
    ["#1B2233", "#F5F7FB", 7],
    ["#5A6478", "#FFFFFF", 4.5],
    ["#5A6478", "#F5F7FB", 4.5],
    ["#46608C", "#FFFFFF", 4.5],
    ["#46608C", "#F5F7FB", 4.5],
    ["#FFFFFF", "#3A4160", 7],
    ["#E8ECF5", "#0B1220", 7],
    ["#9AA5BD", "#0B1220", 7],
    ["#9AA5BD", "#131C30", 4.5],
    ["#C9D2E3", "#0B1220", 7],
    ["#C7A96B", "#0B1220", 7],
    ["#D96A20", "#0B1220", 4.5],
    ["#D96A20", "#FFFFFF", 3],
    ["#003366", "#FFFFFF", 7],
    ["#003366", "#F5F7FB", 7],
    ["#002244", "#FFFFFF", 7],
    ["#8C6F3D", "#FFFFFF", 4.5],
    ["#B05C08", "#FFFFFF", 4.5],
    ["#E3CB98", "#002244", 7],
    ["#E3CB98", "#0B1220", 7],
    ["#C9D2E3", "#002244", 7],
    ["#9AA5BD", "#002244", 4.5],
    ["#00463C", "#FFFFFF", 7],
    ["#00463C", "#F3F0E6", 7],
    ["#E6F5C8", "#00463C", 7],
    ["#F3F0E6", "#00463C", 7],
  ];
  const EPS = 0.005;
  for (const [fg, bg, min] of pairs) {
    const ratio = contrastRatio(fg, bg);
    s.check(
      `${fg} on ${bg} ≥ ${min}:1`,
      ratio >= min - EPS,
      `実測 ${ratio.toFixed(2)}:1`
    );
  }
}

{
  const s = section("(Q) WCAG コントラスト — 非テキスト（フォーカスリング等 3:1）");
  const pairs = [
    ["#46608C", "#F5F7FB", 3],
    ["#46608C", "#FFFFFF", 3],
    ["#C7A96B", "#0B1220", 3],
    ["#C7A96B", "#131C30", 3],
  ];
  const EPS = 0.005;
  for (const [fg, bg, min] of pairs) {
    const ratio = contrastRatio(fg, bg);
    s.check(
      `${fg} on ${bg} ≥ ${min}:1`,
      ratio >= min - EPS,
      `実測 ${ratio.toFixed(2)}:1`
    );
  }
}

// ----------------------------------------------------------------
// 6. 結果表示
// ----------------------------------------------------------------
console.log("");
console.log("SAKUOLIA tokens.css ⇔ tokens.json 検証 (verify-tokens.mjs)");
console.log("================================================================");

for (const s of sections) {
  const sectionFail = s.results.filter((r) => !r.ok).length;
  const mark = sectionFail === 0 ? "✓" : "✗";
  console.log(`\n${mark} ${s.title} (${s.results.length - sectionFail}/${s.results.length})`);
  for (const r of s.results) {
    if (!r.ok) {
      console.log(`   ✗ ${r.label} — ${r.detail}`);
    }
  }
}

console.log("");
console.log("----------------------------------------------------------------");
console.log(`検査項目: ${checks}件 / 失敗: ${failures}件`);
if (failures === 0) {
  console.log("PASS — tokens.css と tokens.json は同値です。");
  process.exit(0);
} else {
  console.log("FAIL — 不一致または基準未達の項目があります。");
  process.exit(1);
}

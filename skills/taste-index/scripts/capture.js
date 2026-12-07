#!/usr/bin/env node
// Taste Index page capture, for when no browser tool is at hand. Needs Node and Playwright
// (npm i -D playwright && npx playwright install chromium). Only run it on URLs the person said yes to.
//
//   node capture.js <url or file:// page>... --out <folder> [--width 1440] [--timeout 30000]
//
// For each URL it opens the page in a fresh headless browser (no cookies, never signed in), scrolls to the
// bottom and back so lazy sections load, runs read_page.js, and writes page-N.json (the measurement) and
// shot-N.png (the first 6000 px of the page). It stops at a login wall, a bot check or an error page and
// says so, and never tries to get around one. A summary goes to stdout as JSON:
//   {"pages": [{"url", "ok", "json", "png", "reason"}]}
// Exit code 0 when at least one page was captured, 1 when none were, 2 for bad arguments or no Playwright.
const fs = require('fs');
const path = require('path');

function args(argv) {
  const out = { urls: [], out: null, width: 1440, timeout: 30000 };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--out') out.out = argv[++i];
    else if (a === '--width') out.width = parseInt(argv[++i], 10) || 1440;
    else if (a === '--timeout') out.timeout = parseInt(argv[++i], 10) || 30000;
    else if (/^(https?|file):\/\//i.test(a)) out.urls.push(a);
    else { console.error(`Not a URL: ${a}. Give full addresses that start with https://`); process.exit(2); }
  }
  if (!out.urls.length || !out.out) { console.error('Usage: node capture.js <url>... --out <folder>'); process.exit(2); }
  return out;
}

// A page that is a wall, not the site: the person has to open it themselves.
const WALL = /(captcha|verify you are human|are you a robot|access denied|attention required|just a moment|enable javascript and cookies|sign in to continue|log in to continue)/i;

// Browser errors in words a person can act on.
function plain(msg) {
  const map = [[/ERR_NAME_NOT_RESOLVED/, 'no such site: check the address'],
    [/ERR_TUNNEL_CONNECTION_FAILED|ERR_PROXY/, 'the network here blocked the site (a proxy or firewall); open it in your own browser and give a capture or a screenshot'],
    [/ERR_INTERNET_DISCONNECTED|ERR_NETWORK_CHANGED/, 'no internet connection'],
    [/ERR_CONNECTION_REFUSED|ERR_CONNECTION_RESET|ERR_CONNECTION_CLOSED/, 'the site refused the connection'],
    [/ERR_CERT|SSL/, 'the browser could not verify the site\'s certificate'],
    [/Timeout|timed out/i, 'the page took too long to load'],
    [/ERR_FILE_NOT_FOUND/, 'no such file']];
  for (const [re, words] of map) if (re.test(msg)) return words;
  return msg;
}

async function main() {
  const o = args(process.argv.slice(2));
  let chromium;
  try { ({ chromium } = require('playwright')); } catch (_) {
    console.error('Playwright is not installed here. Use a browser tool with read_page.js, or: npm i -D playwright && npx playwright install chromium');
    process.exit(2);
  }
  fs.mkdirSync(o.out, { recursive: true });
  const reader = fs.readFileSync(path.join(__dirname, 'read_page.js'), 'utf8');
  let browser;
  // behind a proxy (HTTPS_PROXY), the browser has to be told; Playwright doesn't read the variable itself
  const px = process.env.HTTPS_PROXY || process.env.https_proxy || process.env.HTTP_PROXY || process.env.http_proxy;
  const launch = {};
  if (px) {
    try {
      const u = new URL(px);
      launch.proxy = { server: `${u.protocol}//${u.host}`, bypass: process.env.NO_PROXY || process.env.no_proxy || undefined };
      if (u.username) Object.assign(launch.proxy, { username: decodeURIComponent(u.username), password: decodeURIComponent(u.password) });
    } catch (_) { /* not a URL: go without */ }
  }
  try { browser = await chromium.launch(launch); } catch (e) {
    console.error('The browser would not start: ' + String(e.message || e).split('\n')[0] + '. Try: npx playwright install chromium');
    process.exit(2);
  }
  const pages = [];
  for (let i = 0; i < o.urls.length; i++) {
    const url = o.urls[i], n = i + 1, rec = { url, ok: false, json: null, png: null, reason: null };
    const ctx = await browser.newContext({ viewport: { width: o.width, height: 900 }, deviceScaleFactor: 1 });
    const page = await ctx.newPage();
    try {
      const res = await page.goto(url, { waitUntil: 'domcontentloaded', timeout: o.timeout });
      await page.waitForLoadState('networkidle', { timeout: Math.min(o.timeout, 10000) }).catch(() => {});
      const status = res ? res.status() : 0;
      const title = await page.title().catch(() => '');
      const text = await page.evaluate(() => (document.body && document.body.innerText || '').slice(0, 3000)).catch(() => '');
      if (status >= 400) throw new Error(`the server answered ${status}`);
      if (WALL.test(title + ' ' + text.slice(0, 600))) throw new Error('a login wall or bot check is in the way; open the page yourself and give a screenshot or a capture');
      // scroll down and back so lazy sections and entrance animations load
      await page.evaluate(async () => {
        const step = Math.max(400, window.innerHeight * 0.8), end = Math.min(document.documentElement.scrollHeight, 30000);
        for (let y = 0; y < end; y += step) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 120)); }
        window.scrollTo(0, 0); await new Promise(r => setTimeout(r, 400));
      });
      const raw = await page.evaluate(reader);
      const data = typeof raw === 'string' ? JSON.parse(raw) : raw;
      if (!data || !data.values) throw new Error('read_page.js returned nothing; the page may draw everything in a canvas');
      rec.json = path.join(o.out, `page-${n}.json`);
      fs.writeFileSync(rec.json, JSON.stringify(data, null, 1));
      rec.png = path.join(o.out, `shot-${n}.png`);
      const h = Math.min(6000, await page.evaluate(() => document.documentElement.scrollHeight));
      await page.screenshot({ path: rec.png, clip: { x: 0, y: 0, width: o.width, height: Math.max(900, h) }, fullPage: true });
      rec.ok = true;
    } catch (e) {
      rec.reason = plain(String(e.message || e).split('\n')[0].replace(/^page\.goto: /, ''));
    }
    pages.push(rec);
    await ctx.close();
  }
  await browser.close();
  console.log(JSON.stringify({ pages }, null, 1));
  process.exit(pages.some(p => p.ok) ? 0 : 1);
}

main().catch(e => { console.error(String(e && e.message || e)); process.exit(1); });

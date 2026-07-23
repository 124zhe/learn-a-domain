#!/usr/bin/env node
const fs = require('fs');
const path = require('path');
const { pathToFileURL } = require('url');
const { chromium } = require('playwright');

const files = process.argv.slice(2).map(item => path.resolve(item));
if (!files.length) {
  console.error('Usage: node visual_check.cjs <index.html> [index.html ...]');
  process.exit(2);
}

const edge = 'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe';
const output = path.resolve(process.cwd(), 'output', 'playwright');
fs.mkdirSync(output, { recursive: true });

(async () => {
  const options = { headless: true };
  if (fs.existsSync(edge)) options.executablePath = edge;
  const browser = await chromium.launch(options);
  const results = [];
  for (const file of files) {
    const stem = path.basename(path.dirname(file)) + '-' + path.basename(file, '.html');
    for (const viewport of [{ name: 'desktop', width: 1440, height: 900 }, { name: 'mobile', width: 390, height: 844 }]) {
      const context = await browser.newContext({ viewport });
      const page = await context.newPage();
      const errors = [];
      page.on('pageerror', error => errors.push(error.message));
      await page.goto(pathToFileURL(file).href, { waitUntil: 'load' });
      const base = await page.evaluate(() => ({
        scrollWidth: document.documentElement.scrollWidth,
        clientWidth: document.documentElement.clientWidth,
        modules: document.querySelectorAll('.mm-module-node').length,
        topics: document.querySelectorAll('.mm-topic-node').length,
        mapScrollWidth: document.querySelector('.mindmap-viewport')?.scrollWidth || 0,
        mapClientWidth: document.querySelector('.mindmap-viewport')?.clientWidth || 0
      }));
      if (base.scrollWidth > base.clientWidth + 1) throw new Error(`${stem} ${viewport.name} 横向溢出`);
      if (!base.modules || !base.topics) throw new Error(`${stem} ${viewport.name} 缺少地图内容`);
      await page.locator('[data-open]').first().click();
      if (!(await page.locator('.detail').isVisible())) throw new Error(`${stem} ${viewport.name} 知识点详情无法打开`);
      await page.locator('[data-view="route"]').click();
      if (!(await page.locator('#routeView').isVisible())) throw new Error(`${stem} ${viewport.name} 目标路径无法打开`);
      if (!(await page.locator('.route-step').count())) throw new Error(`${stem} ${viewport.name} 目标路径为空`);
      const routeButton = await page.locator('#routeTab').evaluate(element => ({
        text: element.textContent.trim(),
        color: getComputedStyle(element).color,
        width: element.getBoundingClientRect().width
      }));
      if (!routeButton.text) throw new Error(`${stem} ${viewport.name} 路径标签文字为空`);
      await page.screenshot({ path: path.join(output, `${stem}-${viewport.name}.png`), fullPage: true });
      if (errors.length) throw new Error(`${stem} ${viewport.name} 页面脚本错误: ${errors.join('; ')}`);
      results.push({ file, viewport: viewport.name, ...base, routeButton, errors });
      await context.close();
    }
  }
  await browser.close();
  console.log(JSON.stringify(results, null, 2));
})().catch(error => {
  console.error(error);
  process.exit(1);
});

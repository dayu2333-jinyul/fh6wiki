// E2E test: simulate user switching languages and verify DOM updates
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const BASE = 'http://localhost:8766';
const PAGES = [
  'index.html',
  'cars.html',
  'map.html',
  'beginner-guide.html',
  'compare.html',
  'guides.html',
  'contact.html',
  'privacy-policy.html',
  'download.html',
  'requirements.html',
  'faq.html',
  'tools.html',
];

const LANGS = [
  { code: 'zh', flag: '🇨🇳', label: '简体中文' },
  { code: 'ja', flag: '🇯🇵', label: '日本語' },
  { code: 'ko', flag: '🇰🇷', label: '한국어' },
  { code: 'de', flag: '🇩🇪', label: 'Deutsch' },
  { code: 'es', flag: '🇪🇸', label: 'Español' },
  { code: 'fr', flag: '🇫🇷', label: 'Français' },
  { code: 'pt', flag: '🇧🇷', label: 'Português' },
];

function sleep(ms) { return new Promise(r => setTimeout(r, ms)); }

(async () => {
  const browser = await chromium.launch({ headless: true });
  const results = [];
  let totalChecks = 0;
  let passedChecks = 0;

  for (const pageName of PAGES) {
    const url = `${BASE}/${pageName}`;
    console.log(`\n📄 ${pageName}`);

    const context = await browser.newContext();
    const page = await context.newPage();

    try {
      await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 10000 });
      await page.waitForSelector('[data-i18n]', { timeout: 5000 });

      // Grab initial English texts from key elements
      const enTexts = await page.evaluate(() => {
        const els = document.querySelectorAll('[data-i18n]');
        const map = {};
        els.forEach(el => {
          if (el.children.length === 0 && el.textContent.trim()) {
            const key = el.getAttribute('data-i18n');
            map[key] = el.textContent.trim();
          }
        });
        return map;
      });

      const enKeys = Object.keys(enTexts).length;
      console.log(`  en: ${enKeys} text-bearing i18n elements`);

      // Test switching to each language
      for (const lang of LANGS) {
        // Open language dropdown
        const toggle = await page.$('.lang-toggle');
        if (!toggle) {
          console.log(`  ❌ ${lang.code}: no lang-toggle found`);
          continue;
        }
        await toggle.click();
        await sleep(300);

        // Click the language option
        const option = await page.$(`.lang-option[data-lang="${lang.code}"]`);
        if (!option) {
          console.log(`  ❌ ${lang.code}: no lang-option for ${lang.code}`);
          await page.locator('.lang-dropdown').first().evaluate(el => el.classList.remove('open'));
          continue;
        }
        await option.click();
        await sleep(500);  // Wait for XHR + DOM update

        // Verify the button label updated
        const flag = await page.$eval('#langFlag', el => el.textContent);
        const label = await page.$eval('#langLabel', el => el.textContent);

        if (flag !== lang.flag || label !== lang.label) {
          console.log(`  ⚠️ ${lang.code}: button shows ${flag} ${label}, expected ${lang.flag} ${lang.label}`);
        }

        // Verify document.lang attribute
        const docLang = await page.evaluate(() => document.documentElement.lang);
        if (docLang !== lang.code) {
          console.log(`  ⚠️ ${lang.code}: document.lang=${docLang}`);
        }

        // Sample check: pick 5 elements that SHOULD change and verify they did
        const changedKeys = Object.keys(enTexts).filter(k => {
          // Language labels stay same, they show language name in that language
          if (k.startsWith('lang_')) return false;
          // Proper nouns
          const noChangeKeys = ['dl_xbox_heading','dl_ps5_heading','dl_steam_heading','dl_pc_heading',
            'index_dl_xbox_title','index_dl_ps5_title','index_dl_pc_title',
            'compare_th_fh5','compare_th_fh6','spec_label_directx',
            'index_fact_platforms_val','index_fact_cars_val',
            'map_barn_th_num','map_stunt_th_num'];
          if (noChangeKeys.includes(k)) return false;
          return true;
        });

        // Sample up to 10 keys to check
        const sampleKeys = changedKeys.slice(0, 10);
        let changedCount = 0;
        let sameCount = 0;

        for (const key of sampleKeys) {
          const currentText = await page.evaluate((k) => {
            const el = document.querySelector(`[data-i18n="${k}"]`);
            if (el && el.children.length === 0) return el.textContent.trim();
            return null;
          }, key);

          if (currentText === null) continue;

          totalChecks++;
          if (currentText !== enTexts[key]) {
            changedCount++;
            passedChecks++;
          } else {
            sameCount++;
          }
        }

        const rate = sampleKeys.length > 0 ? Math.round((changedCount / sampleKeys.length) * 100) : 0;
        const icon = rate >= 50 ? '✅' : rate > 0 ? '⚠️' : '❌';
        console.log(`  ${icon} ${lang.code}: ${changedCount}/${sampleKeys.length} texts changed (${rate}%), flag=${flag} label=${label}`);
        results.push({ page: pageName, lang: lang.code, changedCount, total: sampleKeys.length, rate });
      }

    } catch (err) {
      console.log(`  ❌ Error: ${err.message}`);
      results.push({ page: pageName, error: err.message });
    } finally {
      await context.close();
    }
  }

  // Summary
  console.log('\n' + '='.repeat(60));
  console.log('SUMMARY');
  console.log('='.repeat(60));

  const pageResults = {};
  for (const r of results) {
    if (!pageResults[r.page]) pageResults[r.page] = [];
    pageResults[r.page].push(r);
  }

  for (const [page, langResults] of Object.entries(pageResults)) {
    const errors = langResults.filter(r => r.error).length;
    const successLangs = langResults.filter(r => r.rate >= 50);
    const partialLangs = langResults.filter(r => r.rate > 0 && r.rate < 50);
    const failLangs = langResults.filter(r => r.rate === 0);

    if (errors > 0) {
      console.log(`❌ ${page}: ${errors} errors`);
    } else if (failLangs.length > 0) {
      console.log(`❌ ${page}: ${failLangs.map(r=>r.lang).join(',')} failed (0% change)`);
    } else if (partialLangs.length > 0) {
      console.log(`⚠️ ${page}: ${partialLangs.map(r=>`${r.lang}(${r.rate}%)`).join(',')} partial`);
    } else {
      console.log(`✅ ${page}: all ${successLangs.length} languages OK`);
    }
  }

  console.log(`\nPassed: ${passedChecks}/${totalChecks} text-change checks`);
  console.log(`Total: ${totalChecks} element checks across ${results.length} page-language combinations`);

  await browser.close();
})();

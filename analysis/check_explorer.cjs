// Optional offline UI regression checks. Requires Playwright and a local Chromium browser.
const assert = require("node:assert/strict");
const path = require("node:path");
const { pathToFileURL } = require("node:url");
const { chromium } = require("playwright");

async function check(page) {
  const errors = [];
  page.on("pageerror", error => errors.push(error.message));
  page.on("requestfailed", request => errors.push(request.url()));
  page.on("request", request => {
    if (/^https?:/.test(request.url())) errors.push("Unexpected network dependency: " + request.url());
  });
  page.setDefaultTimeout(5000);
  await page.goto(pathToFileURL(path.resolve(__dirname,"../docs/index.html")).href);
  await page.evaluate(() => document.fonts.ready);
  assert.ok(await page.evaluate(() => document.fonts.check("80px Anton") && document.fonts.check('16px "DM Sans"')));
  const text = selector => page.locator(selector).innerText();
  const click = selector => page.locator(selector).click();
  const ranks = () => page.locator(".series strong").allTextContents();
  const deltas = () => page.locator("#rates strong").evaluateAll(nodes=>nodes.map(n=>n.firstChild.textContent));
  assert.deepEqual(await ranks(), ["#4","#11"]);
  assert.deepEqual(await deltas(), ["+3.39","−3.27","−0.34"]);
  assert.deepEqual(await page.locator("#phase-counts b").allTextContents(), ["2 / 6","4 / 6"]);
  if (process.argv.includes("--preview")) {
    await page.setViewportSize({width:1120,height:900});
    await page.emulateMedia({media:"print"});
    await page.waitForFunction(()=>document.querySelector("#chart").clientHeight===265);
    await page.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(done))));
    const {y} = await page.locator("#findings").boundingBox();
    await page.screenshot({path:path.resolve(__dirname,"../outputs/matchday.png"),
      clip:{x:0,y:0,width:1120,height:Math.floor(y)}});
    await page.emulateMedia({media:"screen"});
  }
  await click('[data-depth="20"]');
  assert.equal(await text(".status strong"), "Both lists");
  await click('[data-example="0"]');
  assert.deepEqual(await ranks(), ["#2","#12"]);
  await click('[data-example="1"]');
  assert.deepEqual(await ranks(), ["#50","—"]);
  assert.equal(await text(".status strong"), "Türkiye only");
  await click('[data-depth="pair_min"]');
  assert.equal(await text(".status strong"), "Neither list");
  await click('[data-example="2"]');
  await click("#compare summary");
  await page.focus('#matrix button[aria-pressed=true]');
  await page.keyboard.press("ArrowDown");
  await page.keyboard.press("Enter");
  assert.equal(await page.inputValue("#city"), "Izmir");
  await page.keyboard.press("ArrowRight");
  assert.match(await text(".interval"), /21:30/);
  await click(".rank-table summary");
  await page.waitForSelector("#times tbody tr");
  assert.equal(await page.locator("tbody tr").count(),12);

  // Independently decode every displayed outcome from ranks in the export.
  const checked = await page.evaluate(() => {
    const data = window.MATCH_DATA;
    let count = 0;
    const fixture = document.querySelector("#fixture");
    for (const f of data.fixtures) {
      fixture.value = f.id;
      fixture.dispatchEvent(new Event("change"));
      for (const depth of ["10","20","full","pair_min"]) {
        document.querySelector('[data-depth="'+depth+'"]').click();
        const cells = document.querySelectorAll("#matrix button");
        if (cells.length !== 144) throw Error("Matrix size");
        for (const node of cells) {
          const s = f.series[node.dataset.city][node.dataset.slot];
          let expected = "excluded";
          if (Array.isArray(s)) {
            const k = {full:Infinity, pair_min:Math.min(s[2],s[3])}[depth] ?? +depth;
            const flag = Number(!!s[0] && s[0]<=k) + 2*Number(!!s[1] && s[1]<=k);
            expected = ["neither","country_only","city_only","both"][flag];
          }
          if (!node.classList.contains(expected)) throw Error("Matrix mismatch for " + f.id);
          count++;
        }
      }
    }
    return count;
  });
  assert.equal(checked,12096);
  await page.selectOption("#fixture","234982");
  assert.equal(await page.locator(".empty-plot").isVisible(),true);
  await page.selectOption("#fixture","2037607");
  assert.match(await text("#times"),/Next day/);
  await click("#spelling button:last-child");
  assert.deepEqual(await deltas(),["+4.03","−2.63","+0.30"]);
  await click("#tr");
  assert.deepEqual(await deltas(),["+4,03","−2,63","+0,30"]);
  assert.match(await text("#times"),/Ertesi gün/);
  await click('[data-example="2"]');
  assert.equal(await text(".status strong"), "Yalnız Türkiye");

  for (const width of [320,375,430,620,768,820,1024,1366,1920]) {
    await page.setViewportSize({width,height:840});
    for (const language of ["en","tr"]) {
      await click("#"+language);
      const overflow = await page.evaluate(async()=>{
        await document.fonts.ready;
        await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
        return document.documentElement.scrollWidth-window.innerWidth;
      });
      assert.equal(overflow,0,language+" at "+width);
    }
    if (width===375) {
      await click(".menu");
      assert.equal(await page.evaluate(()=>document.activeElement.hash),"#overview");
      await page.keyboard.press("Escape");
      assert.equal(await page.getAttribute(".menu","aria-expanded"),"false");
    }
  }
  assert.deepEqual(errors,[]);
  console.log(checked+" matrix cells verified. Both languages, nine widths, keyboard navigation and offline assets passed.");
}

(async()=>{
  const browser = await chromium.launch({channel:process.env.BROWSER_CHANNEL || "chrome",headless:true});
  try {
    await check(await browser.newPage({reducedMotion:"reduce",offline:true}));
  } finally {
    await browser.close();
  }
})().catch(error=>{console.error(error);process.exitCode=1;});

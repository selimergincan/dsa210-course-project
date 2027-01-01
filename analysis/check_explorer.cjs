// Optional offline UI regression checks. Requires Playwright and a local Chromium browser.
const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const path = require("node:path");
const { pathToFileURL } = require("node:url");
const { chromium } = require("playwright");
// The audited files have no embedded commas, quoted fields or multiline values.
function report(file) {
  const csv=readFileSync(path.resolve(__dirname,"../outputs",file),"utf8").trim().split(/\r?\n/);
  const header=csv.shift().split(",");
  return csv.map(line=>{
    const row=line.split(",");
    assert.equal(row.length,header.length);
    return Object.fromEntries(header.map((key,index)=>[key,row[index]]));
  });
}

function assertPrimarySummary(summary,lang) {
  const primary=report("depth_contrasts.csv").find(row=>row.measure==="10");
  const values=[primary.mean_change_pp,primary.ci95_low_pp,primary.ci95_high_pp];
  assert.deepEqual(summary.match(/[+−]\d+[.,]\d{2}/g),values.map(raw=>{
    const n=Number(raw);
    return (n<0?"−":"+")+Math.abs(n).toFixed(2).replace(".",lang==="tr"?",":".");
  }));
  assert.match(summary,lang==="tr"?/düşüş de olası/:/decline is also plausible/);
}

const explorerUrl=process.env.EXPLORER_URL || pathToFileURL(path.resolve(__dirname,"../docs/index.html")).href;

async function checkWithoutScripts(page) {
  await page.goto(explorerUrl);
  assert.ok(await page.locator("#primary-summary").isVisible());
  assertPrimarySummary(await page.locator("#primary-summary").innerText(),"en");
  const reports=page.locator(".reports a:visible");
  assert.deepEqual(await reports.evaluateAll(links=>links.map(a=>a.href.split("/").pop())),
    ["README.md","PROJE_PROTOKOLU.md"]);
  assert.equal(await page.locator("button:visible").count(),0);
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  await page.close();
}

async function checkPrimarySummary(page) {
  assert.ok(await page.locator(".reports").isHidden());
  const link=page.locator(".primary-summary a");
  assert.equal(await link.getAttribute("href"),"#findings");
  for(const lang of ["tr","en"]) {
    await page.locator("#"+lang).click();
    assertPrimarySummary(await page.locator("#primary-summary").innerText(),lang);
    await link.focus();
    await page.keyboard.press("Enter");
    await page.waitForURL(/#findings$/);
    const target=await page.locator("#findings h2").boundingBox();
    const header=await page.locator("header").boundingBox();
    assert.ok(target.y>=header.y+header.height-1 && target.y<page.viewportSize().height);
    await page.locator(".brand").click();
    await page.waitForURL(/#overview$/);
  }
}

async function checkZeroOverlap(page) {
  const rows=report("zero_overlap_summary.csv").filter(r=>r.side==="match" && r.phase==="post");
  const zero=rows.find(r=>r.zero==="1");
  const total=rows.reduce((sum,r)=>sum+Number(r.snapshots),0);
  const example=report("headline_pairs.csv").find(r=>r.fixture_id==="234962" && r.city==="Istanbul" && r.bin==="6");
  const section=page.locator("#city-zero");
  page.setDefaultTimeout(5000);
  await page.goto(explorerUrl+"#city-zero");
  await page.evaluate(()=>document.fonts.ready);
  await section.locator("p").first().waitFor();
  assert.ok((await section.boundingBox()).y<page.viewportSize().height);
  for (const lang of ["en","tr"]) {
    await page.locator("#"+lang).click();
    const contents=await section.innerText();
    const time=example.city_time_trt.slice(0,5).replace(":",lang==="tr"?".":":");
    for(const value of [zero.snapshots,total,zero.national_topics,zero.below_local,time]) {
      assert.ok(contents.includes(value),String(value));
    }
    await section.locator("button").click();
    assert.deepEqual(await page.locator(".series strong").allTextContents(),
      ["#"+example.national_rank,"#"+example.city_rank]);
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  }
  await page.locator('.benchmark-note a[href="#city-evenings"]').click();
  await page.locator("#city-evenings table").waitFor();
  await page.close();
}

async function checkTimes(page) {
  page.setDefaultTimeout(6000);
  const errors=[];
  page.on("pageerror",e=>errors.push(e.message));
  const series=report("clock_sweep.csv"), evening=report("city_half_hours.csv");
  const blocks=report("city_blocks.csv"), parts=report("visibility_parts.csv");
  const text=selector=>page.locator(selector).innerText();
  await page.goto(explorerUrl+"#clock-check");
  await page.waitForSelector("#clock-check[open] #clock-plot svg");
  await page.evaluate(()=>document.fonts.ready);
  const steps=await page.evaluate(()=>window.MATCH_CLOCK.steps);
  const ordered=series.map(r=>+r.fixed_change_pp).sort((a,b)=>a-b);
  const median=(ordered[899]+ordered[900])/2;
  let j=0;
  for (let t=0;t<1800;t++) {
    if(j+1<steps.length && steps[j+1][0]<=t) j++;
    const r=series[t];
    assert.deepEqual(steps[j].slice(1),["fixed_pre_pct","fixed_post_pct","fixed_change_pp",
      "free_pre_pct","free_post_pct","free_change_pp","free_pre_n","free_post_n","free_cities"].map(k=>+r[k]));
  }
  const checkPlot=async sel=>{
    await page.waitForFunction(sel=>{
      const plot=document.querySelector(sel),s=plot.querySelector("svg");
      return s && Math.abs(s.getBoundingClientRect().width-plot.clientWidth)<1 &&
        Math.abs(s.viewBox.baseVal.width-plot.clientWidth)<1;
    },sel);
    const good=await page.locator(sel+" svg").evaluate(svg=>{
      const box=svg.getBoundingClientRect();
      const ticks=[...svg.querySelectorAll("text")].map(el=>el.getBoundingClientRect());
      const bottom=ticks.filter(b=>b.y>box.bottom-26);
      return box.height>=180 && bottom.length>=5 &&
        bottom.every((b,i)=>!i || bottom[i-1].right+2<=b.left) &&
        ticks.every(b=>b.x>=box.x-2 && b.right<=box.right+2) &&
        document.documentElement.scrollWidth<=innerWidth;
    });
    assert.ok(good,sel+" tick spacing at "+page.viewportSize().width);
  };
  for (const width of [320,360,460,550,820,1366]) {
    await page.setViewportSize({width,height:830});
    for(const lang of ["tr","en"]) {
      await page.locator("#"+lang).click();
      const value=n=>Number(n).toFixed(2).replace(".",lang==="tr"?",":".");
      const caption=await text("#clock-caption");
      for (const v of [ordered[0],median,series[900].fixed_change_pp,ordered.at(-1)])
        assert.ok(caption.includes("+"+value(v)),`Missing ${v} in ${lang} timing note`);
      await checkPlot("#clock-plot");
      for(const second of [300,1500,900]) {
        await page.locator('[data-second="'+second+'"]').click();
        const r=series[second];
        const s=await text("#clock-readout");
        assert.ok(s.includes("+"+value(r.fixed_change_pp)) && s.includes("+"+value(r.free_change_pp)));
        assert.equal(await page.inputValue("#clock-target"),String(second));
      }
      await page.focus("#clock-target");
      await page.keyboard.press("End");
      assert.match(await text("#clock-readout"),/29:59/);
      await page.keyboard.press("Home");
      await page.keyboard.press("ArrowRight");
      assert.match(await text("#clock-readout"),/00:01/);
      const split=await page.locator("#weighted-split").textContent();
      for (const term of parts) assert.ok(split.includes(value(Math.abs(term.contribution_pp))));
    }
  }
  await page.goto(explorerUrl+"#city-evenings");
  await page.waitForSelector("#city-evenings[open] #evening-plot svg");
  if (process.argv.includes("--evening-preview") || process.argv.includes("--preview")) {
    await page.setViewportSize({width:1120,height:900});
    await page.locator("#evening-profile").screenshot({path:path.resolve(__dirname,"../outputs/evening-profile.png"),
      style:"header{visibility:hidden}#evening-length{display:none}#evening-note{font-size:0}#evening-note:after{content:'Minutes from kickoff. Coverage varies from 18 to 20 games. Each game has equal weight.';font-size:14px}"});
  }
  for (const width of [320,360,460,550,820,1366]) {
    await page.setViewportSize({width,height:850});
    const lang=width===360 || width===550 || width===1366 ? "en" : "tr";
    await page.locator("#"+lang).click();
    for (const [idx,table] of [[0,evening],[1,blocks]]) {
      await page.locator("#evening-length button").nth(idx).click();
      await checkPlot("#evening-plot");
      const buttons=page.locator("#evening-plot button");
      assert.equal(await buttons.count(),table.length);
      await buttons.first().click();
      for(const [i,row] of table.entries()) {
        if(i) await page.keyboard.press("ArrowRight");
        const current=await text("#evening-readout");
        assert.equal(await buttons.nth(i).getAttribute("aria-pressed"),"true");
        for(const value of [row.match_gap,row.comparison_gap]) {
          assert.ok(current.includes(Number(value).toFixed(2).replace(".",lang==="tr"?",":".")));
        }
        assert.ok(current.includes(row.games) && current.includes(row.pairs));
      }
      await page.keyboard.press("Home");
      assert.equal(await buttons.first().getAttribute("aria-pressed"),"true");
      await page.keyboard.press("End");
      assert.equal(await buttons.last().getAttribute("aria-pressed"),"true");
    }
  }
  await page.goto(explorerUrl+"#visibility");
  await page.waitForSelector("#visibility[open] #weighted-split");
  assert.deepEqual(errors,[]);
  console.log("Both clock series at 1,800 seconds, 12 half hours, four evening blocks, labels and keyboard passed.");
  await page.close();
}

async function checkCityEvenings(page) {
  const [main,removed]=report("city_evening_summary.csv");
  const section=page.locator("#city-evenings");
  await section.locator("summary").click();
  for(const tr of [true,false]) {
    await page.locator(tr?"#tr":"#en").click();
    const format=n=>Number(n).toFixed(2).replace(".",tr?",":".");
    const expected=["match","comparison"].flatMap(side=>
      ["pre","post","change"].map(phase=>"+"+format(main[side+"_"+phase])));
    assert.deepEqual(await section.locator("td").allTextContents(),expected);
    const text=await section.innerText();
    for (const value of [main.contrast,main.lower,main.upper,removed.contrast]) {
      assert.ok(text.includes(format(value)),value);
    }
    assert.ok(text.includes(main.dates));
  }
  await section.locator("summary").click();
}

async function checkClubs(page) {
  const rows=report("../extension/comparison.csv");
  const entries=report("../extension/entry.csv");
  const shared=entries.find(r=>r.sample==="without_FB" && r.rule==="shared_equal_game");
  const context=report("../extension/context.csv");
  const near=context.find(r=>r.measure==="neighbours");
  const paired=context.find(r=>r.measure==="label_minus_neighbours");
  const broad=context.find(r=>r.measure==="label_minus_all_others");
  const area=page.locator("#other-clubs");
  for (const tr of [true,false]) {
    await page.locator(tr?"#tr":"#en").click();
    const overview=await page.locator(".hero p").textContent();
    for(const term of ["21","53","100",tr?"üç saat":"three hours from kickoff"]) {
      assert.ok(overview.includes(term),term);
    }
    const baseGap=(+rows[0].gap_pp).toFixed(2).replace(".",tr?",":".");
    assert.match(await area.locator("#clubs-title").innerText(),tr?/İstanbul diğer şehirlerden/:/İstanbul compare with other cities/);
    const description=await area.locator(".wrap > div:first-child p").first().innerText();
    for (const term of [rows[0].games,rows[0].starts,tr?"üç saatte":"three hours from kickoff"]) {
      assert.ok(description.includes(term),term);
    }
    assert.ok((await area.locator(".club-check h3").innerText()).includes(baseGap));
    assert.ok((await area.locator(".wrap > div:first-child p").last().textContent()).includes(baseGap));
    const text=await area.locator("#club-context").textContent();
    for(const value of [near.gap_pp,paired.gap_pp,paired.lower_pp,paired.upper_pp,broad.gap_pp]) {
      const number=(+value).toFixed(2).replace("-","−").replace(".",tr?",":".");
      assert.ok(text.includes(number),number);
    }
    for(const next of [true,false]) {
      const control=area.locator(next?"#club-next":"#club-now");
      await control.focus();
      await page.keyboard.press("Enter");
      assert.equal(await control.getAttribute("aria-pressed"),"true");
      const samples=rows.filter(r=>["without_FB","original_FB"].includes(r.sample) &&
        r.measure===(next?"next_top10":"miss"));
      const pct=samples.flatMap(r=>[+r.istanbul_pct,+r.other_pct]);
      assert.equal(pct.length,4);
      assert.deepEqual(await area.locator(".club-rate b").allTextContents(),
        pct.map(n=>tr?"%"+n.toFixed(2).replace(".",","):n.toFixed(2)+"%"));
      assert.deepEqual(await area.locator("#club-bars h3 span").allTextContents(),
        samples.map(r=>tr?r.games+" maç · "+r.starts+" ortak kayıt":r.games+" games · "+r.starts+" shared snapshots"));
      const message=await area.locator("#club-bars p").last().textContent();
      const interval=next?shared:samples[0];
      const signed=value=>(+value<0?"−":"+")+Math.abs(+value).toFixed(2).replace(".",tr?",":".");
      assert.deepEqual(message.match(/[+−]\d+[.,]\d{2}/g),
        (next?[interval.gap_pp,interval.lower_pp,interval.upper_pp]:[interval.lower_pp,interval.upper_pp]).map(signed));
      if(next) {
        const entry=entries.filter(r=>r.rule==="all_pairs");
        const labels=await area.locator("#club-bars tbody th").allTextContents();
        assert.deepEqual(labels.map(label=>label.split(" · ").pop()),entry.map(r=>r.games+(tr?" maç":" games")));
        assert.deepEqual(await area.locator("#club-bars td").allTextContents(),
          entry.flatMap(r=>[r.istanbul_hits+"/"+r.istanbul_total,r.other_hits+"/"+r.other_total]));
        for(const r of [entry[0],samples[0]]) {
          assert.ok(message.includes(Math.abs(+r.gap_pp).toFixed(2).replace(".",tr?",":".")));
        }
      } else for(const r of rows.slice(0,3)) {
        assert.ok(message.includes((+r.gap_pp).toFixed(2).replace(".",tr?",":".")));
      }
    }
  }
}

async function checkFixtureNames(page) {
  const examples=report("fixture_name_pairs.csv");
  const original=report("headline_pairs.csv").filter(r=>!r.city_rank);
  const key=r=>[r.fixture_id,r.city,+r.bin+5].join("|");
  const byKey=new Map(original.map(r=>[key(r),r]));
  assert.equal(original.length,44);
  assert.equal(examples.length,7);
  assert.deepEqual(await page.evaluate(()=>window.FIXTURE_NAMES),
    Object.fromEntries(examples.map(r=>[key(r),[+r.national_fixture_name_rank,+r.city_fixture_name_rank]])));
  await page.locator("#names summary").click();
  const select=page.locator("#name-case");
  assert.equal(await select.locator("option").count(),7);
  for (const [index,r] of examples.entries()) {
    await select.selectOption({index});
    const orig=byKey.get(key(r));
    assert.deepEqual(await page.locator("#name-ranks tbody th").allTextContents(),[orig.label,r.fixture_name]);
    assert.deepEqual(await page.locator("#name-ranks small").allTextContents(),[orig.national_time_trt,orig.city_time_trt]);
    assert.deepEqual(await page.locator("#name-ranks td").allTextContents(),
      ["#"+orig.national_rank,"Absent","#"+r.national_fixture_name_rank,"#"+r.city_fixture_name_rank]);
    await page.locator("#name-chart").click();
    assert.equal(await page.inputValue("#city"),r.city);
    assert.equal(await page.inputValue("#fixture"),r.fixture_id);
    const selected=page.locator("#chart button").nth(+r.bin+5);
    assert.match(await selected.getAttribute("aria-label"),/Top 10/);
    assert.ok(await selected.evaluate(el=>el===document.activeElement));
    assert.deepEqual(await page.locator(".series strong").allTextContents(),["#"+orig.national_rank,"—"]);
  }
  await page.locator("#tr").click();
  assert.equal(await select.inputValue(),"6");
  assert.deepEqual(await page.locator("#name-ranks td").allTextContents(),["#9","Yok","#23","#21"]);
  await page.locator("#en").click();
  await page.locator("#open-example").click();
}

async function checkFollowup(page) {
  const ledger=report("followup_pairs.csv").filter(r=>r.label_rule==="original" && r.spelling==="original");
  const rows=ledger.filter(r=>r.next_status==="valid");
  assert.equal(rows.length,85);
  assert.equal(ledger.filter(r=>r.next_status==="end").length,14);
  assert.equal(ledger.filter(r=>!+r.city_rank && +r.other_post_seen).length,44);
  const counts=[true,false].map(local=>{
    const group=rows.filter(r=>(r.city==="Istanbul")===local);
    return group.filter(r=>+r.next_top10).length+" / "+group.length;
  });
  assert.deepEqual(await page.locator("#follow-bars span:not([aria-hidden])").allTextContents(),counts);
  assert.deepEqual(await page.locator("#follow-bars strong").allTextContents(),["15%","80%"]);
  assert.deepEqual(await page.locator("#follow-example b").allTextContents(),["#4","#2","#11","#11","#33","#2"]);
  assert.deepEqual(await page.locator("#follow-example small").allTextContents(),
    ["21:10:25","21:32:07","21:08:06","21:38:19","21:08:52","21:39:05"]);
  for (const [city,a,b] of [["Istanbul",11,11],["Izmir",33,2]]) {
    for (const [i,value] of [a,b].entries()) {
      await page.locator('#follow-example [data-city="'+city+'"][data-slot="'+(7+i)+'"]').click();
      assert.equal(await page.inputValue("#fixture"),"234962");
      assert.equal(await page.inputValue("#city"),city);
      assert.deepEqual(await page.locator(".series strong").allTextContents(),[i?"#2":"#4","#"+value]);
      assert.ok(await page.locator("#chart button").nth(i+7).evaluate(el=>el===document.activeElement));
    }
  }
  await page.locator("#tr").click();
  assert.deepEqual(await page.locator("#follow-bars strong").allTextContents(),["%15","%80"]);
  await page.locator("#en").click();
  await page.locator("#open-example").click();
  return ledger;
}

async function checkHeadline(page) {
  await checkPrimarySummary(page);
  await checkCityEvenings(page);
  await checkClubs(page);
  const followup=await checkFollowup(page);
  const pairs=report("headline_pairs.csv");
  assert.equal(pairs.length,100);
  const variants=report("headline_sensitivity.csv");
  assert.deepEqual(variants.map(r=>[+r.retained,+r.added,+r.city_below_10,+r.national_only,+r.city_only]),
    [[100,0,56,100,0],[100,9,56,109,0],[90,9,45,99,0],[90,18,45,108,0]]);
  assert.ok(variants.every(r=>+r.valid_post===1456 && +r.retained + +r.lost===100 &&
    +r.national_only===+r.retained + +r.added && +r.national_only===+r.city_absent + +r.city_below_10));
  assert.equal(pairs.filter(r=>+r.city_rank===11).length,5);
  const deep=pairs.filter(r=>+r.city_rank>33);
  assert.equal(deep.filter(r=>["247177","247199"].includes(r.fixture_id)).length,27);
  assert.deepEqual(pairs.filter(r=>+r.city_rank>+r.national_length).map(r=>[r.fixture_id,r.city,r.bin]),
    [["234962","Istanbul","6"]]);
  await page.locator("#all-pairs").click();
  assert.ok(await page.locator("#trace[open]").count());
  assert.ok(await page.locator("#trace summary:focus").count());
  assert.match(await page.locator("#trace p:last-child").innerText(),/56\/100 to 45\/99/);
  assert.deepEqual(await page.locator("#rank-groups b").allTextContents(),["18","8","30","44"]);
  assert.equal(await page.locator("#pair-proof b").innerText(),"#FBvANK");
  // Exercise the same interactions for each published row without 100 scroll animations.
  const groups=["11-20","21-33","34+","absent"].map(g=>pairs.filter(r=>r.city_rank_group===g));
  const visited=await page.evaluate(({groups,followup})=>{
    const $=sel=>document.querySelector(sel);
    const all=sel=>Array.from(document.querySelectorAll(sel));
    const select=$("#pair");
    let count=0;
    for(const [g,rows] of groups.entries()) {
      all("#rank-groups button")[g].click();
      if(select.options.length!==rows.length) throw Error("Wrong rank range");
      for(const [i,r] of rows.entries()) {
        select.selectedIndex=i;
        select.dispatchEvent(new Event("change"));
        const times=all("#pair-proof small").map(n=>n.textContent);
        const ranks=all("#pair-proof strong").map(n=>n.textContent);
        const square=all("#story-grid i")[count++];
        const audit=followup.find(x=>x.fixture_id===r.fixture_id && x.city===r.city && x.bin===r.bin);
        const line=all("#pair-timeline div span");
        const noteAfter=$("#pair-timeline>span").textContent;
        if(line.length!==6 || !line[+r.bin-1].matches("[aria-current]") ||
           line[+r.bin-1].querySelector("b").textContent!==(r.city_rank?"#"+r.city_rank:"—"))
          throw Error("Wrong starting half hour "+count);
        if(audit.next_status==="valid"){
          const rank=+audit.next_city_rank;
          if(line[+r.bin].querySelector("b").textContent!==(rank?"#"+rank:"—") ||
             !noteAfter.includes(rank?(+audit.next_top10?"in the top ten":"outside the top ten"):"Absent"))
            throw Error("Wrong next half hour "+count);
        } else if(!noteAfter.startsWith(audit.next_status==="end"?"Last interval":"No valid pair"))
          throw Error("Mislabeled exclusion "+count);
        if(!square.matches(".current") || square.matches(".absent")!==!r.city_rank ||
            $("#pair-proof b").textContent!==r.label || times[0]!==r.national_time_trt ||
            times[1]!==r.city_time_trt || ranks[0]!==r.national_rank+" / "+r.national_length ||
            ranks[1]!== (r.city_rank||"—")+" / "+r.city_length) throw Error("Wrong pair preview "+count);
        $("#see-pair").click();
        if($("#fixture").value!==r.fixture_id || $("#city").value!==r.city ||
            all("#chart button").indexOf(document.activeElement)!==+r.bin+5 ||
            $(".status strong").textContent!=="Türkiye only") throw Error("Wrong chart "+count);
        const expected=r.city_rank && +r.city_rank<=20?"20":"full";
        const note=$("#quick-note").textContent;
        const decision=expected==="20"?"Top 20 Agreement":"Full lists "+(r.city_rank?"Agreement":"Mismatch");
        const verifyDecision=active=>{
          const parts=all("#quick-decisions span:not([aria-hidden])");
          if($("#quick-check").hidden || $("#quick-note").textContent!==note ||
              parts[0].textContent!=="Top 10 Mismatch" || parts[1].textContent!==decision ||
              all("#quick-decisions [aria-current=true]").length!==1 ||
              parts[active].getAttribute("aria-current")!=="true") throw Error("Wrong quick comparison "+count);
        };
        verifyDecision(0);
        $("#quick-depth").click();
        verifyDecision(1);
        if($("#depth [aria-pressed=true]").dataset.depth!==expected ||
            $(".status strong").textContent!==(r.city_rank?"Both lists":"Türkiye only"))
          throw Error("Wrong second depth "+count);
        $("#quick-depth").click();
        verifyDecision(0);
      }
    }
    return count;
  },{groups,followup});
  assert.equal(visited,100);
  const selected=await page.inputValue("#pair");
  await page.locator("#tr").click();
  assert.equal(await page.inputValue("#pair"),selected);
  assert.equal(await page.locator("#rank-groups [aria-pressed=true] span").innerText(),"Listede yok");
  await page.locator("#en").click();
  await page.locator("#open-example").click();
  assert.equal(await page.locator("#chart button[tabindex='0']").count(),1);
  await page.keyboard.press("End");
  assert.deepEqual(await page.locator(".series strong").allTextContents(),["#2","#49"]);
  await page.keyboard.press("Tab");
  assert.equal(await page.evaluate(()=>document.activeElement.id),"quick-depth");
  await page.keyboard.press("Enter");
  assert.equal(await page.locator(".status strong").innerText(),"Both lists");
  assert.match(await page.locator(".status p").innerText(),/#48.*#49/);
  await page.locator('[data-depth="pair_min"]').click();
  assert.equal(await page.locator(".status strong").innerText(),"Türkiye only");
  await page.locator("#open-example").click();
  await page.keyboard.press("Home");
  assert.equal(await page.evaluate(()=>document.activeElement===document.querySelector("#chart button")),true);
}

async function checkTransitions(page) {
  const [overall,istanbul,other]=report("top20_transitions.csv");
  const counts=r=>[r.top10,r.resolved,r.added,r.top20];
  assert.deepEqual(await page.locator("#switch-math strong").allTextContents(),counts(overall));
  assert.deepEqual(counts(istanbul).map(Number),[53,18,1,36]);
  assert.deepEqual(counts(other).map(Number),[47,0,8,55]);
  assert.deepEqual([overall.resolved_fixtures,overall.added_national_snapshots],["11","1"]);
  const cases=await page.evaluate(()=>{
    const rows=[];
    for (const f of window.MATCH_DATA.fixtures) {
      for(const [city,slots] of Object.entries(f.series)){
        for(const s of slots.slice(6)){
          if(!Array.isArray(s)) continue;
          const mismatch=k=>(s[0]>0 && s[0]<=k)!==(s[1]>0 && s[1]<=k);
          if(mismatch(10)!==mismatch(20)) rows.push([f.id,city,s[4],mismatch(10),s[0],s[1]]);
        }
      }
    }
    return rows;
  });
  const added=cases.filter(r=>!r[3]), resolved=cases.filter(r=>r[3]);
  assert.equal(added.length,9);
  assert.equal(new Set(added.map(r=>r[1])).size,9);
  assert.ok(added.every(r=>r[0]==="247187" && r[2]==="21:43:55"));
  assert.ok(added.every(r=>r[4]===11 && (!r[5] || r[5]>20)));
  assert.equal(resolved.length,18);
  assert.ok(resolved.every(r=>r[1]==="Istanbul"));
  assert.ok(resolved.every(r=>r[4]>0 && r[4]<=10 && r[5]>=11 && r[5]<=20));
  assert.equal(new Set(resolved.map(r=>r[0])).size,11);
  for (const [i,id,slot,status] of [[0,"234962",7,["Türkiye only","Both lists"]],
                                     [1,"247187",8,["Neither list","Türkiye only"]]]) {
    for (const [k,limit] of ["10","20"].entries()) {
      const btn=page.locator('[data-flip="'+i+'"][data-limit="'+limit+'"]');
      assert.equal(await btn.locator("span").textContent(),status[k]);
      await btn.click();
      assert.equal(await page.inputValue("#fixture"),id);
      assert.equal(await page.inputValue("#city"),"Istanbul");
      assert.equal(await page.locator("#depth [aria-pressed=true]").getAttribute("data-depth"),limit);
      assert.equal(await page.locator(".status strong").innerText(),status[k]);
      assert.ok(await page.locator("#chart button").nth(slot).evaluate(el=>el===document.activeElement));
      const toggle=page.locator("#quick-depth");
      const decisions=i===0?["Top 10 Mismatch","Top 20 Agreement"]:["Top 10 Agreement","Top 20 Mismatch"];
      const active=page.locator("#quick-decisions [aria-current=true]");
      assert.deepEqual(await page.locator("#quick-decisions span:not([aria-hidden])").allTextContents(),decisions);
      assert.equal(await active.textContent(),decisions[k]);
      assert.equal(await toggle.getAttribute("data-next"),k===0?"20":"10");
      await toggle.click();
      assert.equal(await active.textContent(),decisions[1-k]);
      assert.equal(await page.locator(".status strong").innerText(),status[1-k]);
      await toggle.click();
      assert.equal(await page.locator(".status strong").innerText(),status[k]);
    }
  }
  await page.locator("#open-example").click();
}

async function check(page) {
  const hostedUrl = process.env.EXPLORER_URL;
  const hostedRoot = hostedUrl && new URL(".", hostedUrl).href;
  const errors = [];
  page.on("pageerror", error => errors.push(error.message));
  page.on("requestfailed", request => errors.push(request.url()));
  if (hostedUrl) {
    page.setDefaultNavigationTimeout(30000);
    page.on("response", response => {
      if (response.status() >= 400) errors.push(response.status()+" "+response.url());
    });
  }
  page.on("request", request => {
    if (/^https?:/.test(request.url()) && (!hostedRoot || !request.url().startsWith(hostedRoot))) {
      errors.push("Unexpected network dependency: " + request.url());
    }
  });
  page.setDefaultTimeout(5000);
  const response = await page.goto(explorerUrl);
  if (hostedUrl) assert.equal(response.status(), 200);
  const repo = "https://github.com/selimergincan/dsa210-course-project";
  assert.equal(await page.locator("a.repo").getAttribute("href"), repo);
  assert.equal(await page.getByRole("link",{name:"Read the full study",exact:true}).getAttribute("href"),
               repo+"/blob/main/README.md");
  await page.evaluate(() => document.fonts.ready);
  assert.ok(await page.evaluate(() => document.fonts.check("80px Anton") && document.fonts.check('16px "DM Sans"')));
  const text = selector => page.locator(selector).innerText();
  const click = selector => page.locator(selector).click();
  const ranks = () => page.locator(".series strong").allTextContents();
  const deltas = () => page.locator("#rates strong").evaluateAll(nodes=>nodes.map(n=>n.firstChild.textContent));
  assert.deepEqual(await ranks(), ["#4","#11"]);
  assert.deepEqual(await deltas(), ["+3.39","−3.27","−0.34"]);
  assert.deepEqual(await page.locator("#phase-counts b").allTextContents(), ["2 / 6","4 / 6"]);
  assert.match(await text("#phase-counts"), /22.50%[\s\S]+9.72%/);
  assert.equal(await text("#phase-counts small"), "Across 12 cities · 1 up · 7 down · 4 unchanged");
  assert.equal(await page.locator("#cities button").count(),12);
  assert.deepEqual(await page.locator("#omission-result strong").allTextContents(),["+3.39","+0.32"]);
  if (process.argv.includes("--preview")) {
    await page.setViewportSize({width:1120,height:900});
    await page.emulateMedia({media:"print"});
    await page.waitForFunction(()=>document.querySelector("#chart").clientHeight===265);
    await page.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(done))));
    const {y} = await page.locator("#findings").boundingBox();
    await page.screenshot({path:path.resolve(__dirname,"../outputs/matchday.png"),
      clip:{x:0,y:0,width:1120,height:Math.floor(y)}});
    await page.locator("#city-check").screenshot({path:path.resolve(__dirname,"../outputs/city-check.png"),
      style:"#profile,.city-context,.recovery{display:none!important}"});
    await page.locator("#profile").screenshot({path:path.resolve(__dirname,"../outputs/cutoffs.png")});
    await page.emulateMedia({media:"screen"});
  }
  if (process.argv.includes("--preview") || process.argv.includes("--rank-preview")) {
    await page.setViewportSize({width:1280,height:900});
    await page.locator("#eleventh").screenshot({path:path.resolve(__dirname,"../outputs/rank-eleven.png"),
      style:".switch-examples small{display:none}#eleventh{border-radius:0}header{visibility:hidden}"});
  }
  if (process.argv.includes("--preview") || process.argv.includes("--names-preview")) {
    await page.setViewportSize({width:1120,height:900});
    await page.locator("#story").screenshot({path:path.resolve(__dirname,"../outputs/followup.png"),
      style:"header{visibility:hidden}#names,#trace,.city-jump,#followup .follow-hint{display:none}.story-grid{display:none}.follow-example button b{text-decoration:none}"});
    await page.locator("#names summary").click();
    await page.locator("#name-case").selectOption("0");
    await page.locator("#story").screenshot({path:path.resolve(__dirname,"../outputs/label-check.png"),
      style:`header{visibility:hidden}#followup,#trace,#names summary,#name-case,.name-proof label,#name-chart,.city-jump{display:none}
        .name-layout{padding-block:25px}.name-proof::before{content:"19 March · Alanyaspor – Fenerbahçe · TRT";font-weight:700}`});
    await page.locator("#names summary").click();
  }
  await checkTransitions(page);
  assert.equal(await page.locator("#story-grid i").count(),100);
  assert.equal(await page.locator("#story-grid i.absent").count(),44);
  await checkFixtureNames(page);
  await checkHeadline(page);
  const gamesById=report("headline_by_fixture.csv");
  assert.equal(gamesById.length,21);
  const total=key=>gamesById.reduce((sum,row)=>sum+Number(row[key]),0);
  assert.deepEqual(["valid_post","mismatches","national_snapshots","city_below_10","city_absent"].map(total),
    [1456,100,54,56,44]);
  const remaining=gamesById.filter(r=>!["247177","247199"].includes(r.fixture_id));
  assert.deepEqual(["city_below_10","mismatches"].map(k=>remaining.reduce((s,r)=>s+(+r[k]),0)),[26,63]);
  const bench=report("national_neighbours.csv").filter(r=>r.scope==="all_eligible");
  const conditional=report("conditional_city_misses.csv").find(r=>r.phase==="post" &&
    r.spelling==="original" && r.label_rule==="original");
  assert.deepEqual([conditional.comparable_fixtures,conditional.istanbul_higher,conditional.tied],["18","16","2"]);
  const benchValues=bench.flatMap(r=>[r.label_miss_pct,r.nearest_miss_pct].map(n=>(+n).toFixed(1)));
  const benchCounts=bench.map(r=>[r.label_misses,r.pairs]);
  const split=report("neighbour_pairs.csv").filter(r=>r.city==="Istanbul" && r["miss_"+r.label_rank]==="1").map(r=>{
    const k=Number(r.label_rank);
    // Blank flags have no eligible name at that rank.
    const near=[k-1,k+1].filter(i=>["0","1"].includes(r["miss_"+i]));
    return near.reduce((sum,i)=>sum+Number(r["miss_"+i]),0)/near.length;
  });
  assert.deepEqual(await page.locator(".miss-split b").allTextContents(),
    [1,.5,0].map(rate=>String(split.filter(x=>x===rate).length)));
  const checkBases=async()=>assert.deepEqual((await page.locator(".pair-base").allTextContents()).map(s=>s.replace(/\D/g,"")),benchCounts.map(r=>r[1]));
  await checkBases();
  assert.deepEqual(benchCounts,["istanbul","others"].map(s=>[conditional[s+"_misses"],conditional[s+"_national_top10"]]));
  assert.deepEqual(await page.locator("#benchmark td b").allTextContents(),benchValues.map(n=>n+"%"));
  assert.deepEqual(await page.locator("#benchmark td small").allTextContents(),benchCounts.map(([a,b])=>a+" / "+Number(b).toLocaleString("en-US")));
  assert.match(await text(".story-grid p"),/42% to 56%/);
  const recovery=report("neighbour_recovery_summary.csv");
  assert.deepEqual(recovery.map(r=>r.group),["all","Istanbul","other_cities"]);
  const recovered=tr=>recovery.flatMap(r=>[r.eligible_pairs,...[r.label_below_pct,r.neighbour_below_pct].map(v=>{
    const n=Number(v).toFixed(1);
    return tr ? "%"+n.replace(".",",") : n+"%";
  })]);
  await click("#recovery summary");
  assert.deepEqual(await page.locator("#recovery td").allTextContents(),recovered(false));
  assert.match(await text("#trace .trace-intro"),/100 of 1,456.*56.*44/);
  const context=report("list_context_by_city.csv");
  assert.equal(context.length,24);
  assert.ok(context.every(r=>+r.changed_cells===0));
  const contextNumbers=[true,false].flatMap(istanbul=>["pre","post"].map(phase=>{
    const selected=context.filter(r=>r.phase===phase&&(r.city==="Istanbul")===istanbul);
    assert.equal(selected.length,istanbul?1:11);
    return (selected.reduce((sum,r)=>sum+Number(r.shared_out_of_9),0)/selected.length).toFixed(2);
  }));
  await click("#city-overlap summary");
  assert.deepEqual(await page.locator("#city-overlap td").allTextContents(),contextNumbers);
  await click("#open-example");
  assert.equal(await text("#quick-note"),"Türkiye #4 · İstanbul #11");
  await click("#quick-depth");
  assert.equal(await text(".status strong"),"Both lists");
  await click("#quick-depth");
  assert.equal(await text(".status strong"),"Türkiye only");
  const timing = await page.evaluate(()=>window.MATCH_TIMING);
  assert.equal(Object.keys(timing).length,2903);
  const counts={confirmed:0, different:0, unavailable:0};
  for(const r of report("timing_brackets.csv")){
    const key=[r.fixture_id,r.city,+r.bin-1+(r.phase==="post"?6:0)].join("|");
    assert.deepEqual(timing[key],r.national_check==="unavailable"?null:
      [+r.seconds_before,+r.visible_before,+r.seconds_after,+r.visible_after]);
    if(r.phase==="post" && r.cell_10.endsWith("_only")) counts[r.national_check]++;
  }
  assert.deepEqual(counts,{confirmed:66,different:16,unavailable:18});
  await click("#timing summary");
  assert.match(await text("#timing-detail"),/No usable national/);
  await page.locator("#chart button").nth(9).click();
  assert.deepEqual(await page.locator(".timing-cards b").allTextContents().then(v=>[v[0],v[2]]),["−4:39","+3:06"]);
  await page.locator("#chart button").nth(7).click();
  const cityReport = report("city_influence.csv");
  const profile = report("cutoff_profile.csv");
  assert.equal(profile.length,33);
  assert.equal(cityReport.length,12);
  for(const row of cityReport) {
    const btn = '[data-omit="'+row.city+'"]';
    await click(btn);
    const curves=await page.locator("#profile-lines polyline").evaluateAll(lines=>
      lines.map(line=>Array.from(line.points,point=>8-point.y/24)));
    assert.equal(curves.length,2);
    for(const [i,record] of profile.entries()){
      assert.ok(Math.abs(curves[0][i]-record.change_pp)<1e-5);
      assert.ok(Math.abs(curves[1][i]-record["without_"+row.city])<1e-5);
      assert.ok(curves.every(c=>c[i]>=-2 && c[i]<=8));
    }
    const change=(+row.without_city_change_pp).toFixed(2);
    assert.equal(await text("#omission-result div:last-child strong"),"+"+change);
    assert.equal(await text(btn+" b"),row.post_mismatches);
    const parts = await page.locator(btn+" i").evaluateAll(nodes=>nodes.map(n=>Math.round(parseFloat(n.style.width)*53/100)));
    assert.deepEqual(parts,[+row.post_city_below_10,row.post_mismatches-row.post_city_below_10]);
  }
  await click('[data-omit="Istanbul"]');
  assert.equal(await page.inputValue("#profile-city"),"Istanbul");
  await page.selectOption("#profile-city","Ankara");
  assert.equal(await page.getAttribute('[data-omit="Ankara"]',"aria-pressed"),"true");
  await page.selectOption("#profile-city","Istanbul");
  await page.focus("#profile-range");
  await page.keyboard.press("ArrowLeft");
  assert.match(await text("#profile-key"),/2.78.*−0.60/s);
  await page.keyboard.press("ArrowRight");
  assert.match(await text("#profile-key"),/3.39.*0.32/s);
  await click("#games summary");
  assert.equal(await page.locator("[data-game]").count(),21);
  assert.equal(await page.locator("[data-game] b").count(),6);
  assert.match(await text("#game-summary"),/13 matches.*4.*4.*6 matches/);
  const gameBars=await page.locator("[data-game]").evaluateAll(rows=>rows.flatMap(row=>
    [...row.querySelectorAll(".game-line i")].map((i,j)=>[row.dataset.game,j?"full":"10",
      parseFloat(i.style.width)*(parseFloat(i.style.left)<50?-1:1)/1.25])));
  const games=report("depth_by_fixture.csv");
  for(const [id,level,value] of gameBars) {
    const expected=games.find(r=>r.fixture_id===id&&r.measure===level);
    assert.ok(Math.abs(value-expected.change_pp)<0.001 && Math.abs(value)<=40);
  }
  await click('[data-game="234850"]');
  assert.equal(await page.inputValue("#fixture"),"234850");
  await click('[data-example="2"]');
  await click("#uncertainty summary");
  const intervals = report("depth_contrasts.csv");
  for(const key of ["10","full","pair_min"]) {
    const row=intervals.find(r=>r.measure===key);
    const sel='[data-ci="'+key+'"]';
    const p = n=> (+n<0?"−":"+")+Math.abs(+n).toFixed(2);
    assert.equal(await text(sel+" span"),p(row.mean_change_pp)+" ["+p(row.ci95_low_pp)+", "+p(row.ci95_high_pp)+"]");
    const plotted=await page.locator(sel+" .ci-range").evaluate(el=>[el.querySelector("em").style.left,
      el.querySelector("i").style.left,el.querySelector("i").style.width].map(parseFloat));
    const expected=[(+row.mean_change_pp+10)*5,(+row.ci95_low_pp+10)*5,(row.ci95_high_pp-row.ci95_low_pp)*5];
    assert.ok(plotted.every((v,i)=>Math.abs(v-expected[i])<0.001));
  }
  assert.match(await text("#contrast"),/\+6\.66.*\+0\.58.*\+13\.66/);
  const equalGap=intervals.find(r=>r.measure==="10_minus_pair_min");
  for(const k of ["mean_change_pp","ci95_low_pp","ci95_high_pp"]) {
    const n=+equalGap[k], value=(n<0?"−":"+")+Math.abs(n).toFixed(2);
    for(const el of ["#equal-gap","#contrast"]) assert.ok((await text(el)).includes(value));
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
  assert.equal(await page.getAttribute("#matrix","aria-describedby"),"matrix-help");
  assert.match(await text("#matrix-help"),/arrow keys.*Enter/);
  await page.focus('#matrix button[aria-pressed=true]');
  await page.keyboard.press("ArrowDown");
  await page.keyboard.press("Enter");
  assert.equal(await page.inputValue("#city"), "Izmir");
  await page.keyboard.press("ArrowRight");
  assert.match(await text(".interval"), /21:30/);
  await click(".rank-table summary");
  await page.waitForSelector("#times tbody tr");
  assert.equal(await page.locator("#times tbody tr").count(),12);
  await click('[data-depth="20"]');
  assert.match(await text("#matrix-help"),/15 Apr.*#FBvANK.*Top 20/);
  assert.match(await text("#timing-detail"),/#FBvANK.*Top 10/);
  assert.equal(await text("#times thead th:last-child"),"Top 20");
  assert.match(await text("#times caption"),/#FBvANK/);

  // A game with 12 ties used to hide the national markers under the local squares.
  await page.selectOption("#fixture","234892");
  await page.selectOption("#city","Mersin");
  const checkTies=async()=>assert.equal(await page.evaluate(()=>{
    for(let i=0;i<12;i++){
      const boxes=[0,1].map(side=>document.querySelector('[data-marker="'+i+'-'+side+'"]').getBBox());
      const [a,b]=boxes;
      if(!a.width || a.x+a.width>=b.x || Math.abs(a.y+a.height/2-b.y-b.height/2)>0.01) return i;
    }
    return -1;
  }),-1);
  await checkTies();
  await page.setViewportSize({width:320,height:840});
  await page.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(done))));
  await checkTies();
  await page.setViewportSize({width:1120,height:900});

  // Independently decode every displayed outcome from ranks in the export.
  const checked = await page.evaluate(expectedRates => {
    const data = window.MATCH_DATA;
    let count = 0;
    const fixture = document.querySelector("#fixture");
    for (const f of data.fixtures) {
      fixture.value = f.id;
      fixture.dispatchEvent(new Event("change"));
      for (const depth of ["10","20","full","pair_min"]) {
        document.querySelector('[data-depth="'+depth+'"]').click();
        const expectedPair=expectedRates[f.id+"-"+depth];
        const shown=[...document.querySelectorAll("#phase-counts strong")].slice(1).map(n=>parseFloat(n.textContent));
        if(shown.length!==2 || shown.some((value,i)=>Math.abs(value-expectedPair[i])>0.00501))
          throw Error("12-city mismatch for "+f.id+" at "+depth);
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
  }, Object.fromEntries(report("depth_by_fixture.csv").map(row=>[row.fixture_id+"-"+row.measure,[+row.pre_pp,+row.post_pp]])));
  assert.equal(checked,12096);
  await page.selectOption("#fixture","234982");
  assert.equal(await page.locator(".empty-plot").isVisible(),true);
  await page.selectOption("#fixture","2037607");
  assert.match(await text("#times"),/Next day/);
  await click("#spelling-check summary");
  const selectedStyle=async()=>{
    const btn=page.locator('#spelling [aria-pressed=true]');
    await btn.hover();
    return btn.evaluate(el=>[getComputedStyle(el).color,getComputedStyle(el).backgroundColor]);
  };
  const selectedColors=["rgb(7, 23, 46)","rgb(255, 217, 29)"];
  assert.deepEqual(await selectedStyle(),selectedColors);
  await click("#spelling button:last-child");
  assert.deepEqual(await selectedStyle(),selectedColors);
  assert.deepEqual(await deltas(),["+4.03","−2.63","+0.30"]);
  assert.deepEqual(await page.locator("#omission-result strong").allTextContents(),["+3.39","+0.32"]);
  await click("#tr");
  assert.match(await text("#matrix-help"),/yön tuşlarıyla.*Enter/);
  assert.match(await text("#measure-title"),/I ve İ eşdeğer/);
  assert.match(await text("#primary-delta"),/\+3,39.*−0,77.*\+8,06/s);
  assert.match(await text("#paired-delta"),/\+6,66.*\+0,58.*\+13,66/s);
  assert.match(await text("#equal-gap"),/\+3,74.*−0,91.*\+9,15/);
  assert.deepEqual(await page.locator("#benchmark td b").allTextContents(),benchValues.map(n=>"%"+n.replace(".",",")));
  await checkBases();
  assert.match(await text(".story-grid p"),/%42 ile %56/);
  assert.deepEqual(await page.locator("#recovery td").allTextContents(),recovered(true));
  assert.match(await text("#trace .trace-intro"),/1\.456.*100.*56.*44/);
  assert.deepEqual(await page.locator("#city-overlap td").allTextContents(),contextNumbers.map(s=>s.replace(".",",")));
  await click("#open-example");
  assert.equal(await text("#quick-depth"),"İlk 20’yi göster");
  assert.deepEqual(await page.locator("#quick-decisions span:not([aria-hidden])").allTextContents(),
    ["İlk 10 Uyumsuz","İlk 20 Uyumlu"]);
  await click("#quick-depth");
  assert.equal(await text("#quick-depth"),"İlk 10’a dön");
  assert.equal(await text("#quick-decisions [aria-current=true]"),"İlk 20 Uyumlu");
  await click('[data-depth="full"]');
  assert.equal(await text("#quick-decisions [aria-current=true]"),"Tam listeler Uyumlu");
  await click("#quick-depth");
  await page.selectOption("#fixture","2037607");
  assert.match(await text("#contrast"),/\+6,66.*\+0,58.*\+13,66/);
  assert.deepEqual(await deltas(),["+4,03","−2,63","+0,30"]);
  assert.deepEqual(await page.locator("#omission-result strong").allTextContents(),["+3,39","+0,32"]);
  assert.match(await text("#times"),/Ertesi gün/);
  await click('[data-example="2"]');
  assert.equal(await text(".status strong"), "Yalnız Türkiye");

  // Test either side of each main layout breakpoint, especially the longer Turkish labels.
  const widths=[320,355,360,375,410,411,430,620,621,768,800,801,820,980,981,1024,1150,1151,1366,1920];
  for (const width of widths) {
    await page.setViewportSize({width,height:840});
    for (const language of ["en","tr"]) {
      await click("#"+language);
      const overflow = await page.evaluate(async()=>{
        await document.fonts.ready;
        await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
        return document.documentElement.scrollWidth-window.innerWidth;
      });
      assert.equal(overflow,0,language+" at "+width);
      const wrapped=await page.locator("nav a:visible").evaluateAll(links=>links.filter(link=>{
        const range=document.createRange();
        range.selectNodeContents(link);
        return range.getClientRects().length>1;
      }).map(link=>link.textContent));
      assert.deepEqual(wrapped,[],language+" nav wrapped at "+width);
    }
    if (width===375) {
      await click(".menu");
      assert.equal(await page.evaluate(()=>document.activeElement.hash),"#overview");
      await page.keyboard.press("Escape");
      assert.equal(await page.getAttribute(".menu","aria-expanded"),"false");
    }
  }
  assert.deepEqual(errors,[]);
  console.log(checked+" matrix cells, 100 headline pairs and 7 fixture names verified. Both languages, "+widths.length+" widths, keyboard navigation and "+(hostedUrl?"hosted assets":"offline assets")+" passed.");
}

(async()=>{
  const browser = await chromium.launch({channel:process.env.BROWSER_CHANNEL || "chrome",headless:true});
  try {
    const options={reducedMotion:"reduce",offline:!process.env.EXPLORER_URL};
    await checkWithoutScripts(await browser.newPage({...options,javaScriptEnabled:false,viewport:{width:320,height:680}}));
    await checkZeroOverlap(await browser.newPage({...options,viewport:{width:360,height:800}}));
    await checkTimes(await browser.newPage(options));
    await check(await browser.newPage(options));
  } finally {
    await browser.close();
  }
})().catch(error=>{console.error(error);process.exitCode=1;});

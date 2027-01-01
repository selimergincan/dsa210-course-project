"use strict";
(() => {
  const { fixtures, cities, study } = window.MATCH_DATA;
  const $ = id => document.getElementById(id);
  const all = selector => [...document.querySelectorAll(selector)];
  const repo = "https://github.com/selimergincan/dsa210-course-project";
  const examples = [
    ["234850", "Istanbul", 7, "10"],
    ["234872", "Adana", 2, "full"],
    ["234962", "Istanbul", 7, "10"],
    ["234962", "Istanbul", 11, "full"],
  ];
  let [id, city, slot, depth] = examples[2];
  let turkish = false, fold = false;
  const t = (en, tr) => turkish ? tr : en;
  const fixture = () => fixtures.find(f => f.id === id);
  const series = () => fixture().series[city];
  const cityName = key => ({Istanbul:"İstanbul", Izmir:"İzmir"})[key] || key;
  const icon = name => '<svg aria-hidden="true"><use href="#' + name + '"/></svg>';
  const urlLink = (url, label) => '<a class="text-link" target="_blank" rel="noopener" href="' + url + '">' + label + icon("external") + '</a>';
  const number = n => Math.abs(n).toFixed(2).replace(".",t(".",","));
  const percent = n => turkish ? "%" + number(n) : number(n) + "%";
  const signed = n => (n < 0 ? "−" : "+") + number(n);
  const date = f => new Date(f.kickoff).toLocaleDateString(t("en-GB","tr-TR"),
    {day:"numeric",month:"short",timeZone:"Europe/Istanbul"});
  const colors = ["#336ad8","#bd7300"];
  const compact = window.matchMedia("(max-width:620px)");
  const states = ["both","country_only","city_only","neither","excluded"];
  const marks = ["=", "T", "C", "·", "×"];

  function clock(index) {
    const [h, m] = fixture().kickoff.slice(11,16).split(":").map(Number);
    const time = (60 * h + m + 30 * (index - 6) + 1440) % 1440;
    return String(Math.floor(time / 60)).padStart(2,"0") + ":" + String(time % 60).padStart(2,"0");
  }
  const interval = i => clock(i) + "–" + clock(i+1);
  function dayNote(i) {
    return i>=6 && clock(i)<clock(6) ? t("Next day","Ertesi gün") : "";
  }

  // Ranks are 1-based. A zero is observed absence. A string is an unusable pair.
  function cutoff(s, side, limit=depth) {
    if (limit === "pair_min") return Math.min(s[2], s[3]);
    return limit === "full" ? s[2+side] : Number(limit);
  }
  function outcome(s,limit=depth) {
    if (!Array.isArray(s)) return "excluded";
    const seen = side => s[side] > 0 && s[side] <= cutoff(s,side,limit);
    return seen(0) ? (seen(1) ? "both" : "country_only") : (seen(1) ? "city_only" : "neither");
  }
  function reason(s) {
    return s === "gap" ? t("Snapshots more than 10 minutes apart","Kayıtlar arasında 10 dakikadan fazla fark var")
      : t("A snapshot is missing","Kayıtlardan biri eksik");
  }
  function result(s, name=cityName(city), limit=depth) {
    return ({
      both:t("Both lists","İki listede de var"),
      country_only:t("Türkiye only","Yalnız Türkiye"),
      city_only:t(name + " only","Yalnız " + name),
      neither:t("Neither list","İki listede de yok"),
      excluded:t("No comparison","Karşılaştırma yok"),
    })[outcome(s,limit)];
  }
  const depthName = k=>k==="full"?t("Full lists","Tam listeler"):
    k==="pair_min"?t("Equal length","Eşit uzunluk"):t("Top ","İlk ")+k;
  const matchKey = ()=>date(fixture())+" · "+fixture().label;
  function detail(s) {
    if (!Array.isArray(s)) return reason(s);
    if (depth==="full" && outcome(s)==="both" && outcome(s,"pair_min")==="country_only") {
      return t("The national list ends at #"+s[2]+". Stopping both there would hide the city entry at #"+s[1]+".",
        "Türkiye listesi "+s[2]+". sırada bitiyor. İkisini de orada kesersek şehirdeki "+s[1]+". sırayı kaçırırız.");
    }
    if (outcome(s)==="country_only" && s[1]) {
      return t("The city listed it at #" + s[1] + ", outside the first " + cutoff(s,1) + ".",
        "Şehirde " + s[1] + ". sırada olduğu için ilk " + cutoff(s,1) + " dışında kalıyor.");
    }
    if (depth==="pair_min" && outcome(s)!==outcome(s,"full")) {
      return t("Both lists stop at #" + cutoff(s,0) + ". A deeper entry on the longer list changes the result at full depth.",
        "İki listeyi " + cutoff(s,0) + ". sırada kestik. Uzun listenin devamındaki bir başlık tam listede sonucu değiştiriyor.");
    }
    const range = depth === "pair_min" ? t("First " + cutoff(s,0) + " ranks on each list.","İki listede de ilk " + cutoff(s,0) + " sıra.")
      : depth === "full" ? t("All available ranks.","Mevcut tüm sıralar.")
      : t("First " + depth + " ranks.","İlk " + depth + " sıra.");
    return range + " " + (outcome(s).endsWith("_only") ? t("Mismatch.","Uyuşmazlık var.") : t("No mismatch.","Uyuşmazlık yok."));
  }
  function labelFor(s, i, key) {
    const name = cityName(key);
    const ranks = Array.isArray(s)
      ? "Türkiye " + (s[0] || t("absent","yok")) + ", " + name + " " + (s[1] || t("absent","yok")) + ", " + result(s,name)
      : name + ", " + reason(s);
    const scope=depth==="pair_min" && Array.isArray(s)
      ? depthName(depth)+" ("+cutoff(s,0)+")" : depthName(depth);
    return interval(i) + " " + dayNote(i) + ", " + scope + ", " + ranks;
  }
  function renderFilters() {
    function short(team) {
      return compact.matches && team==="Fenerbahçe" ? "FB" : team;
    }
    $("fixture").replaceChildren(...fixtures.map(f => new Option(date(f) + "  ·  " + short(f.home) + " – " + short(f.away), f.id)));
    $("city").replaceChildren(...cities.map(key => new Option(cityName(key),key)));
    $("fixture").value = id;
    $("city").value = city;
    all("[data-depth]").forEach(btn => btn.setAttribute("aria-pressed", btn.dataset.depth === depth));
    const f = fixture();
    $("city-label").textContent = cityName(city);
    const caption = document.createElement("small");
    const tournament = turkish ? f.competition : ({"Türkiye Kupası":"Turkish Cup","UEFA Avrupa Ligi":"UEFA Europa League"})[f.competition] || f.competition;
    caption.textContent = [tournament, date(f) + " 2023", t("Kickoff ","Başlangıç ") + clock(6) + t(" TRT"," TSİ")].join("  ·  ");
    const opponent = document.createElement("span");
    opponent.className = "teams";
    opponent.textContent = f.home + " – " + f.away;
    caption.prepend(opponent);
    $("chart-title").replaceChildren(document.createTextNode(f.label + t(" · Trend rank"," · Gündem sırası")),caption);
  }

  // Equal-width half hours, including any bins without a valid observation.
  function drawPlot() {
    const host = $("chart");
    const w = host.clientWidth, h = host.clientHeight;
    if (!w || !h) return;
    const narrow = w < 470, left = narrow ? 23 : 33, right = w - (narrow ? 11 : 18);
    const top = 35, bottom = h-55, step = (right-left)/12;
    const x = i => left + step*(i+.5);
    const y = rank => top + (rank-1)*(bottom-top)/49;
    const rows = series();
    const line = (a,b,c,d,stroke,width=1,extra="") =>
      `<line x1="${a}" y1="${b}" x2="${c}" y2="${d}" stroke="${stroke}" stroke-width="${width}" ${extra}/>`;
    const rect = (a,b,c,d,fill) => `<rect x="${a}" y="${b}" width="${c}" height="${d}" fill="${fill}"/>`;
    const text = (a,b,value,anchor="middle",klass="") => `<text x="${a}" y="${b}" class="${klass}" text-anchor="${anchor}">${value}</text>`;
    const point = (a,b,side,r,fill,stroke,index) => {
      const data=index===undefined?"":` data-marker="${index}-${side}"`;
      const attrs = `fill="${fill}" stroke="${stroke}" stroke-width="1.7"${data}`;
      return side ? `<rect x="${a-r}" y="${b-r}" width="${2*r}" height="${2*r}" rx="1.2" ${attrs}/>`
        : `<circle cx="${a}" cy="${b}" r="${r}" ${attrs}/>`;
    };
    let svg = '<defs><pattern id="hatch" width="7" height="7" patternUnits="userSpaceOnUse"><path d="M0 7 7 0" stroke="#d7dee8"/></pattern></defs>';
    rows.forEach((s,i)=>{
      if (!Array.isArray(s)) svg += rect(left+i*step,top-5,step,bottom-top+29,"url(#hatch)");
      else if(depth!=="full") {
        const k = cutoff(s,0);
        svg += rect(left+i*step,top-5,step,y(k)-top+7,"#edf4ff");
      }
    });
    svg += rect(left+slot*step,top-5,step,bottom-top+29,"#142e5010");
    for (const rank of [1,10,20,30,40,50]) {
      const active = Number(depth) === rank;
      svg += line(left,y(rank),right,y(rank),active ? "#7a94bc" : "#dfe5ed",1,active ? 'stroke-dasharray="4 4"' : "");
      svg += text(left-8,y(rank)+4,rank,"end",active?"ko":"");
    }
    const center = left + 6*step;
    svg += line(center,top-11,center,bottom+24,"#7a899c",1.3,'stroke-dasharray="4 4"');
    svg += text(center,14,t("Kickoff","Başlangıç"),"middle","ko");
    for(let k=0;k<=12;k+=narrow?3:2) {
      const offset = (k-6)/2;
      const value = offset === 0 ? "0" : (offset<0?"−":"+") + Math.abs(offset).toString().replace(".",t(".",",")) + t("h","sa");
      svg += text(left+k*step,h-8,value,"middle",offset===0?"ko":"");
    }
    svg += line(x(slot),top-5,x(slot),bottom+24,"#6e8099",1,'stroke-dasharray="2 3"');
    // Marker separation is horizontal only. Each pair still occupies one time bin.
    const radius = i=>Math.min(i===slot?5:3.8,step/4-1.15);
    const offset = (s,i)=>{
      if(!s[0] && !s[1]) return Math.min(4.7,step/4);
      if(!s[0] || !s[1]) return 0;
      const gap=radius(i)+1.15;
      return Math.abs(y(s[0])-y(s[1]))<2*gap ? gap : 0;
    };
    const markerX = (s,i,side)=>x(i)+(side?1:-1)*offset(s,i);
    for (const side of [0,1]) {
      rows.forEach((s,i)=>{
        const prev = rows[i-1];
        if (!Array.isArray(s) || !Array.isArray(prev) || !s[side] || !prev[side]) return;
        // Keep the line at the interval midpoint so coincident trends cannot
        // appear to lead or lag each other when their symbols are separated.
        svg += line(x(i-1),y(prev[side]),x(i),y(s[side]),colors[side],narrow?2:2.6,side?'stroke-dasharray="6 4"':"");
      });
    }
    rows.forEach((s,i)=>{
      if (!Array.isArray(s)) {svg += text(x(i),bottom+21,"×");return;}
      for (const side of [0,1]) {
        const rank = s[side];
        const r = radius(i);
        const px = markerX(s,i,side);
        const py = rank ? y(rank) : bottom+17;
        const inside = rank && rank <= cutoff(s,side);
        if(rank && px!==x(i)) svg+=line(x(i),py,px,py,colors[side],1.5);
        if (i===slot && rank) svg+=point(px,py,side,r+3,colors[side]+"24","none");
        svg += point(px,py,side,rank ? r : 2.7,inside ? colors[side] : "white",inside ? "white" : colors[side],i);
      }
    });
    host.querySelector("svg").innerHTML = svg;
    const empty = host.querySelector(".empty-plot");
    empty.hidden = rows.some(s=>Array.isArray(s) && (s[0] || s[1]));
    empty.textContent = t("The selected label never appeared in these paired lists. Fans may have used other words.",
      "Seçilen ifade bu eşleşmelerin hiçbirinde görünmedi. Taraftarlar farklı ifadeler kullanmış olabilir.");
    host.querySelectorAll(".slot").forEach((b,i)=>{
      b.style.left = (left+i*step) + "px";
      b.style.width = step + "px";
      b.tabIndex = i===slot ? 0 : -1;
      b.setAttribute("aria-pressed",i===slot);
      b.setAttribute("aria-label",labelFor(rows[i],i,city));
    });
    let hint = t("Select a half hour. Filled markers count. Open markers fall outside the cutoff.",
      "Bir yarım saat seç. Dolu işaretler seçili sınırın içinde, boşlar dışında.");
    if (depth==="full") hint=t("Each list ends at its own last entry. Select a half hour to see both lengths.",
      "Her liste kendi son sırasında biter. İki listenin uzunluğunu görmek için bir yarım saat seç.");
    if (rows.some((s,i)=>Array.isArray(s) && s[0] && s[1] && offset(s,i)))
      hint+=t(" Nearby markers are separated sideways for clarity, not by time.",
        " Yakın işaretler okunabilmesi için yan yana çizildi. Aralarındaki yatay fark süre göstermez.");
    if (depth==="pair_min") hint = t("Equal length stops each pair at its shorter list. ","Eşit uzunluk her çifti kısa listenin son sırasında keser. ") + hint;
    if (rows.some(s=>Array.isArray(s) && (!s[0] || !s[1])))
      hint += t(" Markers below rank 50 mean the label was absent from that list. They have no rank.",
        " 50. sıranın altında çizilen işaretler etiketin listede olmadığını gösterir. Bunlar bir sıra değeri taşımaz.");
    if (rows.some(s=>!Array.isArray(s))) hint += t(" Hatched intervals lack a usable pair of snapshots and are excluded.",
      " Taralı aralıklarda kullanılabilir kayıt çifti yoktur. Bu aralıklar hesap dışıdır.");
    $("plot-help").textContent = hint;
  }

  function phaseStats(slots, start, limit) {
    const valid = slots.slice(start,start+6).filter(Array.isArray);
    const mismatches = valid.filter(s=>outcome(s,limit).endsWith("_only"));
    return {hits:mismatches.length, n:valid.length, pct:100*mismatches.length/valid.length};
  }
  const average = values => values.reduce((a,b)=>a+b,0) / values.length;
  function phaseCounts() {
    const pairs = cities.map(key=>[0,6].map(k=>phaseStats(fixture().series[key],k,depth)));
    const selected = pairs[cities.indexOf(city)];
    const mean = [0,1].map(k=>average(pairs.map(row=>row[k].pct)));
    const higher = pairs.filter(([a,b])=>a.pct<b.pct).length;
    const lower = pairs.filter(([a,b])=>a.pct>b.pct).length;
    const tied = pairs.length-higher-lower;
    const local = selected.map(v=>'<b>'+v.hits+' / '+v.n+'</b>');
    $("phase-counts").innerHTML =
      '<strong>'+t("Mismatches","Uyuşmazlık")+'</strong><span>'+t("Before","Önce")+'</span><span>'+t("From kickoff","Sonra")+'</span>'+
      '<span>'+cityName(city)+'</span>'+local.join("")+
      '<span>'+t("12-city mean","12 şehir ortalaması")+'</span><strong>'+percent(mean[0])+'</strong><strong>'+percent(mean[1])+'</strong>'+
      '<small>'+t("Across 12 cities · "+higher+" up · "+lower+" down · "+tied+" unchanged",
        "12 şehirde değişim · "+higher+" artış · "+lower+" azalış · "+tied+" aynı")+'</small>';
  }

  function timingCheck(s) {
    const panel=$("timing-detail");
    const pair=window.MATCH_TIMING[[id,city,slot].join("|")];
    const head=[matchKey(),cityName(city),interval(slot),dayNote(slot),depthName("10")].filter(Boolean).join(" · ");
    if(!pair) {
      panel.textContent=head+" · "+(Array.isArray(s)?
        t("No usable national snapshot on one or both sides. The original comparison still counts.",
          "Şehir kaydının iki yanından en az birinde uygun Türkiye kaydı yok. İlk karşılaştırma geçerli."):
        t("Excluded interval.","Bu aralık analiz dışında."));
      return;
    }
    const [left,before,right,after]=pair;
    const offset=n=>(n<0?"−":"+")+Math.floor(Math.abs(n)/60)+":"+String(Math.abs(n)%60).padStart(2,"0");
    const card=(name,when,visible)=>'<div><small>'+name+'</small><b>'+when+'</b>'+
      (visible?t("In top 10","İlk 10’da"):t("Outside top 10","İlk 10’da yok"))+'</div>';
    const ok=before===after && before===Number(s[0]>0 && s[0]<=10);
    panel.innerHTML='<b>'+head+'</b><div class="timing-cards">'+card("Türkiye",offset(-left),before)+
      card(cityName(city),s[5],s[1]>0 && s[1]<=10)+card("Türkiye",offset(right),after)+'</div>'+
      '<small>'+t("Offsets from local snapshot (min:sec). ","Şehir kaydına göre fark (dk:sn). ")+
      (ok?t("Both national records agree with the selected national observation.","İki Türkiye kaydı da seçilen Türkiye kaydıyla uyumlu."):
      t("At least one national record differs from the selected national observation.","En az bir Türkiye kaydı seçilen Türkiye kaydından farklı."))+'</small>';
  }
  function readout() {
    const s = series()[slot];
    timingCheck(s);
    const valid = Array.isArray(s);
    const addedAt20=valid && outcome(s,"10")==="neither" && outcome(s,"20")==="country_only";
    const nextDepth=valid && depth!=="full" && (addedAt20 || outcome(s,"20")==="both") ? "20" : "full";
    const canCompare=valid && ["10",nextDepth].includes(depth) && (addedAt20 || outcome(s,"10")==="country_only");
    $("quick-check").hidden=!canCompare;
    if(canCompare) {
      $("quick-note").textContent="Türkiye #"+s[0]+" · "+cityName(city)+" "+(s[1]?"#"+s[1]:t("absent","listesinde yok"));
      // Keep both decisions in rank order. The readout already announces the ranks.
      const decisions=$("quick-decisions");
      for(const [node,k] of [[decisions.firstElementChild,"10"],[decisions.lastElementChild,nextDepth]]) {
        const state=mismatch(s,k)?t("Mismatch","Uyumsuz"):t("Agreement","Uyumlu");
        node.innerHTML="<b>"+depthName(k)+"</b> "+state;
        if(k===depth) node.setAttribute("aria-current","true");
        else node.removeAttribute("aria-current");
      }
      $("quick-depth").dataset.next=depth==="10"?nextDepth:"10";
      $("quick-depth").textContent=depth!=="10"?t("Back to top 10","İlk 10’a dön"):
        nextDepth==="20"?t("Show top 20","İlk 20’yi göster"):t("Show full lists","Tam listeleri göster");
    }
    const rank = side => {
      const value = s[side];
      return `<div class="series"><div><span class="series-name ${side?"local":""}">${side ? cityName(city) : "Türkiye"}</span>
        <small>${s[side+4]} · ${s[side+2]}${t(" entries"," başlık")}</small></div>
        <strong>${value ? "#" + value : "—"}</strong></div>`;
    };
    let extra = "";
    if (valid && (!s[0] || !s[1])) extra = t("A dash means the label was absent.","Çizgi, etiketin listede olmadığını gösterir.");
    if (id==="234982") extra = t("The archive spells this label #FBvIST. This view preserves the original İ.","Arşivde #FBvIST yazıyor. Bu grafik sözlükteki İ harfini koruyor.");
    const scope = depth==="full" ? t("Full lists","Tam listeler")
      : depth==="pair_min" ? (valid ? t("First "+cutoff(s,0)+" on both lists","İki listede de ilk "+cutoff(s,0))
        : t("Equal length","Eşit uzunluk"))
      : t("Top ","İlk ")+depth;
    $("selection").textContent = interval(slot) + " · " + scope + " · " + result(s);
    $("readout").innerHTML = `<div><div class="snap-title">${dayNote(slot) || t("Selected interval","Seçili aralık")}</div>
      <div class="interval">${interval(slot)} <small>${t("TRT","TSİ")}</small></div></div>
      ${valid ? rank(0) + rank(1) : ""}
      <div class="status">${valid ? '<span class="kicker">'+scope+'</span>' : ""}<strong>${result(s)}</strong><p>${detail(s)}</p><small>${extra}</small></div>
      ${urlLink(fixture().source,t("Match label source","Etiket kaynağı"))}`;
  }

  function selectInterval(i) {
    slot = i;
    drawPlot();
    readout();
    all("#matrix button").forEach(btn=>{
      const selected = btn.dataset.city===city && +btn.dataset.slot===slot;
      btn.setAttribute("aria-pressed", selected);
      btn.tabIndex = selected ? 0 : -1;
    });
  }
  function setupChart() {
    const host = $("chart");
    host.innerHTML = '<svg aria-hidden="true"></svg><div class="empty-plot" hidden></div>';
    for(let i=0;i<12;i++){
      const b = document.createElement("button");
      b.className="slot";
      b.onclick=()=>selectInterval(i);
      b.onkeydown=e=>{
        if (!["ArrowRight","ArrowLeft","Home","End"].includes(e.key)) return;
        e.preventDefault();
        const j = {ArrowRight:Math.min(11,i+1),ArrowLeft:Math.max(0,i-1),Home:0,End:11}[e.key];
        selectInterval(j);
        host.querySelectorAll("button")[j].focus();
      };
      host.append(b);
    }
    new ResizeObserver(drawPlot).observe(host);
  }

  function renderMatrix() {
    $("matrix-help").textContent = matchKey()+" · "+depthName(depth)+" · "+t("Numbers mark the start of each half hour in minutes from kickoff. Select a cell to open the chart, or use the arrow keys and press Enter.",
      "Sayılar her yarım saatin maç başlangıcına göre kaçıncı dakikada başladığını gösterir. Grafiği açmak için bir hücreye dokun veya yön tuşlarıyla hücreyi seçip Enter’a bas.");
    const keys = [t("Both","İkisi de"),t("Türkiye only","Yalnız Türkiye"),t("City only","Yalnız şehir"),t("Neither","İkisinde de yok"),t("Excluded","Hesap dışı")];
    $("key").innerHTML = states.map((s,i)=>`<span><i class="${s}">${marks[i]}</i>${keys[i]}</span>`).join("");
    const head = series().map((_,i)=>`<span>${i>6?"+":""}${(i-6)*30}</span>`).join("");
    $("matrix").innerHTML = '<div class="matrix-row head"><span class="name"></span>'+head+'</div>' + cities.map(key=>{
      const cells = fixture().series[key].map((s,i)=>{
        const code = outcome(s);
        const selected = key===city && i===slot;
        return `<button class="${code}" data-city="${key}" data-slot="${i}" tabindex="${selected?0:-1}" aria-pressed="${selected}" aria-label="${labelFor(s,i,key)}">${marks[states.indexOf(code)]}</button>`;
      }).join("");
      return `<div class="matrix-row"><span class="name">${cityName(key)}</span>${cells}</div>`;
    }).join("");
  }

  function renderTimes() {
    const rows = series().map((s,i)=>{
      const cells = Array.isArray(s) ? [0,1].map(k=>`<td>${s[k+4]}<small>${s[k] || "—"} / ${s[2+k]}</small></td>`).join("") + "<td>" + result(s) + "</td>"
        : '<td colspan="3">'+reason(s)+'</td>';
      return '<tr><th scope="row">' + interval(i) + ' ' + dayNote(i) + '</th>' + cells + '</tr>';
    }).join("");
    $("times").innerHTML = `<table><caption class="table-caption">${matchKey()} · ${t("Local time in Türkiye · Rank / list length · Dash = absent","Türkiye saati · Sıra / liste uzunluğu · Çizgi = listede yok")}</caption><thead><tr>
      <th>${t("Interval","Aralık")}</th><th>Türkiye</th><th>${cityName(city)}</th><th>${depthName(depth)}</th></tr></thead><tbody>${rows}</tbody></table>`;
  }
  function renderMatch() {
    renderFilters();
    drawPlot();
    readout();
    phaseCounts();
    if ($("compare").open) renderMatrix();
    if ($("times").parentElement.open) renderTimes();
  }
  // Hold the post-kickoff sample fixed. A deeper cutoff can introduce
  // mismatches among pairs where neither top ten contained the label.
  const postPairs=fixtures.flatMap(f=>cities.flatMap(key=>f.series[key].slice(6))).filter(Array.isArray);
  const mismatch=(s,k)=>outcome(s,k).endsWith("_only");
  const flipCounts=[
    postPairs.filter(s=>mismatch(s,10)).length,
    postPairs.filter(s=>mismatch(s,10) && !mismatch(s,20)).length,
    postPairs.filter(s=>!mismatch(s,10) && mismatch(s,20)).length,
    postPairs.filter(s=>mismatch(s,20)).length
  ];
  const flips=[["234962",7],["247187",8]];
  function renderFlips() {
    const labels=[depthName(10), t("Resolved","Düzelen"),t("New","Yeni"),depthName(20)];
    $("switch-math").innerHTML=flipCounts.map((n,i)=>
      (i?'<span>'+["","−","+","="][i]+'</span>':"")+'<div><strong>'+n+'</strong><small>'+labels[i]+'</small></div>').join("");
    const heading='<div class="switch-row switch-key"><span>'+t("Match and ranks","Maç ve sıralar")+
      '</span><span>'+depthName(10)+'</span><span>'+depthName(20)+'</span></div>';
    $("switch-rows").innerHTML=heading+flips.map(([game,i],index)=>{
      const f=fixtures.find(item=>item.id===game), s=f.series.Istanbul[i];
      const title=date(f)+" · "+f.label;
      const rank="Türkiye #"+s[0]+" · "+(s[1]?"İstanbul #"+s[1]:t("Missing in İstanbul","İstanbul’da yok"));
      const cell=k=>{
        const value=result(s,"İstanbul",k);
        const state=mismatch(s,k)?t("Mismatch","Uyumsuz"):t("Agreement","Uyumlu");
        return '<button class="'+(mismatch(s,k)?"diff":"same")+'" data-flip="'+index+'" data-limit="'+k+
          '" data-heading="'+depthName(k)+'" aria-label="'+[title,rank,depthName(k),state,value,t("Open chart","Grafiği aç")].join(", ")+'">'+
          '<b>'+state+'</b><span>'+value+'</span></button>';
      };
      return '<div class="switch-row"><div><b>'+title+'</b><span>'+rank+'</span></div>'+cell(10)+cell(20)+'</div>';
    }).join("");
  }
  $("switch-rows").onclick=e=>{
    const button=e.target.closest("[data-flip]");
    if (!button) return;
    [id,slot]=flips[+button.dataset.flip];
    city="Istanbul";
    depth=button.dataset.limit;
    renderMatch();
    showPlot();
  };
  function renderFindings() {
    const rows = fold ? study.fold : study.frozen;
    $("measure-title").textContent=fold?t("Mean mismatch rate · I and İ merged","Ortalama uyuşmazlık oranı · I ve İ eşdeğer"):
      t("Mean mismatch rate","Ortalama uyuşmazlık oranı");
    const titles = [t("Top 10","İlk 10"),t("Equal length","Eşit uzunluk"),t("Full lists","Tam listeler")];
    const notes = [t("Primary","Ana analiz"),t("Post hoc","Ek kontrol"),t("Sensitivity","Duyarlılık")];
    const bar = (value,period)=>`<div style="width:${value/8*100}%"><span aria-label="${period} ${percent(value)}">${percent(value)}</span></div>`;
    $("rates").innerHTML = [0,2,1].map(i=>{
      const [pre,post,diff] = rows[i];
      return `<div class="rate-row"><div><b>${titles[i]}</b><small>${fold?t("Spelling check","Yazım kontrolü"):notes[i]}</small></div>
        <div class="bars">${bar(pre,t("Before","Önce"))}${bar(post,t("After","Sonra"))}</div>
        <strong>${signed(diff)}<small>${t("percentage points","yüzde puanı")}</small></strong></div>`;
    }).join("");
    $("rate-note").textContent = fold ? t("Merging dotted and dotless i changed only the İstanbulspor match. At equal length the difference stayed close to zero but switched sign. This post hoc check changes these bars only. The match explorer keeps the original spelling.",
      "21 maçta i ve ı harflerini eşdeğer sayınca yalnız İstanbulspor maçı değişti. Eşit uzunlukta fark sıfıra yakın kaldı ancak yön değiştirdi. Bu ek kontrol yalnızca bu çubukları değiştirir. Maç incelemesi özgün yazımı korur.")
      : t("Counting all pairs gives 100 / 1,456 = 6.87% after kickoff. Giving cities equal weight within each match and then averaging the 21 matches gives 6.77%. Changes use unrounded rates. Equal length stops both lists at the end of the shorter one.",
      "Başlama anından sonraki tüm çiftleri sayınca 100 / 1.456 = %6,87 buluyoruz. Her maçta şehirlere eşit ağırlık verip 21 maçın ortalamasını alınca oran %6,77 oluyor. Farkları yuvarlamadan önce hesapladık. Eşit uzunlukta iki listeyi kısa olanın bittiği sırada kestik.");
    all("#spelling button").forEach((b,i)=>b.setAttribute("aria-pressed",!!i===fold));
    $("spelling-check").querySelector("summary").textContent=fold
      ? t("I and İ merged · Change rule","I ve İ birleştirildi · Kuralı değiştir")
      : t("Test the spelling rule","Yazım kuralını dene");
  }

  function renderGames() {
    let both=0, up=0, down=0;
    $("game-list").innerHTML = fixtures.map(f=>{
      const [top,full]=["10","full"].map(limit=>average(cities.map(key=>
        phaseStats(f.series[key],6,limit).pct-phaseStats(f.series[key],0,limit).pct)));
      const match=top>0 && full<0;
      if(match) both++;
      if(top>0) up++;
      if(top<0) down++;
      const opponent=f.home==="Fenerbahçe"?f.away:f.home;
      const bar=(v,label)=>'<span class="game-cell"><span class="sr-only">'+label+' </span>'+
        (v===0?number(0):signed(v))+'<span class="game-line"><i style="left:'+
        (50+Math.min(v,0)*1.25)+'%;width:'+Math.abs(v)*1.25+'%"></i></span></span>';
      return '<button class="game-row" data-game="'+f.id+'"><span><small>'+date(f)+
        (match?' <b>◆</b>':'')+'</small>'+opponent+'</span>'+bar(top,t("Top 10","İlk 10"))+
        bar(full,t("Full lists","Tam liste"))+'</button>';
    }).join("");
    const flat=fixtures.length-up-down;
    $("game-summary").textContent=t(
      "Top-ten disagreement rose in "+up+" matches, fell in "+down+" and stayed flat in "+flat+". Only "+both+" matches (◆) showed both a top-ten rise and a full-list decline.",
      "İlk 10’da uyuşmazlık "+up+" maçta arttı, "+down+" maçta azaldı, "+flat+" maçta değişmedi. Yalnızca "+both+" maçta (◆) ilk 10’da artış ve tam listede düşüş birlikte görüldü.");
  }
  $("game-list").onclick=e=>{
    const row=e.target.closest("[data-game]");
    if(!row) return;
    id=row.dataset.game;
    depth="10";
    slot=series().findIndex((s,i)=>i>=6 && Array.isArray(s));
    renderMatch();
    $("explorer").scrollIntoView();
    $("fixture").focus({preventScroll:true});
  };
  function renderIntervals() {
    const chart = window.MATCH_INTERVALS;
    const [change,lower,upper] = chart["10"].map(signed);
    $("primary-summary").textContent = t(
      `The average change was ${change} percentage points (95% interval ${lower} to ${upper}). A small decline is also plausible.`,
      `Ortalama değişim ${change} yüzde puanıydı (%95 aralık ${lower} ile ${upper}). Küçük bir düşüş de olası.`);
    for(const [host,k] of [["primary-delta","10"],["paired-delta","10_minus_full"]]) {
      const [value,low,high]=chart[k].map(signed);
      $(host).innerHTML=value+' <span>'+t("95% interval ","%95 aralık ")+low+t(" to "," ile ")+high+'</span>';
    }
    const levels = [["10",t("Top 10","İlk 10")],["full",t("Full lists","Tam listeler")],
      ["pair_min",t("Equal length","Eşit uzunluk")]];
    const scale = n => (n+10)*5;
    $("intervals").innerHTML = levels.map(([key,title])=>{
      const [delta,low,high] = chart[key];
      return `<div class="ci-row" data-ci="${key}"><b>${title}</b>
        <div class="ci-range" aria-hidden="true"><i style="left:${scale(low)}%;width:${scale(high)-scale(low)}%"></i>
        <em style="left:${scale(delta)}%"></em></div>
        <span><strong>${signed(delta)}</strong> [${signed(low)}, ${signed(high)}]</span></div>`;
    }).join("")+'<div class="ci-row ci-axis"><div class="ci-ticks"><span>−10</span><span>0</span><span>+10</span></div><span>'+
      t("Percentage points","Yüzde puanı")+'</span></div>';
    const [d,l,h] = chart["10_minus_full"].map(signed);
    const [adjusted,a,b] = chart["10_minus_pair_min"].map(signed);
    const equalGap=t("Stopping both lists at the shorter length reduces the gap to "+adjusted+" points (95% interval "+a+" to "+b+").",
      "İki listeyi de kısa olanın sonunda kesince fark "+adjusted+" puana iniyor (%95 aralık "+a+" ile "+b+").");
    $("equal-gap").textContent=equalGap;
    $("contrast").textContent = t(
      "Subtracting the full-list change from the top-ten change within each match gave a mean gap of "+d+" points (95% interval "+l+" to "+h+"). ",
      "Her maçın ilk 10 değişiminden tam liste değişimini çıkarınca ortalama fark "+d+" puan oldu (%95 aralık "+l+" ile "+h+"). ")+equalGap;
  }

  // Exploratory omission check. Always use the original top ten, irrespective of the other controls.
  let omitted = "Istanbul";
  const profiles = Array.from({length:33},(_,i)=>{
    const changes = cities.map(key=>average(fixtures.map(f=>
      phaseStats(f.series[key],6,i+1).pct-phaseStats(f.series[key],0,i+1).pct)));
    return [average(changes),...cities.map((_,j)=>average(changes.filter((v,k)=>k!==j)))];
  });
  function renderProfile() {
    const rank=+$("profile-range").value, j=cities.indexOf(omitted)+1;
    const [a,b]=[0,j].map(k=>signed(profiles[rank-1][k]));
    const name=cityName(omitted);
    const labels=[t("Top "+rank,"İlk "+rank),t("12 cities","12 şehir")+" "+a,
      t("Without "+name,name+" hariç")+" "+b];
    $("profile-key").innerHTML=labels.map(s=>"<b>"+s+"</b>").join("");
    $("profile-range").setAttribute("aria-valuetext",labels.join(", ")+t(" percentage points"," yüzde puanı"));
    const line=k=>profiles.map((row,i)=>30*i+","+(8-row[k])*24).join(" ");
    const x=(rank-1)*30;
    $("profile-lines").innerHTML=[0,48,96,144,192,240].map(y=>
      `<path d="M0 ${y}H960" stroke="${y===192?'#53647e':'#dce3ec'}"/>`).join("")+
      `<path d="M${x} 0V240" stroke="#53647e" stroke-dasharray="4 4"/>`+
      [0,j].map(k=>`<polyline points="${line(k)}" stroke="${k?'#a85b00':'#305fae'}" stroke-width="3" stroke-dasharray="${k?'7 5':'none'}" vector-effect="non-scaling-stroke"/>`).join("");
    const negative=profiles.filter(row=>row[j]<-1e-9).length;
    $("profile-text").textContent=t(
      "The 12-city estimate is positive at all 33 cutoffs. Without "+name+", it is negative at "+negative+" of 33. These are related estimates, not independent tests. The primary top-ten interval includes zero.",
      "12 şehirle 33 sınırın tamamında tahmin pozitif. "+name+" hariç tutulduğunda "+(negative?negative+" sınırda negatif.":"hiçbir sınırda negatif değil.")+" Bu tahminler birbirine bağlı. Ana analizde ilk 10 için güven aralığı sıfırı içeriyor.");
  }
  $("profile-range").oninput=renderProfile;
  $("profile-city").onchange=e=>selectOmission(e.target.value);
  const cityStats = cities.map(key=>{
    const post = fixtures.flatMap(f=>f.series[key].slice(6)).filter(Array.isArray);
    const mismatches = post.filter(s=>outcome(s,"10").endsWith("_only"));
    const below = mismatches.filter(s=>s[1]>10).length;
    const delta = average(fixtures.map(f=>phaseStats(f.series[key],6,"10").pct-phaseStats(f.series[key],0,"10").pct));
    return {key,delta,n:post.length,hits:mismatches.length,below};
  }).sort((a,b)=>b.hits-a.hits);

  const belowCount=cityStats.reduce((sum,c)=>sum+c.below,0);
  const mismatchCount=cityStats.reduce((sum,c)=>sum+c.hits,0);
  $("below-count").textContent=belowCount;
  $("absent-count").textContent=mismatchCount-belowCount;
  // Freeze membership at the original post-kickoff top ten. Exploring a pair
  // at a different depth must never swap new mismatches into these 100.
  const cases = fixtures.flatMap(f=>cities.flatMap(key=>f.series[key].flatMap((s,i)=>
    i>=6 && outcome(s,"10")==="country_only" ? [{f,key,i,s}] : [])));
  function renderFollowup() {
    const follow = cases.filter(({f,key,i})=>Array.isArray(f.series[key][i+1]));
    $("follow-bars").innerHTML=[true,false].map(local=>{
      const rows=follow.filter(({key})=>(key==="Istanbul")===local);
      const hits=rows.filter(({f,key,i})=>{
        const rank=f.series[key][i+1][1];
        return rank>0 && rank<=10;
      }).length;
      const pct=Math.round(100*hits/rows.length);
      return '<div><b>'+(local?"İstanbul":t("Other cities","Diğer şehirler"))+'</b>'+
        '<span aria-hidden="true"><i style="width:'+pct+'%"></i></span><span>'+hits+' / '+rows.length+
        '</span><strong>'+t(pct+"%","%"+pct)+'</strong></div>';
    }).join("");
    // The two cities share both national records. Read every rank from the paired slots.
    const [game,start]=flips[0], f=fixtures.find(g=>g.id===game);
    $("follow-example").innerHTML=["","Istanbul","Izmir"].map(key=>{
      const label=key?cityName(key):"Türkiye", side=key?1:0;
      return '<tr><th scope="row">'+label+'</th>'+[start,start+1].map(i=>{
        const s=f.series[key||"Istanbul"][i], rank=s[side], time=s[4+side];
        const value='<b>#'+rank+'</b><small>'+time+'</small>';
        const aria=[label,"#"+rank,time,t("Open chart","Grafiği aç")].join(", ");
        return '<td>'+(key?'<button data-city="'+key+'" data-slot="'+i+'" aria-label="'+aria+'">'+value+'</button>':value)+'</td>';
      }).join("")+'</tr>';
    }).join("");
  }
  $("follow-example").onclick=e=>{
    const button=e.target.closest("button[data-city]");
    if(button) openPair({f:fixtures.find(f=>f.id===flips[0][0]),key:button.dataset.city,i:+button.dataset.slot});
  };
  function renderTimeline({f,key,i}) {
    const slots=f.series[key], next=slots[i+1];
    const caption=cityName(key)+" · "+t("Rank every half hour","Yarım saatlik sıralar");
    const row=slots.slice(6).map((s,j)=>{
      const value=Array.isArray(s)?s[1]||0:null;
      const cell=value===null?"×":value?"#"+value:"—";
      const current=i===j+6?' aria-current="true"':"";
      return '<span'+current+'><small>+'+(30*j)+'</small><b>'+cell+'</b></span>';
    }).join("");
    const status=i===11?t("Last interval in the study window.","İncelemenin son aralığı."):
      !Array.isArray(next)?t("No valid pair in the next interval.","Sonraki aralıkta geçerli çift yok."):
      t("Next half hour · ","Sonraki yarım saat · ")+next[5]+" · "+
        (next[1]?("#"+next[1]+(next[1]<=10?t(" in the top ten"," ilk 10’da"):t(" outside the top ten"," ilk 10 dışında"))):t("Absent","Listede yok"));
    $("pair-timeline").innerHTML='<b>'+caption+'</b><div>'+row+'</div><span>'+status+'</span>';
  }
  const bands = [[11,20],[21,33],[34,Infinity],[0,0]].map(([lo,hi])=>
    cases.filter(({s})=>s[1]>=lo && s[1]<=hi).sort((a,b)=>
      a.f.kickoff.localeCompare(b.f.kickoff) || a.i-b.i || cities.indexOf(a.key)-cities.indexOf(b.key)));
  const displayCases=bands.flat();
  // Only the original absences are eligible here. Keep the primary chart unchanged.
  const nameCases=bands[3].map(entry=>{
    const {f,key,i}=entry;
    return {...entry, ranks:window.FIXTURE_NAMES[[f.id,key,i].join("|")]};
  }).filter(entry=>entry.ranks);
  let nameIndex=0;
  function renderNameRanks() {
    const {f,key,s,ranks}=nameCases[nameIndex];
    const rank=value=>value ? "#"+value : t("Absent","Yok");
    const heading=(region,time)=>`<th scope="col">${region}<small>${time}</small></th>`;
    const line=(label,a,b)=>`<tr><th scope="row">${label}</th><td>${rank(a)}</td><td>${rank(b)}</td></tr>`;
    $("name-ranks").innerHTML=`<table><thead><tr><th scope="col">${t("Search term","Aranan ifade")}</th>
      ${heading("Türkiye",s[4])}${heading(cityName(key),s[5])}</tr></thead>
      <tbody>${line(f.label,s[0],s[1])}${line(f.home+" - "+f.away,...ranks)}</tbody></table>`;
  }
  function renderNames() {
    $("name-case").replaceChildren(...nameCases.map(({f,key,s},k)=>new Option(
      [date(f),cityName(key),s[5]].join(" · "), k)));
    $("name-case").selectedIndex=nameIndex;
    renderNameRanks();
  }
  $("name-case").onchange=e=>{
    nameIndex=e.target.selectedIndex;
    renderNameRanks();
  };
  const highlighted = [["234962",7],["234850",11],["234962",11],["234850",6]];
  const choices = bands.map((band,k)=>Math.max(0,band.findIndex(({f,key,i})=>
    key==="Istanbul" && f.id===highlighted[k][0] && i===highlighted[k][1])));
  let group=0;
  const chosen = ()=>bands[group][choices[group]];
  $("story-grid").innerHTML=displayCases.map(({s})=>s[1]?"<i></i>":"<i class='absent'></i>").join("");
  function renderProof() {
    const entry=chosen(), {s,f,key}=entry;
    renderTimeline(entry);
    const row=(name,side)=>'<div><span class="series-name '+(side?"local":"")+'">'+name+
      '</span><small>'+s[4+side]+'</small><strong>'+(s[side]||"—")+' / '+s[2+side]+'</strong></div>';
    $("pair-proof").innerHTML='<b>'+f.label+'</b> · '+t("Rank / list length","Sıra / liste uzunluğu")+
      row("Türkiye",0)+row(cityName(key),1);
    const square=displayCases.indexOf(entry);
    all("#story-grid i").forEach((el,k)=>el.classList.toggle("current",k===square));
  }
  function selectGroup(k) {
    group=k;
    all("#rank-groups button").forEach((b,j)=>b.setAttribute("aria-pressed",j===group));
    $("pair").replaceChildren(...bands[group].map(({f,key,s},index)=>new Option(
      [date(f),cityName(key),s[5].slice(0,5),s[1]?"#"+s[1]:t("absent","yok")].join(" · "), index)));
    $("pair").selectedIndex=choices[group];
    renderProof();
  }
  function renderTrace() {
    const names=["11–20","21–33","34+",t("Not listed","Listede yok")];
    const max=Math.max(...bands.map(b=>b.length));
    $("rank-groups").innerHTML=bands.map((band,k)=>
      '<button aria-controls="pair"><span>'+names[k]+'</span><i style="width:'+band.length*100/max+
      '%"></i><b>'+band.length+'</b></button>').join("");
    all("#rank-groups button").forEach((b,k)=>b.onclick=()=>selectGroup(k));
    selectGroup(group);
  }
  $("pair").onchange=e=>{
    choices[group]=e.target.selectedIndex;
    renderProof();
  };
  $("all-pairs").onclick=e=>{
    e.preventDefault();
    $("trace").open=true;
    $("trace").scrollIntoView({block:"start"});
    $("trace").querySelector("summary").focus({preventScroll:true});
  };
  function openPair({f,key,i}) {
    [id,city,slot,depth]=[f.id,key,i,"10"];
    renderMatch();
    showPlot();
  }
  $("see-pair").onclick=()=>openPair(chosen());
  $("name-chart").onclick=()=>openPair(nameCases[nameIndex]);
  function selectOmission(key) {
    omitted = key;
    $("profile-city").value=key;
    renderProfile();
    const estimate = average(cityStats.filter(c=>c.key!==key).map(c=>c.delta));
    const caption = t("Without "+cityName(key),cityName(key)+" hariç");
    $("omission-result").innerHTML =
      '<div><span>'+t("All 12 cities","12 şehrin tümü")+'</span><strong>'+signed(study.frozen[0][2])+'</strong></div>'+
      icon("next")+'<div><span>'+caption+'</span><strong>'+signed(estimate)+'</strong></div>';
    all("#cities button").forEach(button=>{
      const active=button.dataset.omit===key;
      button.setAttribute("aria-pressed",active);
      button.querySelector("small").textContent = active ? caption + " · " + signed(estimate) + t(" pp"," puan") : "";
    });
  }

  function renderCities() {
    $("profile-city").innerHTML=cities.map(key=>'<option value="'+key+'">'+cityName(key)+'</option>').join("");
    const scale = 100 / cityStats[0].hits;
    $("cities").innerHTML = cityStats.map(({key,n,hits,below})=>{
      const name = cityName(key);
      const label = t("Leave out "+name+". "+hits+" mismatches in "+n+" pairs. "+below+" below the local top ten.",
        name+" hariç hesapla. "+n+" çiftte "+hits+" uyuşmazlık. Bunların "+below+" tanesi şehirde 10. sıranın altında.");
      return `<button data-omit="${key}" aria-label="${label}"><span>${name}</span>
        <span class="track"><i style="width:${below*scale}%"></i><i style="width:${(hits-below)*scale}%"></i></span>
        <span><b>${hits}</b> / ${n}</span><small></small></button>`;
    }).join("");
    selectOmission(omitted);
  }
  $("cities").onclick=e=>{
    const target=e.target.closest("[data-omit]");
    if(target) selectOmission(target.dataset.omit);
  };

  function renderMethod() {
    const sections = [
      [t("Why one label per match?","Neden maç başına tek etiket?"),
       t("With city, time and rank hidden, I marked three of 11 pilot labels as match-specific. They mapped to two games on the calendar. One label pointed to another sport and seven were ambiguous. This was a personal check. The main analysis used 19 sourced hashtags and two home–away pairings. Other phrases can go uncounted.",
         "Şehir, saat ve sıra gizliyken 11 pilot başlığın üçünü maça özgü buldum. Bunlar fikstürde iki maça karşılık geldi. Biri başka bir branşa aitti, yedisi belirsizdi. Bu kişisel bir değerlendirmeydi. Ana analizde 19 maç için kaynaklı hashtag, ikisi için takım eşleşmesi kullandık. Başka ifadeler gözden kaçabilir."),
       "/blob/main/outputs/selim_pilot_responses.csv",t("See Selim’s pilot responses","Selim’in pilot yanıtları")],
      [t("How exact is a match?","İfadeler nasıl eşleştirildi?"),
       t("I compared whole trend names after Unicode normalization, Turkish lowercasing and replacing punctuation with spaces. Extra spaces collapse. The dotted İ and the dotless I stay distinct. As an exploratory check, I also searched for the two short team names together in home–away order.",
         "Unicode normalleştirmesi yaptım, Türkçe kurallarıyla küçük harfe çevirdim, noktalama işaretlerini boşlukla değiştirdim ve fazla boşlukları sildim. İ ve I ayrı kaldı. Başlığın tamamını eşleştirdim. Ek kontrolde iki takımın kısa adını ev sahibi önce gelecek şekilde birlikte aradım."),
       "/blob/main/EVIDENCE.md#what-if-we-also-look-for-the-fixture-name",t("See the seven cases","Yedi örneği incele")],
      [t("What does the fixture calendar add?","Fikstür bu araştırmaya ne katıyor?"),
       t("Najafi and colleagues already found distinctive trends in İstanbul. I chose games by date, kept three whose labels never appeared and checked the same pairs of lists at different depths. That separates a label below tenth place from one absent from that city snapshot.",
         "Najafi ve arkadaşları İstanbul’un kendine özgü gündemini daha önce göstermişti. Maçları fikstürden seçtim. Etiketi hiç görünmeyen üç maç da hesapta kaldı. Aynı kayıtları farklı sıralarda keserek etiketin şehirde aşağıda mı kaldığını, yoksa o anki listede hiç mi yer almadığını ayırdım."),
       "https://www.nature.com/articles/s41598-024-58006-w#Fig6",t("Earlier research · Figure 6","Önceki araştırma · Şekil 6")],
      [t("Can the same hashtag appear at another game?","Aynı etiket başka bir maçta da görünebilir mi?"),
       t("On 4 June, Türkiye’s 21:11 list ranked #GSvFB first and the January derby label #FBvGS 27th. I checked each study game’s lists for the other 20 labels. This was the only overlap among those 21 games, confined to 11 snapshots in one half hour. The June label ranked first in all 11. The lists cannot tell us which game people meant.",
         "4 Haziran saat 21.11’de Türkiye listesinde #GSvFB birinci, ocak derbisinde izlediğim #FBvGS ise 27. sıradaydı. Her maçın listelerinde diğer 20 etiketi aradım. Ana örneklemdeki tek örtüşme bu derbide aynı yarım saatteki 11 kayıtta görüldü. Haziran etiketi 11’inde de birinciydi. Listelerden insanların hangi maçı kastettiğini bilemeyiz."),
       "/blob/main/EVIDENCE.md#can-a-label-appear-during-another-match",t("Check all 21 games and the five pilot tags","21 maçı ve beş pilot etiketini incele")],
      [t("How much did one game contribute to the 56?","56 karşılaştırmanın kaçı tek maçtan geldi?"),
       t("Rizespor supplied 19 of the 56 lower ranks and 25 of the 100 mismatches. Without it the fraction is 37/75. Omitting Konyaspor as well gives 26/63. These two games contributed the most lower ranks. All 21 games stay in the main estimate.",
         "19 Ocak’taki Rizespor maçında 25 uyuşmazlığın 19’unda etiket şehirde 10. sıranın altındaydı. Bu maç çıkarılınca oran 37/75’e, Konyaspor da çıkarılınca 26/63’e iniyor. Bu iki maç 56 örneğe en çok katkı yapanlardı. Ana tahminde 21 maçın tamamı var."),
       "/blob/main/outputs/headline_by_fixture.csv",t("See counts by match","Maçlara göre sayılar")],
      [t("Where did the lists come from?","Listeler nereden geldi?"),
       t("The #Secim2023 research archive includes Twitter trends for Türkiye and 12 cities. We matched those records to the football calendar for January–June 2023. Two of 28 fixtures were awarded without play. We used five May games to develop the method and kept the remaining 21 for analysis. The stadium cover is an AI illustration.",
         "#Secim2023 araştırma arşivi, Türkiye ve 12 şehrin Twitter gündem listelerini içeriyor. Bu verileri Ocak–Haziran 2023 maç takvimiyle eşleştirdik. 28 maçtan ikisi hükmen sonuçlandı. Mayıstaki beş maçı yöntemi geliştirmek için ayırdık. Kalan 21 maçı analiz ettik. Stadyum görseli yapay zekâyla üretilmiş bir illüstrasyondur."),
       "https://doi.org/10.7910/DVN/QJA1ZW",t("Harvard Dataverse · v8","Harvard Dataverse · v8")],
      [t("How were snapshots paired?","Kayıtlar nasıl eşleştirildi?"),
       t("Rank is the position in the archived list. In each half hour we took the national snapshot nearest its midpoint, then the nearest city snapshot in that interval. Of 3,024 planned pairs, 37 lacked a snapshot and 84 were over ten minutes apart. The 2,903 valid pairs used 250 national snapshots. The median gap was 2 minutes 20 seconds. A trend can move within that gap. Lines connect half-hour midpoints. The table gives actual times.",
         "Sıra, arşivdeki listenin başından itibaren sayılır. Her yarım saatin ortasına en yakın Türkiye kaydını ve aynı aralıkta bu kayda en yakın şehir kaydını aldık. Planlanan 3.024 çiftin 37’sinde eksik kayıt, 84’ünde 10 dakikadan fazla fark vardı. 2.903 geçerli çiftte 250 farklı Türkiye kaydı kullanıldı. Ortanca zaman farkı 2 dakika 20 saniyeydi. Bu sırada gündem değişebilir. Çizgiler yarım saatlerin orta noktalarını birleştiriyor. Tabloda gerçek saatler var."),
       "/blob/main/outputs/paired_windows.csv",t("See the paired records","Eşleşen kayıtlar")],
      [t("How certain is the result?","Sonuç ne kadar kesin?"),
       t("Cities can share a national snapshot. We resampled whole matches 10,000 times for the 95% interval. Only six matches showed both a top-ten rise and a full-list fall. Missing pairs could also change the overall direction. The equal-length and spelling checks came after the main analysis. AI assisted with research, code, validation and editing.",
         "Şehirler aynı Türkiye kaydını paylaşabiliyor. %95 güven aralığı için maçları bütün halinde 10.000 kez yeniden örnekledik. Yalnızca altı maçta ilk 10’da artış ve tam listede azalma birlikte görüldü. Eksik çiftler de sonucun yönünü değiştirebilir. Eşit uzunluk ve yazım kontrollerini ana analizden sonra yaptık. Yapay zekâ araştırma, kod, doğrulama ve yazım süreçlerine yardımcı oldu."),
       "/blob/main/PROJE_PROTOKOLU.md",t("Study protocol and limitations","Araştırma protokolü ve sınırlar")],
    ];
    const expanded = all("#methods details").map(el=>el.open);
    $("methods").innerHTML = sections.map(([heading,description,path,label],i) =>
      `<details ${expanded[i]?"open":""}><summary>${heading}${icon("plus")}</summary><p>${description}</p>${urlLink(path.startsWith("/") ? repo+path : path,label)}</details>`
    ).join("");
  }

  // Estimated separately from the 21-game explorer. See extension/comparison.csv.
  let clubNext = false;
  function renderClubs() {
    $("club-now").setAttribute("aria-pressed", !clubNext);
    $("club-next").setAttribute("aria-pressed", clubNext);
    const caption = clubNext
      ? t("Shared misses · How often did the label enter the city’s top ten in the next half hour? Each game counts equally.",
          "Ortak kaçırmalar · İki tarafın da kaçırdığı etiket sonraki yarım saatte şehirde ne sıklıkla ilk 10’a girdi? Her maç eşit ağırlıkta.")
      : t("When the label made Türkiye’s top ten in the three hours from kickoff, how often did it miss the city’s?",
          "Başlama vuruşundan itibaren üç saat içinde Türkiye’de ilk 10’a giren etiket şehirde ilk 10’u ne sıklıkla kaçırdı?");
    const samples = clubNext
      ? [[15,23,56.666667,59.960317],[7,11,28.571429,86.054422]]
      : [[33,149,47.979798,12.253750],[18,93,58.240741,4.372428]];
    const bar = (name,pct) => '<div class="club-rate"><span>'+name+'</span><i aria-hidden="true"><span style="width:'+pct+'%"></span></i><b>'+percent(pct)+'</b></div>';
    $("club-bars").innerHTML = "<p>"+caption+"</p>"+samples.map(([games,records,ist,rest],i) => {
      const team = i===0 ? t("Without Fenerbahçe","Fenerbahçe hariç") : "Fenerbahçe";
      const scale = games+t(" games · "," maç · ")+records+t(" shared snapshots"," ortak kayıt");
      return "<h3>"+team+"<span>"+scale+"</span></h3>"+bar("İstanbul",ist)+bar(t("Other cities","Diğer şehirler"),rest);
    }).join("");
    if (clubNext) {
      const caption = t("All eligible misses · entries / pairs","İzlenebilen tüm kaçırmalar · giriş / çift");
      const header = "<thead><tr><th scope=\"col\">"+t("Sample","Örneklem")+"</th><th scope=\"col\">İstanbul</th><th scope=\"col\">"+t("Others","Diğerleri")+"</th></tr></thead>";
      const lines = [
        [t("Without Fenerbahçe · 28 games","Fenerbahçe hariç · 28 maç"),"12/51","81/155"],
        [t("Fenerbahçe · 14 games","Fenerbahçe · 14 maç"),"6/40","36/45"]
      ];
      const body = lines.map(([name,a,b])=>'<tr><th scope="row">'+name+'</th><td>'+a+'</td><td>'+b+'</td></tr>').join("");
      $("club-bars").insertAdjacentHTML("beforeend","<table><caption>"+caption+"</caption>"+header+"<tbody>"+body+"</tbody></table>");
    }
    const note = clubNext
      ? t("Without Fenerbahçe, İstanbul’s entry rate was 28.73 points lower across all eligible pairs. The chart keeps 23 of 51 İstanbul cases with a shared miss. Weighting the 15 games equally gives −3.29 points. The post hoc 95% bootstrap interval (−26.11 to +20.09) allows a large gap in either direction.",
          "Fenerbahçe hariç tüm geçerli çiftlerde İstanbul’un giriş oranı 28,73 puan daha düşüktü. Grafikte İstanbul’daki 51 gözlemden yalnızca 23 ortak kaçırma kaldı. 15 maça eşit ağırlık verince fark −3,29 puan oldu. Sonradan hesaplanan %95 bootstrap aralığı (−26,11 ile +20,09) iki yönde de büyük bir fark olabileceğini gösteriyor.")
      : t("In the 33 games, the gap was 35.73 points (95% bootstrap interval +21.35 to +50.93). Lower ranks accounted for 17.60 points and absences for 18.13.",
          "33 maçta fark 35,73 puandı (%95 bootstrap aralığı +21,35 ile +50,93). Bunun 17,60 puanı alt sıralardan, 18,13 puanı etiketin listede bulunmamasından geldi.");
    $("club-bars").insertAdjacentHTML("beforeend","<p>"+note+"</p>");
  }
  $("club-now").addEventListener("click",()=>{clubNext=false;renderClubs();});
  $("club-next").addEventListener("click",()=>{clubNext=true;renderClubs();});

  const staticCopy = all("[data-tr]").map(el=>[el,el.textContent,el.dataset.tr]);
  // Coordinates use the actual container width, so labels stay readable on a phone.
  const clockData = window.MATCH_CLOCK;
  let longBlocks = false, selectedHalf = 11;
  const countLocal = n => n.toLocaleString(t("en-GB","tr-TR"));
  const timeLabel = (x,y,value,anchor="middle",style="") =>
    '<text x="'+x+'" y="'+y+'" text-anchor="'+anchor+'" class="'+style+'">'+value+'</text>';
  const timeLine = (x,y,x2,y2,style="") =>
    '<line x1="'+x+'" y1="'+y+'" x2="'+x2+'" y2="'+y2+'" class="'+style+'"/>';

  function timeAxes(width,max) {
    const left=26, right=width-12, top=24, bottom=width<490 ? 162 : 200;
    const x = r => left + (right-left)*r, y = v => bottom - (bottom-top)*v/max;
    let grid="";
    for (let i=0;i<=4;i++) {
      const v=i*max/4;
      grid+=timeLine(left,y(v),right,y(v),"guide")+timeLabel(left-8,y(v)+4,v,"end");
    }
    const svg = inner => '<svg width="'+width+'" height="'+(bottom+30)+'" viewBox="0 0 '+width+' '+(bottom+30)+
      '" aria-hidden="true">'+grid+inner+'</svg>';
    return {x,y,svg,bottom,top};
  }

  function drawClock() {
    const plot=$("clock-plot"), input=$("clock-target"), tick=+input.value;
    if (!clockData || !plot.clientWidth) return;
    const {x,y,svg,bottom,top}=timeAxes(plot.clientWidth,4);
    const rows=clockData.steps;
    const d=rows.findLast(r=>r[0]<=tick);
    const cx=x(tick/1800);
    const stamp=[Math.floor(tick/60),tick%60].map(n=>String(n).padStart(2,"0")).join(":");
    const stepLine=(j,cls)=>{
      let path="M"+x(0)+" "+y(rows[0][j]);
      for (let i=1;i<rows.length;i++) {
        if (rows[i][j]!==rows[i-1][j]) path+="H"+x(rows[i][0]/1800)+"V"+y(rows[i][j]);
      }
      return '<path class="'+cls+'" d="'+path+'H'+x(1)+'"/>';
    };
    let labels=timeLabel(x(0),13,t("Change in percentage points","Değişim, yüzde puanı"),"start","unit");
    for(let m=0;m<=30;m+=5) labels+=timeLabel(x(m/30),bottom+20,m);
    const point=(v,cls)=>'<circle class="dot '+cls+'" cx="'+cx+'" cy="'+y(v)+'" r="4.5"/>';
    plot.innerHTML=svg(labels+stepLine(6,"second")+stepLine(3,"first")+
      timeLine(cx,top,cx,bottom,"cursor")+point(d[6],"second")+point(d[3],"first"));
    const pairCount=countLocal(d[7]+d[8]);
    const fixed=signed(d[3]), free=signed(d[6]);
    $("clock-readout").innerHTML='<div><b>'+stamp+'</b>'+t("min : sec","dk : sn")+'</div>'+
      '<div><b>'+fixed+'</b>'+t("Same slots","Aynı aralıklar")+'</div>'+
      '<div><b>'+free+'</b>'+pairCount+t(" eligible pairs"," geçerli çift")+'</div>';
    input.setAttribute("aria-valuetext",stamp+t(" into the bin. Same slots ",". Aynı aralıklar ")+fixed+
      t(" points. Reselected "," puan. Yeniden seçilenler ")+free+t(" points."," puan."));
    all("#clock-presets button").forEach(b=>b.setAttribute("aria-pressed",+b.dataset.second===tick));
  }

  function drawEvening() {
    const plot=$("evening-plot"),w=plot.clientWidth;
    if (!clockData || !w) return;
    const rows=longBlocks ? clockData.blocks : clockData.halves;
    const n=rows.length, span=360/n, i=Math.floor(selectedHalf*n/12);
    const {x,y,svg,bottom}=timeAxes(w,80);
    const center=j=>x((j+.5)/n);
    const series=(key,cls)=>{
      const path=rows.map((r,k)=>center(k)+","+y(r[key])).join(" ");
      return '<polyline class="'+cls+'" points="'+path+'"/>'+rows.map((r,k)=>
        '<circle class="dot '+cls+'" cx="'+center(k)+'" cy="'+y(r[key])+'" r="'+(i===k?5:3.4)+'"/>').join("");
    };
    const signedMin=v=>v===0 ? "0" : (v>0 ? "+" : "−")+Math.abs(v);
    const period=k=>signedMin(k*span-180)+" → "+signedMin((k+1)*span-180);
    let grid=timeLine(x(.5),20,x(.5),bottom,"divider")+
      timeLabel(x(.5),13,t("Kickoff","Başlama"),"middle","unit");
    const stride=longBlocks ? 1 : (w<380?3:2);
    for (let j=0;j<=n;j+=stride) {
      grid+=timeLabel(x(j/n),bottom+21,signedMin(j*span-180),j===n ? "end" : j===0 ? "start" : "middle");
    }
    const shade='<rect class="band" x="'+x(i/n)+'" y="23" width="'+(x(1)-x(0))/n+'" height="'+(bottom-22)+'"/>';
    // Keep the same buttons and focus when navigating across the chart with arrow keys.
    if (plot.querySelectorAll("button").length!==n) {
      plot.innerHTML='<div class="evening-lines"></div><div class="evening-hits">'+
        rows.map(()=>'<button type="button"></button>').join("")+'</div>';
    }
    plot.firstElementChild.innerHTML=svg(shade+grid+series("other","second")+series("match","first"));
    const buttons=all("#evening-plot button");
    buttons.forEach((button,j)=>{
      const row=rows[j];
      const describe=period(j)+t(" min. Match night "," dk. Maç akşamı ")+number(row.match)+
        t(", comparison ",", karşılaştırma ")+number(row.other)+t(" points. "," puan. ")+
        row.games+t(" matches, "," maç, ")+row.pairs+t(" date pairs."," tarih çifti.");
      button.setAttribute("aria-label",describe);
      button.setAttribute("aria-pressed",j===i);
      button.tabIndex=j===i?0:-1;
      button.onclick=()=>{selectedHalf=j*12/n;drawEvening();};
    });
    const row=rows[i];
    $("evening-readout").innerHTML='<div><b>'+period(i)+t(" min"," dk")+'</b>'+
      row.games+t(" games · "," maç · ")+row.pairs+t(" date pairs"," tarih çifti")+'</div>'+
      '<div><b>'+number(row.match)+'</b>'+t("Match night","Maç akşamı")+'</div>'+
      '<div><b>'+number(row.other)+'</b>'+t("A week apart","Diğer akşam")+'</div>';
    $("evening-note").textContent=t("Minutes from kickoff. ","Başlama saatine göre dakika. ")+(longBlocks?
      t("Each block covers the same 20 games and 32 date pairs. Select a block to compare.",
        "Her bölüm aynı 20 maçı ve 32 tarih çiftini kapsıyor. Karşılaştırmak için bir bölüm seç."):
      t("Select a half hour to compare. Coverage varies from 18 to 20 games.",
        "Karşılaştırmak için bir yarım saat seç. Aralığa göre 18 ile 20 maç arasında veri var."));
    all("#evening-length button").forEach((b,k)=>b.setAttribute("aria-pressed",k===+longBlocks));
  }

  if (clockData) {
    document.querySelector(".clock-panel").hidden=$("evening-profile").hidden=false;
    $("clock-target").oninput=drawClock;
    all("#clock-presets button").forEach(b=>b.onclick=()=>{
      $("clock-target").value=b.dataset.second;
      drawClock();
    });
    all("#evening-length button").forEach((b,k)=>b.onclick=()=>{longBlocks=!!k;drawEvening();});
    $("evening-plot").onkeydown=e=>{
      const buttons=all("#evening-plot button"),j=buttons.indexOf(e.target);
      const k={ArrowLeft:j-1,ArrowRight:j+1,Home:0,End:buttons.length-1}[e.key];
      if (j<0 || k===undefined) return;
      e.preventDefault();
      if(buttons[k]) {buttons[k].click(); buttons[k].focus({preventScroll:true});}
    };
    new ResizeObserver(drawClock).observe($("clock-plot"));
    new ResizeObserver(drawEvening).observe($("evening-plot"));
  }

  function language(tr) {
    turkish = tr;
    document.documentElement.lang = t("en","tr");
    document.title = t("Beyond the top ten","İlk 10’un ötesinde") + " · Matchday";
    $("nav").setAttribute("aria-label",t("Sections","Bölümler"));
    $("en").setAttribute("aria-pressed",!tr);
    $("tr").setAttribute("aria-pressed",tr);
    staticCopy.forEach(([el,en,trText])=>el.textContent=t(en,trText));
    renderFollowup();
    renderClubs();
    renderTrace();
    renderNames();
    renderFlips();
    renderMatch();
    renderFindings();
    renderGames();
    renderIntervals();
    renderCities();
    renderMethod();
    drawClock();
    drawEvening();
  }

  const sections = all("main>section"), menu = document.querySelector(".menu");
  function navOpen(open) {
    $("nav").classList.toggle("open",open);
    menu.setAttribute("aria-expanded",open);
    if (open) $("nav").querySelector("a").focus();
  }
  function trackSection() {
    const bottom = window.innerHeight + window.scrollY >= document.documentElement.scrollHeight-3;
    const current = bottom ? sections.at(-1) : sections.filter(s=>s.getBoundingClientRect().top<=110).at(-1);
    all("nav a").forEach(a=>{
      if (a.hash==="#"+current?.id) a.setAttribute("aria-current","location");
      else a.removeAttribute("aria-current");
    });
  }
  window.addEventListener("scroll",trackSection,{passive:true});
  window.addEventListener("resize",trackSection);
  compact.addEventListener("change",renderFilters);
  menu.onclick=()=>navOpen(!menu.matches("[aria-expanded=true]"));
  document.addEventListener("click",e=>{if (!menu.contains(e.target)) navOpen(false);});
  document.addEventListener("keydown",e=>{
    if (e.key==="Escape" && $("nav").classList.contains("open")) {navOpen(false);menu.focus();}
  });

  $("tr").onclick=()=>language(true);
  $("open-example").onclick=e=>{
    e.preventDefault();
    [id,city,slot,depth]=examples[2];
    renderMatch();
    showPlot();
  };
  $("quick-depth").onclick=()=>{
    depth=$("quick-depth").dataset.next;
    renderMatch();
  };
  $("en").onclick=()=>language(false);
  $("fixture").onchange=e=>{id=e.target.value;renderMatch();};
  $("city").onchange=e=>{city=e.target.value;renderMatch();};
  all("[data-depth]").forEach(b=>b.onclick=()=>{depth=b.dataset.depth;renderMatch();});
  all("#spelling button").forEach((b,i)=>b.onclick=()=>{fold=!!i;renderFindings();});
  $("compare").ontoggle=()=>{if ($("compare").open) renderMatrix();};
  $("times").parentElement.ontoggle=()=>{if ($("times").parentElement.open) renderTimes();};
  $("matrix").onkeydown=e=>{
    const b = e.target, i=+b.dataset.slot, j=cities.indexOf(b.dataset.city);
    const coords = {ArrowUp:[j-1,i],ArrowDown:[j+1,i],ArrowLeft:[j,i-1],ArrowRight:[j,i+1]}[e.key];
    if (!coords) return;
    e.preventDefault();
    const target = $("matrix").querySelector('[data-city="'+cities[coords[0]]+'"][data-slot="'+coords[1]+'"]');
    if (target) {
      b.tabIndex=-1;
      target.tabIndex=0;
      target.focus();
    }
  };
  function showPlot() {
    const controls = document.querySelector(".controls");
    const plot = document.querySelector(".plot-layout");
    const available = innerHeight-document.querySelector("header").offsetHeight;
    const fits = $("chart").getBoundingClientRect().bottom-controls.getBoundingClientRect().top+90 <= available;
    (fits && !compact.matches ? controls : plot).scrollIntoView({block:"start"});
    $("chart").querySelectorAll("button")[slot].focus({preventScroll:true});
  }
  $("matrix").onclick=e=>{
    const b = e.target.closest("button");
    if (!b) return;
    city=b.dataset.city;
    slot=+b.dataset.slot;
    renderMatch();
    showPlot();
  };
  all("[data-example]").forEach(b=>b.onclick=()=>{
    [id,city,slot,depth]=examples[+b.dataset.example];
    renderMatch();
    $("explorer").scrollIntoView();
    $("fixture").focus({preventScroll:true});
  });
  setupChart();
  language(false);
  document.body.classList.remove("static-view");
  function openCheck() {
    if (["#city-evenings","#city-zero","#clock-check","#visibility"].includes(location.hash)) {
      const section = $(location.hash.slice(1));
      section.open = true;
      section.scrollIntoView({block:"start"});
    }
  }
  window.addEventListener("hashchange", openCheck);
  openCheck();
  trackSection();
})();

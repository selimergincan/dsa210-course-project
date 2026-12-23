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
  function cutoff(s, side) {
    if (depth === "pair_min") return Math.min(s[2], s[3]);
    return depth === "full" ? s[2+side] : Number(depth);
  }
  function outcome(s) {
    if (!Array.isArray(s)) return "excluded";
    const seen = side => s[side] > 0 && s[side] <= cutoff(s,side);
    return seen(0) ? (seen(1) ? "both" : "country_only") : (seen(1) ? "city_only" : "neither");
  }
  function reason(s) {
    return s === "gap" ? t("Snapshots more than 10 minutes apart","Kayıtlar arasında 10 dakikadan fazla fark var")
      : t("A snapshot is missing","Kayıtlardan biri eksik");
  }
  function result(s, name=cityName(city)) {
    return ({
      both:t("Both lists","İki listede de var"),
      country_only:t("Türkiye only","Yalnız Türkiye"),
      city_only:t(name + " only","Yalnız " + name),
      neither:t("Neither list","İki listede de yok"),
      excluded:t("No comparison","Karşılaştırma yok"),
    })[outcome(s)];
  }
  function detail(s) {
    if (!Array.isArray(s)) return reason(s);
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
    return interval(i) + " " + dayNote(i) + ", " + ranks;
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
    const point = (a,b,side,r,fill,stroke) => {
      const attrs = `fill="${fill}" stroke="${stroke}" stroke-width="1.7"`;
      return side ? `<rect x="${a-r}" y="${b-r}" width="${2*r}" height="${2*r}" rx="1.2" ${attrs}/>`
        : `<circle cx="${a}" cy="${b}" r="${r}" ${attrs}/>`;
    };
    let svg = '<defs><pattern id="hatch" width="7" height="7" patternUnits="userSpaceOnUse"><path d="M0 7 7 0" stroke="#d7dee8"/></pattern></defs>';
    rows.forEach((s,i)=>{
      if (!Array.isArray(s)) svg += rect(left+i*step,top-5,step,bottom-top+29,"url(#hatch)");
      else {
        const k = Math.max(cutoff(s,0),cutoff(s,1));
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
    for (const side of [0,1]) {
      rows.forEach((s,i)=>{
        const prev = rows[i-1];
        if (!Array.isArray(s) || !Array.isArray(prev) || !s[side] || !prev[side]) return;
        svg += line(x(i-1),y(prev[side]),x(i),y(s[side]),colors[side],narrow?2:2.6,side?'stroke-dasharray="6 4"':"");
      });
    }
    rows.forEach((s,i)=>{
      if (!Array.isArray(s)) {svg += text(x(i),bottom+21,"×");return;}
      for (const side of [0,1]) {
        const rank = s[side], same = s[0]===s[1];
        const r = (i===slot?5:3.8) + (same && !side && rank ? 2 : 0);
        const px = x(i) + (!rank && same ? (side ? 4.7 : -4.7) : 0);
        const py = rank ? y(rank) : bottom+17;
        const inside = rank && rank <= cutoff(s,side);
        if (i===slot && rank && (!same || !side)) svg+=point(px,py,side,r+3,colors[side]+"24","none");
        svg += point(px,py,side,rank ? r : 2.7,inside ? colors[side] : "white",inside ? "white" : colors[side]);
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
      b.setAttribute("aria-pressed",i===slot);
      b.setAttribute("aria-label",labelFor(rows[i],i,city));
    });
    let hint = t("Select a half hour. Filled points count at this depth. Open points are outside it.",
      "Bir yarım saat seç. Dolu işaretler seçili sınırın içinde, boşlar dışında.");
    if (depth==="pair_min") hint = t("Equal length stops each pair at its shorter list. ","Eşit uzunluk her çifti kısa listenin son sırasında keser. ") + hint;
    if (rows.some(s=>Array.isArray(s) && (!s[0] || !s[1])))
      hint += t(" Marks below 50 mean absent from the list."," 50’nin altındaki işaretler etiketi içermeyen listeleri gösterir.");
    if (rows.some(s=>!Array.isArray(s))) hint += t(" Hatched gaps are excluded."," Taralı aralıklar hesap dışı.");
    $("plot-help").textContent = hint;
  }

  function phaseCounts() {
    const counts = [0,6].map(k=>{
      const valid = series().slice(k,k+6).filter(Array.isArray);
      const hits = valid.filter(s=>outcome(s).endsWith("_only")).length;
      return '<b>'+hits+' / '+valid.length+'</b>';
    });
    $("phase-counts").innerHTML = '<strong>'+t("Mismatches in valid pairs","Geçerli çiftlerde uyuşmazlık")+'</strong>' +
      '<span>'+t("Before","Önce")+' '+counts[0]+'</span><span>'+t("From kickoff","Sonra")+' '+counts[1]+'</span>';
  }

  function readout() {
    const s = series()[slot];
    const valid = Array.isArray(s);
    const rank = side => {
      const value = s[side];
      return `<div class="series"><div><span class="series-name ${side?"local":""}">${side ? cityName(city) : "Türkiye"}</span>
        <small>${s[side+4]} · ${s[side+2]}${t(" entries"," başlık")}</small></div>
        <strong>${value ? "#" + value : "—"}</strong></div>`;
    };
    let extra = "";
    if (valid && (!s[0] || !s[1])) extra = t("A dash means the label was absent.","Çizgi, etiketin listede olmadığını gösterir.");
    if (id==="234982") extra = t("The archive spells this label #FBvIST. This view preserves the original İ.","Arşivde #FBvIST yazıyor. Bu grafik sözlükteki İ harfini koruyor.");
    $("selection").textContent = interval(slot) + " · " + result(s);
    $("readout").innerHTML = `<div><div class="snap-title">${dayNote(slot) || t("Selected interval","Seçili aralık")}</div>
      <div class="interval">${interval(slot)} <small>${t("TRT","TSİ")}</small></div></div>
      ${valid ? rank(0) + rank(1) : ""}
      <div class="status"><strong>${result(s)}</strong><p>${detail(s)}</p><small>${extra}</small></div>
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
    $("matrix-help").textContent = t("Choose a cell to inspect that city and half hour. Numbers show minutes from kickoff at the start of each interval.",
      "Şehri ve yarım saati seçmek için bir hücreye dokun. Sayılar, aralığın başladığı dakikayı maç başlangıcına göre gösterir.");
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
    $("times").innerHTML = `<table><caption class="table-caption">${t("Local time in Türkiye · Rank / list length · Dash = absent","Türkiye saati · Sıra / liste uzunluğu · Çizgi = listede yok")}</caption><thead><tr>
      <th>${t("Interval","Aralık")}</th><th>Türkiye</th><th>${cityName(city)}</th><th>${t("At this depth","Seçili sınırda")}</th></tr></thead><tbody>${rows}</tbody></table>`;
  }
  function renderMatch() {
    renderFilters();
    drawPlot();
    readout();
    phaseCounts();
    if ($("compare").open) renderMatrix();
    if ($("times").parentElement.open) renderTimes();
  }
  function renderFindings() {
    const rows = fold ? study.fold : study.frozen;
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
      : t("Each city has equal weight within its match. Each match has equal weight overall. We calculated changes before rounding. Equal length stops both lists at the last rank they share in each pair.",
      "Her maçta şehirlere, genel ortalamada maçlara eşit ağırlık verdik. Farkları yuvarlamadan önce hesapladık. Eşit uzunlukta her çiftin kısa listesinin bittiği sırada durduk.");
    all("#spelling button").forEach((b,i)=>b.setAttribute("aria-pressed",!!i===fold));
  }

  function renderMethod() {
    const sections = [
      [t("Why one label per match?","Neden maç başına tek etiket?"),
       t("With the city, time and rank hidden, I could tie only three of 11 labels to two specific fixtures. One label pointed to a different sport and seven were ambiguous. This illustrates why we tracked one documented phrase per match, using 19 hashtags and two home–away pairings. Other ways of discussing a game may go uncounted.",
         "Şehir, saat ve sıra gizliyken 11 başlığın yalnızca üçünü toplam iki maçla eşleştirebildim. Biri başka bir branşa aitti, yedisi belirsizdi. Bu örnek, her maç için neden tek bir kaynaklı ifade izlediğimizi gösteriyor. 19 maç etiketi ve iki ev sahibi–deplasman takım adı ikilisi kullandık. Taraftarların kullandığı başka ifadeler gözden kaçabilir."),
       "/blob/main/outputs/selim_pilot_responses.csv",t("See Selim’s pilot responses","Selim’in pilot yanıtları")],
      [t("Where did the lists come from?","Listeler nereden geldi?"),
       t("The #Secim2023 research archive includes Twitter trends for Türkiye and 12 cities. We matched those records to the football calendar for January–June 2023. Two of 28 fixtures were awarded without play. We used five May games to develop the method and kept the remaining 21 for analysis. The stadium cover is an AI illustration.",
         "#Secim2023 araştırma arşivi, Türkiye ve 12 şehrin Twitter gündem listelerini içeriyor. Bu verileri Ocak–Haziran 2023 maç takvimiyle eşleştirdik. 28 maçtan ikisi hükmen sonuçlandı. Mayıstaki beş maçı yöntemi geliştirmek için ayırdık. Kalan 21 maçı analiz ettik. Stadyum görseli yapay zekâyla üretilmiş bir illüstrasyondur."),
       "https://doi.org/10.7910/DVN/QJA1ZW",t("Harvard Dataverse · v8","Harvard Dataverse · v8")],
      [t("How were snapshots paired?","Kayıtlar nasıl eşleştirildi?"),
       t("In each half hour we took the national snapshot nearest its midpoint, then the nearest city snapshot in the same interval. Of 3,024 planned pairs, 37 lacked a snapshot and 84 were over ten minutes apart. The remaining 2,903 pairs covered all 12 cities in every match. The chart positions each pair at its interval midpoint. The table gives the actual times.",
         "Her yarım saatin ortasına en yakın Türkiye kaydını ve aynı aralıkta bu kayda en yakın şehir kaydını aldık. Planlanan 3.024 çiftin 37’sinde eksik kayıt, 84’ünde 10 dakikadan fazla fark vardı. Kalan 2.903 çift her maçta 12 şehri kapsadı. Grafikte her çift aralığın ortasında yer alıyor. Tabloda gerçek saatler var."),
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

  const staticCopy = all("[data-tr]").map(el=>[el,el.textContent,el.dataset.tr]);
  function language(tr) {
    turkish = tr;
    document.documentElement.lang = t("en","tr");
    document.title = t("Beyond the top ten","İlk 10’un ötesinde") + " · Matchday";
    $("nav").setAttribute("aria-label",t("Sections","Bölümler"));
    $("en").setAttribute("aria-pressed",!tr);
    $("tr").setAttribute("aria-pressed",tr);
    staticCopy.forEach(([el,en,trText])=>el.textContent=t(en,trText));
    renderMatch();
    renderFindings();
    renderMethod();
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
    const panel = document.querySelector(".plot-layout");
    panel.scrollIntoView({block:"start"});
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
  trackSection();
})();

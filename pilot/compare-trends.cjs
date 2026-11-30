// Usage: node pilot/compare-trends.cjs DIRECTORY_WITH_MONTHLY_FILES
// Prints CSV. The May files keep Dataverse names or the local download names.
const fs = require('node:fs');
const path = require('node:path');
const { gunzipSync } = require('node:zlib');

const games = require('./fixtures.json');
const regions = ['Turkey', 'Istanbul', 'Ankara', 'Adana', 'Antalya'];
const halfHour = 30 * 60 * 1000;
const normalize = s => s.normalize('NFC').toLocaleLowerCase('tr').replace(/\s+/g, ' ').trim();

function readRegion(region) {
  const dir = process.argv[2];
  const file = [region + '_2023-05.jsons.gz', 'dsa210-trends-' + region + '-202305.gz']
    .map(name => path.join(dir, name)).find(p => fs.existsSync(p));
  if (!file) throw new Error('Missing May file for ' + region);
  return gunzipSync(fs.readFileSync(file)).toString('utf8').trim().split('\n').map(line => {
    const { as_of, trends } = JSON.parse(line);
    return { time: Date.parse(as_of), names: trends.map(t => normalize(t.name)) };
  }).sort((a,b) => a.time - b.time);
}

// Six consecutive half-hours after kickoff. Take the observation nearest each
// midpoint within that half-hour. An empty half-hour stays missing.
function sample(rows, start, labels, depth) {
  return Array.from({length: 6}, (_, i) => {
    const left = start + i * halfHour;
    const mid = left + halfHour / 2;
    const candidates = rows.filter(r => r.time >= left && r.time < left + halfHour);
    if (!candidates.length) return null;
    const nearest = candidates.reduce((a,b) => Math.abs(a.time-mid) <= Math.abs(b.time-mid) ? a : b);
    return nearest.names.slice(0, depth).some(n => labels.includes(n));
  });
}

const rows = Object.fromEntries(regions.map(r => [r, readRegion(r)]));
console.log('kickoff,fixture,region,depth,paired_bins,both,city_only,national_only,neither');
for (const [date, tag, fixture] of games) {
  for (const depth of [10,50]) {
    const labels = [tag, fixture].map(normalize);
    const measure = region => sample(rows[region], Date.parse(date), labels, depth);
    const national = measure('Turkey');
    for (const region of regions.slice(1)) {
      const city = measure(region);
      const counts = [0,0,0,0];
      city.forEach((v,i) => {
        if (v !== null && national[i] !== null) counts[(v ? 0 : 2) + (national[i] ? 0 : 1)]++;
      });
      console.log([date, fixture, region, depth, counts.reduce((a,b)=>a+b), ...counts].join(','));
    }
  }
}

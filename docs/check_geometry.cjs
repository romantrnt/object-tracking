/* Check the JS registration against the SVD scores from a research checkout. */
const path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict');
const lab=process.argv[2],fixture=process.argv[3]||'docs/fixture.json',js=process.argv[4]||'web/geometry.js';
if(!lab)throw Error('Expected a results directory containing TG-001 and TR-001');
const {geometryScores,seatSets}=require(path.resolve(js)),D=JSON.parse(fs.readFileSync(fixture));
function rows(run,file){
 const [top,...body]=fs.readFileSync(path.join(lab,run,file+'.csv'),'utf8').trimEnd().split(/\r?\n/);
 const names=top.split(',');
 return body.map(line=>Object.fromEntries(line.split(',').map((s,i)=>[names[i],s])))
}
const sim=rows('TG-001','sets'),plans=rows('TR-001','robust');
assert.equal(sim.length,9690);assert.equal(plans.length,40);
let worst=0;
for(const r of sim){
 const c=r.ids.split(' ').map(Number);
 assert.deepEqual(c,D.ranks[+r.index-1]);
 const actual=geometryScores(D,r.system,c,true);
 worst=Math.max(worst,Math.abs(actual.fit-Number(r.fit)),Math.abs(actual.test-Number(r.test)));
 assert.equal(actual.out,+r.above20)
}
for(const r of plans){
 const z=seatSets(D,r.extra_mm,Number(r.max_tilt));
 assert.equal(z.count,+r.certified);assert.equal(z.maybe,+r.possible);
 assert.equal(z.first+1,Number(r.rank));if(z.first>=0)assert.equal(D.ranks[z.first].join(' '),r.controls)
}
assert(worst<1.5e-7);
console.log('Validated',sim.length,'fits and held-out distributions, worst RMS difference',worst,'mm,',plans.length,'access conditions.')

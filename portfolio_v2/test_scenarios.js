const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),vm=require('node:vm');
const app=fs.readFileSync(path.join(__dirname,'app.js'),'utf8');
const block=app.slice(app.indexOf('function calculate('),app.indexOf('function calc()'));
const calc=vm.runInNewContext(block+'\ncalculate');
const root=path.resolve(__dirname,'..','projects');
let checked=0;
for(const slug of fs.readdirSync(root).sort()){
 if(!/^(0[2-9]|1[0-6])-/.test(slug))continue;
 const html=fs.readFileSync(path.join(root,slug,'v2','index.html'),'utf8');
 const data=JSON.parse(html.split('<script type="application/json" id="data">')[1].split('</script>')[0]);
 const result=calc(data.scenario.kind,data.scenario.inputs.map(x=>x[2]));
 assert.ok(Math.abs(result[0]-data.scenario.expected[0])<1e-6,slug);
 assert.equal(result[1],data.scenario.expected[1],slug);checked++;
}
assert.equal(checked,15);
for(const [k,a] of [['ratio',[0,1]],['bounded_ratio',[10,11]],['revpar',[8,101]],['growth',[10,-101]],['nrw',[10,11]]])assert.throws(()=>calc(k,a));
console.log('15 browser-side scenario calculations match Python; invalid inputs rejected.');

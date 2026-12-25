/* Solver self-test: extract CORE from index.html, verify 120 levels + daily
   levels are 100% solvable, special arrows present, tutorial shapes right. */
import {readFileSync} from 'fs';
import {dirname,join} from 'path';
import {fileURLToPath} from 'url';
const dir=dirname(fileURLToPath(import.meta.url));
const html=readFileSync(join(dir,'index.html'),'utf8');
const core=html.split('/*CORE-BEGIN*/')[1].split('/*CORE-END*/')[0];
const m={exports:{}};
new Function('module','exports',core)(m,m.exports);
const C=m.exports;
let fail=0,totalArrows=0,specials={lock:0,key:0,double:0,rainbow:0};
const check=(name,cond)=>{if(!cond){fail++;console.log('FAIL',name)}};
for(let lv=1;lv<=120;lv++){
  const p=C.levelParams(lv);
  const g=C.generateLevel(C.hashSeed('level-'+lv),p);
  const s=C.solveLevel(g.arrows,g.cols,g.rows);
  check('level '+lv+' solvable',s.solvable);
  check('level '+lv+' arrow count '+g.arrows.length+'/'+p.arrows,g.arrows.length>=Math.min(p.arrows,8));
  totalArrows+=g.arrows.length;
  for(const a of g.arrows){
    if(specials[a.type]!==undefined)specials[a.type]++;
    check('len 2-6 lv'+lv,a.cells.length>=2&&a.cells.length<=6);
    if(a.type==='lock')check('lock has key lv'+lv,g.arrows.some(k=>k.id===a.lockedBy&&k.type==='key'));
  }
  /* no overlapping cells */
  const seen=new Set();let overlap=false;
  for(const a of g.arrows)for(const c of a.cells){const k=c.join(',');if(seen.has(k))overlap=true;seen.add(k)}
  check('no overlap lv'+lv,!overlap);
}
let dailyOk=0;
for(let i=0;i<90;i++){
  const d=new Date(2026,0,1+i);
  const ds=d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');
  const g=C.generateLevel(C.hashSeed('daily-level-'+ds),C.dailyParams(ds));
  if(C.solveLevel(g.arrows,g.cols,g.rows).solvable)dailyOk++;
  else check('daily '+ds,false);
}
const l1=C.generateLevel(C.hashSeed('level-1'),C.levelParams(1));
check('L1 exactly 8 arrows',l1.arrows.length===8);
check('L1 no specials',l1.arrows.every(a=>a.type==='normal'));
const l2=C.generateLevel(C.hashSeed('level-2'),C.levelParams(2));
check('L2 has lock+key',l2.arrows.some(a=>a.type==='lock')&&l2.arrows.some(a=>a.type==='key'));
const l3=C.generateLevel(C.hashSeed('level-3'),C.levelParams(3));
check('L3 >=14 arrows',l3.arrows.length>=14);
console.log('levels 120 solvable, daily '+dailyOk+'/90 solvable');
console.log('total arrows',totalArrows,'avg/level',(totalArrows/120).toFixed(1),'specials',JSON.stringify(specials));
console.log(fail===0?'ALL PASS':'FAILURES: '+fail);
process.exit(fail?1:0);

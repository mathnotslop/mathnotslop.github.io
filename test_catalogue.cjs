
const assert=require('node:assert/strict');
const vm=require('node:vm');
const fs=require('node:fs');
const bs=[
  {name:'New geometry', area:'convex-geometry', posted:'500', significance:'2', search:'body'},
  {name:'Erdős–Rényi',numbers:'42', area:'number-theory', posted:'400', significance:'3', search:'prime'},
  {name:'Old geometry',numbers:'420 777', area:'convex-geometry', posted:'300', significance:'3', priority:'1', search:'polytope'},
  {name:'Newer unrated',area:'number-theory',posted:'600',significance:'0',search:''},
  {name:'Rudin',area:'number-theory',posted:'200',significance:'5',priority:'2',search:'square'},
  {name:'Skolem',area:'number-theory',posted:'190',significance:'5',priority:'1',search:'recurrences'},
  {name:'Another five-star note',area:'number-theory',posted:'700',significance:'5',search:''},
  {name:'Equal chronology',area:'convex-geometry',posted:'300',significance:'3',search:'also polytope'}
];
const cards=bs.map(({name,...dataset})=>({textContent:name,dataset,hidden:false}));
const family={open:false};
cards[2].querySelector=selector=>{assert.equal(selector,'[data-child-number="777"]');return {closest:()=>family};};
let shown=[...cards];let route='https://example.org/?sort=significance&area=number-theory&utm=x';
function control(extra={}){return {events:{},hidden:true,addEventListener(ev,cb){this.events[ev]=cb;},...extra};}
const selectors={};
const document={querySelector(s){return selectors[s];}};
const field=selectors['#filter']=control({value:''});
const order=selectors['#catalogue-order']=control({value:''});
const count=selectors['#count']={};
const empty=selectors['#no-notes']={};
const filters=['','number-theory','convex-geometry'].map(area=>({dataset:{filterArea:area},setAttribute(name,v){this[name]=v;},focus(){this.focused=true;}}));
const tools=selectors['#catalogue-controls']=control({querySelectorAll(){return filters;},contains(b){return filters.includes(b);}});
const catalogue=selectors['#catalogue']=control({querySelectorAll(){return cards;},append(card){shown=shown.filter(c=>c!==card);shown.push(card);},contains(){return true;}});
const location={get href(){return route;}};
const history={state:null,replaceState(_,__,next){route=next.href;}};
vm.runInNewContext(fs.readFileSync('catalogue.js','utf8'),{URL,document,location,history});
const visible=()=>shown.filter(c=>!c.hidden).map(c=>c.textContent);
assert.deepEqual(visible(),['Rudin','Skolem','Another five-star note','Erdős–Rényi','Newer unrated']);
assert.equal(filters[1]['aria-pressed'],'true');
assert.equal(tools.hidden,false);
field.value='erdos';
field.events.input();
assert.deepEqual(visible(),['Erdős–Rényi']);
assert.ok(route.includes('utm=x')&&route.includes('q=erdos'));
field.value='does not exist';field.events.input();
assert.equal(empty.hidden,false); assert.equal(count.textContent,'0 of 8 entries');
field.value='';field.events.input();
tools.events.click({target:{closest(){return filters[0];}}});
assert.deepEqual(visible(),['Rudin','Skolem','Another five-star note','Old geometry','Erdős–Rényi','Equal chronology','New geometry','Newer unrated']);
order.value='newest';order.events.change();
assert.deepEqual(visible(),['Another five-star note','Newer unrated','New geometry','Erdős–Rényi','Old geometry','Equal chronology','Rudin','Skolem']);
catalogue.events.click({target:{closest(){return {dataset:{cardArea:'convex-geometry'}};}}});
assert.deepEqual(visible(),['New geometry','Old geometry','Equal chronology']);
assert.equal(filters[2].focused,true);
assert.equal(empty.hidden,true);
console.log('PASS: order, tie stability, unrated, dates, accent-insensitive search, combined filter, card tags, URL and empty state.');


function search(text) {
  field.value=text;
  field.events.input();
  return visible();
}
tools.events.click({target:{closest(){return filters[0];}}});
for (const q of ['42','Note 42','Note~42','#42','№ 042','SLOP 42','[KO26, Note 42, Thm. 1]']) {
  assert.deepEqual(search(q), ['Erdős–Rényi']);
}
assert.deepEqual(search('4'), []);
assert.deepEqual(search('Note 420'), ['Old geometry']);
assert.deepEqual(search('Note 777'), ['Old geometry']);
assert.equal(family.open,true);
assert.deepEqual(search('Rudin'), ['Rudin']);
console.log('PASS: exact, nested and pasted note numbers, ordinary text and preprints.');

// Two actual publication batches, a grouped entry, and unnumbered preprints.
cards.length = 0;
for (const [name,numbers,posted,sourceOrder] of [
  ['jottrand-infinite-skeleton-paths','1421',1798186527,1],
  ['lehmann-gaussian-correlation-ancillary','1422',1798186527,2],
  ['turan-maximal-rational-interpolation','1420',1798185714,4],
  ['jottrand-vanishing-segment-directions','1419',1798185714,3],
  ['single','1440',100,5],
  ['group','12 1441 34',100,6],
  ['first preprint','',90,7],
  ['second preprint',undefined,90,8]
]) {
  cards.push({textContent:name,dataset:{numbers,posted,sourceOrder,significance:'2',search:''}});
}
shown=[...cards];
route='https://example.org/';
vm.runInNewContext(fs.readFileSync('catalogue.js','utf8'),{URL,document,location,history});
const chronology = () => shown.map(c=>c.dataset.numbers || c.textContent);
const newest = ['1422','1421','1420','1419','12 1441 34','1440','first preprint','second preprint'];
assert.deepEqual(chronology(),newest);
assert.deepEqual(search('Note 1420'),['turan-maximal-rational-interpolation']);
search('');
order.value='significance';order.events.change();
assert.deepEqual(chronology(),['1421','1422','1419','1420','1440','12 1441 34','first preprint','second preprint']);
order.value='newest';order.events.change();
assert.deepEqual(chronology(),newest);
console.log('PASS: tied publication times, grouped numbers, stable preprints and unchanged significance ties.');

const {JSDOM}=require("jsdom");
const assert=require("node:assert/strict");
const dom=new JSDOM(require("node:fs").readFileSync("spec/Parite.html","utf8"),{runScripts:"dangerously"});
const doc=dom.window.document;
const get=q=>doc.querySelector(q);
const count=n=>assert.ok(get('#count').textContent.startsWith(n+" "),get('#count').textContent);
count(33);
get('#actions').click();count(1412);
for(const [i,n] of [1412,1401,1399,685,716,126,6,12,296].entries()){
 get('#mode').selectedIndex=i;get('#mode').onchange();count(n);
}
get('#reset').click();get('#q').value='editor::selectnext';get('#q').oninput();assert.ok(get('details').textContent.includes('replace_newest'))
get('#settings').click();count(348);get('#more').click();assert.equal(doc.querySelectorAll('article').length,100);
get('#manual').click();count(190);get('#matrix').click();count(33);
get('nav').scrollIntoView=()=>{};
get('article button').click();
assert(get('#group').value);
console.log("ZED_SPEC_OK matrix actions filters context search settings pagination manual navigation");

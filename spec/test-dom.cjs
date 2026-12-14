const {JSDOM}=require("jsdom");
const assert=require("node:assert/strict");
const dom=new JSDOM(require("node:fs").readFileSync("spec/Parite.html","utf8"),{runScripts:"dangerously"});
const doc=dom.window.document;
const get=q=>doc.querySelector(q);
const count=n=>assert.ok(get('#count').textContent.startsWith(n+" "),get('#count').textContent);
count(33);
for(const [state,n] of Object.entries({'Partiel':28,'À porter':3,'À vérifier':2})){
 get('#mode').value=state;get('#mode').onchange();count(n);
}
get('#reset').click();get('#q').value='git https temporaire';get('#q').oninput();count(1);
assert(get('article code').textContent.includes('Partiel'));
assert(get('details small').textContent.includes('À porter'));
get('#actions').click();count(1411);
for(const [i,n] of [1411,1401,1399,1183,218,126,5,12,471,321].entries()){
 get('#mode').selectedIndex=i;get('#mode').onchange();count(n);
}
if(process.argv[2]){
 const log=require('node:fs').readFileSync(process.argv[2],'utf8').split(/\r?\n/);
 // Walk the same pagination a reader uses and fail if it ever stops advancing.
 while(!get('#more').hidden){
  const before=doc.querySelectorAll('main article').length;
  get('#more').click();
  assert(doc.querySelectorAll('main article').length>before);
 }
 const cards=[...doc.querySelectorAll('main article')];
 assert.equal(new Set(cards.map(card=>card.querySelector('h2').textContent)).size,cards.length);
 assert.equal(cards.length,321);
 for(const card of cards){
  const marker=card.querySelector('code:last-of-type').textContent;
  assert.match(marker,/^ZED_(?:TREE_[A-Z_]+|FINDER|BUFFER_FIND|MARKDOWN|IMAGE|DATA_PREVIEW|SIGNATURE|CODE_ACTION|INLAY|FORMAT|MODAL|MODAL_SEARCH|EX|PRED|MERGE|GIT_COMPARE|GIT_TABS_UI|PROJECT_DIAGNOSTICS_UI|GIT_STASH_UI|GIT_GRAPH_UI|GIT_REVIEW_UI|DOWNLOAD|BOOKMARKS|CALLS|OUTLINE|THINKING|BRANCH_REVIEW|GIT_LIST_UI|GIT_FILE|GIT_INIT|SELECTORS_UI|EXCHANGE_UI|EXCHANGE|DESKTOP_IMPORT|ENDINGS|GIT_DOCUMENTS|TASK|DEBUG|TOOLCHAIN|REPL|NOTEBOOK|PROFILES|AGENT_DIFF|DEFERRED_REVIEW|THREAD_SEARCH|THREAD_MARKDOWN|MARKET_VERSIONS|EXTENSION_RESTART|NEW_THREAD_UI|SWITCH|AGENT_CONTEXT|AGENT_QUEUE|COMPOSER)_OK$/);
  if(marker==='ZED_SWITCH_OK'){
   for(const scope of ['local','mac','sftp']){
    assert(log.includes('ZED_SWITCH_OK '+scope+' · MRU · reverse · UIKit · release · fuzzy · touch · pane · all · here · clone · pin · dirty'),'Tab switcher '+scope);
    assert(log.includes('ZED_SWITCH_DISK_OK '+scope+' · 4 originals unchanged'),'Tab disk '+scope);
   }
   continue;
  }
  if(['ZED_EXCHANGE_UI_OK','ZED_EXCHANGE_OK','ZED_DESKTOP_IMPORT_OK'].includes(marker)){
   const evidence={
    ZED_EXCHANGE_UI_OK:' · cmd-alt-m · shift-tab · Write Ask Minimal Write · malformed · Return · cancel · scope · private · touch · JSON · restart',
    ZED_EXCHANGE_OK:' · desktop · SQLite · original preserved · explicit follow-up · 1 request · no tools',
    ZED_DESKTOP_IMPORT_OK:' · SharedThread · DbThread · Markdown'
   };
   for(const scope of ['local','mac','sftp'])assert(log.includes(marker+' '+scope+evidence[marker]),marker+' '+scope);
   continue;
  }
  if(marker==='ZED_SELECTORS_UI_OK' || marker==='ZED_ENDINGS_OK'){
   const checks=marker==='ZED_SELECTORS_UI_OK'?' · cmd-k m · touch · selection · auto · plain · cancel · draft · stale':' · mixed → CRLF · CRLF → LF · UTF-8 · concurrent edit · external preserved';
   for(const scope of ['local','mac','sftp'])assert(log.includes(marker+' '+scope+checks),marker+' '+scope);
   continue;
  }
  if(marker==='ZED_PROJECT_DIAGNOSTICS_UI_OK'){
   assert(log.includes(marker+' mac · cmd-shift-m · draft · closed · warnings · ctrl-r · cancel · touch · stale · refresh · filter · UTF-16 · annotated'),marker);
   assert(log.includes('ZED_PROJECT_DIAGNOSTICS_OK mac basedpyright · rust-analyzer · vtsls · CRLF · disk unchanged'),'Project diagnostics disk mac');
   for(const scope of ['local','sftp']){
    assert(log.includes('ZED_PROJECT_DIAGNOSTICS_OK '+scope+' unpaired · no request · disk unchanged'),'Project diagnostics '+scope);
   }
   continue;
  }
  if(marker==='ZED_GIT_STASH_UI_OK'){
   for(const scope of ['local','mac']){
    assert(log.includes(marker+' '+scope+' · tabs · all tracked staged · index work extra · apply pop drop · cancel · reload · partial'),marker+' '+scope);
    assert(log.includes('ZED_GIT_STASH_OK '+scope+' HEAD · stash · partial index · disk · restored'),'Git stash refs '+scope);
   }
   assert(log.includes('ZED_GIT_STASH_OK sftp unsupported · files only · unchanged'),'SFTP Git stash');
   continue;
  }
  if(marker==='ZED_GIT_GRAPH_UI_OK'){
   for(const scope of ['local','mac']){
    const prefix=marker+' '+scope+' · 30 commits · half page · tab shift-tab · filter · enter · tree flat · folder · tags · anchor · back · draft · ';
    assert(log.some(line=>line.startsWith(prefix)&&/^[0-9a-f]{40}$/.test(line.slice(prefix.length))),marker+' '+scope);
    assert(log.includes('ZED_GIT_GRAPH_OK '+scope+' HEAD~29 · peeled tag · refs · index · disk · unchanged'),'Git graph refs '+scope);
   }
   assert(log.includes('ZED_GIT_GRAPH_OK sftp unsupported · files only · unchanged'),'SFTP Git graph');
   continue;
  }
  if(marker==='ZED_GIT_TABS_UI_OK'){
   for(const scope of ['local','mac']){
    assert(log.includes(marker+' '+scope+' · toggle · touch · fixed tabs · file filter · cmd-1 cmd-2 · commit restored · staged · unstaged page 2 · main · choose base · working · retained base · close · draft'),marker+' '+scope);
    assert(log.includes('ZED_GIT_TABS_OK '+scope+' feature · refs · index · disk · unchanged'),'Git refs '+scope);
   }
   assert(log.includes('ZED_GIT_TABS_OK sftp unsupported · files only · unchanged'),'SFTP Git tabs');
   continue;
  }
  if(marker==='ZED_FINDER_OK'){
   for(const scope of ['local','mac','sftp']){
    assert(log.includes('ZED_FINDER_OK '+scope+' · UIKit · GPUI · touch · cycle · stay · UTF-16 · ignored · multi · draft · cancel · stale · missing · four splits · release'),'Finder '+scope);
    assert(log.some(l=>l.startsWith('ZED_ENTRY_PAIR_OK '+scope+' finder · ')),'Finder panes '+scope);
    assert(log.includes('ZED_FINDER_DISK_OK '+scope+' · external deletion only · drafts unchanged on disk'),'Finder disk '+scope);
   }
   continue;
  }
  if(marker==='ZED_TREE_NAV_OK'){
   for(const scope of ['local','mac','sftp']){
    let detail=scope==='sftp'?'hidden':'GPUI · touch · Vim · palette · index · working · boundary · tabs';
    if(scope==='mac')detail+=' · draft · closed · severity';
    assert(log.includes('ZED_TREE_NAV_OK '+scope+' · '+detail),'Navigation '+scope);
    assert(log.includes('ZED_TREE_NAV_DISK_OK '+scope+' · HEAD · index · files'),'Navigation disk '+scope);
   }
   continue;
  }
  if(marker==='ZED_DOWNLOAD_OK'){
   for(const scope of ['local','mac','sftp']){
    const detail=scope==='local'?'hidden':'GPUI · touch · palette · folder · cancel · conflict · stale source · stale destination · limit · new project';
    const disk=scope==='local'?'unchanged':'binary · executable · empty · UTF-8 · CRLF · originals · no residue';
    assert(log.includes('ZED_DOWNLOAD_OK '+scope+' · '+detail),'Download '+scope);
    assert(log.includes('ZED_DOWNLOAD_DISK_OK '+scope+' · '+disk),'Download disk '+scope);
   }
   continue;
  }
  if(marker==='ZED_BOOKMARKS_OK'){
   for(const scope of ['local','mac','sftp']){
    assert(log.includes('ZED_BOOKMARKS_OK '+scope+' · GPUI · palette · multiple · wrap · label · persisted · draft · UTF-8 · preview · closed · clear'),'Bookmarks '+scope);
    assert(log.includes('ZED_BOOKMARKS_DISK_OK '+scope+' · 2 originals unchanged'),'Bookmarks disk '+scope);
   }
   continue;
  }
  if(marker==='ZED_CALLS_OK'){
   for(const scope of ['local','mac','sftp']){
    const detail=scope==='mac'?'GPUI · touch · palette · two sites · child · reverse · parent · filter · adjacent · draft · stale · UTF-8':'unpaired · no request';
    assert(log.includes('ZED_CALLS_OK '+scope+' · '+detail),'Calls '+scope);
    assert(log.includes('ZED_CALLS_DISK_OK '+scope+' · 5 originals unchanged · '+(scope==='mac'?9:0)+' requests'),'Calls disk '+scope);
   }
   assert(log.some(l=>l.startsWith('ZED_ENTRY_PAIR_OK mac calls · ')),'Call site panes');
   continue;
  }
  if(marker==='ZED_OUTLINE_OK'){
   for(const scope of ['local','mac','sftp']){
    assert(log.includes('ZED_OUTLINE_OK '+scope+' · touch · GPUI · palette · draft · stale · pin · parent · collapse · filter · UTF-8 · Vim · half page · top center bottom'),'Outline '+scope);
    assert(log.includes('ZED_OUTLINE_DISK_OK '+scope+' · 2 originals unchanged'),'Outline disk '+scope);
   }
   continue;
  }
  if(marker==='ZED_THINKING_OK'){
   for(const scope of ['local','mac','sftp']){
    assert(log.includes('ZED_THINKING_OK '+scope+' · menu · tap · shortcuts · palette · cycle · pending · save'),'Thinking '+scope);
    assert(log.includes('ZED_THINKING_RESUME_OK '+scope+' · SQLite · scoped defaults · new thread'),'Thinking resume '+scope);
    assert(log.includes('ZED_THINKING_WIRE_OK '+scope+' · omitted · xhigh · max · minimal · low · medium · high · none · high'),'Thinking wire '+scope);
   }
   continue;
  }
  if(marker==='ZED_BRANCH_REVIEW_OK'){
   for(const scope of ['local','mac']){
    assert(log.includes('ZED_BRANCH_REVIEW_OK '+scope+' · touch · chord · action · stale · draft · scope · fold · detach · @Diff · history · preserved'),'Branch review '+scope);
    assert(log.includes('ZED_BRANCH_WIRE_OK '+scope+' · git diff --merge-base · 35 files · SQLite · no tools · one request'),'Branch wire '+scope);
   }
   assert(log.includes('ZED_BRANCH_REVIEW_BLOCKED sftp · no Git · no request'),'SFTP review');
   continue;
  }
  if(marker==='ZED_GIT_REVIEW_UI_OK'){
   for(const scope of ['local','mac']){
    assert(log.includes(marker+' '+scope+' · 35 files · first last previous next · scroll · touch 31 32 31 · index 2 disk 3 · draft'),marker+' '+scope);
    assert(log.includes('ZED_GIT_REVIEW_OK '+scope+' feature · refs · index · disk · unchanged'),'Git review refs '+scope);
   }
   assert(log.includes('ZED_GIT_REVIEW_OK sftp unsupported · files only · unchanged'),'SFTP Git review');
  }
  if(marker==='ZED_GIT_LIST_UI_OK'||marker==='ZED_GIT_REVIEW_UI_OK'){
   for(const scope of ['local','mac']){
    assert(log.includes('ZED_GIT_LIST_UI_OK '+scope+' · touch · staging status none · name path · tree · partial · cmd-up cmd-down up down left right · Enter diff · persisted'),marker+' '+scope);
    assert(log.includes('ZED_GIT_LIST_OK '+scope+' partial index · HEAD · disk · unchanged'),'Git index '+scope);
   }
   assert(log.includes('ZED_GIT_LIST_OK sftp unsupported · files only · unchanged'),'SFTP Git list');
   continue;
  }
  if(marker==='ZED_GIT_INIT_OK'){
   for(const scope of ['local','mac']){
    assert(log.includes(marker+' '+scope+' GPUI · touch · main · empty index'),scope+' init');
   }
   assert(log.includes(marker+' sftp unsupported · files only'),'sftp init');
   continue;
  }
  if(marker==='ZED_GIT_DOCUMENTS_OK'){
   const navigation=['GPUI','touch','empty workspace','modified tabs','CRLF','ViewFile','OpenFileAtHead','draft preserved','index and disk unchanged'];
   for(const scope of ['local','mac']){
    assert(log.some(l=>l.startsWith('ZED_GIT_PANEL_OK '+scope+' ') && navigation.every(t=>l.includes(t))),scope+' panel');
   }
   assert(log.includes('ZED_GIT_PANEL_OK sftp unsupported · files only · index and disk unchanged'),'sftp panel');
   const tags=['OpenModifiedFiles','cmd-alt-g m','14 tabs','draft','CRLF','binary skipped','index unchanged'];
   assert(log.some(l=>l.startsWith(marker+' local ') && tags.every(t=>l.includes(t))),marker);
   for(const scope of ['local','SSH']){
    assert(log.includes('ZED_GIT_MODIFIED_READ_OK '+scope+' · UTF-8 · both sides · working copy · invalid path skipped'),scope);
   }
   continue;
  }
  if(marker==='ZED_GIT_FILE_OK'){
   const action=card.querySelector('h2').textContent.split('::')[1];
   assert(log.includes(marker+' local · '+action+' · touch · same buffer'),action);
   continue;
  }
  if(marker==='ZED_GIT_COMPARE_OK'){
   const tags=['ctrl-shift-d','Diff ·','DiffBranch','DiffHead','ToggleDiffBase','Add','staged · unstaged','CompareWithBranch','touch','index unchanged'];
   assert(log.some(l=>l.startsWith(marker+' local ') && tags.every(t=>l.includes(t))),marker);
   continue;
  }
  if(marker==='ZED_MARKET_VERSIONS_OK' || marker==='ZED_EXTENSION_RESTART_OK'){
   const checks={
    'ZED_MARKET_TOML_OK':['official','install','reload','uninstall','SHA-256'],
    'ZED_TOML_WASM_OK install':['1.1.0','Taplo','Cargo.lock','Pipfile','uv.lock','outline'],
    'ZED_TOML_OK install':['live activation','touch format','undo','redo','diagnostic','UTF16','invalid unchanged'],
    'ZED_TOML_OK restart':['cached','remove','open buffer preserved'],
    'ZED_MARKET_UPDATES_OK':['official','cache','single','batch','stale','retry','restart','version'],
    'ZED_EXTENSION_RESTART_OK':['cache','current','category','id','reactivate','clipboard','reload','corrupt','missing','repair'],
    'ZED_MARKET_VERSIONS_OK':['startup','pin','inactive','downgrade','resume','preferences','HTML'],
    'ZED_VERSIONS_OK initial':['automatic','html','inactive','semver','old schema','filter','touch','downgrade','theme'],
    'ZED_VERSIONS_OK pinned':['skipped','other updated','unpin','global off','remove html'],
    'ZED_VERSIONS_OK manual':['no network','global on'],
    'ZED_VERSIONS_OK resume':['upgraded','no reinstall','stale preferences'],
    'ZED_VERSIONS_OK invalid':['preserved']
   };
   for(const [key,tags] of Object.entries(checks)){
    assert(log.some(line=>line.startsWith(key+' ') && tags.every(t=>line.includes(t))),key);
   }
   continue;
  }
  for(const scope of ['local','mac','sftp']){
   assert(log.some(l=>l.startsWith(marker+' '+scope+' ')),marker+' · '+scope);
  }
 }
 for(const scope of ['local','mac','sftp']){
  assert(log.includes('ZED_DIRECTORY_OK '+scope+' · touch · draft · nested · snapshot · limit · scope · cancel · remove · search · link · edit guard'),'Directory '+scope);
  assert(log.includes('ZED_DIRECTORY_WIRE_OK '+scope+' · exact JSON · ignore · hidden · key · SQLite · disk'),'Directory wire '+scope);
  assert(log.includes('ZED_SYMBOL_CONTEXT_OK '+scope+' · touch · GPUI · paging · search · homonyms · nested · closed · snapshot · draft · scope · cancel · remove · dedup · edit guard'),'Symbol '+scope);
  assert(log.includes('ZED_SYMBOL_CONTEXT_WIRE_OK '+scope+' · exact JSON · Unicode · CRLF · ignore · hidden · history · SQLite · disk'),'Symbol wire '+scope);
  const contextTags=['selection','UTF-16','cursor line','keys','palette','touch','draft','history','empty','stale','edit guard','SQLite','wire'];
  assert(log.some(l=>l.startsWith('ZED_AGENT_CONTEXT_OK '+scope+' ') && contextTags.every(tag=>l.includes(tag))),scope+' context');
  const composer=['UIKit','Return','GPUI','touch','keys','expand','collapse','paste','indent','draft','private','queue','interrupt','32 KiB guard','SQLite','wire'];
  assert(log.some(l=>l.startsWith('ZED_COMPOSER_OK '+scope+' ') && composer.every(tag=>l.includes(tag))),scope+' composer');
  const queued=['touch','keys','palette','FIFO','edit','clear','remove','stop','priority','interrupt','steer','refusal','stale','retry','review','other tab','SQLite','guard close','private','23 requests','16 saved turns'];
  assert(log.some(l=>l.startsWith('ZED_AGENT_QUEUE_OK '+scope+' ') && queued.every(tag=>l.includes(tag))),scope+' queue');
  const markdownThread=['touch','palette','GPUI','draft','tools','refusal','collision','save all','second save','preview','discard','concurrent edit','close','no resend'];
  assert(log.some(l=>l.startsWith('ZED_THREAD_MARKDOWN_OK '+scope+' ') && markdownThread.every(tag=>l.includes(tag))),scope+' thread Markdown');
  const savedTools=['touch','one approved snapshot','two restarts','scope','search','cancel','remove','SQLite','JSON','no resend'];
  assert(log.some(l=>l.startsWith('ZED_SAVED_TOOLS_OK '+scope+' ') && savedTools.every(tag=>l.includes(tag))),scope+' saved tools');
  const cards=['touch','keys','labels','expand','collapse','snapshot','grep','denial','stale','SQLite','no resend'];
  assert(log.some(l=>l.startsWith('ZED_TOOL_CARDS_OK '+scope+' ') && cards.every(tag=>l.includes(tag))),scope+' tool cards');
  const threadSearch=['touch','keys','12 turns','markdown','regex','palette','scroll'];
  assert(log.some(l=>l.startsWith('ZED_THREAD_SEARCH_OK '+scope+' ') && threadSearch.every(tag=>l.includes(tag))),scope+' thread search');
  const deferred=['GPUI','touch','history','two restarts','stale','closed files','selection','partial','dirty draft','profile','model','no resend','private','cancel','forget','SQLite','CRLF'];
  assert(log.some(l=>l.startsWith('ZED_DEFERRED_REVIEW_OK '+scope+' ') && deferred.every(tag=>l.includes(tag))),scope+' deferred review');
  const diff=['GPUI','touch','keys','palette','keep','reject','undo','stale','batch','Unicode','CRLF','disk unchanged'];
  assert(log.some(l=>l.startsWith('ZED_AGENT_DIFF_OK '+scope+' ') && diff.every(tag=>l.includes(tag))),scope+' agent diff');
  const profiles=['GPUI','touch','keys','palette','Write','Ask','Minimal','duplicate','grep','blocked read_file','refusal','SQLite','scope',...(scope==='mac'?['restart','rename','delete']:[])];
  assert(log.some(l=>l.startsWith('ZED_PROFILES_OK '+scope+' ') && profiles.every(tag=>l.includes(tag))),scope+' agent profiles');
  const notebook=['GPUI','touch','keys','JSON','create','edit','move','add','delete','undo','save','reopen',...(scope==='mac'?['SSH','RunAll','advance','42','clear','interrupt','stale','PNG','restart','NameError','stop']:['unpaired','no execution'])];
  assert(log.some(l=>l.startsWith('ZED_NOTEBOOK_OK '+scope+' ') && notebook.every(tag=>l.includes(tag))),scope+' notebooks');
  const repl=['GPUI','keys','Python','CRLF',...(scope==='mac'?['SSH','Jupyter','touch','selection','advance','in place','42','inline','interrupt','resume','PNG','stale','clear','restart','NameError','stop']:['unpaired','no execution'])];
  assert(log.some(l=>l.startsWith('ZED_REPL_OK '+scope+' ') && repl.every(tag=>l.includes(tag))),scope+' Jupyter');
  const env=['GPUI','keys','Python',...(scope==='mac'?['SSH','touch','add','two venvs','basedpyright','stale cleared','task','42','bleu','restart','arrows','forget','reset']:['unpaired','no execution'])];
  assert(log.some(l=>l.startsWith('ZED_TOOLCHAIN_OK '+scope+' ') && env.every(tag=>l.includes(tag))),scope+' Python');
  const debug=['GPUI','keys','JSONC','F9',...(scope==='mac'?['touch','SSH','LLDB','input 40','into','stack','threads','over','delta 2','out','clear','continue','Total = 42','exit 0']:['no execution'])];
  assert(log.some(l=>l.startsWith('ZED_DEBUG_OK '+scope+' ') && debug.every(tag=>l.includes(tag))),scope+' LLDB');
  const expected=['GPUI','keys','JSONC','CRLF',...(scope==='mac'?['save','selection','symbol','SSH','touch','context','stderr','exit 7','jump','rerun','exit 0','stream','cancel']:['no execution'])];
  assert(log.some(l=>l.startsWith('ZED_TASK_OK '+scope+' ') && expected.every(tag=>l.includes(tag))),scope+' tasks');
 }
 for(const scope of ['local','mac','sftp']){
  const tags=['touch','keys','diff3','both','base','undo','save','CRLF',...(scope==='sftp'?['index unchanged']:['parents','partial'])];
  assert(log.some(l=>l.startsWith('ZED_MERGE_OK '+scope+' ') && tags.every(tag=>l.includes(tag))),scope+' merge');
 }
 for(const scope of ['local','mac','sftp'])assert(log.some(l=>l.startsWith('ZED_PRED_OK '+scope+' ') && ['UIKit','touch','keys','Qwen','cycle','word','line','full','undo','auto','cancel','stale','excluded','CRLF'].every(tag=>l.includes(tag))));
 for(const scope of ['local','mac','sftp'])assert(log.some(l=>l.startsWith('ZED_EX_OK '+scope+' ') && ['UIKit','touch','history','panels','marks','options','regex','captures','count','visual','confirm','cancel','stale','sort','undo','tabs','save','close','CRLF'].every(tag=>l.includes(tag))));
 for(const scope of ['local','mac','sftp'])assert(log.some(l=>l.startsWith('ZED_MODAL_SEARCH_OK '+scope+' ') && ['Vim','Helix','regex','word','count','delete','visual','touch','cancel','stale','scroll','async'].every(tag=>l.includes(tag))));
 for(const scope of ['local','mac','sftp'])assert(log.some(l=>l.startsWith('ZED_MODAL_OK '+scope+' ') && ['Vim','Helix','UIKit','touch','tabs','count','restart','undo'].every(tag=>l.includes(tag))));
 assert(log.some(l=>l.startsWith('ZED_FORMAT_OK mac ') && l.includes('multisélection') && l.includes('stale') && l.includes('bypass') && l.includes('save all')));
 for(const mode of ['local','sftp'])assert(log.some(l=>l.startsWith('ZED_FORMAT_OK '+mode+' unpaired')));
 assert(log.some(l=>l.startsWith('ZED_INLAY_OK mac ') && l.includes('multicursor') && l.includes('resolve') && l.includes('undo') && l.includes('stale')));
 for(const mode of ['local','sftp'])assert(log.some(l=>l.startsWith('ZED_INLAY_OK '+mode+' unpaired')));
 assert(log.some(l=>l.startsWith('ZED_CODE_ACTION_OK mac ') && l.includes('touch') && l.includes('undo') && l.includes('stale')));
 for(const mode of ['local','sftp'])assert(log.some(l=>l.startsWith('ZED_CODE_ACTION_OK '+mode+' unpaired')));
 assert(log.some(l=>l.startsWith('ZED_SIGNATURE_OK mac ') && l.includes('touch') && l.includes('overloads') && l.includes('stale')));
 for(const mode of ['local','sftp'])assert(log.some(l=>l.startsWith('ZED_SIGNATURE_OK '+mode+' unpaired')));
 assert(log.some(l=>l.startsWith('ZED_IMAGE_PIXELS_OK ')),'missing rendered image comparison');
 assert(log.includes('ZED_AGENT_DIAGNOSTICS_UI_OK mac · levels · touch · draft · edit guard · stale · detach'),'Agent diagnostics touch');
 assert(log.includes('ZED_AGENT_DIAGNOSTICS_OK mac · draft + closed · ±2 lines · provider · history · SQLite · disk unchanged'),'Agent diagnostics mac');
 for(const scope of ['local','sftp']){
  assert(log.includes('ZED_AGENT_DIAGNOSTICS_OK '+scope+' Taplo · HTML · UTF-16 · no provider request'),'Agent diagnostics '+scope);
 }
 for(const scope of ['local','mac','sftp']){
  assert(log.includes('ZED_THREAD_MENTION_UI_OK '+scope+' · touch · search · archives · preview · draft · detach · edit guard'),'Thread UI '+scope);
  assert(log.includes('ZED_THREAD_MENTION_OK '+scope+' desktop prompt · full history · no tools · two summaries · SQLite · wire'),'Thread mention '+scope);
 }
 for(const scope of ['local','mac','sftp']){
  assert(log.includes('ZED_TREE_OPEN_OK '+scope+' · touch · GPUI · preview · permanent · stale · failure · Markdown · SVG · split · mirror · Vim · half page · top center bottom · dirty'),'Entry open '+scope);
  assert(log.includes('ZED_TREE_OPEN_DISK_OK '+scope+' · 60 originals unchanged'),'Entry disk '+scope);
  for(const direction of ['right','down']){
   assert(log.some(line=>line.startsWith('ZED_ENTRY_PAIR_OK '+scope+' '+direction+' · ')),'Entry panes '+scope+' '+direction);
  }
  assert(log.includes('ZED_NEW_THREAD_UI_OK '+scope+' · plus · cmd-alt-shift-n · escape · palette · GPUI · 100 turns · draft · history · cmd-n · private'),'New thread UI '+scope);
  assert(log.includes('ZED_NEW_THREAD_OK '+scope+' 100 + 1 · original unchanged · minimal · no tools · two requests · SQLite'),'New thread storage '+scope);
 }
 console.log('ZED_SPEC_EVIDENCE_OK 321 cards · local · mac · sftp · extensions');
}
get('#q').value='ZED_SWITCH_OK';get('#q').oninput();count(4);
get('#q').value='ZED_NEW_THREAD_UI_OK';get('#q').oninput();count(3);
get('#q').value='ZED_EXCHANGE_UI_OK';get('#q').oninput();count(2);
get('#q').value='ZED_EXCHANGE_OK';get('#q').oninput();count(1);
get('#q').value='ZED_PROJECT_DIAGNOSTICS_UI_OK';get('#q').oninput();count(3);
get('#q').value='ZED_GIT_STASH_UI_OK';get('#q').oninput();count(13);
get('#q').value='ZED_GIT_GRAPH_UI_OK';get('#q').oninput();count(8);
get('#q').value='ZED_GIT_TABS_UI_OK';get('#q').oninput();count(9);
get('#q').value='ZED_GIT_LIST_UI_OK';get('#q').oninput();count(8);
get('#q').value='ZED_FINDER_OK';get('#q').oninput();count(10);
get('#q').value='ZED_TREE_NAV_OK';get('#q').oninput();count(4);
get('#q').value='ZED_DOWNLOAD_OK';get('#q').oninput();count(1);
get('#q').value='ZED_BOOKMARKS_OK';get('#q').oninput();count(8);
get('#q').value='ZED_CALLS_OK';get('#q').oninput();count(6);
get('#q').value='ZED_OUTLINE_OK';get('#q').oninput();count(14);
get('#q').value='ZED_THINKING_OK';get('#q').oninput();count(5);
get('#q').value='ZED_BRANCH_REVIEW_OK';get('#q').oninput();count(2);
get('#q').value='ZED_GIT_REVIEW_UI_OK';get('#q').oninput();count(4);
get('#q').value='ZED_DESKTOP_IMPORT_OK';get('#q').oninput();count(1);
get('#q').value='ZED_PROFILES_OK';get('#q').oninput();count(2);
get('#q').value='ZED_NOTEBOOK_OK';get('#q').oninput();count(16);
get('#q').value='ZED_REPL_OK';get('#q').oninput();count(8);
get('#q').value='ZED_TOOLCHAIN_OK';get('#q').oninput();count(2);
get('#q').value='ZED_DEBUG_OK';get('#q').oninput();count(12);
get('#q').value='ZED_TASK_OK';get('#q').oninput();count(2);
get('#q').value='ZED_SELECTORS_UI_OK';get('#q').oninput();count(1);
get('#q').value='ZED_ENDINGS_OK';get('#q').oninput();count(1);
get('#q').value='ZED_GIT_INIT_OK';get('#q').oninput();count(1);
get('#q').value='ZED_GIT_DOCUMENTS_OK';get('#q').oninput();count(1);
get('#q').value='ZED_GIT_FILE_OK';get('#q').oninput();count(2);
get('#q').value='ZED_GIT_COMPARE_OK';get('#q').oninput();count(9);
get('#q').value='ZED_MERGE_OK';get('#q').oninput();count(4);
get('#q').value='ZED_PRED_OK';get('#q').oninput();count(7);
get('#q').value='ZED_EX_OK';get('#q').oninput();count(10);
get('#q').value='ZED_MODAL_SEARCH_OK';get('#q').oninput();count(8);
for(const [action,key] of [['HelixSelectNext','Helix · n'],['HelixSelectPrevious','Helix · shift-n'],['MoveToNextMatch','Vim · n']]){
 const card=[...doc.querySelectorAll('article')].find(a=>a.querySelector('h2').textContent==='vim::'+action);
 assert(card?.textContent.includes('Raccourcis du bureau · '+key),action);
}
get('#q').value='ZED_MODAL_OK';get('#q').oninput();count(15);
get('#q').value='ZED_FORMAT_OK';get('#q').oninput();count(2);
get('#q').value='ZED_INLAY_OK';get('#q').oninput();count(2);
get('#q').value='ZED_CODE_ACTION_OK';get('#q').oninput();count(2);
get('#q').value='ZED_SIGNATURE_OK';get('#q').oninput();count(4);
assert(get('main').textContent.includes('ToggleAutoSignatureHelp'));
get('#q').value='ZED_DATA_PREVIEW_OK';get('#q').oninput();count(8);
assert(get('main').textContent.includes('ExtendSelection'));
get('#q').value='ZED_IMAGE_OK';get('#q').oninput();count(5);
assert(get('main').textContent.includes('ZoomToActualSize'));
get('#q').value='ZED_MARKDOWN_OK';get('#q').oninput();count(12);
assert(get('main').textContent.includes('OpenFollowingPreview'));
get('#q').value='ZED_BUFFER_FIND_OK';get('#q').oninput();count(15);
assert(get('main').textContent.includes('assertion arrière'));
get('#q').value='ZED_TREE_OPEN_OK';get('#q').oninput();count(11);
get('#q').value='ZED_TREE_DUPLICATE_OK';get('#q').oninput();count(4);
assert(get('main').textContent.includes('presse-papiers système'));
get('#reset').click();
get('#group').value='FILE';get('#mode').selectedIndex=8;
get('#q').value='projects::openremote';get('#q').oninput();count(1);
get('#q').value='projects::openrecent';get('#q').oninput();count(1);
get('#mode').selectedIndex=3;
for(const name of ['recent_projects::removeselected','recent_projects::toggleactionsmenu','project_panel::duplicate','project_panel::newsearchindirectory','workspace::copypath','workspace::copyrelativepath','project_panel::rename','project_panel::trash','project_panel::undo','project_panel::redo','project_panel::opencontextmenu','project_panel::newfile','project_panel::newdirectory','project_panel::copy','project_panel::cut','project_panel::paste','project_panel::selectparent','project_panel::expandselectedentry','project_panel::collapseselectedentry','project_panel::selectnextdirectory','project_panel::selectprevdirectory']){
 get('#q').value=name;get('#q').oninput();
 // Both workspace path actions have deprecated project_panel::Copy… aliases.
 count(name==='project_panel::copy'?3:1);
 assert.equal([...doc.querySelectorAll('article h2')].filter(el=>el.textContent.toLowerCase()===name).length,1);
}
get('#reset').click();
get('#group').value='PANE';get('#mode').selectedIndex=8;
for(const [term,n] of [['pane::alternatefile',1],['pane::revealinprojectpanel',1],['pane::activate',3],['pane::close',6],['pane::swapitem',2],['pane::reopencloseditem',1],['pane::togglepintab',1],['pane::unpinalltabs',1],['pane::split',10],['pane::join',2],['workspace::swappane',5],['workspace::togglezoom',1],['workspace::resetpanesizes',1],['workspace::activate',7]]){
 get('#q').value=term;get('#q').oninput();count(n);
}
get('#reset').click();
get('#group').value='GIT';get('#q').value='blame';get('#q').oninput();count(6);
get('#mode').selectedIndex=8;get('#mode').onchange();count(4);
for(const action of ['stageall','unstageall','stagefile','unstagefile','init','openmodifiedfiles','openfilediff','diffbranch','diffhead','comparewithbranch','togglediffbase','viewuncommittedchanges','viewstagedchanges','viewunstagedchanges']){
 get('#q').value='git::'+action;get('#q').oninput();count(1);
}
get('#reset').click();
get('#group').value='GIT';get('#q').value='branch_picker';get('#q').oninput();count(7);
get('#mode').selectedIndex=3;get('#mode').onchange();count(4);
get('#reset').click();
get('#group').value='SYNC';get('#q').value='git::fetch';get('#mode').selectedIndex=8;get('#q').oninput();count(2);
get('#q').value='git::clone';get('#q').oninput();count(1);
get('#group').value='AGENT';
for (const name of ['agent::openactivethreadasmarkdown','agent::newthread','agent::archiveselectedthread','agent::removeselectedthread','agent::renameselectedthread','agent::copythreadtoclipboard','agents_sidebar::togglethreadhistory']){
 get('#q').value=name;get('#q').oninput();count(1);
}
get('#mode').selectedIndex=3;
for(const name of ['agent::allowonce','agent::rejectonce']){
 get('#q').value=name;get('#q').oninput();count(1);
}
get('#reset').click();get('#q').value='editor::selectnext';get('#q').oninput();assert.ok(get('details').textContent.includes('replace_newest'))
get('#settings').click();count(348);get('#more').click();assert.equal(doc.querySelectorAll('article').length,100);
get('#manual').click();count(190);get('#matrix').click();count(33);
get('nav').scrollIntoView=()=>{};
get('article button').click();
assert(get('#group').value);
console.log("ZED_SPEC_OK matrix current coverage actions filters context search settings pagination manual navigation");

'use strict';
// 教材只提供缩略线索，不读取磁盘上的项目。
const Work=(()=>{
 const phases=['辨认技术栈','定位入口','梳理协作','局部改动','维护与验证','跨文件迭代'];
 const course=()=>data.reading.projects.units,refs=()=>data.reading.projects.reference;
 const base=path=>path.split('/').at(-1);
 const fileIcon=(name,folder=false)=>folder?'<svg viewBox="0 0 24 24" width="17" height="17" aria-hidden="true"><path d="M2 5h8l2 2h10v13H2Z" fill="#e1ab50"/><path d="M2 9h20v11H2Z" fill="#f2c574"/></svg>':
  '<i class="filetype ext-'+(name.split('.').at(-1).replace(/[^a-z0-9]/gi,'').slice(0,8))+'">'+h(name.includes('.')&&base(name).split('.').at(-1).length<=4?base(name).split('.').at(-1):'≡')+'</i>';
 let refIndex=null;
 function references(){
  if(refIndex)return refIndex;
  const exact=new Map(),dirs=new Map(),extensions=[];
  for(const r of refs())for(const alias of r.aliases){
   const a=alias.toLowerCase();
   if(r.kind==='后缀')extensions.push([a,r]);
   else (r.kind==='目录'?dirs:exact).set(a,r);
  }
  extensions.sort((a,b)=>b[0].length-a[0].length);
  return refIndex={exact,dirs,extensions};
 }
 function ref(name,folder=false){
  const n=base(name).toLowerCase();
  const {exact,dirs,extensions}=references();
  return folder?dirs.get(n):exact.get(n)||extensions.find(([a])=>n.endsWith(a))?.[1];
 }
 const first=p=>p.tasks.find(t=>!stat(t).done)||p.tasks[0];
 let selected='',picked=new Set(),folded=new Set(),paths=[],view='task',filterWord='',lastProject='',activeQ='';
 const pickedAnswer=()=>q.number===1?chosen===q.answer:picked.size===q.targets.length&&q.targets.every(k=>picked.has(k));
 function render(){
  if(lastProject!==unit.slug){
   selected=Object.keys(unit.files)[0];lastProject=unit.slug;folded.clear();filterWord='';
  }
  if(activeQ!==q.id){picked=new Set();view='task';activeQ=q.id}
  const n=unit.no;
  el('app').classList.add('project');
  el('app').innerHTML='<div class="worktop"><div class="pickproject"><label for="projectpick">示例工程</label><select id="projectpick" aria-label="选择示例工程">'+
    course().map(u=>'<option value="'+u.no+'" '+(u===unit?'selected':'')+'>'+pad(u.no)+'　'+h(u.title)+'　'+passed(u.tasks)+'/6</option>').join('')+
    '</select></div><div class="steps">'+unit.tasks.map((t,i)=>btn('go:'+t.id,(stat(t).done?ico('check',13):'<i>'+(i+1)+'</i>')+h(t.label),q===t?'current':stat(t).done?'complete':'',phases[i])).join('')+
    '</div><a class="plain allprojects" href="#courses">'+ico('map',15)+' 全部工程</a></div>'+
    '<div class="workgrid">'+
    '<section id="navigator"><div class="panelhead spread"><b>'+ico('menu',16)+' 工程目录</b>'+btn('workunfold','展开全部','plain')+'</div>'+
    '<div class="finder"><input id="pathfind" type="search" aria-label="筛选目录" placeholder="按文件名或职责查找"></div><div id="filetree"></div><div class="treetip" id="treetip"></div></section>'+
    '<section id="filedesk"><div class="spread panelhead"><b>'+ico('book',17)+' 文件解读</b>'+btn('workref','查目录与后缀','plain')+'</div><div id="filecontent" class="scroll"></div></section>'+
    '<section id="mission"></section></div>';
  el('projectpick').onchange=e=>go(first(L[+e.target.value-1]).id);
  el('pathfind').value=filterWord;el('pathfind').oninput=e=>{filterWord=e.target.value;tree()};
  tree();detail();task();scrollFile();
 }
 function scrollFile(){
  const active=$('#filetree .filefocus'),box=el('filetree');
  if(active&&box&&(active.offsetTop<box.scrollTop||active.offsetTop+active.offsetHeight>box.scrollTop+box.clientHeight))
   box.scrollTop=Math.max(0,active.offsetTop-box.clientHeight*.36);
 }
 function tree(){
  const box=el('filetree'),y=box.scrollTop;
  const root={dirs:new Map(),leaves:[]},kw=filterWord.toLowerCase().trim();
  for(const [k,f] of Object.entries(unit.files)){
   if(kw&&!(f.path+' '+f.role+' '+f.purpose).toLowerCase().includes(kw))continue;
   let node=root,path='';
   const parts=f.path.split('/');parts.pop();
   for(const part of parts){
    path+=(path?'/':'')+part;
    if(!node.dirs.has(path))node.dirs.set(path,{dirs:new Map(),leaves:[]});
    node=node.dirs.get(path);
   }
   node.leaves.push([k,f]);
  }
  paths=[];
  function html(node,level){
   const indent='style="--indent:'+Math.min(level*13,74)+'px"';
   let lines=node.leaves.map(([k,f])=>{
    const checked=picked.has(k),isRight=out&&q.targets?.includes(k);
    return '<div class="fileentry '+(selected===k?'filefocus ':'')+(isRight?'needed':out&&checked?'excess':'')+'" '+indent+'>'+
     '<button data-act="workfile:'+k+'" title="'+h(f.path)+'" class="fileopen">'+fileIcon(f.path)+'<span>'+h(base(f.path))+'</span></button>'+
     (q.number===1?'':'<input type="checkbox" data-act="workcheck:'+k+'" aria-label="选入 '+h(f.path)+'" '+(checked?'checked':'')+(out?' disabled':'')+'>')+'</div>';
   }).join('');
   for(const [path,child] of node.dirs){
    const i=paths.push(path)-1,hidden=!kw&&folded.has(path);
    lines+='<div class="direntry '+(selected==='/'+path?'filefocus':'')+'" '+indent+'>'+
     btn('workfold:'+i,ico(hidden?'next':'down',13),'fold',hidden?'展开':'折叠')+
     btn('workdir:'+i,fileIcon('',true)+h(base(path)),'folder',path)+'</div>'+(hidden?'':html(child,level+1));
   }
   return lines;
  }
  box.innerHTML='<b class="rootdir">'+h(unit.root)+'/</b>'+(html(root,0)||'<p class="muted">没有匹配的项目文件</p>');
  box.scrollTop=y;
  el('treetip').textContent=q.number===1?'点文件名看线索，点文件夹看职责。':'点击文件名预览，勾选方框作答。';
 }
 function selectFile(k){
  selected=k;filterWord='';el('pathfind').value='';
  if(!k.startsWith('/'))for(const name of folded)if(unit.files[k].path.startsWith(name+'/'))folded.delete(name);
  tree();detail();scrollFile();
 }
 function fileLink(k){
  const path=unit.files[k].path,parts=path.split('/');
  let count=1;
  while(count<parts.length&&Object.values(unit.files).some(f=>f.path!==path&&f.path.split('/').slice(-count).join('/')===parts.slice(-count).join('/')))count++;
  return btn('workfile:'+k,fileIcon(path)+h(parts.slice(-count).join('/')),'pathlink',path);
 }
 function ecosystem(e){
  return '<details class="ecosystem"><summary>'+h(e.name)+ico('down',15)+'</summary><p>'+h(e.features)+'</p><b>入口与依赖</b><p>'+h(e.entry)+'</p><b>改动与验证</b><p>'+h(e.change)+'</p><div class="flowlinks">'+
   e.examples.map(slug=>btn('workexample:'+slug,h(course().find(p=>p.slug===slug).title)+ico('arrow',13),'soft')).join('')+'</div></details>';
 }
 function detail(){
  const box=el('filecontent'),folder=selected.startsWith('/');
  const f=unit.files[selected],path=folder?selected.slice(1):f.path,r=ref(path,folder);
  const same=Object.keys(unit.files).filter(k=>unit.files[k].path.startsWith(path+'/'));
  box.innerHTML='<div class="pathtrail">'+h(unit.root)+' / '+h(path.split('/').join(' / '))+'</div>'+
   '<h2>'+fileIcon(path,folder)+h(base(path))+'</h2>'+
   (folder?'<p class="filenote">'+h(r?.tip||'这个目录按本工程的模块边界组织文件。先看它的入口、依赖与下层文件，再确认职责。')+'</p>'+
   '<h3>目录中的文件</h3><div class="sibling">'+same.map(k=>btn('workfile:'+k,'<b>'+h(base(unit.files[k].path))+'</b><small>'+h(unit.files[k].role)+'</small>','')).join('')+'</div>':
   '<div class="filepreview"><div>'+ico('code',15)+' 内容线索 <small>节选或示意</small></div><code>'+h(f.excerpt)+'</code></div>'+
   '<h3>'+h(f.role)+'</h3><p class="filenote">'+h(f.purpose)+'</p>'+
   (r?'<div class="filehint"><b>'+h(r.role)+'</b><p>'+h(r.tip)+'</p></div>':'')+
   (q.number!==1&&!out?btn('workcheck:'+selected,(picked.has(selected)?ico('check',15)+'已选中 · 取消':'＋ 选入答案'),picked.has(selected)?'soft':'secondary'):''))
   +'<div class="workflow"><h3>这些文件如何协作</h3><div class="flowlinks">'+unit.flow.map(fileLink).join(ico('arrow',14))+'</div><p>'+h(unit.chain)+'</p></div>';
  box.scrollTop=0;
 }
 function task(){
  el('mission').innerHTML='<div class="panelhead spread"><div class="mtabs">'+[['task','实战任务'],['brief','项目梳理'],['note','笔记']].map(([v,label])=>btn('worktab:'+v,label,v===view?'on':'')).join('')+
    '</div>'+btn('fav',ico('star',18),'icon '+(stat(q).fav?'gold':''),'收藏本题')+'</div><div id="workquestion" class="scroll"></div>';
  const box=el('workquestion');
  if(view==='note'){
   box.innerHTML='<h3>'+h(q.title)+'</h3><textarea id="notes" placeholder="记录从哪个文件进入，修改影响到谁，以及如何验证…" maxlength="6000"></textarea>';
   el('notes').value=stat(q).note||'';el('notes').oninput=e=>{item().note=e.target.value;save()};return;
  }
  if(view==='brief'){
   box.innerHTML='<div class="eyebrow">技术栈与依据</div><h2>'+h(unit.stack)+'</h2><p>'+h(unit.proof)+'</p><h3>框架与生态</h3>'+data.reading.projects.ecosystems.filter(e=>e.examples.includes(unit.slug)).map(ecosystem).join('')+'<h3>维护时从哪查起</h3>'+
    unit.tasks.slice(1).map(t=>'<details><summary>'+h(t.label)+ico('down',15)+'</summary><p>'+h(t.text)+'</p><div class="flowlinks">'+t.targets.map(fileLink).join('')+'</div><p>'+h(t.note)+'</p></details>').join('')+
    btn('worktab:task','回到任务','soft');return;
  }
  const verdict=out?(out.ok?'判断正确':'再核对一次'):'';
  box.innerHTML='<div class="eyebrow">任务 '+q.number+' / 6　·　'+phases[q.number-1]+'</div><h2>'+h(q.text)+'</h2>'+
    (q.number===1?'<div class="stackopts">'+q.options.map((o,i)=>'<button class="choice '+(out&&q.answer===i?'correct':i===chosen?out?'incorrect':'picked':'')+'" data-act="workoption:'+i+'" '+(out?'disabled':'')+' aria-pressed="'+(chosen===i)+'"><b>'+'ABC'[i]+'</b><span>'+h(o)+'</span></button>').join('')+'</div>':
     '<div class="chosenfiles"><small>已选 '+picked.size+' 个文件　·　'+(q.number<4?'定位相关文件':'只选需要修改或新增的文件')+'</small>'+
      (picked.size?[...picked].map(k=>btn(out?'workfile:'+k:'workcheck:'+k,'<span>'+h(unit.files[k].path)+'</span>'+ico(out?'next':'close',14),'picktag',out?'查看':'移除')).join(''):'<p>勾选左侧文件，或打开文件后点「选入答案」。</p>')+'</div>')+
    (out?'<div role="status" class="judged '+(out.ok?'pass':'fail')+'"><b>'+verdict+'</b>'+
     (q.number===1?'<p>'+h(q.options[q.answer])+'</p>':fileFeedback())+'<p>'+h(q.note)+'</p></div>':'')+
    '<div class="spread workactions">'+(out?btn('workretry',ico('reset',14)+'重做','secondary')+btn('next',(q===flat.at(-1)?'课程地图':q.number===6?'下个工程':'下一题')+ico('arrow',15),'primary'):
     btn('worktab:brief','查看项目梳理','plain')+btn('workgrade','提交判断 '+ico('check',15),'primary'))+'</div>'+
    (out&&q.number>=4?'<details class="prompthelp"><summary>如何让 AI 实施并验收'+ico('down',14)+'</summary><p>需求为“'+h(q.text.split('。')[0])+'”。请先核对 '+q.targets.map(k=>h(unit.files[k].path)).join('、')+' 的实际职责和引用关系。列出最小改动、需保持不变的行为和测试用例。若实际结构与假设不符，先解释偏差。完成后逐文件说明变更，区分已运行与未运行的检查。</p></details>':'')+
    (stat(q).tries&&!out?'<p class="muted history">'+(stat(q).done?'上次已通过':'待订正')+' · 已答 '+stat(q).tries+' 次</p>':'');
 }
 function fileFeedback(){
  const missing=q.targets.filter(k=>!picked.has(k)),extra=[...picked].filter(k=>!q.targets.includes(k));
  return [[missing,'漏选'],[extra,'多选'],[q.targets,'参考范围']].map(([files,label],i)=>{
   if(!files.length)return '';
   return '<div class="fbfiles"><b>'+label+'</b>'+files.map(k=>'<div>'+fileLink(k)+'<span>'+h(i<2?unit.files[k].purpose:unit.files[k].role)+'</span></div>').join('')+'</div>';
  }).join('');
 }
 function grade(){
  if(out)return;
  if(q.number===1?chosen==='':picked.size===0){toast(q.number===1?'请先选一个技术栈':'请先选入相关文件');return}
  const v=item();v.done=pickedAnswer();v.wrong=!v.done;v.tries=(v.tries||0)+1;out={ok:v.done};save();subjectBar();render();
  const box=el('workquestion');box.scrollTop=Math.max(0,$('.judged').offsetTop-14);
 }
 function map(){
  el('app').innerHTML='<div class="wide"><div class="spread"><h1>项目维护 · 课程地图</h1>'+btn('go:'+q.id,'继续实战 '+ico('arrow'),'primary')+'</div><p class="muted">14 个示例工程，84 道任务。按模块辨别语言，再查入口和数据流，最后练习圈定改动范围。路径与职责以每个示例的约定为准。</p>'+
   '<details class="ecobox"><summary>'+ico('book')+'分语言看框架与生态 · 10 组'+ico('down',16)+'</summary>'+data.reading.projects.ecosystems.map(ecosystem).join('')+'</details><div class="searchrow"><input id="search" type="search" aria-label="搜索工程" placeholder="搜索技术栈、目录和改动，例如 Qt、Java、文案、迁移">'+btn('random','随机一题','soft')+'</div><div class="cards" id="casecards"></div></div>';
  function fill(kw){
   const list=L.filter(u=>[u.title,u.stack,u.proof,...data.reading.projects.ecosystems.filter(e=>e.examples.includes(u.slug)).map(e=>e.name),...Object.values(u.files).flatMap(f=>[f.path,f.role]),...u.tasks.map(t=>t.text)].join(' ').toLowerCase().includes(kw));
   el('casecards').innerHTML=list.map(u=>btn('go:'+first(u).id,'<div class="spread"><span class="eyebrow">工程 '+pad(u.no)+' · '+h(u.root)+'</span>'+ico('arrow',16)+'</div><h3>'+h(u.title)+'</h3><p>'+h(u.stack)+'</p><small>'+h(u.tasks.slice(3).map(t=>t.label).join('　/　'))+'</small><div class="spread"><small>'+passed(u.tasks)+' / 6</small>'+progress(u.tasks)+'</div>','card')).join('')||'<p>没有匹配的工程</p>';
  }
  fill('');el('search').oninput=e=>fill(e.target.value.toLowerCase().trim());
 }
 function dictionary(quick=false){
  const box=quick?el('modal'):el('app');
  if(quick)box.className='quick';
  const current=quick?(selected.startsWith('/')?base(selected):base(unit.files[selected].path)):'';
  let kind='',term='';
  box.innerHTML='<div class="'+(quick?'':'wide')+'"><div class="spread"><h1>文件速查</h1>'+(quick?btn('close',ico('close'),'icon','关闭'):btn('go:'+q.id,'返回练习 '+ico('arrow',15),'primary'))+'</div>'+
   '<p class="muted">234 个目录名、文件名和后缀，归纳为 82 组。结合启动脚本与真实引用确认职责，同名文件在不同项目中可能有不同含义。</p>'+
   '<input id="filequery" type="search" aria-label="搜索文件类型" placeholder="例如 .vue、pom.xml、src、入口、测试"><div class="switch" id="filefilters"></div><div id="fileref"></div></div>';
  function refresh(){
   el('filefilters').innerHTML=['','目录','文件','后缀'].map(k=>'<button data-kind="'+k+'" class="'+(kind===k?'soft':'simple')+'">'+(k||'全部')+'</button>').join('');
   const same=r=>r.aliases.some(a=>a.toLowerCase()===term);
   const rows=refs().filter(r=>(!kind||kind===r.kind)&&[...r.aliases,r.role,r.tip].join(' ').toLowerCase().includes(term)).sort((a,b)=>+same(b)-+same(a));
   el('fileref').innerHTML=rows.map(r=>{
    const p=course().find(u=>Object.values(u.files).some(f=>r.kind==='目录'?f.path.split('/').slice(0,-1).some(d=>r.aliases.includes(d)):ref(f.path)===r));
    return '<article class="refrow"><small>'+r.kind+'</small><div><code>'+h(r.aliases.join('  ·  '))+'</code><b>'+h(r.role)+'</b><p>'+h(r.tip)+'</p></div>'+(p?btn('refcase:'+p.no,p.title+ico('arrow',14),'plain'):'')+'</article>';
   }).join('')||'<p class="muted">没有匹配的条目，请尝试更短的关键词。</p>';
   if(quick)box.scrollTop=0;
  }
  if(current){const r=ref(current,selected.startsWith('/'));if(r)term=r.aliases[0].toLowerCase()}
  el('filequery').value=term;el('filequery').oninput=e=>{term=e.target.value.trim().toLowerCase();refresh()};
  el('filefilters').onclick=e=>{if(e.target.dataset.kind!=null){kind=e.target.dataset.kind;refresh()}};
  refresh();if(quick){box.showModal();el('filequery').select()}
 }

 // 输入仅限路径名，不读取文件内容；密钥值、源码和目录均不进入学习记录。
 let raw='',operation='全部',results=null;
 const ignore=/^(?:node_modules|\.git|\.venv|venv|dist|out|build|release|target|third_party|vendor|\.next|coverage|generated|\.gradle|__pycache__|\.idea|\.vscode)$/i;
 function namesFromText(text){
  const output=[],dirs=[];
  for(const row of text.split(/\r?\n/)){
   if(!row.trim())continue;
   const tree=row.match(/^((?:(?:│|\|| ) {3})*)(?:├── |└── |\+---|\\---|├─|└─)(.+)$/);
   let name;
   if(tree){
    const level=Math.floor(tree[1].length/4);
    dirs.length=level;dirs[level]=tree[2].trim().replace(/[/\\]$/,'');
    name=dirs.join('/');
   }else{
    const win=row.match(/^((?:(?:│|\|| ) {3})+)([^ │|].+)$/);
    name=win?[...dirs.slice(0,Math.max(0,win[1].length/4-1)),win[2]].join('/'):row.trim();
   }
   name=name.replaceAll('\\','/').replace(/^(\.\/)+/,'').replace(/\/+/g,'/').trim();
   if(name&&!name.endsWith('/')&&!name.includes('│')&&!name.includes('\0'))output.push(name);
  }
  return [...new Set(output)].filter(n=>base(n).includes('.')||/^(Makefile|Dockerfile|CMakeLists.txt|mvnw|gradlew)$/i.test(base(n)));
 }
 const langs={'py':'Python','pyw':'Python','java':'Java','cpp':'C++','cc':'C++','cxx':'C++','c':'C','kt':'Kotlin','ts':'TypeScript','tsx':'TypeScript','js':'JavaScript','mjs':'JavaScript','cjs':'JavaScript','jsx':'JavaScript','vue':'Vue 组件','cs':'C#','go':'Go','rs':'Rust','php':'PHP','swift':'Swift','rb':'Ruby','dart':'Dart','svelte':'Svelte 组件'};
 const idRules=[
  [/\.vue$/i,'Vue','在 package.json 核对 vue，再从 main.ts 或 main.js 找挂载和路由。','shop'],
  [/(?:^|\/)next\.config\.|\/app\/(?:.+\/)?page\.tsx$/i,'Next.js 候选','核对 next 依赖与构建命令，按 app 或 pages 对照 URL。','next'],
  [/\.(?:tsx|jsx)$/i,'JSX 组件','可能是 React 等界面库。看 import 和依赖，再确定组件由哪个页面渲染。','react'],
  [/(?:^|\/)package\.json$/i,'JavaScript 工具链','对照 scripts 与 dependencies。前端工具、Node 服务、桌面壳都可能使用它。','express'],
  [/(?:^|\/)manage\.py$/i,'Django 候选','查 django 依赖、settings 和 urls.py，再追踪 include 与视图。','django'],
  [/(?:^|\/)(?:requirements\.txt|pyproject\.toml|Pipfile)$/i,'Python 工程','查依赖和实际导入，区分 FastAPI、Flask、Django、PySide 等框架。','flask'],
  [/(?:^|\/)AndroidManifest\.xml$/i,'Android','核对应用模块的 Gradle 插件、启动 Activity 和 Java 或 Kotlin 源文件。','android'],
  [/(?:^|\/)(?:pom\.xml|build\.gradle(?:\.kts)?)$/i,'JVM 构建线索','先分模块，看是否有 Spring Boot 依赖、Android 插件或普通 Java 入口。','spring'],
  [/\.(?:ui|qml|qrc|pro)$/i,'Qt 候选','区分 Python 绑定与 C++：分别核对 PySide/PyQt 依赖或 CMake 的 Qt 链接目标。','qt'],
  [/(?:^|\/)(?:CMakeLists\.txt|Makefile)$/i,'原生构建线索','查看编译器、库链接和源文件列表。区分 .c 和 .cpp，区分库目标和可执行目标。','libcpp'],
  [/\.ioc$/i,'STM32 候选','确认生成配置、启动汇编、芯片和自有 App 层边界。','firmware'],
  [/\.(?:csproj|sln)$/i,'.NET 工程','查看启动项目、目标框架和 Program.cs，判断是否嵌入其他语言模块。','studio']
 ];
 function pathPurpose(path){
  const parts=path.split('/'),name=parts.pop();
  const owner=parts.reverse().map(d=>ref(d,true)).find(Boolean);
  const exact=references().exact.get(name.toLowerCase());
  return exact||owner||ref(name);
 }
 const fileRoles=[
  ['测试',/(?:^|\/)(?:test|tests|__tests__|mocks|fixtures|androidtest|e2e)\/|(?:\.test\.|\.spec\.|\/test_|^test_|Test\.(java|kt|cpp)$|_test\.)/i],
  ['配置与依赖',/(?:^|\/)(?:config|settings|resources)\/|(?:^|\/)(?:package.*\.json|pom\.xml|.*\.gradle.*|\.env.*|requirements.*|pyproject\.toml|.*\.lock|.*\.config\.\w+|Makefile|CMakeLists\.txt|application.*\.yml|.*\.ini|Dockerfile|compose\.ya?ml)$/i],
  ['入口',/(?:^|\/)(?:main\.\w+|app\.(?:js|ts|py|vue|tsx|jsx)|index\.(?:html|js|ts|tsx)|manage\.py|(?:a|w)sgi\.py|Program\.cs|.*Application\.java|server\.(?:js|py|ts)|AndroidManifest\.xml|README.*)$/i],
  ['页面与组件',/(?:^|\/)(?:pages|views|components|screens|templates|styles|res|ui|layouts|forms|assets|widgets)\/|\.(?:vue|tsx|jsx|ui|qml|css|scss|html|j2)$/i],
  ['数据与迁移',/(?:^|\/)(?:repository|repositories|db|migrations?|data|models|entity|dao)\/|(?:Dao|Repository|Model)\.|(?:models\.py|\.(?:csv|sql|sqlite|db))$/i],
  ['接口与业务',/(?:^|\/)(?:api|service|services|router|routes|controller|controllers|dto|handlers|hooks|lib)\/|(?:Controller|Service|ViewModel|Dto)\.|(?:routes|views|urls)\.py$/i]
 ];
 function analyze(text){
  const names=namesFromText(text),files=names.filter(n=>!n.split('/').some(x=>ignore.test(x)));
  const classified=files.map(path=>{
   const role=fileRoles.find(([,pat])=>pat.test(path))?.[0]||'其他文件';
   const suffix=base(path).split('.').at(-1).toLowerCase();
   return {path,role,lang:role!=='测试'&&!/\.d\.ts$|\.min\.js$|\.config\.[mc]?[jt]s$/i.test(path)?langs[suffix]:'',hint:pathPurpose(path)};
  });
  const evidence=idRules.map(([rule,name,tip,example])=>({name,tip,example,path:files.find(p=>rule.test(p))})).filter(e=>e.path);
  const count=new Map();
  for(const f of classified)if(f.lang)count.set(f.lang,(count.get(f.lang)||0)+1);
  return {classified,evidence,ignored:names.length-files.length,languages:[...count].sort((a,b)=>b[1]-a[1])};
 }
 function scan(){
  el('app').innerHTML='<div class="wide myproject"><div class="spread"><h1>读我的项目</h1><a class="soft" href="#inspect">单独读代码片段</a></div>'+
   '<p class="muted">选一个本机项目文件夹，或粘贴每行一个相对路径。只分析名称，不读取文件正文、不运行、不上传。目录只留在本次窗口内。建议选单个工程，最多 30,000 个路径。</p>'+
   '<div class="scanbar">'+btn('workbrowse',ico('map')+'选择项目文件夹','primary')+btn('worksample','试用订单项目','soft')+btn('workclear','清空','simple')+
   '<input type="file" id="dirinput" webkitdirectory multiple hidden></div><div id="scanresult"></div></div>';
  el('dirinput').onchange=e=>{
   const files=e.target.files;if(!files.length)return;
   if(files.length>30000){e.target.value='';toast('文件较多，请只选一个源码模块或粘贴关键路径');return}
   raw=Array.from(files,f=>f.webkitRelativePath||f.name).join('\n');e.target.value='';runScan();
  };
  if(results)scanResults();else editNames();
 }
 function editNames(){
  el('scanresult').innerHTML='<textarea id="pathlist" spellcheck="false" aria-label="项目文件路径" placeholder="web/package.json&#10;web/src/main.ts&#10;web/src/pages/Orders.vue&#10;server/requirements.txt&#10;server/app/main.py"></textarea>'+
   '<div class="spread"><span class="muted">只贴路径，请先移除敏感名称。无需粘贴任何配置值。</span>'+btn('workanalyze','分析目录 '+ico('arrow',16),'primary')+'</div>';
  el('pathlist').value=raw;el('pathlist').oninput=e=>raw=e.target.value;
 }
 function runScan(){
  if(!raw.trim()){toast('请先选择文件夹或粘贴文件路径');return}
  if(raw.split('\n').length>30000){toast('请先缩小到 30,000 个路径以内');return}
  results=analyze(raw);operation='全部';scanResults();
 }
 function scanResults(){
  const {classified,evidence,ignored,languages}=results;
  el('scanresult').innerHTML='<div class="scanhead spread"><b>'+classified.length+' 个文件线索　·　跳过 '+ignored+' 个依赖或产物路径</b>'+btn('workedit','编辑路径','plain')+'</div>'+
   '<div class="readout"><section><h3>语言线索</h3><div class="langlist">'+(languages.map(([k,n])=>'<span>'+k+'　'+n+'</span>').join('')||'没有足够的源码后缀')+'</div><p>按常见源码后缀计数，排除常见生成目录、测试和声明文件。多语言项目要分别看启动目标和依赖，文件数无法证明主语言。</p></section>'+
   '<section><h3>下一步核对什么</h3>'+(evidence.map(e=>'<p><b>'+e.name+'</b>　<code>'+h(e.path)+'</code><br>'+h(e.tip)+' '+btn('workexample:'+e.example,'看案例 '+ico('arrow',13),'plain')+'</p>').join('')||'<p>暂无可辨认的框架标记。先找 README、启动命令、依赖与入口，加上子目录路径再分析。</p>')+'</section></div>'+
   '<h2>要改这个功能，先看哪些文件？</h2><div class="scanbar" id="rolebar"></div><input type="search" id="filequery" placeholder="按路径、模块名继续筛选" aria-label="筛选项目文件"><div id="rolelist"></div>';
  el('filequery').oninput=showRoles;showRoles();
 }
 function showRoles(){
  const kw=el('filequery').value.toLowerCase().trim(),items=results.classified;
  el('rolebar').innerHTML=['全部',...fileRoles.map(([name])=>name),'其他文件'].map(name=>btn('workrole:'+name,name,operation===name?'soft':'simple')).join('');
  const matching=items.filter(f=>(operation==='全部'||f.role===operation)&&f.path.toLowerCase().includes(kw));
  el('rolelist').innerHTML='<p class="muted">'+matching.length+' 个候选路径，按常见约定推测。'+(matching.length>100?'先显示前 100 个，请缩小筛选条件。':'')+'</p>'+
   matching.slice(0,100).map(f=>'<article class="refrow"><small>'+f.role+'</small><div><code>'+h(f.path)+'</code><p>'+(f.hint?'<b>'+h(f.hint.role)+'</b>　':'')+h(f.hint?.tip||'继续查找谁引用这个文件，以及对外提供了哪些能力。')+'</p></div></article>').join('');
 }
 function action(act,arg){
  if(act==='refcase'){if(el('modal').open)el('modal').close();go(first(course()[+arg-1]).id);return true}
  if(!act.startsWith('work'))return false;
  switch(act){
   case 'workfile':selectFile(arg);break;
   case 'workfold':{
    const path=paths[+arg];if(filterWord){filterWord='';el('pathfind').value=''}
    if(folded.has(path))folded.delete(path);else folded.add(path);tree();break;
   }
   case 'workdir':selectFile('/'+paths[+arg]);break;
   case 'workunfold':folded.clear();filterWord='';el('pathfind').value='';tree();break;
   case 'worktab':view=arg;task();break;
   case 'workref':dictionary(true);break;
   case 'workoption':if(!out){chosen=+arg;task()}break;
   case 'workcheck':
    if(out||!q.targets)break;
    if(picked.has(arg))picked.delete(arg);else picked.add(arg);
    view='task';tree();if(selected===arg)detail();task();break;
   case 'workretry':picked.clear();out=null;chosen='';render();break;
   case 'workgrade':grade();break;
   case 'workbrowse':el('dirinput').click();break;
   case 'worksample':raw=Object.values(course()[0].files).map(f=>f.path).join('\n');runScan();break;
   case 'workclear':raw='';results=null;el('dirinput').value='';editNames();break;
   case 'workedit':results=null;editNames();break;
   case 'workanalyze':runScan();break;
   case 'workrole':operation=arg;showRoles();break;
   case 'workexample':{
    const target=course().find(p=>p.slug===arg);
    if(mode==='learn'&&target===unit){view='task';task()}else go(first(target).id);
    break;
   }
  }
  return true;
 }
 return {render,action,map,dictionary,scan,analyze,task,ref,reset(){activeQ=''}};
})();

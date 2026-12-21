'use strict';
const courseNames={work:'项目维护',core:'计算机通识',py:'Python',cpp:'C++',java:'Java',c:'C 语言',sql:'MySQL'};
const icons={work:'map',core:'map',py:'Py',cpp:'C+',java:'J',c:'C',sql:'db'};
let books,track,step=0,annotated=false,inspectLang='py',paste='',selectedLine=0;
function poolFor(t){return books[t].flatMap(u=>u.tasks)}
function restorePositions(dst,source){
 for(const [k,id] of Object.entries(source.positions||{})){
  if(Object.hasOwn(courseNames,k)&&Object.hasOwn(Q,id)&&Q[id].track===k)dst.positions[k]=id;
 }
 dst.positions[Q[dst.current].track]=dst.current;
}
function prepareBooks(){
 books={work:data.reading.projects.units,...data.reading.books,sql:data.lessons};
 for(const [lang,lessons] of Object.entries(books)){
  for(const u of lessons){
   if(lang!=='work'&&lang!=='sql'){
    u.tasks=u.cases.flatMap((c,j)=>c.tasks.map((t,k)=>({
     ...t,lesson:u.no,story:c,stage:k,number:2*j+k+1,title:c.title+' · '+(k?'再判断':'读结果'),
    })));
   }
   u.tasks.forEach(t=>t.track=lang);
  }
 }
 Q=Object.fromEntries(Object.keys(books).flatMap(poolFor).map(t=>[t.id,t]));
 if(!Object.hasOwn(Q,S.current)||!S.items||typeof S.items!=='object')S=fresh();
 if(S.version!==3){
  const old=S;
  S={...fresh(),items:old.items,font:old.font||15};
  restorePositions(S,old);S.positions[Q[old.current].track]=old.current;
 }
 S.positions??={};restorePositions(S,S);
 save();
}
function subjectBar(){
 el('subjects').innerHTML='<div class="coursebar">'+Object.entries(courseNames).map(([k,label])=>(k==='core'?'<small class="optional">选修</small>':'')+
 btn('subject:'+k,'<i class="langicon '+k+'">'+(k==='sql'||k==='core'||k==='work'?ico(icons[k],15):icons[k])+'</i>'+label,
 k===track?'current':'',passed(poolFor(k))+' / '+poolFor(k).length+' 题')).join('')+'</div>'+
 '<small>'+ico('check',15)+' 总进度　<b>'+passed(Object.values(Q))+' / '+Object.keys(Q).length+'</b></small>';
}
function selectTrack(k){
 if(k===track&&mode==='learn')return;
 const id=S.positions[k]||poolFor(k)[0].id;
 S.current=id;S.positions[k]=id;save();resetView();
 if(mode==='manual'||mode==='inspect'||mode==='tour'||mode==='scan'||mode==='files')location.hash='learn';else render();
}
function resetReader(){step=0;annotated=false}
function entryFor(u,c){
 const pair=u.tasks.filter(t=>t.story===c);
 return pair.find(t=>!stat(t).done)||pair[0];
}
function readingRail(){
 el('rail').innerHTML='<div class="overall"><div class="spread"><b>'+courseNames[track]+'</b><small>'+passed(flat)+' / '+flat.length+' 题</small></div>'+progress(flat)+'</div><div id="tree">'+L.map((u,i)=>
  (track==='core'&&u.topic!==L[i-1]?.topic?'<div class="groupname">'+h(u.topic)+'</div>':'')+
  '<details '+(u===unit?'open':'')+'><summary><span>'+pad(u.no)+'</span><b>'+h(u.title)+'</b>'+ico('down',14)+'</summary>'+
  u.cases.map((c,j)=>{
   let pair=u.tasks.slice(j*2,j*2+2),count=passed(pair);
   return btn('case:'+entryFor(u,c).id,'<span class="dot '+(count===2?'yes':pair.some(t=>stat(t).wrong)?'no':'')+'">'+(count===2?ico('check',11):pair.some(t=>stat(t).wrong)?'!':'')+'</span><span>'+h(c.title)+'</span><small>'+count+'/2</small>',(c===q.story?'here ':'')+'treeitem')
  }).join('')+'</details>').join('')+'</div>';
 let tree=el('tree'),target=tree.querySelector('.here');
 if(target)tree.scrollTop=Math.max(0,target.offsetTop-tree.clientHeight*.38);
}
function reader(){
 const c=q.story;
 el('app').classList.add('reading');
 el('app').innerHTML='<div id="shade" data-act="drawer"></div><aside id="rail"></aside><div id="desk"><div class="crumb spread"><div>'+
 btn('drawer',ico('menu'),'icon mobile','课程目录')+'<b>第 '+pad(unit.no)+' 课</b>'+ico('next',13)+'<span>'+h(unit.title)+'</span></div><div>'+
 btn('caseprev',ico('prev',15)+'上一例','simple')+'<small>'+Math.floor((flat.indexOf(q))/2+1)+' / '+flat.length/2+'</small>'+btn('casenext','下一例'+ico('next',15),'simple')+'</div></div>'+
 '<div class="panels"><section class="story"><div class="brief"><div class="spread"><h1>'+h(c.title)+'</h1>'+btn('quick',ico('book',15)+'查术语','plain')+'</div><p>'+h(c.goal)+'</p></div>'+
 '<div id="snippet"></div><div id="translate"></div></section><section id="problem"></section></div></div>';
 readingRail();showStep(0);questions();
}
function tokens(s,lang){
 // 逐个转义，粘贴的内容只作为文本显示。
 const pattern=/(\/\/.*$|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|@[a-zA-Z_.]+|\b(?:def|class|from|import|as|async|await|for|in|if|elif|else|break|continue|while|return|try|catch|except|with|finally|yield|None|True|False|or|and|not|true|false|null|new|this|void|const|static|public|private|final|volatile|int|float|char|unsigned|size_t|double|long|boolean|auto|bool|struct|virtual|template|interface|implements|override|var|String|NULL|GET|POST|PUT|PATCH|DELETE|SELECT|WHERE|FROM|UPDATE|LOAD|STORE|SUB|COMMIT)\b|\b\d+(?:\.\d+)*\b|[a-zA-Z_][\w.]*(?=\()|→|#\w+)/g;
 return s.split(pattern).map((v,i)=>{
  if(!(i%2))return h(v);
  if(v.startsWith('//')&&(lang==='py'||lang==='core'))return h(v);
  const kind=/^['"]/.test(v)?'str':/^\d/.test(v)?'num':v.startsWith('//')?'comment':v==='→'||v.startsWith('@')?'operator':s.includes(v+'(')?'fn':'kw';
  return '<span class="'+kind+'">'+h(v)+'</span>';
 }).join('');
}
function linePanel(lines,n,lang,free=false){
 const trace=lang==='core',name=trace?'调用与执行过程':courseNames[lang]+' 代码片段';
 return '<div class="screen"><div class="screenbar spread"><b>'+ico(trace?'table':'code',17)+name+'</b><span>'+(free?'点行查看提示':btn('annotate',annotated?'收起整段注释':'显示整段注释','toggleall')+'<small>点选一行看讲解</small>')+'</span></div><div class="source">'+
 lines.map((line,i)=>'<button class="line '+(n===i?'lit':'')+'" aria-pressed="'+(n===i)+'" data-act="'+(free?'inspectline':'line')+':'+i+'"><i>'+String(i+1).padStart(2,'0')+'</i><code>'+tokens(line,lang)+(!free&&annotated?'<span class="translation">'+h(q.story.lines[i][1])+'</span>':'')+'</code></button>').join('')+
 '</div></div>';
}
function showStep(n){
 const lines=q.story.lines;
 step=Math.min(Math.max(n,0),lines.length-1);
 if(!el('snippet').firstChild)el('snippet').innerHTML=linePanel(lines.map(x=>x[0]),step,track);
 markLine(el('snippet'),step);
 el('translate').innerHTML='<div class="spread"><b>'+ico('bulb')+'第 '+(step+1)+' 行讲解</b><div class="stepnav">'+
 '<button data-act="line:'+(step-1)+'" aria-label="上一行" '+(!step?'disabled':'')+'>'+ico('prev',15)+'</button><small>'+(step+1)+' / '+lines.length+'</small>'+
 btn('line:'+((step+1)%lines.length),step===lines.length-1?ico('reset',15):ico('next',15),'',step===lines.length-1?'回到第一行':'下一行')+'</div></div>'+
 '<p>'+h(lines[step][1])+'</p>';
}
function markLine(parent,n){
 const box=parent.querySelector('.source');
 box.querySelectorAll('.line').forEach((node,i)=>{node.classList.toggle('lit',i===n);node.setAttribute('aria-pressed',String(i===n))});
 const line=box.children[n],top=line.offsetTop;
 if(top<box.scrollTop||top+line.offsetHeight>box.scrollTop+box.clientHeight)box.scrollTop=Math.max(0,top-box.clientHeight*.42);
}
function relatedWords(){
 const terms=data.reading.terms;
 const near=terms.filter(t=>Q[t.target].track===track&&Q[t.target].lesson===q.lesson);
 const extra=terms.filter(t=>t.word.split(' / ').some(w=>w.length>=2&&unit.guide.includes(w)));
 const text=[q.story.goal,...q.story.lines.flat(),unit.guide].join(' ');
 const direct=terms.filter(t=>t.word.split(/[ /]+/).some(w=>w.length>=2&&text.includes(w)));
 const most=[...new Set([...near.filter(t=>direct.includes(t)),...direct,...extra,...near])].slice(0,4);
 if(!most.length)return '';
 return '<div class="related"><h3>本课术语</h3><div>'+most.map(t=>btn('gloss:'+terms.indexOf(t),h(t.word.split(' / ')[0])+ico('next',12),'wordlink')).join('')+'</div></div>';
}
function questions(){
 const flags=stat(q),pair=unit.tasks.filter(t=>t.story===q.story);
 el('problem').innerHTML='<div class="strip spread"><div>'+[['question','理解练习'],['guide','核心知识'],['notes','笔记']].map(([k,v])=>btn('tab:'+k,v,tab===k?'active':'')).join('')+'</div>'+btn('fav',ico('star',19),'icon '+(flags.fav?'gold':''),flags.fav?'取消收藏':'收藏本题')+'</div><div class="scroll" id="question"></div>';
 const box=el('question');
 const stages='<div class="stages">'+pair.map((t,i)=>btn('go:'+t.id,(stat(t).done?ico('check',14):'<i>'+(i+1)+'</i>')+(i?'再做判断':'读懂过程'),t===q?'now':'')).join(ico('next',13))+'</div>';
 if(tab==='notes'){
  box.innerHTML=stages+'<h3>'+h(q.text)+'</h3><p class="muted">笔记自动保存到本题的复习记录。</p><textarea id="notes" placeholder="用自己的话写下输入、处理过程和你想核对的地方…" maxlength="6000"></textarea>';
  el('notes').value=flags.note||'';el('notes').oninput=e=>{item().note=e.target.value;save()};return;
 }
 if(tab==='guide'){
  box.innerHTML='<div class="eyebrow">'+h(unit.topic)+'</div><h2>'+h(unit.ask)+'</h2><p class="guidep">'+h(unit.guide)+'</p><h3>本课的两个场景</h3>'+unit.cases.map(c=>btn('guidecase:'+entryFor(unit,c).id,h(c.title)+ico('arrow',15),'guidecase')).join('')+btn('tab:question','回到练习','soft');
  return;
 }
 box.innerHTML=stages+'<h2>'+h(q.text)+'</h2><div id="options"></div><div id="judgement" aria-live="polite"></div>'+relatedWords();
 choices();
}
function choices(){
 el('options').innerHTML=q.options.map((o,i)=>{
  let css=out&&i===q.answer?'correct':chosen===i?out?'incorrect':'picked':'';
  return '<button data-act="pick:'+i+'" class="choice '+css+'" aria-pressed="'+(chosen===i)+'" '+(out?'disabled':'')+'><b>'+'ABC'[i]+'</b><span>'+h(o)+'</span>'+(css==='correct'?ico('check'):css==='incorrect'?ico('close'):'')+'</button>';
 }).join('');
 let last=flat.at(-1)===q;
 el('judgement').innerHTML=(out?'<div class="explain '+(out.ok?'pass':'fail')+'"><b>'+(out.ok?'回答正确':'再看一下 · 正确选项 '+'ABC'[q.answer])+'</b><p>'+h(q.note)+'</p></div>':'')+
 '<div class="quizactions">'+(out?btn('again',ico('reset',15)+'重做','secondary')+btn('next',(last?'查看进度':q.stage?'下一例':'第二问')+ico('arrow',15),'primary'):
 btn('tab:guide',ico('book',16)+'看知识点','plain')+btn('grade','提交判断 '+ico('check',16),'primary'))+'</div>'+
 (!out&&stat(q).tries?'<small class="history">'+(stat(q).done?'上次已通过':'上次答错，已加入复习本')+' · 已答 '+stat(q).tries+' 次</small>':'');
}
function gradeReading(){
 if(out)return;
 if(chosen===''){toast('请先选择一项');return}
 const v=item();v.done=chosen===q.answer;v.wrong=!v.done;v.tries=(v.tries||0)+1;
 out={ok:v.done};save();readingRail();subjectBar();questions();
 const sc=el('question'),last=el('judgement').getBoundingClientRect().bottom;
 sc.scrollTop=Math.max(0,last-sc.getBoundingClientRect().bottom+20);
}
function readingCourses(){
 el('app').innerHTML='<div class="wide"><div class="spread"><h1>'+courseNames[track]+' · 课程地图</h1>'+btn('go:'+S.current,'继续学习 '+ico('arrow'),'primary')+'</div><p class="muted">'+L.length+' 课 · '+flat.length/2+' 个场景 · 已通过 '+passed(flat)+' / '+flat.length+' 题。点开一课，从还没通过的题开始。</p>'+
 '<div class="searchrow"><input type="search" aria-label="搜索当前课程" placeholder="搜索本课程的概念、片段和题目" id="search">'+btn('random','随机一题','soft')+'</div><div id="matches"></div><div class="cards" id="library">'+L.map(u=>{
  const t=u.tasks.find(t=>!stat(t).done)||u.tasks[0];
  return btn('go:'+t.id,'<div class="spread"><span class="eyebrow">'+pad(u.no)+'　'+h(u.topic)+'</span>'+ico('arrow')+'</div><h3>'+h(u.title)+'</h3><p>'+h(u.ask)+'</p><div class="spread"><small>'+passed(u.tasks)+' / '+u.tasks.length+' 题</small>'+progress(u.tasks)+'</div>','card');
 }).join('')+'</div></div>';
 el('search').oninput=e=>{
  const word=e.target.value.trim().toLowerCase();
  el('library').hidden=!!word;el('matches').innerHTML=word?list(flat.filter(t=>{
   const u=L[t.lesson-1];return [u.title,u.topic,u.guide,t.text,t.title,t.story.goal,t.story.lines.flat().join(' ')].join(' ').toLowerCase().includes(word)
  })):'';
 };
}
function dictionary(quick=false,lookup=''){
 let section='';
 const all=data.reading.terms,groups=[...new Set(all.map(t=>t.category))];
 const target=quick?el('modal'):el('app');
 if(quick)target.className='quick';
 target.innerHTML='<div class="'+(quick?'':'wide')+'"><div class="spread"><h1>术语速查</h1>'+
 (quick?btn('close',ico('close'),'icon','关闭'):btn('go:'+S.current,'继续学习 '+ico('arrow'),'primary'))+
 '</div><p class="muted">共 '+all.length+' 条。点开查看含义和相关场景。</p><input id="terms" aria-label="搜索术语" type="search" placeholder="试试 API、端口、框架、内存、编译器…"><div id="groups" class="switch"></div><div id="definitions" class="manuals"></div>'+
 (quick?'':'<h2>MySQL 速查</h2><div class="manuals">'+sheets.map(([name,tip,sql,no])=>'<details><summary>'+ico('code')+name+ico('down')+'</summary><p>'+tip+'</p><pre>'+color(sql)+'</pre>'+btn('go:'+no+'-01','去练习 '+ico('arrow'),'plain')+'</details>').join('')+'</div>')+'</div>';
 function filterTerms(){
  const word=lookup.trim().toLowerCase();
  el('groups').innerHTML=['',...groups].map((g,i)=>'<button class="'+(section===g?'soft':'simple')+'" data-term="'+i+'">'+(g||'全部')+'</button>').join('');
  const hit=t=>t.word.toLowerCase().includes(word);
  let results=all.filter(t=>(!section||section===t.category)&&(hit(t)||t.meaning.toLowerCase().includes(word))).sort((a,b)=>+hit(b)-+hit(a));
  el('definitions').innerHTML=results.map((t,i)=>{
   const dest=Q[t.target];
   return '<details '+(!i&&word?'open':'')+'><summary>'+h(t.word)+ico('down',15)+'</summary><p>'+h(t.meaning)+'</p>'+btn('term:'+t.target,h(courseNames[dest.track]+' · '+dest.story.title)+ico('arrow',15),'plain')+'</details>';
  }).join('')||'<p>未找到，试试更短的关键词或切换到全部。</p>';
  if(quick)target.scrollTop=0;
 }
 el('terms').value=lookup;el('terms').oninput=e=>{lookup=e.target.value;section='';filterTerms()};
 el('groups').onclick=e=>{if(e.target.dataset.term!=null){section=['',...groups][+e.target.dataset.term];filterTerms()}};
 filterTerms();if(quick){target.showModal();el('terms').focus()}
}

const clues=[
 [/(@(app|router)\.|@.*Mapping|add_route|add_url_rule)/,'这是路由登记的线索。找请求方法、路径占位符和下方负责处理的函数。','core5a1'],
 [/@(Service|Repository|Controller|Autowired|Component|Bean|RestController)|@Transactional/,'这是框架元数据。核对对象由谁创建，调用时有哪些拦截动作。','core5b1'],
 [/\b(listen|socket|bind|port|localhost)\b|127\.0\.0\.1/i,'找到服务地址、监听端口和客户端所在机器，核对两端的配置是否一致。','core2a1'],
 [/https?:|fetch\(|requests\.|axios\.|HttpClient/,'可能在与外部服务交换数据。核对参数类型、返回码、业务结果以及失败后的行为。','core3a1'],
 [/\b(SELECT|query|execute|commit|rollback|save|insert|update)\b/i,'可能涉及数据读写。找实际调用的实现、影响的记录及失败时的处理。','core8a1'],
 [/\b(async|await|Future|CompletableFuture|Thread|thread|join|synchronized|mutex|lock_guard|volatile)\b/,'顺着任务的启动、等待和结果读取顺序走一遍。标出不同任务是否同时修改相同对象。','core12b1'],
 [/\b(fopen|fread|open|File|fclose|with|close|StreamReader)\b/,'检查文件路径或资源从哪里来，失败时返回什么，退出时由谁关闭。','core13a1'],
 [/\b(shared_ptr|unique_ptr|make_unique|make_shared|weak_ptr|move)\b/,'标出当前持有者、所有权转移和最后一次释放。移动后的状态取决于具体类型。','cpp4a1'],
 [/\b(malloc|free|realloc|calloc|delete|sizeof|strlen|NULL|nullptr)\b/,'先核对分配的字节数，再找对象生命周期结束的位置，检查后续是否继续访问。','c6a1'],
 [/\b(try|catch|finally|except|throw|raise)\b/,'把正常和异常两条路径分开。出错后哪些行被跳过，错误会传给谁？','java7a1'],
 [/\b(for|while|break|continue|range)\b/,'圈出循环的第一项、最后一项和退出条件。用空集合和只有一项的集合推演。','py3a1'],
 [/\b(if|elif|else|switch|case)\b/,'分别假设条件成立和不成立，比较两条路径。尤其留意相等、零与缺失值。','py2a1'],
 [/\b(return|yield)\b/,'看看交回的是值、对象还是等待结果。return 通常结束调用，yield 可以暂停后继续。','py5a1'],
 [/\b(class|interface|implements|virtual|override|struct|extends)\b/,'区分类型声明与实际创建的对象。继续寻找实现、构造位置和方法调用。','java4a1'],
 [/\b(import|from|include|package|using)\b/,'可能在引入模块、类型或声明。先分清项目自身文件、标准库和第三方依赖。','core18a1'],
 [/\b(def|void|public|private|static)\b|=>|->/,'看看这里是在定义函数还是登记处理动作，再找谁在什么时机调用它。','c8a1'],
 [/\b(print|printf|cout|println|log)\b/,'找到实际输出的表达式，向上追踪变量最后一次赋值，注意显示和存储的区别。','py1a1'],
 [/\b(add|append|push_back|put|remove)\s*\(/,'检查容器是否原地改变、是否共享，以及重复操作会不会覆盖原数据。','py6b1'],
 [/[^=!<>]=(?!=)/,'先读等号右侧的表达式，再看左边接收的是值、引用还是对象中的一个字段。','py1a1']
];
function inspectPage(){
 el('app').innerHTML='<div class="wide"><div class="spread"><h1>读我的代码</h1><a href="#scan" class="plain">查看整个项目目录</a>'+btn('go:'+S.current,'回到练习 '+ico('arrow'),'primary')+'</div>'+
 '<p class="muted">粘贴一小段 AI 给出的代码，点击行号查看相关知识与核对方法。只按本地关键词提示，可能误判。不会执行、上传或写入学习记录。</p>'+
 '<div class="switch" id="langs">'+['py','cpp','java','c'].map(k=>btn('language:'+k,courseNames[k],k===inspectLang?'soft':'simple')).join('')+'</div>'+
 '<div id="scratch"></div></div>';
 if(paste)inspectView();else editPaste();
}
function editPaste(){
 el('scratch').innerHTML='<textarea id="paste" spellcheck="false" maxlength="12000" aria-label="粘贴代码" placeholder="粘贴一段代码，最多 12,000 个字符。建议先去掉私密内容。"></textarea><div class="spread">'+btn('sample','使用课程示例','plain')+btn('readpaste','开始逐行阅读 '+ico('arrow',15),'primary')+'</div>';
 el('paste').value=paste;el('paste').oninput=e=>{paste=e.target.value;selectedLine=0};
}
function inspectView(){
 const lines=paste.split('\n');
 if(!paste.trim()){toast('请先粘贴一段代码');editPaste();return}
 if(lines.length>300){toast('请截取不超过 300 行的片段');editPaste();return}
 el('scratch').innerHTML='<div class="scan"><div>'+linePanel(lines,selectedLine,inspectLang,true)+'<div class="spread">'+btn('editpaste',ico('note',15)+'继续编辑','secondary')+btn('clear','清空片段','simple')+'</div></div><section id="clues"></section></div>';
 lineClues(selectedLine);
}
function lineClues(i){
 selectedLine=i;markLine(el('scratch'),i);
 const s=paste.split('\n')[i].trim();
 const rules=/^(\/\/|\/\*|\*\/)/.test(s)||(inspectLang==='py'&&s.startsWith('#'))?[]:clues.filter(([pattern])=>pattern.test(s)).slice(0,3);
 el('clues').innerHTML='<div class="eyebrow">第 '+(i+1)+' 行 · '+courseNames[inspectLang]+' 阅读提示</div><h2>顺着这行看下去</h2>'+
 (rules.length?rules.map(([,tip,id])=>'<p>'+h(tip)+'</p>'+btn('go:'+id,'相关案例 · '+h(Q[id].story.title)+ico('arrow',14),'plain')).join(''):'<p>没有识别到特定关键词。看上下两行，找出这行涉及的名字在哪里定义，结果又在哪里被使用。</p>')+
 '<hr><h3>可以这样追问 AI</h3><p>请用一组具体输入说明这段代码从哪开始、每步改变了什么、最后返回什么。再举一个失败或边界输入，标出处理它的行。</p>';
}
function readerAction(act,arg){
 if(act==='route'){routeNo=+arg;stopNo=0;tour()}
 else if(act==='stop'){stopNo=+arg;tour()}
 else if(act==='subject')selectTrack(arg);
 else if(act==='case'||act==='guidecase'){
  if(Q[arg].story===q.story){tab='question';questions();el('app').classList.remove('open')}else go(arg);
 }
 else if(act==='caseprev'||act==='casenext'){
  const next=flat[flat.indexOf(q)-q.stage+(act==='caseprev'?-2:2)];
  if(next)go(entryFor(L[next.lesson-1],next.story).id);
  else if(act==='caseprev')toast('已经是第一个案例');else location.hash='courses';
 }
 else if(act==='line')showStep(+arg);
 else if(act==='annotate'){annotated=!annotated;el('snippet').replaceChildren();showStep(step)}
 else if(act==='gloss')dictionary(true,data.reading.terms[arg].word);
 else if(act==='quick')dictionary(true);
 else if(act==='term'){if(el('modal').open)el('modal').close();go(arg)}
 else if(act==='pick'){if(!out){chosen=+arg;choices();el('options').children[chosen].focus({preventScroll:true})}}
 else if(act==='grade')gradeReading();
 else if(act==='again'){out=null;chosen='';questions()}
 else if(act==='language'){inspectLang=arg;inspectPage()}
 else if(act==='sample'){el('paste').value=books[inspectLang][0].cases[0].lines.map(l=>l[0]).join('\n');paste=el('paste').value;selectedLine=0}
 else if(act==='readpaste')inspectView();
 else if(act==='inspectline')lineClues(+arg);
 else if(act==='editpaste')editPaste();
 else if(act==='clear'){paste='';selectedLine=0;editPaste()}
 else return false;
 return true;
}
document.getElementById('modal').addEventListener('close',event=>{
 const d=event.target;if(!d.open){d.className='';d.replaceChildren()}
});

// 每条路线围绕同一项需求。路径和片段为教学示意，不假设固定的项目目录。
const routes=[
 ['FastAPI','py','从网址找到订单金额','core5a1',[
 ['应用入口','main.py','app = FastAPI()\napp.include_router(orders.router, prefix="/api")','应用把一组路由挂在 /api 下。先看加载了哪些模块，再找每个路由自己的路径。','只搜完整路径可能搜不到，因为前缀和实际路由写在不同文件里。'],
 ['匹配路径','orders.py','@router.get("/orders/{oid}")\ndef detail(oid: int):\n    return service.detail(oid)','把前缀和路径接起来。访问 /api/orders/42 时，框架把 42 当作整数交给 detail。','让 AI 标出编号如何从路径进入函数，以及编号不是数字时谁负责报错。'],
 ['计算金额','service.py','def detail(oid):\n    order = repo.find(oid)\n    return {"total": order.price * order.qty}','假设查到了订单，单价是 20，数量是 3。服务层把乘积 60 放进 total。','在查不到订单时，继续访问 price 是否会出错？沿失败路径找处理逻辑。'],
 ['核对响应','浏览器 · 网络面板','GET /api/orders/42\n200 OK\n{"total": 60}','从页面的网络请求中核对返回值，再看渲染时取的是 total 还是另一个字段。','把页面、响应和数据库中的单位对齐。60 元与 60 分的数字看起来完全一样。']]],
 ['Django','py','从 URL 配置追到模板','core8a1',[
 ['项目路由','project/urls.py','path("shop/", include("shop.urls"))','以 shop/ 开头的路径由另一个模块继续处理。','注意 include 把匹配的前缀消费掉了，接下来只匹配剩余路径。'],
 ['应用路由','shop/urls.py','path("item/<int:pk>/", views.detail)','访问 /shop/item/7/ 会选中 detail，主键参数 pk 是 7。','留意尾部斜杠和参数类型，检查实际生成的 URL。'],
 ['读取模型','shop/views.py','def detail(request, pk):\n    item = get_object_or_404(Item, pk=pk)\n    return render(request, "detail.html", {"item": item})','主键用于找记录。找不到会进入 404 处理，找到则把对象作为 item 传给模板。','核对浏览器收到的是服务端生成的 HTML 还是 JSON，决定接下来去哪找展示逻辑。'],
 ['展示字段','templates/detail.html','<h1>{{ item.name }}</h1>\n<span>{{ item.price }}</span>','模板用两个字段生成标题和价格。花括号里的名字来自上一步的上下文。','页面缺少价格时检查模型属性、模板变量和上下文字典里的键是否对得上。']]],
 ['Spring Boot','java','从控制器追到数据层','java9a1',[
 ['启动容器','ShopApplication.java','@SpringBootApplication\nclass ShopApplication { … }','从应用启动类进入，观察扫描包和配置。容器会创建并连接注册的组件。','如果应用启动失败，先找最早的依赖或配置错误，页面请求这时还没进入控制器。'],
 ['绑定参数','BookController.java','@GetMapping("/books/{id}")\nBook get(@PathVariable("id") int id) {\n    return service.find(id);\n}','GET /books/7 使 id 得到整数 7。service 从哪里来，通常看字段和构造器。','核对有没有类级别的公共路径前缀，以及请求的 HTTP 方法。'],
 ['执行业务','BookService.java','Book find(int id) {\n    return repo.findById(id).orElseThrow();\n}','仓储可能没有结果。orElseThrow 在没有值时抛出异常，正常分支则交回书籍对象。','缺失记录会成为哪种 HTTP 响应，还要查项目的异常映射。'],
 ['定位实现','BookRepository.java','interface BookRepository\n    extends JpaRepository<Book, Integer> { }','Spring Data 可以根据仓储接口提供实现。方法可以来自继承，工程中未必有手写的实现类。','用查询日志核对真实 SQL，检查返回关系有无导致额外查询。']]],
 ['React','core','点击后为什么界面改变','core7a1',[
 ['事件入口','Counter.jsx','<button onClick={add}>加一</button>','把 add 函数交给按钮。用户点击时触发处理器。','区分传入函数与在渲染时直接求出函数调用结果。'],
 ['状态更新','Counter.jsx','const [count, setCount] = useState(0)\nfunction add() {\n  setCount(old => old + 1)\n}','更新函数接收先前的值。初始为 0 时，一次点击提交的更新会得到 1。','如果一次点击要加二，检查多次更新是读取固定快照还是逐次接收前值。'],
 ['组件渲染','Counter.jsx','return <span>{count}</span>','这里单独展示计数标签的渲染片段。新一轮渲染用更新后的状态描述界面。','状态改变不代表服务端已经保存。刷新后仍需保留时，继续找持久化和恢复路径。']]],
 ['Vue','core','区分原始数据和派生数据','core7b1',[
 ['原始状态','Orders.vue · script','const orders = ref([20, 40, 70])','把订单金额保存到可追踪的状态里，脚本用 .value 读取。','看清输入到底是数字数组，还是每一项都带有 amount 的对象数组。'],
 ['计算属性','Orders.vue · script','const large = computed(() =>\n  orders.value.filter(x => x >= 40)\n)','初始结果有 40 和 70。依赖变化后，下次取值时能得到更新后的结果。','如果只是一次普通赋值，原数组随后变化时，旧筛选结果可能不会重算。'],
 ['更新界面','Orders.vue · template','<p>大额订单 {{ large.length }} 笔</p>\n<button @click="orders.push(80)">新增</button>','模板里可以直接用顶层 ref。点击后增加 80，列表长度由两笔变成三笔。','分别用 39、40 和 41 验证门槛，把业务条件和响应式更新分开核对。']]],
 ['Qt 桌面','cpp','从窗口入口找到点击回调','cpp9a1',[
 ['窗口入口','main.cpp','QApplication app(argc, argv);\nWindow w;\nw.show();\nreturn app.exec();','创建应用和窗口，进入事件循环。构造 Window 时往往已经完成组件初始化和连接。','先跟进 Window 的构造函数，再回到事件循环，区分初始化和用户交互。'],
 ['登记信号','window.cpp · Window 构造函数','connect(ui->saveButton, &QPushButton::clicked,\n        this, &Window::save);','这里登记点击后要做的事情。最后一个参数是接收信号的处理方法。','若点一次出现两次提示，检查是否创建了重复的连接。'],
 ['处理回调','window.cpp · save','void Window::save() {\n    bool ok = store.write();\n    ui->status->setText(ok ? "完成" : "失败");\n}','保存方法将真实写入交给 store。问号表达式根据结果选择提示。','检查 write 是否同步阻塞界面，以及返回值表示完成写入还是仅仅开始排队。']]],
 ['C 事件驱动','c','顺着函数指针找到处理器','c8b1',[
 ['定义事件','button.h','typedef void (*Callback)(void);\nvoid on_click(Callback fn);','Callback 表示一种函数指针。注册函数接收一个没有参数和返回值的处理动作。','先核对函数签名。头文件声明能告诉你怎样调用，具体保存在哪里还要看实现。'],
 ['登记动作','main.c','void pressed(void) { led_toggle(); }\nint main(void) {\n    on_click(pressed);\n    run_loop();\n}','应用把 pressed 传给注册函数。单独写函数名传递处理动作，带括号才表示调用。','确认登记发生在事件循环开始之前，以及按键发生时相关数据仍然有效。'],
 ['事件分派','button.c','static Callback handler;\nvoid on_click(Callback fn) { handler = fn; }\nvoid dispatch(void) {\n    if (handler) handler();\n}','假设在单线程事件循环里分派。注册保存地址，事件发生时检查并调用，最后由 pressed 切换指示灯。','确认是谁调用 dispatch。还要看一次物理按键会不会产生多次事件。']]],
 ['编译过程','core','从算式看到可执行程序','core14a1',[
 ['拆成记号','源文件 → 词法分析','int calc(int x) { return x + 3 * 4; }','编译器先认出类型、函数名、参数、运算符和常量等单元。','把变量名、常量和符号分开，问清 x 的类型与来源。'],
 ['组成语法树','语法分析 → 语义分析','return\n  +\n    x\n    *\n      3\n      4','乘法形成加法右侧的子树。语义阶段检查 x 是否已声明、操作是否合法。','若把 x 加 3 整体放进括号，树的根运算会变成乘法。'],
 ['生成中间表示','简化的 IR','t1 = mul 3, 4\nt2 = add x, t1\nreturn t2','把复杂表达式拆成小步骤。常量乘法可以提前算好，运行时只需要计算 x 加 12。','用 x 为 2 的样本核对优化前后都得到 14。'],
 ['链接与启动','目标文件 → 程序 → 进程','calc.o + main.o + 运行库 → 可执行文件\n加载 → 调用 main → 调用 calc(2)','假设另一个文件提供入口并调用 calc。链接器解析引用，系统加载程序后 CPU 开始执行机器指令。','区分语法错误、找不到函数定义和启动缺少运行库。三者需要检查的文件不同。']]],
 ['计算机组成','core','看 CPU 怎样完成库存扣减','core10a1',[
 ['取指与译码','简化 CPU · 指令流','LOAD R1, [stock]\nSUB R1, 1\nSTORE [stock], R1','处理器按指令流取指并识别每条指令的操作和操作数。这是一段简化表示，真实机器可采用不同指令序列。','别把源代码的一次减一当成不可分割的硬件操作。'],
 ['从内存读取','LOAD 执行后','stock = 8\nR1    = 8','数据可能由缓存提供。现在寄存器和内存位置表示相同的数字。','问清正在观察的是寄存器里的临时结果，还是其他执行者能读取的共享位置。'],
 ['运算与写回','SUB 和 STORE','SUB    → R1 = 7，stock = 8\nSTORE  → R1 = 7，stock = 7','运算先改变寄存器，再把结果存回库存位置。本模型暂不考虑其他处理器和可见性延迟。','若第二个执行者也读到了旧值 8，两次扣减可能只体现一次。检查共享更新的协调方式。']]]
];
let routeNo=0,stopNo=0;
function tour(){
 const [title,lang,goal,task,stops]=routes[routeNo];
 const [name,file,snippet,meaning,review]=stops[stopNo];
 el('app').innerHTML='<div class="wide"><div class="spread"><h1>项目导读</h1>'+btn('go:'+S.current,'继续练习 '+ico('arrow'),'primary')+'</div><p class="muted">选一条路线，沿着文件和调用顺序往下读。代码、目录和执行记录均为教学片段，实际项目可能采用其他结构。</p>'+
 '<div class="tours">'+routes.map(([t],i)=>btn('route:'+i,h(t),routeNo===i?'soft':'simple')).join('')+'</div>'+
 '<section class="journey"><div class="eyebrow">'+h(title)+' · '+(stopNo+1)+' / '+stops.length+'</div><h2>'+h(goal)+'</h2><div class="stops">'+stops.map(([n],i)=>btn('stop:'+i,(i+1)+'　'+h(n),i===stopNo?'chosen':'')).join(ico('arrow',16))+'</div>'+
 '<div class="journeygrid"><div><div class="filename">'+ico('code')+h(file)+'</div><pre>'+snippet.split('\n').map(v=>tokens(v,lang)).join('\n')+'</pre></div><div><h3>'+h(name)+'</h3><p>'+h(meaning)+'</p><div class="think"><b>'+ico('bulb')+'核对 AI 的说法</b><p>'+h(review)+'</p></div></div></div>'+
 '<div class="spread">'+(stopNo?btn('stop:'+(stopNo-1),ico('prev',15)+'上一步','secondary'):btn('quick',ico('book')+'查术语','plain'))+
 (stopNo===stops.length-1?btn('go:'+task,'去相关练习 '+ico('arrow'),'primary'):btn('stop:'+(stopNo+1),'下一步 '+ico('arrow'),'primary'))+'</div></section></div>';
}

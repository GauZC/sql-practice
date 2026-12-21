'use strict';
const $=s=>document.querySelector(s), el=id=>document.getElementById(id);
const paths={
  code:'M8 6l-6 6 6 6M16 6l6 6-6 6M14 4l-4 16',
  map:'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
  book:'M12 6Q7 2 2 5v15q5-3 10 0 5-3 10 0V5q-5-3-10 1v14',
  star:'M12 2l3 6.4 7 1-5 5 .99 7L12 18l-6.2 3.4 1.2-7-5-5 7-1z',
  db:'M3 6a9 3.5 0 1 0 18 0a9 3.5 0 1 0-18 0v12c0 5 18 5 18 0V6M3 12c0 5 18 5 18 0',
  run:'M6 4l14 8-14 8z',next:'M9 5l7 7-7 7',prev:'M15 5l-7 7 7 7',down:'M5 9l7 7 7-7',
  close:'M6 6l12 12M6 18L18 6',check:'M4 12l5 5 11-11',menu:'M4 6h16M4 12h16M4 18h16',
  reset:'M3 11a9 9 0 1 1 2 7M3 4v7h7',settings:'M4 7h5m4 0h7M4 17h10m4 0h2M9 4h4v6H9zM14 14h4v6h-4z',
  bulb:'M9 17c0-4-4-4-4-9a7 7 0 0 1 14 0c0 5-4 5-4 9zM10 21h4',
  table:'M3 4h18v16H3zM3 10h18M3 15h18M10 10v10',note:'M4 3h16v13l-5 5H4zM8 8h8M8 12h5M15 21v-5h5',
  arrow:'M4 12h16m-6-6 6 6-6 6',send:'M3 4l18 8-18 8 3-8zM6 12h14',quiz:'M9 8a3 3 0 1 1 5 2c-2 1-2 2-2 4M12 17v.1M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0'
};
const ico=(n,w=17)=>'<svg aria-hidden="true" width="'+w+'" height="'+w+'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8"><path d="'+paths[n]+'"/></svg>';
const h=v=>String(v??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const pad=n=>('0'+n).slice(-2);
const btn=(act,text,cls='',title='')=>'<button data-act="'+act+'" class="'+cls+'" title="'+h(title)+'">'+text+'</button>';
const key='code-lab.v3';
function fresh(){return {version:3,current:'work-shop-1',positions:{},items:{},font:15}}
let S=fresh(),data,L,Q,flat,q,unit,tab='question',out=null,preview=null,busy=false,part=0,mode='learn',filter='wrong',timer,chosen='',serial=0;
try{S=JSON.parse(localStorage.getItem(key)??localStorage.getItem("code-lab.v2")??localStorage.getItem("mysql-lab.v1"))||S}catch{}
function save(){try{localStorage.setItem(key,JSON.stringify(S))}catch{toast('浏览器无法保存，请在设置中导出备份。')}}
function toast(msg){el('toast').textContent=msg;el('toast').hidden=false;clearTimeout(timer);timer=setTimeout(()=>el('toast').hidden=true,3200)}
const stat=x=>S.items[x.id]||{},item=()=>S.items[q.id]??={};
const passed=list=>list.filter(t=>stat(t).done).length;
const progress=list=>'<div class="track"><i style="width:'+passed(list)/list.length*100+'%"></i></div>';
const tabs=[['learn','code','练习室'],['courses','map','课程地图'],['tour','table','项目导读'],['files','book','文件速查'],['scan','bulb','读我的项目'],['review','star','复习本'],['manual','book','术语速查'],['inspect','code','读代码片段']];
const link=(m,t)=>'<a href="#'+m+'">'+t+'</a>';
const status=t=>'<span class="dot '+(stat(t).done?'yes':stat(t).wrong?'no':'')+'">'+(stat(t).done?ico('check',12):stat(t).wrong?'!':'')+'</span>';
const title=(x)=>'<span class="qid">'+(x.track&&x.track!=='sql'?courseNames[x.track]+' '+pad(x.lesson)+'-'+x.number:x.id)+'</span> '+h(x.title);
const tutorial=t=>'<div class="prose"><p>'+h(t.guide).replaceAll('\n','</p><p>')+'</p><pre>'+color(t.demo)+'</pre><a href="'+t.link+'" target="_blank" rel="noreferrer">MySQL 8.4 官方手册 ↗</a></div>';
function resetView(){Work.reset();resetReader();out=preview=null;tab='question';part=0;chosen='';busy=false;serial++}
function go(id){if(!Object.hasOwn(Q,id))return;if(mode==='learn'&&q.id===id){el('app').classList.remove('open');return}S.current=id;S.positions[Q[id].track]=id;save();resetView();if(mode==='learn')render();else location.hash='learn'}
function nav(){
 subjectBar();
 el('nav').innerHTML=tabs.filter(([m])=>m!=='inspect').map(([m,i,label])=>'<a href="#'+m+'" class="'+(mode===m||m==='scan'&&mode==='inspect'?'active':'')+'">'+ico(i)+label+'</a>').join('');
 el('settings').innerHTML='<i class="light"></i><span>离线练习</span>'+ico('settings',19)
}
function render(){
 mode=location.hash.slice(1)||'learn';if(!tabs.some(t=>t[0]===mode))mode='learn';
 q=Q[S.current];track=q.track;L=books[track];flat=poolFor(track);unit=L[q.lesson-1];nav();
 document.documentElement.style.setProperty('--fs',S.font+'px');el('app').className=mode;
 document.title=(mode==='learn'?q.title:tabs.find(t=>t[0]===mode)[2])+' · 代码研习室';
 if(mode==='files')Work.dictionary();
 else if(mode==='scan')Work.scan();
 else if(track==='work'&&mode==='learn')Work.render();
 else if(track==='work'&&mode==='courses')Work.map();
 else if(mode==='tour')tour();
 else if(mode==='inspect')inspectPage();
 else if(mode==='manual')dictionary();
 else if(track!=='sql'&&mode==='learn')reader();
 else if(track!=='sql'&&mode==='courses')readingCourses();
 else if(mode==='learn')workspace();else dashboard();
 window.scrollTo(0,0)
}
function rail(){if(track!=='sql')return readingRail();
 el('rail').innerHTML='<div class="overall"><div class="spread"><b>学习进度</b><small>'+passed(flat)+' / '+flat.length+'</small></div>'+progress(flat)+'</div><div id="tree">'+L.map(u=>
 '<details '+(u===unit?'open':'')+'><summary><span>'+pad(u.no)+'</span><b>'+u.title+'</b>'+ico('down',14)+'</summary>'+
 u.tasks.map(t=>btn('go:'+t.id,status(t)+'<span>'+h(t.title)+'</span>',(t===q?'here ':'')+'treeitem',t.id+' '+t.title)).join('')+'</details>').join('')+'</div>';
 const target=$('.here'),tree=el('tree');if(target)tree.scrollTop=Math.max(0,target.offsetTop-tree.offsetTop-tree.clientHeight*.4)
}
function workspace(){
 let i=flat.indexOf(q),last=i===flat.length-1;
 el('app').innerHTML='<div id="shade" data-act="drawer"></div><aside id="rail"></aside><div id="desk"><div class="crumb spread"><div>'+btn('drawer',ico('menu'),'icon mobile','课程目录')+'<b>第 '+pad(unit.no)+' 课</b>'+ico('next',13)+'<span>'+unit.title+'</span></div><div>'+btn('prev',ico('prev',15)+'上一题','simple')+'<small>'+Number(q.id.split('-')[1])+' / '+unit.tasks.length+'</small>'+btn('next',last?'完成学习':('下一题'+ico('next',15)),'simple')+'</div></div><div class="panels"><section id="problem"></section><div id="right"></div></div></div>';
 rail();problem();if(q.kind==='quiz')quiz();else editor();
}
function problem(){if(track==='work')return Work.task();if(track!=='sql')return questions();
 const tabs=[['question','题目'],['guide','讲解'],['tables','数据表'],['notes','笔记']];
 el('problem').innerHTML='<div class="strip spread"><div>'+tabs.map(([k,s])=>btn('tab:'+k,s,k===tab?'active':'')).join('')+'</div>'+btn('fav',ico('star',19),'icon '+(stat(q).fav?'gold':''),stat(q).fav?'取消收藏':'收藏本题')+'</div><div class="scroll" id="question"></div>';
 const box=el('question');
 if(tab==='tables'){box.innerHTML='<p class="muted">本题相关表已展开，点击表名查看样本。</p>'+[...data.tables].sort((a,b)=>+related(b)-+related(a)).map(t=>schema(t,true)).join('');return}
 if(tab==='notes'){
  box.innerHTML='<h3>我的解题笔记</h3><p class="muted">按题保存，可在复习本集中查看。</p><textarea id="notes" maxlength="6000" placeholder="记录思路、踩过的坑或另一种解法…"></textarea>';
  el('notes').value=stat(q).note||'';el('notes').oninput=e=>{item().note=e.target.value;save()};return}
 if(tab==='guide'){box.innerHTML='<div class="eyebrow">第 '+pad(unit.no)+' 课 · '+unit.topic+'</div><h2>'+unit.title+'</h2>'+tutorial(unit)+(q.kind==='quiz'?'':btn('example','将示例放入编辑器','soft'))+'<h3>本题思路</h3><p>'+h(q.hint)+'</p>';return}
 let kind=q.kind==='change'?'动手实验':q.kind==='quiz'?'单项选择':q.kind==='ordered'?'有序查询':'SQL 查询';
 let label=stat(q).done?'<em>已通过</em>':'';
 box.innerHTML='<div class="meta"><strong>'+q.id+'</strong><span>'+kind+'</span>'+label+'</div><h1>'+h(q.title)+'</h1><p class="prompt">'+format(q.text)+'</p>'+
 (q.kind==='quiz'?'<div class="boxtext">在右侧选择一项并提交。可以先阅读「讲解」，答错的题会自动进入复习本。</div>':
 (q.kind==='change'?'<div class="boxtext">每次运行均从初始数据开始。提交时自动检查最终状态。</div>':
 '<div class="outputhint"><b>输出要求</b><span>'+q.columns.length+' 列 · '+q.count+' 行'+(q.kind==='ordered'?' · 检查顺序':' · 不限行序')+'</span></div><div class="chips">'+q.columns.map(c=>'<code>'+h(short(c))+'</code>').join('')+'</div>')+
 '<div class="spread subhead"><h3>相关数据表</h3>'+btn('tab:tables','查看样本 '+ico('arrow',14),'plain')+'</div>'+
 (data.tables.filter(related).map(t=>schema(t,false)).join('')||'<p class="muted">本题无需查询已有数据表。</p>'))+
 '<div class="helpers"><details><summary>'+ico('bulb')+'解题提示'+ico('down',15)+'</summary><p>'+h(q.hint)+'</p></details><details><summary>'+ico('book')+'参考答案'+ico('down',15)+'</summary>'+
 (q.kind==='quiz'?'<p>答案 '+q.sql+'</p>':'<pre>'+color(pretty(q.sql))+'</pre>'+btn('copy','复制 SQL','soft'))+
 '<div class="notes">'+h(q.note||q.hint)+'</div></details></div>'
}
function short(name){if(name.length<32)return name;return name.split('(')[0].slice(0,15)+'(…)'}
function format(s){return h(s).replace(/\b[A-Za-z][a-zA-Z_0-9]*\b/g,m=>'<code>'+m+'</code>')}
function related(t){return (q.tables||[]).includes(t.name)}
function schema(t,full){
 const body='<div class="fields">'+t.fields.map(([n,ty,desc,pk])=>'<div><code>'+n+'</code><span>'+desc+'</span><small>'+(pk?'PK · ':'')+ty+'</small></div>').join('')+'</div>';
 return '<details class="schema" '+(related(t)&&(full||q.tables.length===1||t.name===q.tables[0])?'open':'')+'><summary>'+ico('table',16)+'<b>'+t.name+'</b><span>'+t.label+' · '+t.count+' 行</span>'+ico('down',14)+'</summary>'+body+(full?grid(t.fields.map(f=>f[0]),t.sample):'')+'</details>'
}
function pretty(s){return s.includes('\n')?s:s.replace(/; /g,';\n').replace(/ (FROM|WHERE|LEFT JOIN|JOIN|GROUP BY|ORDER BY|HAVING|LIMIT|UNION ALL|UNION) /g,'\n$1 ')}
function color(s){
 return s.split(/(--[^\n]*|'(?:''|[^'])*'|\b(?:SELECT|WITH|RECURSIVE|FROM|AS|WHERE|HAVING|COUNT|AVG|SUM|MAX|MIN|OVER|DISTINCT|GROUP|ORDER|BY|AND|OR|JOIN|ON|UNION|ALL|IS|NULL|INNER|LEFT|RIGHT|LIMIT|LIKE|DESC|ASC|BETWEEN|IN|NOT|CASE|WHEN|THEN|ELSE|END|SET|INSERT|UPDATE|INTO|DELETE|START|TRANSACTION|VALUES|CREATE|TABLE|INDEX|VIEW|COMMIT|ROLLBACK|PARTITION|ALTER|ADD|ROUND|EXISTS|\d+)\b)/ig).map((v,i)=>i%2?'<span class="'+(v[0]==="'"?'str':v.startsWith('--')?'comment':/^\d/.test(v)?'num':'kw')+'">'+h(v)+'</span>':h(v)).join('')
}
function starter(){return q.id==='1-01'?'SELECT *\nFROM users\nLIMIT 3;':''}
function editor(){
 el('right').innerHTML='<section class="editor"><div class="editorTitle spread"><div>'+ico('code',19)+' SQL 编辑器</div><div><small>SQLite 兼容模式</small>'+btn('reset',ico('reset',16),'icon','恢复初始代码')+'</div></div>'+
 '<div class="editArea"><div id="numbers"></div><pre id="highlight" aria-hidden="true"></pre><textarea id="code" spellcheck="false" autocapitalize="off" autocomplete="off" wrap="off" aria-label="SQL 编辑器" placeholder="在这里编写 SQL …" maxlength="16000"></textarea></div>'+
 '<div class="action spread"><small>Ctrl + Enter 运行</small><div>'+btn('run',ico('run',15)+'运行','secondary')+btn('submit',ico('check',17)+'提交答案','primary')+'</div></div></section><section class="result" id="result"></section>';
 let c=el('code');c.value=stat(q).draft??starter();
 c.oninput=()=>{item().draft=c.value;save();highlight()};
 c.onscroll=sync;c.onkeydown=e=>{
  if(e.key==='Tab'){e.preventDefault();c.setRangeText('  ',c.selectionStart,c.selectionEnd,'end');c.oninput()}
  if(e.key==='Enter'&&(e.ctrlKey||e.metaKey)){e.preventDefault();run(e.shiftKey)}
 };
 highlight();results();
}
function highlight(){
 let c=el('code');document.documentElement.style.setProperty('--fs',S.font+'px');
 el('highlight').innerHTML=color(c.value)+'\n';
 el('numbers').textContent=c.value.split('\n').map((_,i)=>i+1).join('\n');sync()
}
function sync(){let c=el('code');el('highlight').scrollTop=el('numbers').scrollTop=c.scrollTop;el('highlight').scrollLeft=c.scrollLeft}
function grid(cols,rows){return '<div class="grid"><table><thead><tr>'+cols.map(v=>'<th title="'+h(v)+'">'+h(short(v))+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(v=>'<td>'+(v===null?'<i>NULL</i>':h(v))+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'}
function results(){
 const r=part?preview:out;
 el('result').innerHTML='<div class="strip spread"><div>'+btn('result:0','运行结果',part?'':'active')+btn('result:1',q.kind==='change'?'目标状态':'预期结果',part?'active':'')+'</div><small>'+(r?.columns?.length?r.rows.length+' 行':'')+'</small></div>'+
 (!r?'<div class="empty">'+ico('table',34)+'<b>'+(busy?'正在执行…':'运行 SQL 查看结果')+'</b><span>'+(q.id==='1-01'?'先试运行示例，再修改排序和行数。':'可切换到「'+(q.kind==='change'?'目标状态':'预期结果')+'」进行对照。')+'</span></div>':
 (r.message?'<div class="feedback '+(r.ok?r.submit?'pass':'':'fail')+'">'+(r.ok?ico('check'):ico('quiz'))+'<span>'+h(r.message)+'</span>'+(r.ok&&r.submit?btn('next',flat.at(-1)===q?'查看进度':'下一题 '+ico('arrow',15),'plain'):'')+'</div>':'')+
 (r.columns.length?grid(r.columns,r.rows)+(r.rows.length?'':'<p class="muted center">空结果集</p>'):''));}
function quiz(){
 el('right').innerHTML='<section class="quizbox"><div class="eyebrow">MYSQL · 单选</div><h2>'+h(q.text)+'</h2>'+q.options.map((o,i)=>{
 const k='ABC'[i];return btn('option:'+k,'<b>'+k+'</b><span>'+h(o)+'</span>','choice '+(out&&k===q.sql?'correct':k===chosen?(out?'incorrect':'picked'):''))}).join('')+
 (out?'<div class="explain '+(out.ok?'pass':'fail')+'"><b>'+h(out.message)+' 正确选项为 '+q.sql+'</b><p>'+h(q.note)+'</p></div>':'')+
 '<div class="quizactions">'+(out?btn('retry','再做一次','secondary')+btn('next','继续 '+ico('arrow'),'primary'):btn('submit','提交答案','primary'))+'</div></section>'
}
const sheets=[
 ['查询顺序','先确定来源和筛选条件，再决定分组粒度和最终排序。','SELECT city, COUNT(*) AS n\nFROM users\nWHERE register_date >= \'2026-11-01\'\nGROUP BY city\nHAVING COUNT(*) >= 2\nORDER BY n DESC\nLIMIT 5;',1],
 ['NULL 与空串','IS NULL 查缺失，NULLIF 把空串转为空值，COALESCE 取第一个有效值。',"SELECT id, COALESCE(NULLIF(TRIM(city),''),'未知')\nFROM leads;",4],
 ['去重与计数','COUNT(*) 数行，COUNT(col) 忽略 NULL，DISTINCT 统计不同的非空值。','SELECT COUNT(*), COUNT(bonus), COUNT(DISTINCT dept)\nFROM staff;',2],
 ['连接与反连接','找没有匹配记录的左表行时，检查右侧非空键。','SELECT p.product FROM products p\nLEFT JOIN orders o ON p.product=o.product\nWHERE o.order_id IS NULL;',7],
 ['日期与边界','月份过滤使用包含月初、不含下月月初的区间。',"SELECT * FROM orders\nWHERE create_date >= '2026-10-01'\n  AND create_date < '2026-11-01';",6],
 ['窗口与分组','取每组最新一条，用唯一键解决同日并列。','WITH r AS (\n  SELECT *, ROW_NUMBER() OVER(\n    PARTITION BY user_id ORDER BY create_date DESC, order_id DESC\n  ) AS rn FROM orders\n)\nSELECT * FROM r WHERE rn=1;',10],
 ['检查关联重复','连接前后可以对比订单行数和去重订单号数量。','SELECT COUNT(*), COUNT(DISTINCT o.order_id)\nFROM orders o JOIN products p ON o.product=p.product;',14],
 ['MySQL 与离线环境','原生 MySQL 有严格分组、字符排序规则和 DECIMAL 精度。离线库使用 SQLite 加常用函数，适合练习查询逻辑。锁、执行计划、存储过程等请在原生 MySQL 验证。','SELECT VERSION(), DATABASE(), @@sql_mode;',19]
];
function dashboard(){
 let content='',head='',desc='';
 if(mode==='courses'){
 head='课程地图';desc='共 '+L.length+' 课 · '+flat.length+' 题，已通过 '+passed(flat)+' 题。按顺序学习，或直接跳到感兴趣的主题。';
 content='<div class="searchrow"><input id="search" type="search" placeholder="搜索题号、课程或知识点，例如 JOIN" aria-label="搜索题目">'+btn('random','随机一题','soft')+'</div><div id="matches"></div><div class="cards" id="library">'+L.map(u=>{
  let first=u.tasks.find(t=>!stat(t).done)||u.tasks[0];
  return btn('go:'+first.id,'<div class="spread"><span class="eyebrow">第 '+pad(u.no)+' 课 · '+u.topic+'</span>'+ico('arrow')+'</div><h3>'+h(u.title)+'</h3><p>'+h(u.guide.split('。')[0])+'。</p><div class="spread"><small>'+passed(u.tasks)+' / '+u.tasks.length+' 题</small>'+progress(u.tasks)+'</div>','card')
 }).join('')+'</div>';
 }else if(mode==='review'){
 head=courseNames[track]+' · 复习本';desc='切换上方课程可查看其他科目。答错的题重新答对后会移出待复习，收藏和笔记会保留。';
 const lists={wrong:['待复习',flat.filter(t=>stat(t).wrong)],fav:['收藏',flat.filter(t=>stat(t).fav)],note:['笔记',flat.filter(t=>stat(t).note)],done:['已通过',flat.filter(t=>stat(t).done)]};
 content='<div class="switch">'+Object.entries(lists).map(([id,[name,a]])=>btn('filter:'+id,name+' '+a.length,id===filter?'soft':'simple')).join('')+'</div>'+list(lists[filter][1],filter==='note');
 }else{
 head='MySQL 速查';desc='常用 SQL 模板和 MySQL 专项说明。点开条目看例子，或跳转到对应课程。';
 content='<div class="manuals">'+sheets.map(([name,tip,sql,no],i)=>'<details '+(i===0?'open':'')+'><summary>'+ico('code')+name+ico('down')+'</summary><p>'+tip+'</p><pre>'+color(sql)+'</pre>'+btn('go:'+no+'-01','去练习 '+ico('arrow'),'plain')+'</details>').join('')+'</div><h2>逐课讲义</h2><div class="manuals">'+L.map(u=>'<details><summary>'+pad(u.no)+'　'+u.title+ico('down')+'</summary>'+tutorial(u)+btn('go:'+u.no+'-01','进入本课 '+ico('arrow'),'plain')+'</details>').join('')+'</div>'
 }
 el('app').innerHTML='<div class="wide"><div class="spread"><h1>'+head+'</h1>'+btn('go:'+S.current,'继续练习 '+ico('arrow'),'primary')+'</div><p class="muted">'+desc+'</p>'+content+'</div>';
 if(el('search'))el('search').oninput=e=>{let term=e.target.value.trim().toLowerCase();el('library').hidden=!!term;el('matches').innerHTML=term?list(flat.filter(t=>[t.id,t.title,t.text,t.sql,L[t.lesson-1].title].join(' ').toLowerCase().includes(term))):''}
}
function list(tasks,notes=false){
 return tasks.length?'<div class="list">'+tasks.map(t=>btn('go:'+t.id,status(t)+'<div><b>'+title(t)+'</b><p>'+h(notes?stat(t).note:t.text)+'</p></div>'+ico('next'))).join('')+'</div>':'<div class="empty">'+ico('book',30)+'<b>这里还没有题目</b>'+link('learn','回练习室')+'</div>'
}
async function api(path,payload){
 const r=await fetch(path,payload?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)}:{});
 if(!r.ok)throw Error('请求失败');return await r.json()
}
async function run(submit){
 if(busy)return;
 const sql=q.kind==='quiz'?chosen:el('code').value;
 if(!sql.trim()){toast(q.kind==='quiz'?'请先选择一个选项':'请先输入 SQL');return}
 busy=true;const stamp=++serial;part=0;out=null;
 if(q.kind!=='quiz')results();
 try{
 const r=await api('/run',{key:q.id,sql,submit});
 if(stamp!==serial)return;
 out={...r,submit};
 if(submit){let v=item();v.tries=(v.tries||0)+1;v.done=r.ok;v.wrong=!r.ok;save()}
 if(mode==='learn'){if(submit){rail();problem();subjectBar()}if(q.kind==='quiz')quiz();else results()}
 }catch{toast('连接已断开，请重新启动代码研习室。')}finally{if(stamp===serial)busy=false}
}
function setcode(sql){
 const c=el('code');
 if(c.value.trim()&&c.value!==starter()&&c.value!==sql&&!confirm('替换当前草稿？'))return;
 c.value=sql;c.oninput();c.focus();out=null;part=0;results()
}
function prefs(){
 const d=el('modal');d.innerHTML='<div class="spread"><h2>设置与备份</h2>'+btn('close',ico('close'),'icon','关闭')+'</div>'+
 '<p>代码研习室 3.0 · 14 个项目、84 道维护任务。选修保留 216 道读码题和 200 道 MySQL 练习。项目目录和代码片段仅在本机按名称或关键词分析，不会执行、上传或加入进度备份。</p>'+
 '<p>SQL 练习使用 SQLite 内存库与常用 MySQL 函数，运行结束自动还原。</p>'+
 '<h3>代码字号</h3><div class="switch">'+[14,15,17,19].map(n=>btn('font:'+n,n+' px',n===S.font?'soft':'simple')).join('')+'</div>'+
 '<h3>学习记录</h3><p>进度、草稿和笔记存放在当前浏览器。清理站点数据或切换浏览器前，请导出备份。</p><div class="switch">'+btn('export','导出记录','primary')+btn('import','导入记录','secondary')+'</div><input type="file" id="file" accept=".json" hidden><p class="muted">SQL 快捷键　Ctrl + Enter 运行，Ctrl + Shift + Enter 提交。</p>';
 el('file').onchange=async e=>{try{
 const file=e.target.files[0];if(!file)return;
 const v=JSON.parse(await file.text());if(!Object.hasOwn(Q,v.current)||!v.items||typeof v.items!=='object')throw Error();
 const next=fresh();next.current=v.current;restorePositions(next,v);
 if([14,15,17,19].includes(v.font))next.font=v.font;
 for(let k of Object.keys(v.items)){
 if(!Object.hasOwn(Q,k))continue;
 const old=v.items[k],obj=next.items[k]={};
 for(const flag of ['done','wrong','fav'])obj[flag]=old[flag]===true;
 for(const key of ['note','draft'])if(typeof old[key]==='string')obj[key]=old[key].slice(0,16000);
 obj.tries=Number(old.tries)||0
 }
 if(!confirm('用备份替换当前学习记录？'))return;
 S=next;save();resetView();d.close();if(mode==='learn')render();else location.hash='learn';toast('学习记录已恢复')
 }catch{alert('备份文件无法读取，请使用本程序导出的 JSON。')}};
 if(!d.open)d.showModal()
}
document.addEventListener('click',async event=>{
 let b=event.target.closest('[data-act]');if(!b||!flat)return;
 let [act,arg]=b.dataset.act.split(':'),i=flat.indexOf(q);
 if(Work.action(act,arg)||readerAction(act,arg,b))return;
 if(act==='drawer')el('app').classList.toggle('open');
 if(act==='go')go(arg);
 if(act==='prev'){if(i===0)toast('已经是第一题');else go(flat[i-1].id)}
 if(act==='next'){if(i===flat.length-1)location.hash='courses';else go(flat[i+1].id)}
 if(act==='tab'){tab=arg;problem()}
 if(act==='fav'){item().fav=!stat(q).fav;save();problem();toast(stat(q).fav?'已加入收藏':'已取消收藏')}
 if(act==='example')setcode(unit.demo);
 if(act==='reset')setcode(starter());
 if(act==='copy'){try{await navigator.clipboard.writeText(pretty(q.sql));toast('SQL 已复制')}catch{toast('请选中参考答案后手动复制')}}
 if(act==='run'||act==='submit')run(act==='submit');
 if(act==='result'){
 part=+arg;results();const current=q;
 if(part&&!preview){try{let r=await api('/preview',{key:q.id});if(q===current&&mode==='learn'){preview=r;results()}}catch{toast('请检查练习室是否正在运行。')}}}
 if(act==='option'&&!out&&!busy){chosen=arg;quiz()}
 if(act==='retry'){chosen='';out=null;quiz()}
 if(act==='filter'){filter=arg;dashboard()}
 if(act==='random'){const rem=flat.filter(t=>!stat(t).done);const pool=rem.length?rem:flat;go(pool[Math.floor(Math.random()*pool.length)].id)}
 if(act==='prefs')prefs();
 if(act==='close')el('modal').close();
 if(act==='font'){S.font=+arg;document.documentElement.style.setProperty('--fs',S.font+'px');save();if(el('code'))highlight();prefs()}
 if(act==='export'){let a=document.createElement('a');a.download='代码研习室学习记录-'+new Date().toISOString().slice(0,10)+'.json';a.href=URL.createObjectURL(new Blob([JSON.stringify(S)],{type:'application/json'}));a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)}
 if(act==='import')el('file').click()
});
api('/catalog').then(d=>{
 data=d;prepareBooks();
 window.addEventListener('hashchange',render);render()
}).catch(e=>{el('app').innerHTML='<div class="load">加载失败，请重新启动「开始练习.bat」并刷新。<br>'+h(e.message)+'</div>'});

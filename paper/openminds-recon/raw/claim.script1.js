
const q=new URLSearchParams(location.search);
if(q.get('theme')==='dark'||(!q.get('theme')&&matchMedia('(prefers-color-scheme:dark)').matches))document.documentElement.classList.add('dark');
let tok=q.get('token');
if(tok){try{sessionStorage.setItem('gy_tok',tok)}catch(e){}history.replaceState(null,'',location.pathname)}
else{try{tok=sessionStorage.getItem('gy_tok')||localStorage.getItem('auth_token')}catch(e){}}
const $=id=>document.getElementById(id);
async function api(m,p){const r=await fetch('api/'+p,{method:m,headers:{'Authorization':'Bearer '+(tok||'')}});let j={};try{j=await r.json()}catch(e){}if(!r.ok)throw new Error(r.status===401?'登录已过期，请刷新页面或重新登录':(j.error||('出错了 '+r.status)));return j}
function grow(s){
  const g=$('grow'),t=$('growtxt'),bar=$('growbar');g.style.display='none';
  if(s.rule)$('rule').innerHTML='<b>额度升级规则（确定规则，达标就升）</b><br>'+s.rule+'<br>'+(s.rpm_rule||'');
  if(!s.cap_usd)return;
  if(s.linked&&!s.linked.is_main){g.style.display='';bar.style.width='0%';t.innerHTML='系统识别到一人多号，这个账号不会提额（可提额的账号是 <b>#'+s.linked.main+'</b>）；现有额度不变，照常每天领取。';return}
  if(s.target_usd>=s.cap_usd-0.005){g.style.display='';t.innerHTML='已是最高每日额度 <b>$'+s.cap_usd+'</b>'+(s.rpm_now?'，每分钟 '+s.rpm_now+' 次':'');bar.style.width='100%';return}
  if(s.raise_at==null||!s.next_usd)return;
  const used=+s.used_today||0,need=+s.need_days,done=+s.days_done||0,pct=Math.round(s.use_ratio*100);
  const up='<b>$'+s.next_usd+'</b>'+(s.next_rpm&&s.next_rpm>s.rpm_now?'（每分钟 '+s.rpm_now+' → '+s.next_rpm+' 次）':'');
  g.style.display='';bar.style.width=Math.min(100,used/s.raise_at*100)+'%';
  let m;
  if(used>=s.raise_at)m='✓ 今天已达标（已连续 '+(done+1)+' 天）。'+(done+1>=need?'明天每日额度升到 '+up:'再连续达标 '+(need-done-1)+' 天，升到 '+up);
  else m='今天还差 <b>$'+f2(s.raise_at-used)+'</b> 达标（用到 $'+f2(s.raise_at)+'，即当天额度的 '+pct+'%）。已连续达标 '+done+' 天，'+
         (done+1>=need?'今天达标，明天升到 '+up:'连续 '+need+' 天达标升到 '+up);
  if(s.frozen&&used<s.raise_at)m='限量期间升级进度暂停保留：已连续达标 '+done+' 天，不会清零，限量解除后接着算；期间达标的天照样计入。';
  t.innerHTML=m+'<br><span style="font-size:12px">今天已用 $'+f2(used)+' · 每日额度最高 $'+s.cap_usd+'</span>';
}
async function load(){
  let s;try{s=await api('GET','status')}catch(e){$('m1').innerHTML='<span class="bad">'+e.message+'</span>';return}
  $('target').textContent='$'+s.target_usd;
  const up=s.prev_amount!=null&&s.target_usd>s.prev_amount+0.005;
  $('delta').innerHTML=up?'（比昨天 <b style="color:var(--acc)">+$'+(s.target_usd-s.prev_amount).toFixed(2)+'</b> ↑）':'';
  grow(s);  // Owner 12-10: the raise rule and the cap are public
  // Owner 12-08: show what the balance is made of, as a picture: one bar in spending order
  // (daily first, then permanent), striped parts are not in the balance yet (claimable).
  const bal=Math.max(0,+s.balance),perm=Math.min(bal,Math.max(0,+s.bonus_left||0)),daily=Math.max(0,bal-perm),rw=s.rewards||{};
  const canClaim=s.enabled&&!s.claimed_today&&s.available>=0.01,av=canClaim?+s.available:0,pend=rw.count?+rw.usd:0;
  const parts=[['c-d',daily,'每日额度剩余','不累积，每天补满'],['c-a',av,'今天可领','点下面「领取」'],
               ['c-p',perm,'永久额度','邀请奖励·福利码，不过期'],['c-r',pend,'邀请奖励待领','领后算永久额度']];
  const tot=parts.reduce((x,p)=>x+p[1],0)||1;
  $('bal').innerHTML='<div class="stack">'+parts.filter(p=>p[1]>=0.01).map(p=>'<i class="'+p[0]+'" style="width:'+(p[1]/tot*100)+'%" title="'+p[2]+' $'+f2(p[1])+'"></i>').join('')+'</div>'+
    '<div class="mut" style="font-size:12px">先用左边的每日额度，用完才用右边的永久额度 →</div>'+
    '<div class="lg">'+parts.filter((p,i)=>i==0||i==2||p[1]>=0.01).map(p=>'<div><s class="'+p[0]+'"></s>'+p[2]+'<b>$'+f2(p[1])+'</b>'+p[3]+'</div>').join('')+'</div>';
  usage(s);
  if(!s.enabled){$('avail').textContent='暂停中';$('b1').disabled=true}
  else if(s.claimed_today){  // Owner 12-12: "今天已领 $124.73" read as a smaller daily amount; the day tops up to the target
    const c=+s.claimed_amount,left=Math.max(0,+s.target_usd-c);
    $('avail').innerHTML='今日额度已补满 $'+fm(s.target_usd)+(left>=0.01?'<div class="mut" style="font-size:13px;font-weight:400;margin-top:4px">昨天剩 $'+f2(left)+'，今天补了 $'+f2(c)+'（每天补满到 $'+fm(s.target_usd)+'，不累积）</div>':'');
    $('b1').disabled=true;$('b1').textContent='明天再来'}
  else if(s.available<0.01){$('avail').textContent='余额已满';$('b1').disabled=true;$('b1').textContent='用掉一些再来领'}
  else{$('avail').textContent='可领 $'+(+s.available).toFixed(2);$('b1').disabled=false;$('b1').textContent='领取'}
  const r=s.rewards||{},iv=s.invite||{};$('refcard').style.display=(r.count||iv.enabled)?'':'none';
  $('refoffer').textContent=iv.enabled?'在左侧「邀请返利」复制你的邀请链接，新朋友用这个链接注册、7 天内用过本站，你每邀请 1 位得 $'+(+iv.usd)+' 余额，在这里领取。邀请奖励单独算，不占每日领取的额度。':'';
  $('refclaim').style.display=r.count?'':'none';if(r.count)$('ref').textContent='可领 $'+(+r.usd).toFixed(2)+'（'+r.count+' 位）';
}
const f2=x=>(+x).toFixed(2),fm=x=>String(+(+x).toFixed(2));
function usage(s){const a=s.astra;if(!a||!a.enabled||s.used_today==null){$('usecard').style.display='none';return}
  $('usecard').style.display='';const tot=(+s.used_today)+Math.max(0,+s.balance);
  $('u1t').textContent='$'+f2(s.used_today)+'，剩余 $'+f2(Math.max(0,+s.balance))+'（含永久额度）';  // 12-09: was '/ $tot', read as a $397 daily quota$('u1').style.width=(tot>0?Math.min(100,s.used_today/tot*100):0)+'%';
  const av=(+a.left)+(+a.today_used);
  $('u2t').innerHTML=a.left<0.01?'<span class="bad">已用完</span>，今天已用 $'+f2(a.today_used):'可用 $'+f2(a.left)+'，今天已用 $'+f2(a.today_used);
  $('u2').style.width=(av>0?Math.max(0,Math.min(100,a.left/av*100)):0)+'%';
  $('aper').textContent=a.ratio>0?'每用 $'+fm(1/a.ratio)+' 的 gpt-6.1-sol，自动加 $1（实时到账，不用领取）':'';
  $('abase').textContent=a.base_usd>0?'每天用过本站，再送 $'+fm(a.base_usd):'';
  $('atot').textContent='从 '+a.since+' 起累计获得 $'+f2(a.earned)+'，已用 $'+f2(a.used)+'。'}
async function go(kind,btn){btn.disabled=true;const m=kind==='daily'?$('m1'):$('m2');m.textContent='领取中…';
  try{const r=await api('POST',kind);m.textContent='已到账 $'+(+r.amount).toFixed(2)+'，可以在「兑换记录」里看到'}catch(e){m.innerHTML='<span class="bad">'+e.message+'</span>';btn.disabled=false}
  load()}
load();

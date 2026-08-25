
const API="http://127.0.0.1:5000"; let history=[];
const $=id=>document.getElementById(id);
function scrollToId(id){document.getElementById(id).scrollIntoView({behavior:"smooth"})}
function toast(t){let x=$("toast");x.textContent=t;x.classList.add("show");setTimeout(()=>x.classList.remove("show"),2400)}
async function scanSite(){
 const input=$("urlInput"), url=input.value.trim(); if(!url){toast("Enter a website first");return}
 $("scanResult").classList.remove("hidden"); $("siteName").textContent=url.replace(/^https?:\/\//,"");
 $("resultText").textContent="Analyzing local safety signals…";
 try{
  const r=await fetch(API+"/track",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({email:localStorage.getItem("digiEmail")||"demo@digisafe.local",website:url})});
  const d=await r.json(); if(!r.ok) throw Error(d.message||"Server error");
  const score=d.score||0; $("score").textContent=score; $("heroScore").textContent=String(score).padStart(2,"0")+"%"; $("score").parentElement.style.background=`radial-gradient(circle,#101322 56%,transparent 57%),conic-gradient(${score>=70?"#ff65c3":score>=35?"#ffd36a":"#5ee7ff"} 0 ${score}%,#222538 ${score}% 100%)`;
  $("status").textContent=d.status; $("status").style.color=score>=70?"#ff7d9b":score>=35?"#ffd36a":"#59f2a8";
  $("resultText").textContent=score>=70?"High-risk signals detected. Avoid the site and review the indicators below.":score>=35?"Some signals need review before continuing.":"No major risk signals were detected by the local engine.";
  $("bars").innerHTML=Object.entries(d.details||{}).map(([k,v])=>`<div class="mini">${k.toUpperCase()} ${v}%</div>`).join("");
  await loadDashboard(); toast("Security scan complete");
 }catch(e){$("resultText").textContent="Backend offline. Start the Mac server with ./start_mac.command";toast("Start the local backend first")}
}
async function loadDashboard(){
 try{
  const email=localStorage.getItem("digiEmail")||"demo@digisafe.local";
  const r=await fetch(API+"/get_history",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({email})}); history=await r.json();
  $("scanned").textContent=history.length; $("safe").textContent=history.filter(x=>x.status==="Safe").length;
  $("blocked").textContent=history.filter(x=>x.status==="Blocked").length;
  $("history").innerHTML=history.slice(0,7).map(x=>`<div class="history-row"><span>${x.website}</span><small>${x.status} · ${x.risk_score}%</small></div>`).join("")||'<div class="empty">No scans yet.</div>';
  if(history[0]) setMatrix(history[0]);
 }catch(e){}
}
function setMatrix(x){["adult","violence","toxicity","addiction"].forEach(k=>{let v=x[k]||0; $("m"+k[0].toUpperCase()+k.slice(1)).textContent=v+"%"; $("b"+k[0].toUpperCase()+k.slice(1)).style.width=v+"%"})}
function openLesson(title,body,icon){$("modalTitle").textContent=title;$("modalBody").textContent=body;$("modalIcon").textContent=icon;$("modal").classList.remove("hidden")}
function closeModal(){$("modal").classList.add("hidden")}
function showLogin(){let email=prompt("Enter your email (saved locally for this demo):",localStorage.getItem("digiEmail")||"demo@digisafe.local");if(email){localStorage.setItem("digiEmail",email);toast("Session set for "+email);loadDashboard()}}
function answer(ok){$("quizMsg").textContent=ok?"Correct — verify through a trusted channel instead of using the message link.":"Not quite — urgent pressure is a common phishing tactic. Try again."}
function particles(){const c=$("space"),ctx=c.getContext("2d");let p=[];function resize(){c.width=innerWidth*devicePixelRatio;c.height=innerHeight*devicePixelRatio;ctx.scale(devicePixelRatio,devicePixelRatio)}resize();addEventListener("resize",()=>{ctx.setTransform(1,0,0,1,0,0);resize()});for(let i=0;i<110;i++)p.push({x:Math.random()*innerWidth,y:Math.random()*innerHeight,z:Math.random()*2+.2,v:(Math.random()-.5)*.12});function loop(){ctx.clearRect(0,0,innerWidth,innerHeight);for(let a of p){a.y+=a.v;a.x+=Math.sin(a.y*.004)*.05;if(a.y<0)a.y=innerHeight;if(a.y>innerHeight)a.y=0;ctx.beginPath();ctx.arc(a.x,a.y,a.z,0,7);ctx.fillStyle=`rgba(150,190,255,${.15+a.z*.16})`;ctx.fill()}requestAnimationFrame(loop)}loop()}
particles();loadDashboard();

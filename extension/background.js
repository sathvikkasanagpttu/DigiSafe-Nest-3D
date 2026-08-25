
let blockedSites=[];
async function refresh(){try{const r=await fetch("http://127.0.0.1:5000/get_blocked_sites");blockedSites=await r.json()}catch(e){}}
refresh(); setInterval(refresh,5000);
chrome.tabs.onUpdated.addListener(async(tabId,changeInfo,tab)=>{
 if(changeInfo.status!=="complete"||!tab.url||!/^https?:/i.test(tab.url)) return;
 const domain=new URL(tab.url).hostname;
 if(blockedSites.some(s=>domain.includes(s))){chrome.tabs.update(tabId,{url:chrome.runtime.getURL("blocked.html")});return}
 try{await fetch("http://127.0.0.1:5000/track",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({email:"extension@digisafe.local",website:domain})})}catch(e){}
});

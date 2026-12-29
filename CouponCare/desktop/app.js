const cfg=window.COUPONCARE_CONFIG, api=cfg.apiBaseUrl, token=()=>localStorage.getItem("couponcare_token");
const $=s=>document.querySelector(s), auth=$("#auth"), app=$("#app");
async function req(path,opt={}){opt.headers={...(opt.headers||{}),"Content-Type":"application/json"};if(token())opt.headers.Authorization="Bearer "+token();const r=await fetch(api+path,opt);const d=await r.json();if(!r.ok)throw Error(d.error||"Request failed");return d}
let register=false;
$("#auth-toggle").onclick=()=>{register=!register;$("#name").hidden=!register;$("#auth-title").textContent=register?"Register":"Login";$("#auth-submit").textContent=register?"Register":"Login";$("#auth-toggle").textContent=register?"Already have an account":"Create account"};
$("#auth-submit").onclick=async()=>{try{const d=await req(register?"/register":"/login",{method:"POST",body:JSON.stringify({name:$("#name").value,email:$("#email").value,password:$("#password").value})});localStorage.setItem("couponcare_token",d.token);showApp()}catch(e){$("#message").textContent=e.message}};
function showApp(){auth.hidden=true;app.hidden=false;loadDashboard()}
$("#logout").onclick=async()=>{try{await req("/logout",{method:"POST"})}catch{}localStorage.removeItem("couponcare_token");auth.hidden=false;app.hidden=true}
document.querySelectorAll("nav button").forEach(b=>b.onclick=()=>({dashboard:loadDashboard,coupons:loadCoupons,calendar:loadCalendar,history:loadHistory}[b.dataset.view])());
async function loadDashboard(){const d=await req("/dashboard");$("#page-title").textContent="Dashboard";$("#stats").innerHTML=["total","active","used","expired","expiring_soon"].map(k=>`<div class="stat"><b>${d[k]}</b><br>${k.replace("_"," ")}</div>`).join("");$("#content").innerHTML=`<h3>Recently added</h3><div class="grid">${d.recently_added.map(c=>card(c)).join("")}</div>`}
function card(c){return `<div class="card"><h3>${c.title}</h3><p>${c.brand} · ${c.category||"Other"}</p><p class="code">${c.code}</p><p>Expires ${c.expiry_date}</p></div>`}
async function loadCoupons(){$("#page-title").textContent="Coupons";$("#stats").innerHTML="";$("#content").innerHTML=`<div class="toolbar"><input id="search" placeholder="Search"><input id="brand" placeholder="Brand"><button id="go">Search</button></div><div id="coupons"></div>`;$("#go").onclick=loadCouponData;loadCouponData()}
async function loadCouponData(){const s=$("#search").value,b=$("#brand").value;const d=await req(`/coupons?search=${encodeURIComponent(s)}&brand=${encodeURIComponent(b)}&sort=expiry`);$("#coupons").innerHTML=d.coupons.map(c=>card(c)+`<button onclick="markUsed(${c.id})">Mark used</button>`).join("")}
window.markUsed=async id=>{await req(`/coupons/${id}/used`,{method:"POST",body:'{"used":true}'});loadCouponData()}
async function loadCalendar(){const d=await req("/calendar");$("#page-title").textContent="Calendar";$("#stats").innerHTML="";$("#content").innerHTML=d.events.map(e=>`<div class="card"><b>${e.date}</b> · ${e.title} (${e.brand})</div>`).join("")}
async function loadHistory(){const d=await req("/usage-history");$("#page-title").textContent="Usage History";$("#stats").innerHTML="";$("#content").innerHTML=d.history.map(h=>`<div class="card">${h.title} · ${h.brand} · ${h.used_at}</div>`).join("")}
if(token())showApp();

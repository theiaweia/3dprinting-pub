// Web pages served by the fan: the control page (STA mode) and the Wi-Fi setup page (AP mode).
#pragma once
#include <Arduino.h>

const char PAGE[] PROGMEM = R"HTML(<!doctype html><html><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>Desk fan</title>
<style>
body{font:16px system-ui,sans-serif;margin:0;padding:16px;max-width:480px;margin:auto;background:#111;color:#eee}
h1{font-size:18px;margin:0 0 8px;color:#9ab}
.big{font-size:56px;font-weight:600;line-height:1}.big small{font-size:18px;color:#9ab;font-weight:400}
.row{display:flex;gap:8px;align-items:center;margin:12px 0}
button{flex:1;padding:12px;border:0;border-radius:8px;background:#2a3340;color:#eee;font-size:16px}
button.on{background:#2d7be5}
input[type=range]{flex:1;width:100%}
canvas{width:100%;height:120px;background:#181c22;border-radius:8px}
.k{color:#9ab;font-size:13px}#msg{color:#e5a02d;min-height:1.2em}
</style></head><body>
<h1>Desk fan <span class=k id=src></span></h1>
<div class=big><span id=t>--</span>&deg;F <small id=h></small></div>
<div class=row><div>Fan <b id=f>--</b>% &middot; <span id=r>--</span> rpm</div></div>
<canvas id=c width=480 height=120></canvas>
<div class=k>Last 2 hours: temperature line, fan speed bars. Dashed line = target.</div>
<div class=row><button id=ma>Auto</button><button id=mm>Manual</button><button id=mo>Off</button></div>
<div class=row><button id=td>&minus;</button><div style="flex:2;text-align:center">Target <b id=tg>--</b>&deg;F</div><button id=tu>+</button></div>
<div class=row><span class=k>Fan</span><input id=sl type=range min=0 max=100 step=5><b id=sv>--</b>%</div>
<div id=msg></div>
<div class=k id=info></div>
<script>
let S={},H=null;
const $=i=>document.getElementById(i);
async function post(o){try{let r=await fetch('/api/control',{method:'POST',body:JSON.stringify(o)});S=await r.json();draw()}catch(e){$('msg').textContent='no answer from fan'}}
$('ma').onclick=()=>post({mode:'auto'});
$('mm').onclick=()=>post({mode:'manual',fan_pct:+$('sl').value||S.fan_pct||50});
$('mo').onclick=()=>post({mode:'off'});
$('td').onclick=()=>post({target_f:S.target_f-1});
$('tu').onclick=()=>post({target_f:S.target_f+1});
$('sl').onchange=()=>post({mode:'manual',fan_pct:+$('sl').value});
$('sl').oninput=()=>$('sv').textContent=$('sl').value;
function draw(){
 $('t').textContent=S.temp_f==null?'--':S.temp_f.toFixed(1);
 $('h').textContent=S.humidity==null?'':S.humidity.toFixed(0)+'% RH';
 $('f').textContent=S.fan_pct;$('r').textContent=S.rpm;$('tg').textContent=S.target_f.toFixed(0);
 $('src').textContent='('+S.mode+', knob '+S.pot_pct+'%)';
 ['a','m','o'].forEach(k=>$('m'+k).className=(S.mode=={a:'auto',m:'manual',o:'off'}[k])?'on':'');
 if(document.activeElement!==$('sl')){$('sl').value=S.fan_pct;$('sv').textContent=S.fan_pct}
 $('msg').textContent=S.sensor_ok?'':'sensor not answering: fan runs at the fail-safe speed';
 $('info').textContent='up '+Math.round(S.uptime_s/60)+' min, wifi '+S.rssi+' dBm, '+S.ip;
}
function plot(){
 if(!H||!H.t.length)return;
 let c=$('c'),g=c.getContext('2d'),w=c.width,h=c.height;g.clearRect(0,0,w,h);
 let lo=Math.min(...H.t,S.target_f)-1,hi=Math.max(...H.t,S.target_f)+1,n=H.t.length,dx=w/Math.max(n-1,1);
 g.fillStyle='#2d4f7a';H.f.forEach((v,i)=>g.fillRect(i*dx,h-v*h/100*.5,Math.max(dx,1),v*h/100*.5));
 g.strokeStyle='#e5a02d';g.beginPath();H.t.forEach((v,i)=>{let y=h-(v-lo)/(hi-lo)*h;i?g.lineTo(i*dx,y):g.moveTo(i*dx,y)});g.stroke();
 g.setLineDash([6,4]);g.strokeStyle='#888';let ty=h-(S.target_f-lo)/(hi-lo)*h;g.beginPath();g.moveTo(0,ty);g.lineTo(w,ty);g.stroke();
}
async function tick(){try{S=await (await fetch('/api/status')).json();draw();plot()}catch(e){$('msg').textContent='no answer from fan'}}
async function hist(){try{H=await (await fetch('/api/history')).json();plot()}catch(e){}}
tick();hist();setInterval(tick,2000);setInterval(hist,30000);
</script></body></html>)HTML";

const char SETUP_TOP[] PROGMEM = R"HTML(<!doctype html><html><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>Desk fan Wi-Fi</title>
<style>body{font:16px system-ui,sans-serif;padding:16px;max-width:420px;margin:auto}
input,button{width:100%;padding:12px;margin:6px 0;font-size:16px;box-sizing:border-box}</style></head><body>
<h2>Desk fan Wi-Fi setup</h2>
<p>Pick your network and enter its password. It is stored on the fan only, never in the code.</p>
<form method=post action=/save>
<input name=ssid list=nets placeholder="Network name" required autocapitalize=none>
<datalist id=nets>)HTML";

const char SETUP_BOTTOM[] PROGMEM = R"HTML(</datalist>
<input name=pass type=password placeholder="Password">
<button>Save and restart</button></form></body></html>)HTML";

"""Rádio antigo de cozinha: caixa de madeira, grade do alto-falante,
dial com escala FM e botões giratórios. Toca via WebAudio local."""

PAGINA = """<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ARA 864 · Jingles</title><style>
*{box-sizing:border-box}body{margin:0;font-family:Georgia,serif;color:#3a2a1a;min-height:100vh;
background:repeating-linear-gradient(0deg,#e8dcc4 0 46px,#e2d2b2 46px 48px)}
header{text-align:center;padding:24px 20px 4px}header h1{margin:0;font-size:32px}
header p{font-style:italic;color:#7a5f42;margin:5px 0 0}
.cozinha{display:grid;grid-template-columns:320px 1fr;gap:26px;max-width:1080px;margin:18px auto;padding:0 22px 40px;align-items:start}
@media(max-width:840px){.cozinha{grid-template-columns:1fr}}
.caderno{background:#fffdf4;border:1px solid #d8c6a8;border-radius:6px;padding:20px;box-shadow:0 12px 24px #0004;
background-image:repeating-linear-gradient(#fffdf4 0 27px,#e7dcc2 27px 28px)}
.caderno h2{margin:0 0 8px;font-size:19px}
label{display:block;font-size:12px;letter-spacing:.8px;font-variant:small-caps;margin:12px 0 3px}
input,select{width:100%;padding:8px;border:1px solid #c9b48c;border-radius:4px;background:#fff;font:inherit}
button{margin-top:16px;width:100%;padding:11px;border:0;border-radius:6px;background:#a93226;color:#fdf3da;font:inherit;font-weight:700;cursor:pointer}
.radio{background:linear-gradient(#9a6b3f,#7d5633);border-radius:26px;padding:26px;box-shadow:0 22px 40px #0007,inset 0 3px 8px #fff6}
.radio-topo{display:grid;grid-template-columns:1fr 1.2fr;gap:22px;align-items:center}
.grade{height:190px;border-radius:16px;background:radial-gradient(circle at center,#4a3520 0 34%,#5f452a 35% 58%,#75572f 59%);
background-color:#6e4f2c;position:relative;overflow:hidden}
.grade:before{content:"";position:absolute;inset:0;
background:repeating-linear-gradient(90deg,#0000 0 9px,#3d2812 9px 12px),repeating-linear-gradient(0deg,#0000 0 9px,#3d2812 9px 12px);opacity:.55}
.dial{background:#2e2118;border-radius:14px;padding:16px 18px;color:#e8c87e}
.dial .escala{position:relative;height:44px;border-bottom:2px solid #e8c87e;
background:repeating-linear-gradient(90deg,#e8c87e 0 2px,#0000 2px 26px);background-size:100% 16px;background-repeat:no-repeat}
.agulha{position:absolute;top:-4px;bottom:-6px;width:4px;background:#e74c3c;left:50%;transition:left .6s}
.dial .fm{display:flex;justify-content:space-between;font-size:13px;margin-top:7px}
.dial .estacao{text-align:center;font-style:italic;margin-top:9px;color:#fdf3da}
.botoes{display:flex;gap:34px;justify-content:center;margin-top:22px}
.botao{width:74px;height:74px;border-radius:50%;cursor:pointer;border:0;
background:radial-gradient(circle at 36% 30%,#f4e2b8,#c9a35f 55%,#8a6a34);box-shadow:0 8px 16px #0008;position:relative}
.botao:after{content:"";position:absolute;left:50%;top:7px;width:5px;height:20px;background:#5a3d22;transform:translateX(-50%);border-radius:3px}
.rotulo{text-align:center;color:#fdf3da;font-size:13px;margin-top:7px;font-variant:small-caps;letter-spacing:1px}
.notas{display:flex;gap:8px;flex-wrap:wrap;justify-content:center;margin-top:20px}
.nota{background:#fdf3da;border-radius:99px;padding:6px 13px;font-weight:700;box-shadow:0 4px 9px #0006}
#estrutura{max-width:1080px;margin:0 auto;padding:0 22px 30px;line-height:1.8}
#resumo{text-align:center;font-style:italic;padding:0 22px 26px}
</style></head><body>
<header><h1>Jingles</h1><p>o rádio da cozinha sintoniza o slogan e devolve a música chiclete.</p></header>
<div class="cozinha">
<section class="caderno"><h2>Caderno de pedidos</h2>
<label>Marca</label><input id="marca" value="Padaria Sol Nascente">
<label>Slogan</label><input id="slogan" value="pão quentinho toda manhã">
<label>Estilo</label><select id="estilo"><option>marchinha</option><option>pop</option><option>bossa</option><option>forro</option></select>
<label>BPM (opcional)</label><input id="bpm" type="number" placeholder="padrão do estilo">
<button id="gerar">Sintonizar o jingle</button>
<p style="font-size:13px;color:#7a5f42">Uma nota por sílaba do slogan, refrão repetido e última nota longa na tônica — é assim que gruda.</p></section>
<section class="radio">
<div class="radio-topo"><div class="grade"></div>
<div class="dial"><div class="escala"><div class="agulha" id="agulha"></div></div>
<div class="fm"><span>88</span><span>92</span><span>96</span><span>100</span><span>104</span><span>108</span></div>
<div class="estacao" id="estacao">FM 98.6 — a estação do jingle</div></div></div>
<div class="botoes">
<div><button class="botao" id="tocar" title="tocar o refrão"></button><div class="rotulo">tocar</div></div>
<div><button class="botao" id="baixar" title="baixar o WAV"></button><div class="rotulo">baixar wav</div></div>
</div>
<div class="notas" id="notas"></div>
</section></div>
<div id="estrutura"></div><p id="resumo"></p>
<script>
const $=id=>document.getElementById(id); let jingle=null, ctx=null;
function tocar(){
 if(!jingle) return;
 ctx=ctx||new (window.AudioContext||window.webkitAudioContext)();
 const frase=Math.max(...jingle.melodia.map(n=>n.inicio+n.duracao));
 for(let rep=0;rep<2;rep++) for(const n of jingle.melodia){
  const t0=ctx.currentTime+0.05+rep*frase+n.inicio;
  const g=ctx.createGain(); g.connect(ctx.destination);
  g.gain.setValueAtTime(0.0001,t0);
  g.gain.exponentialRampToValueAtTime(0.3,t0+0.01);
  g.gain.exponentialRampToValueAtTime(0.0001,t0+n.duracao);
  [1,0.45,0.18].forEach((amp,k)=>{
   const o=ctx.createOscillator(),og=ctx.createGain();
   o.frequency.value=n.frequencia*(k+1); og.gain.value=amp;
   o.connect(og); og.connect(g); o.start(t0); o.stop(t0+n.duracao+0.05);
  });
 }
}
async function gerar(){
 const corpo={marca:$("marca").value,slogan:$("slogan").value,estilo:$("estilo").value};
 if($("bpm").value) corpo.bpm=+$("bpm").value;
 const r=await fetch("/api/jingle",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(corpo)});
 const j=await r.json(); if(!r.ok){$("resumo").textContent=j.erro||"erro";return}
 jingle=j;
 $("agulha").style.left=(18+(j.bpm-80))+"%";
 $("estacao").textContent="FM 98.6 · "+j.estilo+" a "+j.bpm+" bpm · "+j.tonalidade;
 $("notas").innerHTML=j.melodia.map(n=>'<span class="nota">'+n.nome+'</span>').join("");
 $("estrutura").innerHTML="<b>Estrutura:</b> "+j.estrutura.map(s=>s.secao+" ("+s.duracao+"s) — "+s.letra).join(" · ");
 $("resumo").textContent=j.resumo;
}
$("gerar").onclick=gerar; $("tocar").onclick=tocar;
$("baixar").onclick=()=>{
 if(!jingle) return;
 const a=document.createElement("a");
 a.href="data:audio/wav;base64,"+jingle.wav_base64; a.download="jingle.wav"; a.click();
};
gerar();
</script></body></html>
"""

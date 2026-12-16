PAGINA = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 166 — Pensamento Crítico</title>
<style>
*{box-sizing:border-box}body{margin:0;font-family:system-ui,sans-serif;color:#ece9e6;
background:radial-gradient(900px 500px at 85% -10%,#4a0f18 0,transparent 55%),
radial-gradient(700px 500px at -10% 110%,#232830 0,transparent 55%),#121317}
.wrap{max-width:1180px;margin:auto;padding:28px 22px 60px}
.pills{display:flex;gap:8px;flex-wrap:wrap}.pill{padding:8px 16px;border-radius:999px;
border:1px solid #ffffff22;background:#ffffff10;color:#d8d5d1;cursor:pointer}
.pill.on{background:#ff3b4e;color:#fff;border-color:#ff3b4e;box-shadow:0 0 22px #ff3b4e66}
h1{font-size:44px;margin:18px 0 4px}h1 b{color:#ff3b4e}.sub{color:#a7adb8}
.grid{display:grid;grid-template-columns:1.55fr 1fr;gap:18px;margin-top:22px}
@media(max-width:820px){.grid{grid-template-columns:1fr}}
.card{background:linear-gradient(160deg,#ffffff14,#ffffff07);border:1px solid #ffffff1f;
border-radius:26px;padding:24px;backdrop-filter:blur(14px)}
.hero{position:relative;overflow:hidden}
.hero:before{content:"";position:absolute;right:-70px;top:-70px;width:300px;height:300px;
border:26px solid #ff3b4e33;border-radius:50%;box-shadow:0 0 60px #ff3b4e33 inset}
.hero:after{content:"";position:absolute;right:34px;top:190px;width:120px;height:24px;
background:#ff3b4e55;border-radius:12px;transform:rotate(42deg)}
textarea{width:100%;min-height:110px;border-radius:16px;border:1px solid #ffffff2a;
background:#0c0d10cc;color:#fff;padding:14px;font-size:16px;position:relative;z-index:1}
.big{font-size:76px;font-weight:800;line-height:1}.big small{font-size:22px;color:#a7adb8}
button.go{background:linear-gradient(90deg,#ff3b4e,#ff7a45);border:0;color:#fff;
padding:13px 24px;border-radius:999px;font-weight:700;cursor:pointer;position:relative;z-index:1}
label.chk{display:flex;gap:10px;padding:9px 0;border-bottom:1px solid #ffffff14;cursor:pointer}
.opt{display:block;width:100%;text-align:left;margin:8px 0;padding:13px 16px;border-radius:16px;
border:1px solid #ffffff26;background:#ffffff0d;color:#ece9e6;cursor:pointer}
.opt.ok{border-color:#3ddc84;background:#3ddc8422}.opt.err{border-color:#ff3b4e;background:#ff3b4e22}
.tag{display:inline-block;padding:4px 11px;border-radius:999px;background:#ff3b4e26;
color:#ffb3ba;font-size:13px;margin:2px}
.mut{color:#a7adb8}.fal{padding:14px 0;border-bottom:1px solid #ffffff14}
</style></head><body><div class="wrap">
<nav class="pills"><span class="pill on">Analisar</span><span class="pill">Quiz</span>
<span class="pill">Checklist</span><span class="pill">Catálogo de falácias</span></nav>
<h1>ARA 166 · Pensamento <b>Crítico</b></h1>
<p class="sub">Lupa sobre a afirmação: falácias prováveis, evidência checada, veredito sem pressa. Tudo local, em 127.0.0.1:1660.</p>
<div class="grid">
<section class="card hero"><h2>Cartão da afirmação 🔎</h2>
<textarea id="texto">Ou você está com a gente, ou está contra a gente. Todo mundo está comprando essa ideia!</textarea>
<p><button class="go" onclick="analisar()">Passar a lupa</button></p>
<div id="saida"><p class="mut">O resultado aparece aqui: sinais, score e como responder.</p></div>
</section>
<aside class="card"><h2>Checklist de checagem</h2><div id="checks"></div>
<p class="mut">Fontes independentes que corroboram:
<input id="corro" type="number" min="0" max="9" value="0" style="width:56px"></p>
<div class="big"><span id="nota">–</span><small>/100</small></div>
<p id="veredito" class="mut">marque o checklist e passe a lupa</p></aside>
</div>
<div class="grid">
<section class="card"><h2>Quiz: que falácia é essa?</h2><div id="quiz"></div>
<p id="placar" class="mut"></p></section>
<section class="card"><h2>Catálogo</h2><div id="catalogo" class="mut">carregando…</div></section>
</div>
<p class="mut">Detector heurístico: sinal não é prova. Confira sempre a fonte original antes de compartilhar.</p>
</div><script>
const CRIT=[["fonte_identificavel","Fonte identificável"],["fonte_primaria","Fonte primária"],
["data_publicacao","Data conhecida e atual"],["dados_verificaveis","Dados verificáveis citados"],
["autor_da_area","Autor é da área"],["sem_conflito_interesse","Sem conflito de interesse"]];
document.getElementById('checks').innerHTML=CRIT.map(c=>
 `<label class="chk"><input type="checkbox" id="c_${c[0]}"> ${c[1]}</label>`).join('');
async function analisar(){
 const ev={corroboracao:+document.getElementById('corro').value};
 CRIT.forEach(c=>ev[c[0]]=document.getElementById('c_'+c[0]).checked);
 const r=await fetch('/api/analisar',{method:'POST',headers:{'Content-Type':'application/json'},
  body:JSON.stringify({texto:document.getElementById('texto').value,evidencia:ev})});
 const d=await r.json(); const res=d.resultados[0];
 document.getElementById('saida').innerHTML=
  `<p><span class="tag">risco ${res.risco}/100</span> ${res.leitura}</p>`+
  (res.falacias_provaveis.map(f=>`<div class="fal"><b>${f.nome}</b> · ${f.score}/100<br>
   <span class="mut">sinais: ${f.sinais.join(', ')}</span><br>↩ ${f.como_responder}</div>`).join('')
   ||'<p>Nenhum gatilho conhecido encontrado.</p>');
 document.getElementById('nota').textContent=res.evidencia.nota;
 document.getElementById('veredito').textContent=res.evidencia.veredito+
  (res.evidencia.faltando.length?' · falta: '+res.evidencia.faltando.join('; '):'');
}
let qi=0,acertos=0,perguntas=[];
async function carregarQuiz(){const d=await (await fetch('/api/quiz')).json();
 perguntas=d.perguntas;mostrar();}
function mostrar(){const q=perguntas[qi];if(!q){document.getElementById('quiz').innerHTML=
 `<div class="big">${acertos}<small>/${perguntas.length}</small></div><p>fim do quiz — lupa afiada.</p>`;return;}
 document.getElementById('quiz').innerHTML=`<p class="mut">pergunta ${qi+1} de ${perguntas.length}</p>
 <p style="font-size:19px">“${q.afirmacao}”</p>`+q.opcoes.map(o=>
 `<button class="opt" onclick="responder(this,'${o.id}')">${o.nome}</button>`).join('');}
function responder(btn,id){const q=perguntas[qi];const ok=id===q.correta;if(ok)acertos++;
 btn.className='opt '+(ok?'ok':'err');
 document.getElementById('placar').textContent=(ok?'✓ ':'✗ ')+q.explicacao;
 setTimeout(()=>{qi++;mostrar();},1600);}
fetch('/api/catalogo').then(r=>r.json()).then(d=>{
 document.getElementById('catalogo').innerHTML=d.falacias.map(f=>
 `<div class="fal"><b style="color:#ece9e6">${f.nome}</b><br>${f.descricao}<br>
 <i>“${f.exemplo}”</i></div>`).join('');});
carregarQuiz();analisar();
</script></body></html>
"""

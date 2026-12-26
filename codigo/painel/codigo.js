(function(){
"use strict";
var D=JSON.parse(document.getElementById('dados').textContent),N=D.nome.length,NY=56,SD=D.sd;
function de8(s){var b=atob(s),u=new Uint8Array(b.length);for(var i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return u}
function i8(s){return new Int8Array(de8(s).buffer)}function u16(s){return new Uint16Array(de8(s).buffer)}function i16(s){return new Int16Array(de8(s).buffer)}
var RH=de8(D.rh),DM=i8(D.dm),DX=i8(D.dx),VA=u16(D.va),DA=u16(D.da),BB=u16(D.bb),MES=['janeiro','fevereiro','março','abril','maio','junho','julho','agosto','setembro','outubro','novembro','dezembro'],M3=MES.map(function(x){return x.slice(0,3)});
var U={},UL=D.ufs,UFde=new Array(N);UL.forEach(function(u){U[u.s]=u;for(var i=u.a;i<u.b;i++)UFde[i]=u.s});
var EM={AC:'no',AL:'em',AP:'no',AM:'no',BA:'na',CE:'no',DF:'no',ES:'no',GO:'em',MA:'no',MT:'em',MS:'em',MG:'em',PA:'no',PB:'na',PR:'no',PE:'em',PI:'no',RJ:'no',RN:'no',RS:'no',RO:'em',RR:'em',SC:'em',SP:'em',SE:'em',TO:'no'};
var H=[],h10=0,EXP=0;for(var y=0;y<NY;y++)H.push(1/(y+1));for(y=46;y<56;y++)h10+=H[y];EXP=h10*12;
var NS='http://www.w3.org/2000/svg',$=function(i){return document.getElementById(i)};
function el(t,at,pa,tx){var e=document.createElementNS(NS,t);for(var k in at)e.setAttribute(k,at[k]);if(tx!=null)e.textContent=tx;if(pa)pa.appendChild(e);return e}
function h(t,pa,tx,c){var e=document.createElement(t);if(tx!=null)e.textContent=tx;if(c)e.className=c;if(pa)pa.appendChild(e);return e}
function mil(x){return String(Math.round(x)).replace(/\B(?=(\d{3})+(?!\d))/g,'.')}
function d1(x){return (Math.round(x*10)/10).toFixed(1).replace('.',',').replace('-','−')}
function d2(x){return x.toFixed(2).replace('.',',').replace('-','−')}
function sg(x){var r=d1(x);return r==='0,0'||r==='−0,0'?'0,0':x>0?'+'+r:r}
function pct(x){return Math.round(x*100)+'%'}
function media(a){var s=0;a.forEach(function(v){s+=v});return s/a.length}
function dt(k){return new Date(Date.UTC(1970,0,1)+k*864e5)}
function dlong(k){var d=dt(k);return d.getUTCDate()+(d.getUTCDate()===1?'º':'')+' de '+MES[d.getUTCMonth()]+' de '+d.getUTCFullYear()}
function dcurta(k){var d=dt(k);return ('0'+d.getUTCDate()).slice(-2)+'/'+('0'+(d.getUTCMonth()+1)).slice(-2)+'/'+d.getUTCFullYear()}
function no(u){return u==='BR'?'no Brasil':EM[u]+' '+U[u].n}
function dica(e,box,t,ln){t.textContent='';ln.forEach(function(l){var d=h('div',t);if(l.b!=null){h('b',d,l.b);d.appendChild(document.createTextNode(' '))}if(l.t)h('em',d,l.t)});t.style.display='block';var r=box.getBoundingClientRect(),x=e.clientX-r.left,y=e.clientY-r.top;t.style.left=Math.max(0,Math.min(x+14,r.width-t.offsetWidth-4))+'px';t.style.top=(y-t.offsetHeight-12)+'px'}
function some(t){t.style.display='none'}
function prs(id,x){[].forEach.call($(id).children,function(b){b.setAttribute('aria-pressed',b.dataset.v===String(x))})}
function caixa(id,ht,f){var B=$(id);function r(){var w=B.clientWidth;if(!w)return;B.textContent='';var s=el('svg',{width:w,height:ht,viewBox:'0 0 '+w+' '+ht},B),t=h('div',B,null,'tip');f(s,w,ht,B,t)}var last=0;new ResizeObserver(function(){if(B.clientWidth!==last){last=B.clientWidth;r()}}).observe(B);r();return r}
/* barra com a ponta arredondada e a base reta */
function barra(x,w,y0,y1,at,pa){var up=y1<y0,a=Math.abs(y1-y0),r=Math.min(3,w/2,a),d;if(a<.4)return null;d=up?'M'+x+' '+y0+'V'+(y1+r)+'Q'+x+' '+y1+' '+(x+r)+' '+y1+'H'+(x+w-r)+'Q'+(x+w)+' '+y1+' '+(x+w)+' '+(y1+r)+'V'+y0+'Z':'M'+x+' '+y0+'V'+(y1-r)+'Q'+x+' '+y1+' '+(x+r)+' '+y1+'H'+(x+w-r)+'Q'+(x+w)+' '+y1+' '+(x+w)+' '+(y1-r)+'V'+y0+'Z';at.d=d;return el('path',at,pa)}

/* citação */
(function(){var d=new Date(),M=['jan.','fev.','mar.','abr.','maio','jun.','jul.','ago.','set.','out.','nov.','dez.'];$('ac').textContent=d.getDate()+' '+M[d.getMonth()]+' '+d.getFullYear();
$('cc').addEventListener('click',function(){var b=this,x=$('ct').textContent.replace(/\s+/g,' ').trim(),ok=function(){b.textContent='Referência copiada';setTimeout(function(){b.textContent='Copiar a referência'},2000)},no=function(){var r=document.createRange(),s=getSelection();r.selectNodeContents($('ct'));s.removeAllRanges();s.addRange(r);try{if(document.execCommand('copy'))return ok()}catch(e){}b.textContent='Texto selecionado: copie com Ctrl+C'};if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(x).then(ok,no);else no()})})();

/* 0. ano do recorde absoluto */
caixa('g0',330,function(s,w,ht,B,t){var v=D.ag.BR.y,l=34,b=26,tp=26,mx=1200,X=function(i){return l+(w-l)*i/NY},Y=function(q){return ht-b-(ht-b-tp)*q/mx},bw=(w-l)/NY-2;
[0,400,800,1200].forEach(function(q){el('line',{x1:l,x2:w,y1:Y(q),y2:Y(q),stroke:q?'#e6eaee':'#9aa5b1'},s);el('text',{x:l-6,y:Y(q)+4,'text-anchor':'end'},s,mil(q))});
v.forEach(function(q,i){barra(X(i)+1,bw,Y(0),Y(q),{fill:i>=46?'#c0432f':'#a9b3be'},s)});
el('line',{x1:l,x2:w,y1:Y(99.46),y2:Y(99.46),stroke:'#17202c','stroke-width':1.5,'stroke-dasharray':'5 4'},s);
[1970,1980,1990,2000,2010,2020].forEach(function(a){el('text',{x:X(a-1970)+bw/2,y:ht-7,'text-anchor':'middle'},s,a)});
[50,53,15].forEach(function(i){el('text',{x:X(i)+bw/2,y:Y(v[i])-7,'text-anchor':'middle',style:'fill:#17202c;font-weight:600'},s,mil(v[i]))});
el('text',{x:X(w>470?16.6:.4),y:Y(99.46)-8,'text-anchor':'start',style:'fill:#17202c'},s,w>470?'clima estável: 99':'estável: 99');
var o=el('rect',{x:l,y:0,width:w-l,height:ht-b,fill:'transparent'},s);o.addEventListener('pointermove',function(e){var i=Math.floor((e.clientX-B.getBoundingClientRect().left-l)/((w-l)/NY));if(i<0||i>=NY)return some(t);dica(e,B,t,[{t:String(1970+i)},{b:mil(v[i]),t:'municípios guardam o recorde deste ano'}])});o.addEventListener('pointerleave',function(){some(t)})});

/* 1. recordes por ano, calor acima e frio abaixo */
var T='h',L1='BR',TX1={h:['Os recordes de calor deveriam rarear, e continuam vindo','Recordes mensais por município em cada ano, de 12 possíveis. Para cima, meses com a maior máxima já registrada; para baixo, meses com a menor mínima. A linha é o que um clima estável daria.'],m:['A média das máximas também segue batendo recordes','Meses por município em que a média das máximas foi a maior já registrada, de 12 possíveis. A linha é o que um clima estável daria.'],a:['O dia mais quente do ano bate recorde em ondas','Parte dos municípios que bateu, em cada ano, o recorde absoluto de calor (para cima) e de frio (para baixo). A linha é o que um clima estável daria.']};
function raz(v,n,f){var s=0;for(var i=46;i<56;i++)s+=v[i];return s/(n*f*h10)}
var r1=caixa('g1',380,function(s,w,ht,B,t){var g=D.ag[L1],f=T==='a'?1:12,n=g.n,q=T==='m'?g.m:T==='a'?g.a:g.h,c=T==='m'?null:T==='a'?g.b:g.f,A=[];for(var i=10;i<NY;i++)A.push(i);
var mu=0,md=0;A.forEach(function(i){mu=Math.max(mu,q[i]/n,f*H[i]);if(c)md=Math.max(md,c[i]/n,f*H[i])});mu*=1.08;md*=1.08;var l=44,b=26,tp=10,Z=tp+(ht-b-tp)*mu/(mu+md),K=(ht-b-tp)/(mu+md),X=function(i){return l+(w-l)*(i-10)/A.length},bw=(w-l)/A.length-2,Y=function(v){return Z-v*K};
var st=[.05,.1,.2,.25,.5,1,2].filter(function(x){return (mu+md)/x<=7})[0]||2;for(var v=-Math.floor(md/st)*st;v<=mu;v+=st){el('line',{x1:l,x2:w,y1:Y(v),y2:Y(v),stroke:'#dfe4ea'},s);el('text',{x:l-6,y:Y(v)+4,'text-anchor':'end'},s,T==='a'?Math.round(Math.abs(v)*100)+'%':d1(Math.abs(v)).replace(/,0$/,''))}
A.forEach(function(i){barra(X(i)+1,bw,Z,Y(q[i]/n),{fill:'#c0432f'},s);if(c)barra(X(i)+1,bw,Z,Y(-c[i]/n),{fill:'#1f86b0'},s)});
[1,-1].forEach(function(sn){if(sn<0&&!c)return;var p='';A.forEach(function(i){p+=(p?'L':'M')+(X(i)+bw/2)+' '+Y(sn*f*H[i])});el('path',{d:p,fill:'none',stroke:'#fff','stroke-width':4.5},s);el('path',{d:p,fill:'none',stroke:'#17202c','stroke-width':2},s)});
el('line',{x1:l,x2:w,y1:Z,y2:Z,stroke:'#17202c'},s);for(var a=1980;a<2026;a+=w<560?10:5)el('text',{x:a===2025?w:X(a-1970)+bw/2,y:ht-7,'text-anchor':a===2025?'end':'middle'},s,a);
var o=el('rect',{x:l,y:0,width:w-l,height:ht-b,fill:'transparent'},s);o.addEventListener('pointermove',function(e){var i=10+Math.floor((e.clientX-B.getBoundingClientRect().left-l)/((w-l)/A.length));if(i<10||i>=NY)return some(t);var F=T==='a'?pct:d2,ln=[{t:String(1970+i)},{b:F(q[i]/n),t:'de calor ('+d1(q[i]/n/f/H[i])+' vez o esperado)'}];if(c)ln.push({b:F(c[i]/n),t:'de frio ('+d1(c[i]/n/f/H[i])+' vez o esperado)'});ln.push({b:F(f*H[i]),t:'num clima estável'});dica(e,B,t,ln)});o.addEventListener('pointerleave',function(){some(t)})});
function leg1(){prs('tipo',T);$('t1').textContent=TX1[T][0];var g=D.ag[L1],q=raz(T==='m'?g.m:T==='a'?g.a:g.h,g.n,T==='a'?1:12),c=T==='m'?null:raz(T==='a'?g.b:g.f,g.n,T==='a'?1:12);$('x1').textContent=TX1[T][1]+' Em 2016–2025, '+no(L1)+', o calor ficou em '+d1(q)+(q<2?' vez':' vezes')+' o esperado'+(c!=null?' e o frio, em '+d1(c)+' vez.':'.')+(T==='h'&&L1==='BR'?' Nas estações do INMET, em 2015–2024, foram 3,9 vezes no calor e 0,8 vez no frio.':'');
var B=$('l1');B.textContent='';function it(st,tx,l){var a=h('span',B),i=h('i',a,null,l?'l':'');i.setAttribute('style',st);a.appendChild(document.createTextNode(tx))}it('background:#c0432f','Recordes de calor');if(c!=null)it('background:#1f86b0','Recordes de frio');it('background:#17202c','Clima estável',1)}
$('tipo').addEventListener('click',function(e){var b=e.target.closest('button');if(b){T=b.dataset.v;leg1();r1()}});
function opts(s,br){h('option',s,br).value='';UL.slice().sort(function(a,b){return a.n.localeCompare(b.n,'pt')}).forEach(function(u){h('option',s,u.n).value=u.s})}
opts($('uf1'),'Brasil inteiro');opts($('uf'),'Brasil inteiro');$('uf1').addEventListener('change',function(){L1=this.value||'BR';leg1();r1()});leg1();

/* 2. mapa */
var S={u:'',i:-1,m:'d',k:0,c:1},GU={};
var CR=[[3,'#f1ead0','0 a 2'],[6,'#f8d893','3'],[9,'#f0a860','6'],[12,'#dd6b4d','9'],[15,'#a93a5c','12'],[999,'#5a2263','15 ou mais']],CR1=[[1,'#f1ead0','0'],[2,'#f5c77c','1'],[3,'#dd6b4d','2'],[4,'#a93a5c','3'],[999,'#5a2263','4 ou mais']];
var CQ=[[1990,'#d7dee6','antes de 1990'],[2000,'#f3e3b3','1990'],[2010,'#f5c77c','2000'],[2016,'#ea8a55','2010'],[2021,'#c0432f','2016'],[2099,'#6d1f4f','2021 a 2025']];
var CD=[[-.25,'#7fb0cf','caiu'],[.25,'#e4e5e6','−0,25'],[.75,'#f6d2ab','+0,25'],[1.25,'#eda673','+0,75'],[1.75,'#d96c52','+1,25'],[2.5,'#ad3a57','+1,75'],[99,'#67245d','+2,5 ou mais']];
var CP=[[4,'#e4e5e6','0 a 3'],[7,'#f8d893','4'],[9,'#f0a860','7'],[11,'#dd6b4d','9'],[12,'#a93a5c','11'],[99,'#5a2263','todos os 12']];
function cls(){return S.m==='r'?(S.k?CR1:CR):S.m==='q'?CQ:S.m==='p'?CP:CD}
function cor(x){var e=cls();if(x==null)return'#dfe3e8';for(var k=0;k<e.length;k++)if(x<e[k][0])return e[k][1]}
function soma(A,g){var s=0;for(var m=0;m<12;m++)s+=A[m*N+g];return s}
function rec(g){return S.k?RH[(S.k-1)*N+g]:soma(RH,g)}
function mud(A,g,k){return (k?A[(k-1)*N+g]:soma(A,g)/12)/20}
function anoR(g){return dt(DA[g]).getUTCFullYear()}
function val(g){return g===SD?null:S.m==='r'?rec(g):S.m==='q'?anoR(g):S.m==='d'?mud(DM,g,S.k):S.m==='x'?mud(DX,g,S.k):PN[S.c*N+g]}
var PN=D.pj?de8(D.pj.nov_mun):null;
function lin(g){var l=[{t:D.nome[g]+' ('+UFde[g]+')'}],x=val(g);if(x==null){l.push({t:'fora da grade'});return l}
if(S.m==='r')l.push({b:x,t:x===1?'recorde de calor em 2016–25':'recordes de calor em 2016–25'},{t:'num clima estável: '+d1(S.k?h10:EXP)});
else if(S.m==='q')l.push({b:d1(VA[g]/10)+' °C',t:'em '+dcurta(DA[g])});else if(S.m==='p')l.push({b:x+' de 12',t:'modelos com novo recorde absoluto em 2026–50'});
else l.push({b:sg(x)+' °C',t:'de 1970–89 para 2006–25'});return l}
var cv=$('cv'),cx=cv.getContext('2d'),P2=D.pn.map(function(p){return p?new Path2D(p):null}),PU=UL.map(function(u){return new Path2D(u.p)}),VW=[0,0,1e4,D.H];
function vista(){if(!S.u)return[0,0,1e4,D.H];var u=U[S.u],a=[1e9,1e9,0,0];for(var g=u.a;g<u.b;g++){if(!P2[g]||g===SD)continue;a[0]=Math.min(a[0],BB[g*4]);a[1]=Math.min(a[1],BB[g*4+1]);a[2]=Math.max(a[2],BB[g*4+2]);a[3]=Math.max(a[3],BB[g*4+3])}var m=(a[2]-a[0])*.03+8;return[a[0]-m,a[1]-m,a[2]-a[0]+2*m,a[3]-a[1]+2*m]}
var esc=1;
function desenha(){var w=cv.clientWidth;if(!w)return;VW=vista();var hh=Math.min(w*VW[3]/VW[2],w*1.05),r=Math.min(2,window.devicePixelRatio||1);esc=Math.min(w/VW[2],hh/VW[3]);var ex=(w-VW[2]*esc)/2;VW[4]=ex;cv.width=Math.round(w*r);cv.height=Math.round(hh*r);cv.style.height=Math.round(hh)+'px';cx.setTransform(esc*r,0,0,esc*r,(ex-VW[0]*esc)*r,-VW[1]*esc*r);cx.lineJoin='round';
var a=S.u?U[S.u].a:0,b=S.u?U[S.u].b:N;for(var g=a;g<b;g++){if(!P2[g])continue;var c=cor(val(g));cx.fillStyle=c;cx.fill(P2[g],'evenodd');cx.lineWidth=S.u?.8/esc:.5/esc;cx.strokeStyle=S.u?'#fff':c;cx.stroke(P2[g])}
if(!S.u){cx.strokeStyle='#fff';cx.lineWidth=1.3/esc;PU.forEach(function(p){cx.stroke(p)})}
if(S.i>=0&&P2[S.i]){cx.strokeStyle='#fff';cx.lineWidth=5/esc;cx.stroke(P2[S.i]);cx.strokeStyle='#17202c';cx.lineWidth=2.4/esc;cx.stroke(P2[S.i])}}
new ResizeObserver(desenha).observe(cv.parentNode);
function acerto(e){var r=cv.getBoundingClientRect(),x=(e.clientX-r.left-VW[4])/esc+VW[0],y=(e.clientY-r.top)/esc+VW[1],a=S.u?U[S.u].a:0,b=S.u?U[S.u].b:N;cx.save();cx.setTransform(1,0,0,1,0,0);var q=-1;for(var g=a;g<b;g++){if(!P2[g]||x<BB[g*4]||x>BB[g*4+2]||y<BB[g*4+1]||y>BB[g*4+3])continue;if(cx.isPointInPath(P2[g],x,y,'evenodd')){q=g;break}}cx.restore();return q}
cv.addEventListener('pointermove',function(e){if(e.pointerType==='touch')return;var g=acerto(e);if(g<0)return some($('mtip'));dica(e,cv.parentNode,$('mtip'),lin(g))});cv.addEventListener('pointerleave',function(){some($('mtip'))});cv.addEventListener('click',function(e){var g=acerto(e);some($('mtip'));if(g>=0)sel(g)});
function legenda(id,c){var B=$(id);B.textContent='';c.forEach(function(x){var d=h('div',B);h('i',d).style.background=x[1];d.appendChild(document.createTextNode(x[2]))})}
/* confiança para comparar municípios, pela conferência com as 108 estações */
var CF={d:[3,'Confiança média para comparar municípios.',' Correlação com as estações: 0,45, e 0,74 nas séries mais homogêneas.'],x:[2,'Confiança baixa para comparar municípios.',' Correlação com as estações: 0,26, e 0,45 nas séries mais homogêneas.'],r:[1,'Confiança muito baixa para comparar municípios.',' Correlação com as estações: 0,10.'],q:[2,'Confiança baixa em cada município.',' O ano coincide com o da estação em 33% das cidades. No acaso, seriam 10%.'],p:[0,'Projeção sem medida para conferir.',' Cada modelo é contado dentro da própria série.']};
function pinta(){prs('seg',S.m);$('mes').hidden=S.m==='q'||S.m==='p';$('cen').hidden=S.m!=='p';$('vb').hidden=!S.u;$('uf').value=S.u;var on=S.u?U[S.u].n:'Brasil',mm=S.k?', '+MES[S.k-1]:'';
$('mt').textContent=on+': '+({r:'recordes mensais de calor em 2016–25'+mm,q:'ano do dia mais quente desde 1970',d:'mudança da média das máximas, em °C'+mm,x:'mudança da máxima absoluta do mês, em °C'+mm,p:'modelos, de 12, em que o recorde absoluto cai até 2050'})[S.m];var cf=CF[S.m];$('cf').textContent='';h('span',$('cf'),cf[0]?'●●●●●'.slice(0,cf[0]):'','bo');h('span',$('cf'),cf[0]?'●●●●●'.slice(cf[0]):'','vz');[].forEach.call($('cf').children,function(b){b.setAttribute('aria-hidden','true')});h('b',$('cf'),cf[1]);$('cf').appendChild(document.createTextNode(cf[2]));desenha();legenda('leg',cls())}

/* ficha */
window.RC_UF=function(o){var n=U[o.u].b-U[o.u].a;GU[o.u]={a:U[o.u].a,n:n,bm:i16(o.bm),bx:i16(o.bx),em:i8(o.em),ex:i8(o.ex),kh:de8(o.kh),km:de8(o.km),kf:de8(o.kf)}};
function carrega(u,f){if(GU[u])return f();var s=document.createElement('script');s.src='uf/'+u+'.js?v='+D.v;s.onload=function(){f()};s.onerror=function(){$('fc').hidden=false;$('fc').textContent='Não foi possível carregar os dados deste estado. Confira a conexão e tente de novo.'};document.head.appendChild(s)}
function serieM(g,q){var G=GU[UFde[g]],j=g-G.a,b=q==='m'?G.bm:G.bx,e=q==='m'?G.em:G.ex,k=q==='m'?G.km:G.kh,o={v:[],r:[]};for(var i=0;i<672;i++){o.v.push((b[j*12+i%12]+e[j*672+i])/10);o.r.push(k[j*84+(i>>3)]>>(7-(i&7))&1)}o.b=[];for(var m=0;m<12;m++){var s=0;for(var y=0;y<20;y++)s+=o.v[y*12+m];o.b.push(s/20)}return o}
function linha(pa,c){var t=h('tr',pa);c.forEach(function(x){var d=h('td',t,null,'num');if(x&&x.s){d.textContent=x.t+' ';h('small',d,x.s)}else d.textContent=x});t.firstChild.className=''}
function cab(c){var t=$('fh');t.textContent='';var r=h('tr',t);c.forEach(function(x){h('th',r,x.replace(/–/g,'\u2060–\u2060'))})}
function obs(l){var B=$('fo');B.textContent='';l.forEach(function(x){var d=h('div',B);h('b',d,x[0],'num');d.appendChild(document.createTextNode(x[1]))})}
function ficha(){var B=$('ft');B.textContent='';$('fc').hidden=true;
if(S.i<0){var k=S.u||'BR',g=D.ag[k],s=0,i,m;for(i=46;i<56;i++)s+=g.y[i];$('fn').textContent=S.u?U[S.u].n:'Brasil';$('fr').textContent=mil(g.n)+(g.n>1?' municípios':' município')+'. Toque no mapa para abrir uma cidade.';$('fb').textContent=pct(s/g.n);$('fs').textContent='dos municípios tiveram em 2016–25 o dia mais quente desde 1970. Num clima estável, seriam 18%.';
obs([[d1(raz(g.h,g.n,12))+'×','recordes mensais de calor em 2016–25, em relação a um clima estável'],[sg(media(g.am))+' °C','na média das máximas, de 1970–89 para 2006–25']]);
cab(['Mês','Média das máximas, 1970–89','2006–25','Mudança','Recordes em 2016–25']);for(m=0;m<12;m++){linha(B,[MES[m],d1(g.tm[m]),d1(g.tm[m]+g.am[m]),sg(g.am[m]),d1(g.mr[m])+'×'])}cal();return}
var q=S.i,nr=soma(RH,q);$('fn').textContent=D.nome[q];$('fr').textContent=U[UFde[q]].n+', '+mil(D.pop[q])+' moradores em 2022';
if(q===SD){$('fb').textContent='';$('fs').textContent='A grade do ERA5-Land não cobre esta ilha.';$('fo').textContent='';$('fh').textContent='';return}
$('fb').textContent=d1(VA[q]/10)+' °C';$('fs').textContent='no dia mais quente desde 1970, em '+dlong(DA[q])+'. Estimativa para a média da área do município: uma estação na cidade costuma marcar mais.';
var l=[[String(nr),(nr===1?'recorde mensal':'recordes mensais')+' de calor em 2016–25, estimativa pouco precisa. Num clima estável seriam '+d1(EXP)],[sg(mud(DM,q,0))+' °C','na média das máximas, de 1970–89 para 2006–25']];if(PN)l.push([PN[S.c*N+q]+' de 12','modelos preveem novo recorde absoluto até 2050, no cenário '+['leve','médio','grave'][S.c]]);obs(l);
carrega(UFde[q],function(){if(S.i!==q)return;B.textContent='';var a=serieM(q,'m'),x=serieM(q,'x');cab(['Mês','Média das máximas, 1970–89','2006–25','Mudança','Maior máxima do mês']);for(var m=0;m<12;m++){var s=0,y,bi=0;for(y=36;y<56;y++)s+=a.v[y*12+m];for(y=1;y<56;y++)if(x.r[y*12+m])bi=y;linha(B,[MES[m],d1(a.b[m]),d1(s/20),sg(s/20-a.b[m]),{t:d1(x.v[bi*12+m]),s:String(1970+bi)}])}cal()})}

/* 3. calendário */
var CQm='m',CA=[[-3,'#2c5f8f','−3 ou menos'],[-2,'#5f94bf','−3'],[-1,'#9dc1da','−2'],[-.3,'#cfdfe9','−1'],[.3,'#eceded','−0,3'],[1,'#f6d2ab','+0,3'],[2,'#eda673','+1'],[3,'#d96c52','+2'],[4.5,'#ad3a57','+3'],[99,'#5a1c52','+4,5 ou mais']];
function corA(x){for(var k=0;k<CA.length;k++)if(x<CA[k][0])return CA[k][1]}
function dadosCal(){if(S.i>=0){if(S.i===SD||!GU[UFde[S.i]])return null;var a=serieM(S.i,CQm);return{an:a.v.map(function(v,i){return v-a.b[i%12]}),v:a.v,r:a.r,mun:1}}var g=D.ag[S.u||'BR'],e=i8(CQm==='m'?g.cm:g.cx),p=de8(CQm==='m'?g.pm:g.ph),t=CQm==='m'?g.tm:g.tx;return{an:[].map.call(e,function(v){return v/20}),v:[].map.call(e,function(v,i){return v/20+t[i%12]}),r:[].map.call(p,function(v){return v/200})}}
var r2=caixa('g2',12*24+30,function(s,w,ht,B,t){var c=dadosCal();if(!c)return;var l=36,cw=(w-l)/NY,ch=24;for(var i=0;i<672;i++){var y=Math.floor(i/12),m=i%12;el('rect',{x:l+y*cw+.5,y:m*ch+.5,width:cw-1,height:ch-1,rx:1.5,fill:corA(c.an[i])},s);if(y>=10&&c.r[i]>0){var R=Math.min(cw*.3,4)*(c.mun?1:Math.sqrt(c.r[i]));if(R>.5){el('circle',{cx:l+y*cw+cw/2,cy:m*ch+ch/2,r:R,fill:'#17202c',stroke:'#fff','stroke-width':1},s)}}}
M3.forEach(function(x,m){el('text',{x:l-7,y:m*ch+ch/2+4,'text-anchor':'end'},s,x)});for(var a=1970;a<2026;a+=5)el('text',{x:a===2025?w:l+(a-1970)*cw+cw/2,y:12*ch+18,'text-anchor':a===2025?'end':'middle'},s,a);
var o=el('rect',{x:l,y:0,width:w-l,height:12*ch,fill:'transparent'},s);o.addEventListener('pointermove',function(e){var r=B.getBoundingClientRect(),y=Math.floor((e.clientX-r.left-l)/cw),m=Math.floor((e.clientY-r.top)/ch);if(y<0||y>=NY||m<0||m>11)return some(t);var i=y*12+m,ln=[{t:MES[m]+' de '+(1970+y)},{b:d1(c.v[i])+' °C',t:sg(c.an[i])+' em relação a 1970–89'}];if(y>0)ln.push(c.mun?{t:c.r[i]?'recorde para o mês até então':''}:{b:pct(c.r[i]),t:'dos municípios com recorde'});dica(e,B,t,ln.filter(function(x){return x.b||x.t}))});o.addEventListener('pointerleave',function(){some(t)})});
function cal(){prs('cq',CQm);var n=S.i>=0?D.nome[S.i]:S.u?U[S.u].n:'Brasil';$('t2').textContent='Mês a mês, de 1970 a 2025: '+n;$('x2').textContent=(CQm==='m'?'Cada quadro é a média das máximas diárias do mês':'Cada quadro é a maior máxima do mês')+', comparada com a de 1970–89. '+(S.i>=0?'O ponto marca recorde para aquele mês do ano.':'O ponto cresce com a parte dos municípios que bateram recorde naquele mês.')+' Os primeiros dez anos ficam sem ponto, porque ali quase tudo é recorde.';legenda('leg2',CA);r2();var z=$('g2').parentNode;z.scrollLeft=z.scrollWidth}
$('cq').addEventListener('click',function(e){var b=e.target.closest('button');if(b){CQm=b.dataset.v;cal()}});

/* 4. mudança por mês */
var RGN='BR',r3=caixa('g3',300,function(s,w,ht,B,t){var g=D.ag[RGN],l=34,b=26,tp=16,mx=3.2,mn=Math.min(0,Math.min.apply(0,g.am.concat(g.ax)))*1.1,Y=function(v){return tp+(ht-b-tp)*(mx-v)/(mx-mn)},cw=(w-l)/12,bw=Math.min(24,(cw-8)/2);[0,1,2,3].forEach(function(v){el('line',{x1:l,x2:w,y1:Y(v),y2:Y(v),stroke:v?'#dfe4ea':'#17202c'},s);el('text',{x:l-6,y:Y(v)+4,'text-anchor':'end'},s,v?'+'+v:'0')});
for(var m=0;m<12;m++){var x=l+m*cw+cw/2;barra(x-bw-1,bw,Y(0),Y(g.am[m]),{fill:'#c98500'},s);barra(x+1,bw,Y(0),Y(g.ax[m]),{fill:'#c0432f'},s);el('text',{x:x,y:ht-7,'text-anchor':'middle'},s,w<420?M3[m][0]:M3[m]);if(m===8||m===9)el('text',{x:x,y:Y(Math.max(g.am[m],g.ax[m]))-6,'text-anchor':'middle',style:'fill:#17202c;font-weight:600'},s,sg(g.am[m]))}
var o=el('rect',{x:l,y:0,width:w-l,height:ht-b,fill:'transparent'},s);o.addEventListener('pointermove',function(e){var m=Math.floor((e.clientX-B.getBoundingClientRect().left-l)/cw);if(m<0||m>11)return some(t);dica(e,B,t,[{t:MES[m]},{b:sg(g.am[m])+' °C',t:'média das máximas'},{b:sg(g.ax[m])+' °C',t:'máxima absoluta do mês'}])});o.addEventListener('pointerleave',function(){some(t)})});
/* 4b. recordes por mês do ano, com e sem o ano mais recordista */
var r5=caixa('g5',280,function(s,w,ht,B,t){var g=D.ag[RGN],l=34,b=26,tp=22,mx=Math.max(8,Math.ceil(Math.max.apply(0,g.mr)/2)*2),Y=function(v){return tp+(ht-b-tp)*(mx-v)/mx},cw=(w-l)/12,bw=Math.min(34,cw-6),mm=g.mr.indexOf(Math.max.apply(0,g.mr));for(var q=0;q<=mx;q+=2){el('line',{x1:l,x2:w,y1:Y(q),y2:Y(q),stroke:q?'#dfe4ea':'#17202c'},s);el('text',{x:l-6,y:Y(q)+4,'text-anchor':'end'},s,q+'×')}
for(var m=0;m<12;m++){var x=l+m*cw+cw/2;barra(x-bw/2,bw,Y(0),Y(g.mr[m]),{fill:'#c0432f'},s);el('circle',{cx:x,cy:Y(g.ms[m]),r:5.5,fill:'#17202c',stroke:'#fff','stroke-width':2},s);el('text',{x:x,y:ht-7,'text-anchor':'middle'},s,w<420?M3[m][0]:M3[m]);if(m===mm)el('text',{x:x,y:Y(g.mr[m])-7,'text-anchor':'middle',style:'fill:#17202c;font-weight:600'},s,d1(g.mr[m])+'×')}
el('line',{x1:l,x2:w,y1:Y(1),y2:Y(1),stroke:'#17202c','stroke-width':1.5,'stroke-dasharray':'5 4'},s);
var o=el('rect',{x:l,y:0,width:w-l,height:ht-b,fill:'transparent'},s);o.addEventListener('pointermove',function(e){var m=Math.floor((e.clientX-B.getBoundingClientRect().left-l)/cw);if(m<0||m>11)return some(t);dica(e,B,t,[{t:MES[m]},{b:d1(g.mr[m])+'×',t:'o esperado em 2016–25'},{b:d1(g.ms[m])+'×',t:'sem '+g.mj[m]},{t:g.mj[m]+' teve '+pct(g.mt[m])+' dos recordes'}])});o.addEventListener('pointerleave',function(){some(t)})});
$('rg').addEventListener('change',function(){RGN=this.value;r3();r5()});
/* 4c. setembro por região */
[['BR','Brasil'],['R_CO','Centro-Oeste'],['R_SE','Sudeste'],['R_N','Norte'],['R_S','Sul'],['R_NE','Nordeste']].forEach(function(x){var g=D.ag[x[0]],t=h('tr',$('ts'));h('td',t,x[1]);h('td',t,d1(g.mr[8])+'×','num');h('td',t,String(g.mj[8]),'num');h('td',t,d1(g.ms[8])+'×','num')});

function ir(g){sel(g);cv.parentNode.parentNode.scrollIntoView({block:'start',behavior:'smooth'})}
/* estado da página */
function slug(x){return x.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'')}
function guarda(){try{history.replaceState(null,'',S.i>=0?'#'+slug(D.nome[S.i])+'-'+UFde[S.i].toLowerCase():S.u?'#'+S.u.toLowerCase():'#')}catch(e){}}
function sel(g){var n=UFde[g]!==S.u;S.u=UFde[g];S.i=g;pinta();ficha();guarda()}
function uf(u){S.u=u;S.i=-1;pinta();ficha();guarda()}
$('uf').addEventListener('change',function(){uf(this.value)});$('vb').addEventListener('click',function(){uf('')});
$('seg').addEventListener('click',function(e){var b=e.target.closest('button');if(b){S.m=b.dataset.v;pinta()}});
h('option',$('mes'),'Ano todo').value=0;MES.forEach(function(m,i){h('option',$('mes'),m[0].toUpperCase()+m.slice(1)).value=i+1});$('mes').addEventListener('change',function(){S.k=+this.value;pinta()});
$('cen').addEventListener('change',function(){S.c=+this.value;pinta();if(S.i>=0)ficha()});if(PN)$('bp').hidden=false;
var SL=D.nome.map(slug);
function busca(i,l,f){i=$(i);l=$(l);var R=[],k=0;function mostra(){l.textContent='';R.forEach(function(g,j){var o=h('li',l,D.nome[g]+' ('+UFde[g]+')');o.setAttribute('role','option');o.setAttribute('aria-selected',j===k);o.dataset.g=g});l.hidden=!R.length;i.setAttribute('aria-expanded',!!R.length)}function fecha(){R=[];mostra()}
i.addEventListener('input',function(){var q=slug(i.value);k=0;if(q.length<2)return fecha();var a=[];for(var g=0;g<N;g++){var p=SL[g].indexOf(q);if(p===0||(p>0&&SL[g][p-1]==='-'))a.push([p===0?0:1,-D.pop[g],g])}a.sort(function(x,y){return x[0]-y[0]||x[1]-y[1]});R=a.slice(0,8).map(function(x){return x[2]});mostra()});
function vai(g){i.value='';fecha();f(g)}i.addEventListener('keydown',function(e){if(e.key==='ArrowDown'&&R.length){k=(k+1)%R.length;mostra();e.preventDefault()}else if(e.key==='ArrowUp'&&R.length){k=(k+R.length-1)%R.length;mostra();e.preventDefault()}else if(e.key==='Enter'&&R.length){vai(R[k]);e.preventDefault()}else if(e.key==='Escape')fecha()});l.addEventListener('pointerdown',function(e){var o=e.target.closest('li');if(o){e.preventDefault();vai(+o.dataset.g)}});i.addEventListener('blur',function(){setTimeout(fecha,150)})}
busca('hq','hl',ir);busca('q','ls',sel);
function abre(){var x=location.hash.slice(1),m=x.match(/^(.+)-([a-z]{2})$/);if(/^[a-z]{2}$/.test(x)&&U[x.toUpperCase()])return uf(x.toUpperCase());if(m&&U[m[2].toUpperCase()]){var u=U[m[2].toUpperCase()];for(var g=u.a;g<u.b;g++)if(SL[g]===m[1])return sel(g)}uf('')}
abre();
/*PROJCOD*/
})();

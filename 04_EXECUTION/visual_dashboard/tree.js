/* ============================================================ THE TREE (W139.4, B-153)
   Plain SVG + JS, no library. Safari-safe: no optional chaining, no nullish coalescing, no replaceAll / .at(), no lookbehind.
   Data: TREE (scripts/visual_tree_data.py). Layout is seeded, so the tree is the same on every load.
   Motion means something: sap moves only where rows are being written; a silent arm's leaves droop and fade; a cut root is severed;
   the whole crown sways gently (the one motion that is not data). Green is used for fruit and nowhere else. */
(function(){
var TREE = __TREE__;
var svg = document.getElementById('trSvg'); if(!svg) return;
var NS = 'http://www.w3.org/2000/svg';
var head = document.getElementById('trHead'), cardEl = document.getElementById('trCard'), crumbEl = document.getElementById('trCrumb');
if(!TREE || TREE.error){
  head.textContent = 'unavailable';
  document.getElementById('trStage').innerHTML = '<div class="note bad" style="margin:12px"><b>The tree could not be built:</b> ' + String((TREE && TREE.error) || 'no data').replace(/[<>&]/g,'') + '</div>';
  return;
}
var reduce = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
function esc(s){ return String(s==null?'':s).replace(/[&<>"]/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); }
function hash(s){ var h=2166136261; for(var i=0;i<s.length;i++){ h=Math.imul(h^s.charCodeAt(i),16777619); } return h>>>0; }
function rng(seed){ var a=seed>>>0; return function(){ a=(a+0x6D2B79F5)|0; var t=Math.imul(a^(a>>>15),1|a); t=(t+Math.imul(t^(t>>>7),61|t))^t; return ((t^(t>>>14))>>>0)/4294967296; }; }
function f(n){ return Math.round(n*10)/10; }

/* ---------- geometry ---------- */
var W=1600, H=1000, GY=700, TX=800, TOP=520;
function bez(p,t){ var u=1-t; return [u*u*u*p[0][0]+3*u*u*t*p[1][0]+3*u*t*t*p[2][0]+t*t*t*p[3][0], u*u*u*p[0][1]+3*u*u*t*p[1][1]+3*u*t*t*p[2][1]+t*t*t*p[3][1]]; }
function tan(p,t){ var u=1-t, x=3*u*u*(p[1][0]-p[0][0])+6*u*t*(p[2][0]-p[1][0])+3*t*t*(p[3][0]-p[2][0]), y=3*u*u*(p[1][1]-p[0][1])+6*u*t*(p[2][1]-p[1][1])+3*t*t*(p[3][1]-p[2][1]); var l=Math.sqrt(x*x+y*y)||1; return [x/l,y/l]; }
function cubic(p){ return 'M'+f(p[0][0])+' '+f(p[0][1])+' C'+f(p[1][0])+' '+f(p[1][1])+' '+f(p[2][0])+' '+f(p[2][1])+' '+f(p[3][0])+' '+f(p[3][1]); }
function ribbon(p,w0,w1,t0,t1){ /* tapered polygon along a cubic, from t0 to t1 */
  t0=t0||0; t1=t1==null?1:t1; var N=16, L=[], R=[];
  for(var i=0;i<=N;i++){ var t=t0+(t1-t0)*i/N, c=bez(p,t), d=tan(p,t), w=(w0+(w1-w0)*(t-0)/1)/2, nx=-d[1], ny=d[0];
    L.push([c[0]+nx*w,c[1]+ny*w]); R.push([c[0]-nx*w,c[1]-ny*w]); }
  var pts=L.concat(R.reverse()), s='M'+f(pts[0][0])+' '+f(pts[0][1]);
  for(var j=1;j<pts.length;j++) s+=' L'+f(pts[j][0])+' '+f(pts[j][1]);
  return s+'Z';
}
function el(tag,attrs,parent){ var e=document.createElementNS(NS,tag); for(var k in attrs){ if(attrs.hasOwnProperty(k)) e.setAttribute(k,attrs[k]); } if(parent) parent.appendChild(e); return e; }
function txt(parent,x,y,s,cls,anchor){ var e=el('text',{x:f(x),y:f(y),'class':'t '+cls,'text-anchor':anchor||'middle'},parent); e.textContent=s; return e; }

var LIMB_GEOM = {
  NFL:  {p:[[TX-8,TOP+8],[690,470],[420,470],[205,340]]},
  NBA:  {p:[[TX-4,TOP+4],[740,400],[610,300],[540,125]]},
  MULTI:{p:[[TX,TOP],[798,400],[802,260],[800,150]]},
  NHL:  {p:[[TX+4,TOP+4],[860,400],[990,300],[1060,125]]},
  MLB:  {p:[[TX+8,TOP+8],[910,470],[1180,470],[1395,340]]}
};
var LEAF='M0 0 C3 -6 13 -7 20 0 C13 7 3 6 0 0Z', VEIN='M2 0 L16 0';
var ARM_COL={RIDE:'var(--a-ride)',FADE:'var(--a-fade)',MODEL_FADE:'var(--a-modelfade)',MOMENTUM:'var(--a-momentum)',NO_BET:'var(--a-nobet)',POT_OF_GOLD:'var(--a-pot)'};
function armName(a){ return String(a||'').replace(/_/g,' ').toLowerCase(); }

/* ---------- build ---------- */
var model = { limbs:{}, branches:{}, cells:{}, roots:{}, nodes:[] };
var gBg=el('rect',{x:-3000,y:-3000,width:7600,height:7600,'class':'tr-bg','data-k':'bg'},svg);
var gSoil=el('g',{},svg);
el('rect',{x:-3000,y:GY,width:7600,height:3000,'class':'soil'},gSoil);
el('path',{d:'M-3000 '+GY+' L4600 '+GY,'class':'ground'},gSoil);
var gRoots=el('g',{},svg), gCrown=el('g',{},svg);
if(!reduce){ var an=el('animateTransform',{attributeName:'transform',type:'rotate',values:'-0.5 '+TX+' '+GY+';0.5 '+TX+' '+GY+';-0.5 '+TX+' '+GY,keyTimes:'0;0.5;1',dur:'12s',repeatCount:'indefinite',calcMode:'spline',keySplines:'.45 0 .55 1;.45 0 .55 1'},gCrown); }
var gTrunk=el('g',{},gCrown), gLimbs=el('g',{},gCrown), gBranches=el('g',{},gCrown), gTwigs=el('g',{},gCrown), gRL=el('g',{},gCrown), gLeaves=el('g',{},gCrown), gLabels=el('g',{},gCrown);

function tag(e,sp,b,c){ if(sp) e.setAttribute('data-sp',sp); if(b) e.setAttribute('data-b',b); if(c) e.setAttribute('data-c',c); e.setAttribute('data-hot','1'); model.nodes.push(e); return e; }

/* trunk: seven rings, layer 1 at the bottom (a cell's model p) to layer 7 at the top (fills) */
var TP=[[TX,GY],[TX-14,GY-70],[TX+16,GY-130],[TX,TOP]];
var trunk=tag(el('g',{'data-k':'trunk'},gTrunk),'ALL');
el('path',{d:ribbon(TP,100,62),'class':'bark'},trunk);
var layers=(TREE.trunk&&TREE.trunk.layers)||[], reg=(TREE.trunk&&TREE.trunk.registered)||129;
for(var li=0;li<7;li++){
  var t0=li/7, t1=(li+1)/7, ly=layers[li], share=ly?ly.passing/reg:0;
  var bp=el('path',{d:ribbon(TP,100-38*0,62,t0,t1).replace(/Z$/,'Z'),'class':'band',style:'opacity:'+f(0.06+0.5*share)},trunk);
  var c=bez(TP,t1), w=(100+(62-100)*t1)/2;
  if(li<6){ el('path',{d:'M'+f(c[0]-w)+' '+f(c[1])+' Q'+f(c[0])+' '+f(c[1]+9)+' '+f(c[0]+w)+' '+f(c[1]),'class':'ring'},trunk); }
  var cm=bez(TP,(t0+t1)/2);
  txt(trunk,cm[0]+90,cm[1]+4,(ly?ly.n+' '+ly.name.replace(/^\d+ /,''):'')+(ly?'  '+ly.passing+' / '+reg:''),'lbl-ring','start');
}
var anyWriting=false;
(TREE.limbs||[]).forEach(function(L){ if(L.sap==='writing') anyWriting=true; });
if(anyWriting){ tag(el('path',{d:cubic(TP),'class':'sap'},gTrunk),'ALL'); }

/* limbs, branches, cells */
(TREE.limbs||[]).forEach(function(L){
  var g=LIMB_GEOM[L.sport]; if(!g) return;
  var P=g.p, R=rng(hash('limb'+L.sport));
  var limb=tag(el('g',{'data-k':'limb:'+L.sport},gLimbs),L.sport);
  el('path',{d:ribbon(P,34,11),'class':'bark'},limb);
  var Lm={sport:L.sport,data:L,p:P,branches:[],tipPts:[bez(P,0.4),bez(P,1)]}; model.limbs[L.sport]=Lm;
  if(L.sap==='writing'){ var sp=el('path',{d:cubic(P),'class':'sap'},gLimbs); tag(sp,L.sport); }
  var lend=bez(P,1), lab=txt(gLabels,lend[0]+(L.sport==='NFL'?-10:L.sport==='MLB'?10:0),lend[1]-(L.sport==='NFL'||L.sport==='MLB'?-70:36),L.label,'lbl-limb',L.sport==='NFL'?'end':L.sport==='MLB'?'start':'middle'); tag(lab,L.sport);
  var n=L.branches.length;
  L.branches.forEach(function(B,i){
    var tt=n===1?0.8:0.3+0.66*(i+0.5)/n, base=bez(P,tt), d=tan(P,tt), side=(i%2===0)?-1:1;
    var ang=Math.atan2(d[1],d[0]); function dirFor(sd){ var a=ang+sd*(0.95+R()*0.2); return [Math.cos(a),Math.sin(a)]; }
    var dir=dirFor(side); if(dir[1]>0.25){ dir=dirFor(-side); }
    var len=105+((i%3)*34)+R()*18; if(n<=2) len=130+i*20;
    var tip=[base[0]+dir[0]*len, base[1]+dir[1]*len];
    if(tip[1]<46) tip[1]=46; if(tip[0]<60) tip[0]=60; if(tip[0]>1540) tip[0]=1540;
    var perp=[-dir[1],dir[0]], jit=(R()-0.5)*40;
    var bp=[base,[base[0]+d[0]*len*0.45,base[1]+d[1]*len*0.45],[tip[0]-dir[0]*len*0.3+perp[0]*jit,tip[1]-dir[1]*len*0.3+perp[1]*jit],tip];
    var cells=B.cells.map(function(id){ return TREE.cells[id]; });
    var live=cells.filter(function(c){ return (c.display==='logging'||c.display==='active') && c.state!=='silent'; }).length>0 && L.sap==='writing';
    var bg=tag(el('g',{'data-k':'branch:'+B.id},gBranches),L.sport,B.id);
    el('path',{d:ribbon(bp,10,3.2),'class':'bark'},bg);
    if(live){ var bs=el('path',{d:cubic(bp),'class':'sap slow'},gBranches); tag(bs,L.sport,B.id); }
    var bl=txt(gLabels,tip[0]+dir[0]*38,tip[1]+dir[1]*38+4,B.label,'lbl-branch',dir[0]<-0.3?'end':dir[0]>0.3?'start':'middle'); tag(bl,L.sport,B.id);
    var Bm={id:B.id,sport:L.sport,data:B,tip:tip,dir:dir,bp:bp,cells:[],label:bl,twigs:[],rl:null,open:false}; model.branches[B.id]=Bm; Lm.branches.push(Bm);
    var k=cells.length, rl=el('g',{'class':'rl'},gRL); tag(rl,L.sport,B.id); Bm.rl=rl;
    var aOut=Math.atan2(dir[1],dir[0]);
    cells.forEach(function(c,j){
      var rr=7+7.2*Math.sqrt(j), th=j*2.39996+aOut, cx=tip[0]+Math.cos(th)*rr*(k>1?1:0), cy=tip[1]+Math.sin(th)*rr*(k>1?1:0);
      var cl={x:cx,y:cy,a:(th*180/Math.PI)+(R()-0.5)*30,s:0.86};
      var span=k>1?2.4:0, ao=aOut+(k>1?(-span/2+span*j/(k-1)):0), dist=88+((j%2)*30), op={x:tip[0]+Math.cos(ao)*dist,y:tip[1]+Math.sin(ao)*dist,a:ao*180/Math.PI,s:2.3};
      var drop=c.state==='silent'?85:(c.state==='degraded'?28:0);
      var lf=tag(el('g',{'class':'lf st-'+c.display+(c.state!=='ok'?' '+c.state:''),'data-k':'cell:'+c.id},gLeaves),L.sport,B.id,c.id);
      var inn=el('g',{'class':'in'},lf);
      if(c.display==='bud'){ el('circle',{cx:5,cy:0,r:4.2,'class':'bud'},inn); }
      else { el('path',{d:LEAF,'class':'bl'},inn); el('path',{d:VEIN,'class':'vein'},inn); }
      var ti=el('title',{},lf); ti.textContent=c.id.replace('|',' · ')+' — '+c.display+(c.state!=='ok'?' ('+c.state+')':'');
      if(c.fruit){ var fr=el('circle',{cx:21,cy:5,r:6.5,'class':'fruit'},inn); }
      var m={c:c,g:lf,inn:inn,cl:cl,op:op,drop:drop,branch:Bm}; model.cells[c.id]=m; Bm.cells.push(m);
      /* twig: from the branch tip to the open position, drawn hidden until the branch is opened */
      var tw=el('path',{d:'M'+f(tip[0])+' '+f(tip[1])+' Q'+f((tip[0]+op.x)/2+(R()-0.5)*14)+' '+f((tip[1]+op.y)/2+(R()-0.5)*14)+' '+f(op.x)+' '+f(op.y),'class':'tw','stroke-width':2.2},gTwigs); Bm.twigs.push(tw);
      var bt=txt(gLabels,op.x+Math.cos(ao)*34,op.y+Math.sin(ao)*34+4,c.band,'lbl-band',Math.cos(ao)<-0.3?'end':Math.cos(ao)>0.3?'start':'middle'); bt.setAttribute('data-c',c.id); m.lab=bt;
      /* router leaves (leaf_map v1): one dot per leaf, coloured by its arm, beyond the cell leaf */
      var lv=(c.router&&c.router.leaves)||[];
      lv.forEach(function(q,qi){
        var row=Math.floor(qi/6), col=qi%6, off=(col-(Math.min(6,lv.length)-1)/2)*7.4, dd=36+row*8;
        var px=op.x+Math.cos(ao)*dd+(-Math.sin(ao))*off, py=op.y+Math.sin(ao)*dd+(Math.cos(ao))*off;
        var dot=el('circle',{cx:f(px),cy:f(py),r:2.7,fill:ARM_COL[q[2]]||'var(--a-nobet)'},rl);
        var dti=el('title',{},dot); dti.textContent='price bin '+q[0]+' · move '+q[1]+' → '+armName(q[2])+(q[3]?' (BH)':'')+(q[4]?' · thin':'');
      });
    });
    setPose(Bm,false);
  });
});

/* roots */
var RO=['nfl_store','nhl_store','nhl_goalies','kalshi','pam','muse','nba_store','nba_lineups','espn','mlb_data'];
var rootList=(TREE.roots||[]).slice().sort(function(a,b){ var ia=RO.indexOf(a.key), ib=RO.indexOf(b.key); return (ia<0?99:ia)-(ib<0?99:ib); });
rootList.forEach(function(r,i){
  var n=rootList.length, x=150+(1300*i/Math.max(1,n-1)), y=880+((i%2)*52);
  var p=[[x,y],[x+(TX-x)*0.05,y-110],[TX+(x-TX)*0.3,GY+130],[TX+(x-TX)*0.04,GY+6]];
  var g=tag(el('g',{'data-k':'root:'+r.key},gRoots),null);
  g.setAttribute('data-root',r.key);
  var st=r.status;
  if(st==='cut'){
    el('path',{d:ribbon(p,6,15,0.46,1),'class':'bark'},g);
    el('path',{d:ribbon(p,3,7,0,0.34),'class':'rt-sever'},g);
    var cp=bez(p,0.4); el('path',{d:'M'+f(cp[0]-11)+' '+f(cp[1]-8)+' l7 6 -5 5 8 6','class':'rt-cut'},g);
  } else if(st==='dormant'||st==='unknown'){ el('path',{d:ribbon(p,3,9),'class':'bark thin'},g); }
  else { el('path',{d:ribbon(p,4,15),'class':'bark'},g); var rs=el('path',{d:cubic(p),'class':'sap'},gRoots); tag(rs,null); rs.setAttribute('data-root',r.key); }
  var words=String(r.label).split(' '), l1='', l2=''; words.forEach(function(w){ if((l1+' '+w).length<=17 || !l1) l1=(l1?l1+' ':'')+w; else l2=(l2?l2+' ':'')+w; });
  txt(g,x,y+19,l1,'sub','middle').setAttribute('style','font-size:13px;fill:var(--ink)');
  if(l2) txt(g,x,y+33,l2,'sub','middle').setAttribute('style','font-size:13px;fill:var(--ink)');
  txt(g,x,y+(l2?48:34),st,'sub','middle').setAttribute('style','font-size:12px;fill:'+(st==='cut'?'var(--crit)':st==='feeding'?'var(--seq-250)':'var(--ink-3)'));
  model.roots[r.key]={data:r,g:g};
});

function setPose(Bm,open){
  Bm.cells.forEach(function(m){
    var P=open?m.op:m.cl, ang=P.a+m.drop;
    m.g.style.transform='translate('+f(P.x)+'px,'+f(P.y)+'px)';
    m.inn.style.transform='rotate('+f(ang)+'deg) scale('+P.s+')';
  });
}

/* ---------- camera ---------- */
var cam={x:0,y:0,w:W,h:H}, camAnim=0, userScale=1;
function applyCam(){ svg.setAttribute('viewBox',f(cam.x)+' '+f(cam.y)+' '+f(cam.w)+' '+f(cam.h)); }
function fit(pts,pad){ var x0=1e9,y0=1e9,x1=-1e9,y1=-1e9; pts.forEach(function(p){ x0=Math.min(x0,p[0]); y0=Math.min(y0,p[1]); x1=Math.max(x1,p[0]); y1=Math.max(y1,p[1]); });
  x0-=pad; y0-=pad; x1+=pad; y1+=pad; var w=x1-x0, h=y1-y0, cx=(x0+x1)/2, cy=(y0+y1)/2; if(w/h<1.6) w=h*1.6; else h=w/1.6; return {x:cx-w/2,y:cy-h/2,w:w,h:h,cx:cx,cy:cy}; }
function withCardRoom(b,show){ if(!show || window.innerWidth<900) return b; var w=b.w/0.66, h=w/1.6; return {x:b.cx-0.33*w,y:b.cy-h/2,w:w,h:h}; }
function flyTo(t){
  cancelAnimationFrame(camAnim); userScale=1;
  if(reduce){ cam={x:t.x,y:t.y,w:t.w,h:t.h}; applyCam(); return; }
  var s={x:cam.x,y:cam.y,w:cam.w,h:cam.h}, t0=null, D=650;
  function step(ts){ if(t0==null) t0=ts; var u=Math.min(1,(ts-t0)/D), e=u<0.5?4*u*u*u:1-Math.pow(-2*u+2,3)/2;
    cam={x:s.x+(t.x-s.x)*e,y:s.y+(t.y-s.y)*e,w:s.w+(t.w-s.w)*e,h:s.h+(t.h-s.h)*e}; applyCam(); if(u<1) camAnim=requestAnimationFrame(step); }
  camAnim=requestAnimationFrame(step);
}
function zoomBy(k,cx,cy){ cancelAnimationFrame(camAnim); var nw=Math.max(120,Math.min(W*1.6,cam.w/k)), nh=nw/1.6;
  var fx=cx==null?0.5:cx, fy=cy==null?0.5:cy; cam={x:cam.x+(cam.w-nw)*fx,y:cam.y+(cam.h-nh)*fy,w:nw,h:nh}; applyCam(); }

/* ---------- state, focus, highlight ---------- */
var state={k:'bot'};
function parts(k){ var a=k.split(':'); return {kind:a[0],id:a.slice(1).join(':')}; }
function cellOf(id){ return TREE.cells[id]; }
function parentOf(k){ var q=parts(k); if(q.kind==='cell'){ var c=cellOf(q.id); return 'branch:'+c.mt; } if(q.kind==='branch'){ return 'limb:'+model.branches[q.id].sport; } return 'bot'; }
function chain(k){ var out=[], cur=k; while(cur&&cur!=='bot'){ out.unshift(cur); cur=parentOf(cur); } return out; }
function label(k){ var q=parts(k); if(q.kind==='limb') return model.limbs[q.id].data.label; if(q.kind==='branch') return model.branches[q.id].data.label;
  if(q.kind==='cell') return cellOf(q.id).band; if(q.kind==='root') return model.roots[q.id].data.label; if(q.kind==='trunk') return 'Seven layers'; return 'Bot'; }
function crumb(){
  var ch=(state.k==='bot')?[]:(parts(state.k).kind==='root'||parts(state.k).kind==='trunk'?[state.k]:chain(state.k));
  var h=state.k==='bot'?'<b>Bot</b>':'<a data-go="bot">Bot</a>';
  ch.forEach(function(k,i){ h+='<span class="sep">&rsaquo;</span>'+(i===ch.length-1?'<b>'+esc(label(k))+'</b>':'<a data-go="'+esc(k)+'">'+esc(label(k))+'</a>'); });
  crumbEl.innerHTML=h;
}
crumbEl.addEventListener('click',function(e){ var a=e.target.closest?e.target.closest('a[data-go]'):null; if(a) go(a.getAttribute('data-go')); });

function hotFor(k){
  var q=parts(k);
  return function(n){
    if(k==='bot') return true;
    var sp=n.getAttribute('data-sp'), b=n.getAttribute('data-b'), kk=n.getAttribute('data-k');
    var rk=n.getAttribute('data-root');
    if(q.kind==='root'){ if(rk) return rk===q.id; var feeds=model.roots[q.id].data.feeds||[]; return sp==='ALL'||feeds.indexOf(sp)>=0; }
    if(rk) return false;
    if(q.kind==='trunk') return kk==='trunk'||sp==='ALL';
    if(sp==='ALL') return true;
    if(q.kind==='limb') return sp===q.id;
    if(q.kind==='branch'){ if(!sp) return false; var mine=model.branches[q.id].sport; return sp===mine && (!b || b===q.id || kk==='limb:'+mine || (n.getAttribute('class')||'').indexOf('lbl-limb')>=0); }
    if(q.kind==='cell'){ var c=cellOf(q.id); if(!sp) return false; return sp===c.sport && (!b || b===c.mt || kk==='limb:'+c.sport || (n.getAttribute('class')||'').indexOf('lbl-limb')>=0); }
    return true;
  };
}
function paint(){
  var hot=hotFor(state.k), q=parts(state.k);
  model.nodes.forEach(function(n){ n.setAttribute('data-hot',hot(n)?'1':'0'); });
  svg.setAttribute('class','tr-svg'+(state.k!=='bot'?' dim':'')+' lv-'+(state.k==='bot'?'bot':q.kind));
  var openB=(q.kind==='branch')?q.id:(q.kind==='cell'?cellOf(q.id).mt:null);
  var showBranchLabels=(q.kind==='limb')?q.id:(openB?model.branches[openB].sport:null);
  Object.keys(model.branches).forEach(function(id){ var B=model.branches[id], on=(id===openB);
    if(B.open!==on){ B.open=on; setPose(B,on); }
    B.twigs.forEach(function(t){ t.setAttribute('class','tw'+(on?' on':'')); });
    B.rl.setAttribute('class','rl'+(on?' on':''));
    B.cells.forEach(function(m){ m.lab.setAttribute('class','t lbl-band'+(on?' on':'')); });
    var bl=B.label, base='t lbl-branch'; bl.setAttribute('class',base+((q.kind==='limb'&&showBranchLabels===B.sport)?' show':''));
  });
  Object.keys(model.cells).forEach(function(id){ var m=model.cells[id], sel=(q.kind==='cell'&&q.id===id); var cls=m.g.getAttribute('class').replace(/ ?\bsel\b/,''); m.g.setAttribute('class',cls+(sel?' sel':'')); });
}
function target(k){
  var q=parts(k);
  if(k==='bot') return withCardRoom({x:0,y:0,w:W,h:H},false);
  if(q.kind==='root'||q.kind==='trunk'){ if(q.kind==='trunk') return withCardRoom(fit([[TX-70,TOP-40],[TX+260,GY+30]],30),true); return withCardRoom({x:0,y:0,w:W,h:H,cx:W/2,cy:H/2},true); }
  if(q.kind==='limb'){ var Lm=model.limbs[q.id], pts=[Lm.p[0],Lm.p[3]]; Lm.branches.forEach(function(b){ pts.push(b.tip); }); return withCardRoom(fit(pts,150),true); }
  var Bm=q.kind==='branch'?model.branches[q.id]:model.branches[cellOf(q.id).mt]; var pts2=[Bm.tip]; Bm.cells.forEach(function(m){ pts2.push([m.op.x,m.op.y]); }); pts2.push(Bm.bp[0]);
  return withCardRoom(fit(pts2,70),true);
}
function go(k,noFly){
  if(k!=='bot'){ var q=parts(k); if((q.kind==='limb'&&!model.limbs[q.id])||(q.kind==='branch'&&!model.branches[q.id])||(q.kind==='cell'&&!TREE.cells[q.id])||(q.kind==='root'&&!model.roots[q.id])) return; }
  state.k=k; paint(); crumb(); renderCard(); if(!noFly) flyTo(target(k));
}
function back(){ if(state.k==='bot') return; go(parentOf(state.k)); }

/* ---------- inspector card ---------- */
function srcTag(id){ var s=TREE.sources[id]; if(!s) return ''; var nm=(s.file||'').split('/').pop().replace(/^\d{8}T\d{4,6}Z_/,'').replace(/\.md$/,'')||id;
  var d=s.date?String(s.date).replace(/^\d{4}-/,'').replace('T',' ').replace(/:\d\dZ$/,'Z'):'no date'; return '<span class="src">'+esc(nm)+' · '+esc(d)+(s.ok?'':' · MISSING')+'</span>'; }
function statusPill(c){ var col={active:'var(--st-active)',logging:'var(--st-logging)',blocked:'var(--st-blocked)',dark:'var(--st-dark)',bud:'var(--st-bud)'}[c.display];
  var h='<span class="pill"><span class="dot" style="background:'+col+'"></span>'+esc(c.display==='bud'?'bud (registered, not built)':c.display)+'</span>';
  if(c.state==='silent') h+='<span class="pill bad">silent</span>'; if(c.state==='degraded') h+='<span class="pill warn">an arm is silent</span>'; if(c.fruit) h+='<span class="pill" style="border-color:var(--good)"><span class="dot" style="background:var(--good)"></span>fruit: wins</span>'; return h; }
function goLink(k,t){ return '<a class="go" data-go="'+esc(k)+'">'+esc(t)+'</a>'; }
function armPills(arms){ var o=''; Object.keys(arms||{}).forEach(function(a){ o+='<span class="pill"><span class="dot" style="background:'+(ARM_COL[a]||'var(--a-nobet)')+'"></span>'+esc(armName(a))+' '+arms[a]+'</span>'; }); return o||'<span class="sub">no router leaves for this cell</span>'; }
function armState(a){ var cls=a.state==='SILENT'?' bad':(a.state==='IDLE'?'':' '); return '<span class="pill'+cls+'" title="'+esc(a.detail)+'">'+esc(a.state.toLowerCase())+' · '+esc(a.name)+'</span>'; }

function cardCell(c){
  var d=c.d6, h='<h3>'+esc(c.mt)+' · '+esc(c.band)+'</h3><div class="sub">cell · '+goLink('branch:'+c.mt,'up to '+model.branches[c.mt].data.label)+'</div>'+statusPill(c);
  h+='<h4>Registry</h4><div>'+esc(c.note||'no registry note')+(c.citing?' <span class="src">'+esc(c.citing)+'</span>':'')+'</div>'+srcTag('registry');
  h+='<h4>Layers passed</h4>'; if(d.passed==null&&!d.wired){ h+='<div class="sub">the d6 read has no word on this cell</div>'; }
  else { h+='<div class="lay">'; for(var i=1;i<=7;i++){ var cls=d.wired||i<=d.passed?'p':(d.blocked_at&&parseInt(d.blocked_at,10)===i?'x':''); h+='<i class="'+cls+'" title="'+esc((TREE.trunk.layers[i-1]||{}).name||'')+'">'+i+'</i>'; } h+='</div>';
    h+=d.wired?'<div>all seven: wired end to end</div>':'<div>stops at layer <b>'+esc(d.blocked_at)+'</b>'+(d.one_short?'; this is the only layer missing':'')+'</div>'; }
  h+=srcTag('d6');
  h+='<h4>Arm per router leaf</h4><div>'+armPills(c.router.arms)+'</div>';
  if(c.router.leaves.length){ h+='<table><tr><th>price bin</th><th>move</th><th>arm</th><th>games</th></tr>'; c.router.leaves.slice(0,14).forEach(function(q){ h+='<tr><td>'+esc(q[0])+'</td><td>'+esc(q[1])+'</td><td><span class="dot" style="display:inline-block;width:7px;height:7px;border-radius:50%;background:'+(ARM_COL[q[2]]||'var(--a-nobet)')+';margin-right:5px"></span>'+esc(armName(q[2]))+(q[4]?' · thin':'')+'</td><td>'+esc(q[5])+'</td></tr>'; }); h+='</table>'; if(c.router.leaves.length>14) h+='<div class="sub">+ '+(c.router.leaves.length-14)+' more leaves</div>'; }
  h+=srcTag('leaf_map')+' <span class="sub">v1 map, frozen</span>';
  h+='<h4>Net per filled contract</h4>';
  if(!c.fills.length){ h+='<div class="sub">no demo fills recorded for this cell</div>'; }
  else { h+='<table><tr><th>arm</th><th>fills · games vs target</th><th>net</th></tr>'; c.fills.forEach(function(r){
      var net=r.judged?(r.net==null?'—':((r.net>=0?'+':'')+(r.net*100).toFixed(1)+'¢ ['+(r.lo*100).toFixed(1)+', '+(r.hi*100).toFixed(1)+']')):'not judged';
      h+='<tr><td>'+esc(armName(r.arm))+'</td><td>'+esc(r.n_fills)+' fills · '+esc(r.n_games)+' of '+esc(r.need_games)+' games</td><td>'+esc(net)+'</td></tr>'; });
    h+='</table><div class="sub">A net and its interval appear only once the cell reaches its judged n.</div>'; }
  h+=srcTag('capacity');
  h+='<h4>Next look</h4>'; if(c.look){ h+='<dl class="kv"><dt>second look</dt><dd>'+esc(c.look.second_look)+'</dd><dt>projected</dt><dd>'+esc(c.look.projected)+'</dd><dt>modal outcome</dt><dd>'+esc(c.look.modal)+'</dd><dt>rows</dt><dd>'+esc(c.look.rows)+'</dd></dl>'; if(c.look.note) h+='<div class="sub">'+esc(c.look.note)+'</div>'; }
  else h+='<div class="sub">no proof-calendar row for this cell</div>';
  h+=srcTag('calendar')+(TREE.sources.calendar.age_h>168?' <span class="pill warn">calendar is '+Math.round(TREE.sources.calendar.age_h/24)+' days old</span>':'');
  if(c.arms_feeding.length){ h+='<h4>Arms feeding it</h4><div>'+c.arms_feeding.map(armState).join('')+'</div>'+srcTag('silent'); }
  return h;
}
function cardBranch(B){
  var h='<h3>'+esc(B.data.label)+'</h3><div class="sub">family · '+goLink('limb:'+B.sport,'up to '+model.limbs[B.sport].data.label)+'</div>';
  h+='<h4>Bands (twigs)</h4><div>'+B.cells.map(function(m){ var c=m.c; return '<a class="go" data-go="cell:'+esc(c.id)+'" style="text-decoration:none"><span class="pill'+(c.state==='silent'?' bad':c.state==='degraded'?' warn':'')+'"><span class="dot" style="background:'+({active:'var(--st-active)',logging:'var(--st-logging)',blocked:'var(--st-blocked)',dark:'var(--st-dark)',bud:'transparent;border:1.5px solid var(--st-bud);box-sizing:border-box'}[c.display])+'"></span>'+esc(c.band)+(c.fruit?' ●':'')+'</span></a>'; }).join('')+'</div>';
  var arms={}; B.cells.forEach(function(m){ var r=m.c.router.arms; Object.keys(r).forEach(function(a){ arms[a]=(arms[a]||0)+r[a]; }); });
  h+='<h4>Arms across its router leaves</h4><div>'+armPills(arms)+'</div>'+srcTag('leaf_map');
  var hy=B.data.hyps||[]; h+='<h4>Hypotheses on this family</h4>';
  if(hy.length){ hy.forEach(function(x){ h+='<div style="margin-bottom:5px"><span class="pill">'+esc(x.status)+'</span> <b style="color:var(--ink)">'+esc(x.id)+'</b><div class="sub">'+esc(x.next||x.claim)+'</div></div>'; }); h+='<div class="sub">matched by the registry row\'s locus text</div>'; }
  else h+='<div class="sub">none matched by locus text</div>';
  return h;
}
function cardLimb(Lm){
  var L=Lm.data, cn=L.counts, h='<h3>'+esc(L.label)+'</h3><div class="sub">limb · '+Lm.branches.length+' families · '+Object.keys(TREE.cells).filter(function(id){ return TREE.cells[id].sport===L.sport; }).length+' cells</div>';
  var sapWord={writing:'sap flowing: arms are writing rows',idle:'idle: nothing expected (out of season or no slate)',silent:'sap stopped: games started but no rows',bud:'nothing built yet',unknown:'no arm read'}[L.sap];
  h+='<div style="margin-bottom:4px"><span class="pill'+(L.sap==='silent'?' bad':'')+'">'+esc(sapWord)+'</span></div>';
  h+='<h4>Cells by status</h4><div>'+['active','logging','blocked','dark','bud'].filter(function(k){ return cn[k]; }).map(function(k){ return '<span class="pill">'+esc(k)+' '+cn[k]+'</span>'; }).join('')+(cn.degraded?'<span class="pill warn">an arm silent '+cn.degraded+'</span>':'')+(cn.silent?'<span class="pill bad">silent '+cn.silent+'</span>':'')+(cn.fruit?'<span class="pill" style="border-color:var(--good)">fruit '+cn.fruit+'</span>':'<span class="pill">fruit 0</span>')+'</div>'+srcTag('registry');
  if(L.arms.length){ h+='<h4>Arms</h4><div>'+L.arms.map(armState).join('')+'</div>'+srcTag('silent'); }
  if(L.fills){ var q=L.fills, line=function(r){ return esc(r.placed)+' placed · '+esc(r.filled)+' filled · per filled contract '+esc(r.e2_gross)+' before fees, '+esc(r.e2_net)+' after (n '+esc(r.e2_n)+')'; }; h+='<h4>Demo orders since the epoch</h4>'; if(q.placed!==undefined){ h+='<div>'+line(q)+'</div>'; } (q.taker||[]).forEach(function(t){ h+='<div>Taker, its own row ('+esc(t.name)+'): '+line(t)+'</div>'; }); h+='<div class="sub">far below any judged n; not a verdict</div>'+srcTag('fills'); }
  h+='<h4>Families</h4><div>'+Lm.branches.map(function(b){ return goLink('branch:'+b.id,b.data.label); }).join(' · ')+'</div>';
  return h;
}
function cardRoot(r){
  var d=r.data, h='<h3>'+esc(d.label)+'</h3><div class="sub">root · data source</div>';
  h+='<span class="pill'+(d.status==='cut'?' bad':d.status==='dormant'?' warn':'')+'">'+esc(d.status)+'</span>';
  h+='<h4>Why</h4><div>'+esc(d.note||'—')+'</div>';
  if(d.last){ h+='<h4>Last delivery</h4><div>'+(d.last.age_h!=null?esc(d.last.age_h)+' h before the probe':'')+(d.last.date?' '+esc(d.last.date):'')+' <span class="src">'+esc(d.last.src||'')+'</span></div>'; }
  h+='<h4>Feeds</h4><div>'+((d.feeds||[]).length?d.feeds.map(function(s){ return model.limbs[s]?goLink('limb:'+s,model.limbs[s].data.label):esc(s); }).join(' · '):'<span class="sub">no limb yet</span>')+'</div>';
  var sid=d.src==='gap_log'?'gap_log':(d.src==='asset_registry'?'asset_registry':'runtime_registry'); h+='<div style="margin-top:8px">'+srcTag(sid)+'</div>';
  return h;
}
function cardTrunk(){
  var T=TREE.trunk, h='<h3>The trunk: seven layers</h3><div class="sub">cells passing each layer, of '+esc(T.registered)+' registered; '+esc(T.wired)+' wired through all seven</div>';
  (T.layers||[]).forEach(function(ly){ var pct=T.registered?100*ly.passing/T.registered:0;
    h+='<div><b style="color:var(--ink)">'+esc(ly.name)+'</b> <span class="src">'+esc(ly.passing)+' / '+esc(T.registered)+'</span><div class="bar"><i style="width:'+pct.toFixed(1)+'%"></i></div><div class="sub">'+Object.keys(ly.by_sport).filter(function(s){ return ly.by_sport[s]; }).map(function(s){ return esc(s+' '+ly.by_sport[s]); }).join(' · ')+(ly.first_blocked?' · '+ly.first_blocked+' cells stop here first':'')+'</div></div>'; });
  return h+srcTag('d6');
}
function cardBot(){
  var t=TREE.totals, bd=t.by_display;
  return '<h3>Everything the bot is</h3><div class="sub">'+esc(t.cells)+' cells · fruit '+esc(t.fruit)+'</div><div>'+['active','logging','blocked','dark','bud'].filter(function(k){ return bd[k]; }).map(function(k){ return '<span class="pill">'+esc(k)+' '+bd[k]+'</span>'; }).join('')+'</div>'+srcTag('registry');
}
function renderCard(){
  var q=parts(state.k), h='';
  if(state.k==='bot'){ cardEl.hidden=true; cardEl.innerHTML=''; return; }
  if(q.kind==='cell') h=cardCell(cellOf(q.id)); else if(q.kind==='branch') h=cardBranch(model.branches[q.id]); else if(q.kind==='limb') h=cardLimb(model.limbs[q.id]);
  else if(q.kind==='root') h=cardRoot(model.roots[q.id]); else if(q.kind==='trunk') h=cardTrunk();
  cardEl.innerHTML='<button class="cl" type="button" data-go="'+esc(parentOf(state.k))+'" aria-label="Close">&times;</button>'+h; cardEl.hidden=false; cardEl.scrollTop=0;
}
cardEl.addEventListener('click',function(e){ var a=e.target.closest?e.target.closest('[data-go]'):null; if(a) go(a.getAttribute('data-go')); });

/* ---------- interaction: click, drag to pan, wheel / pinch zoom, search ---------- */
var drag=null;
svg.addEventListener('pointerdown',function(e){ drag={x:e.clientX,y:e.clientY,cx:cam.x,cy:cam.y,moved:false,id:e.pointerId}; });
svg.addEventListener('pointermove',function(e){ if(!drag) return; var dx=e.clientX-drag.x, dy=e.clientY-drag.y; if(!drag.moved && Math.abs(dx)+Math.abs(dy)<6) return;
  if(!drag.moved){ drag.moved=true; svg.setAttribute('class',svg.getAttribute('class')+' drag'); cancelAnimationFrame(camAnim); try{ svg.setPointerCapture(drag.id); }catch(x){} }
  var k=cam.w/svg.clientWidth; cam.x=drag.cx-dx*k; cam.y=drag.cy-dy*k; applyCam(); });
function endDrag(){ if(drag&&drag.moved){ svg.setAttribute('class',svg.getAttribute('class').replace(' drag','')); } }
svg.addEventListener('pointerup',function(e){ var was=drag; endDrag(); drag=null; if(was&&was.moved) return;
  var t=e.target, k=null; while(t&&t!==svg){ if(t.getAttribute&&t.getAttribute('data-k')){ k=t.getAttribute('data-k'); break; } t=t.parentNode; }
  if(!k||k==='bg'){ back(); return; } go(k); });
svg.addEventListener('pointercancel',function(){ endDrag(); drag=null; });
svg.addEventListener('wheel',function(e){ if(!(e.ctrlKey||e.metaKey)) return; e.preventDefault(); var r=svg.getBoundingClientRect(); zoomBy(Math.exp(-e.deltaY*0.01),(e.clientX-r.left)/r.width,(e.clientY-r.top)/r.height); },{passive:false});
document.getElementById('trBack').addEventListener('click',back);
document.getElementById('trZoomIn').addEventListener('click',function(){ zoomBy(1.35); });
document.getElementById('trZoomOut').addEventListener('click',function(){ zoomBy(1/1.35); });
document.getElementById('trReset').addEventListener('click',function(){ go('bot'); });
document.addEventListener('keydown',function(e){ if(e.key==='Escape' && state.k!=='bot' && document.activeElement!==document.getElementById('trSearch')) back(); });

var inp=document.getElementById('trSearch'), hitsEl=document.getElementById('trHits');
function norm(s){ return String(s).toLowerCase().replace(/[^a-z0-9]+/g,' ').trim(); }
function search(){
  var q=norm(inp.value), ids=Object.keys(TREE.cells), hits=[];
  if(q){ var toks=q.split(' '); ids.forEach(function(id){ var s=norm(id); if(toks.every(function(t){ return s.indexOf(t)>=0; })) hits.push(id); }); }
  Object.keys(model.cells).forEach(function(id){ var g=model.cells[id].g, c=g.getAttribute('class').replace(/ ?\bhit\b/,''); g.setAttribute('class',c+(q&&hits.indexOf(id)>=0?' hit':'')); });
  hitsEl.innerHTML=hits.slice(0,10).map(function(id){ return '<div data-id="'+esc(id)+'">'+esc(id.replace('|',' · '))+'</div>'; }).join('')+(hits.length>10?'<div class="sub" style="padding:4px 9px">+ '+(hits.length-10)+' more</div>':'');
  hitsEl.className='tr-hits'+(hits.length?' on':'');
}
inp.addEventListener('input',search);
inp.addEventListener('keydown',function(e){ if(e.key==='Enter'){ var f1=hitsEl.querySelector('div[data-id]'); if(f1){ go('cell:'+f1.getAttribute('data-id')); hitsEl.className='tr-hits'; } } if(e.key==='Escape'){ inp.value=''; search(); inp.blur(); } });
hitsEl.addEventListener('click',function(e){ var d=e.target.closest?e.target.closest('div[data-id]'):null; if(d){ go('cell:'+d.getAttribute('data-id')); hitsEl.className='tr-hits'; } });
document.addEventListener('click',function(e){ if(!e.target.closest || !e.target.closest('.tr-find')) hitsEl.className='tr-hits'; });

/* ---------- problems, legend, sources ---------- */
var pr=document.getElementById('trProblems'), ph='';
(TREE.problems||[]).forEach(function(p){ ph+='<span class="tp'+(p.kind==='cut_root'?' cut':'')+'" title="'+esc(p.detail||'')+'">'+esc(p.text)+'</span>'; });
pr.innerHTML=ph||'<span class="tp fine">nothing broken in the files this tree reads</span>';
function sw(inner){ return '<svg viewBox="0 0 22 14">'+inner+'</svg>'; }
function lf(cls,extra){ return sw('<g transform="translate(1,7) scale(.95)" class="tr-svg"><g class="lf '+cls+'"><path d="'+LEAF+'" class="bl" '+(extra||'')+'/></g></g>'); }
var arms=['RIDE','FADE','MODEL_FADE','MOMENTUM','POT_OF_GOLD','NO_BET'];
document.getElementById('trLegend').innerHTML=
  '<span>'+lf('st-active')+'active</span><span>'+lf('st-logging')+'logging (shadow)</span><span>'+lf('st-blocked')+'blocked</span><span>'+lf('st-dark')+'dark</span>'+
  '<span>'+sw('<circle cx="11" cy="7" r="4.2" fill="none" stroke="var(--st-bud)" stroke-width="1.6"/>')+'bud: registered, not built</span>'+
  '<span>'+sw('<g transform="translate(1,4) rotate(70)"><path d="'+LEAF+'" fill="var(--st-logging)" stroke="var(--warn)" stroke-width="1.6" opacity=".5"/></g>')+'drooping, faded: its arm is silent</span>'+
  '<span>'+sw('<circle cx="11" cy="7" r="6" fill="var(--good)"/>')+'fruit: a cell whose pre-registered test says it wins ('+esc(TREE.totals.fruit)+' today)</span>'+
  arms.map(function(a){ return '<span>'+sw('<circle cx="11" cy="7" r="3.4" fill="'+ARM_COL[a]+'"/>')+esc(armName(a))+'</span>'; }).join('')+
  '<span>'+sw('<path d="M2 7 H20" stroke="var(--sap)" stroke-width="2.4" stroke-dasharray="1 5" stroke-linecap="round"/>')+'sap: rows are being written</span>'+
  '<span>'+sw('<path d="M2 7 H9 M13 7 H20" stroke="var(--crit)" stroke-width="2.4"/>')+'severed root: the source is cut</span>';
var sh='';
Object.keys(TREE.sources).forEach(function(id){ var s=TREE.sources[id]; sh+=esc(id)+': '+esc(s.file||'MISSING')+(s.date?' · '+esc(s.date):'')+(s.age_h!=null?' · '+esc(s.age_h)+' h old at build':'')+'<br>'; });
document.getElementById('trSrc').innerHTML='Built '+esc(TREE.built)+' from:<br>'+sh;
head.textContent=TREE.totals.cells+' cells · '+(TREE.totals.by_display.logging||0)+' logging · '+(TREE.totals.by_display.bud||0)+' buds · fruit '+TREE.totals.fruit;

paint(); crumb(); applyCam();
if(window.location.hash.indexOf('#tree=')===0){ go('cell:'+decodeURIComponent(window.location.hash.slice(6))); }
})();

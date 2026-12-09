import re, os, io, base64, json
from PIL import Image, ImageFilter
SRC='/downloads/Semester-I/index.html'
OUT=os.environ.get('OUT','/downloads/doom2/index.html')
os.makedirs(os.path.dirname(OUT),exist_ok=True)

# ---------- background photo: same treatment as the published one ----------
PHOTO_SRC='/downloads/bg2-src.jpg'
AR=0.5627; LONG=2160; Q=75; BLUR=18.4
def photo():
    im=Image.open(PHOTO_SRC).convert('RGB'); w,h=im.size
    if w/h > AR:                      # too wide -> crop width
        tw=int(h*AR); l=(w-tw)//2; im=im.crop((l,0,l+tw,h))
    else:                             # too tall -> crop height, keep the throne
        th=int(w/AR); t=int((h-th)*0.46); im=im.crop((0,t,w,t+th))
    im=im.resize((int(round(LONG*AR)),LONG),Image.LANCZOS)
    im=im.filter(ImageFilter.GaussianBlur(BLUR))
    b=io.BytesIO(); im.save(b,'JPEG',quality=Q,optimize=True,progressive=True,subsampling=0)
    return base64.b64encode(b.getvalue()).decode(), len(b.getvalue()), im.size
PB64,PBYTES,PSIZE=photo()
print('photo',PSIZE,PBYTES,'bytes ->',len(PB64),'b64')

s=open(SRC).read()
s=s.replace('<h1 class="mt">Study Tracker</h1>','<h1 class="mt" aria-label="Study Tracker"><span class="wmk" aria-hidden="true"></span><span class="wmt" aria-hidden="true">Tracker</span></h1>')
assert 'class="wmk"' in s, 'lockup not injected'
assert s.count("function paint(){\n  document.querySelectorAll('.sc').forEach(function(sc){\n    var pb=sc.querySelector('.pb'),f=sc.querySelector('.pb i');\n    if(!pb||!f)return;\n    var m=pb.querySelector('.hmk');\n    if(!m){m=document.createElement('span');m.className='hmk';m.innerHTML=HELM;pb.appendChild(m)}\n    var w=parseFloat(f.style.width||'0')||0;\n    m.classList.toggle('off',w<=0);\n    m.style.left=Math.max(0,Math.min(100,w))+'%';\n  });\n}")==1, 'paint body not found'
s=s.replace("function paint(){\n  document.querySelectorAll('.sc').forEach(function(sc){\n    var pb=sc.querySelector('.pb'),f=sc.querySelector('.pb i');\n    if(!pb||!f)return;\n    var m=pb.querySelector('.hmk');\n    if(!m){m=document.createElement('span');m.className='hmk';m.innerHTML=HELM;pb.appendChild(m)}\n    var w=parseFloat(f.style.width||'0')||0;\n    m.classList.toggle('off',w<=0);\n    m.style.left=Math.max(0,Math.min(100,w))+'%';\n  });\n}",'function paint(){/* bar-tip marker removed: the bar is just the bar and its fill */}')
assert "className='hmk'" not in s, 'marker still created'
s=re.sub(r'\.hmk[^{}]*\{[^}]*\}', '', s)
assert 'hmk' not in s, 'hmk remnants'
# swap the embedded photo
m=re.search(r'(#bg \.photo\{[^}]*url\("data:image/jpeg;base64,)([A-Za-z0-9+/=]+)(")', s)
assert m, 'photo url not found'
s=s[:m.start(2)]+PB64+s[m.end(2):]
# theme colours
s=s.replace('content="#eef2e6" media="(prefers-color-scheme:light)"','content="#dfe5e1" media="(prefers-color-scheme:light)"')
s=s.replace('content="#050a08" media="(prefers-color-scheme:dark)"','content="#040a07" media="(prefers-color-scheme:dark)"')

# mask svg and marker are gone: the bar is just the bar and its fill
# ---------- Doom skin ----------
SUBJ=[('Anatomy',    '#0a3f2a','#2fa86a','#a8d8bf'),
      ('Embryology',  '#0a3f2a','#23a98c','#96d8c8'),
      ('Physiology',  '#0a3f2a','#2aa5a0','#9ad6d4'),
      ('Histology',   '#0a3f2a','#4f9e63','#b3d3a8'),
      ('Biochemistry','#0a3f2a','#6f9a45','#c8cf96'),
      ('Genetics',    '#0a3f2a','#8f9450','#cfd0a2'),
      ('PCM',         '#0a3f2a','#7f8f8c','#cdd6d3')]
INK=[('Anatomy','#3fd08f','#0c3a29'),('Embryology','#33cfa8','#0a3a31'),
     ('Physiology','#3fc4bd','#0b3836'),('Histology','#78cc92','#153a26'),
     ('Biochemistry','#a8cf78','#263a18'),('Genetics','#c2c07a','#33351a'),
     ('PCM','#c3cdca','#2a3230')]
bars="\n".join('[data-s="%s"]{--b1:%s;--b2:%s;--b3:%s}'%t for t in SUBJ)
inks="\n".join('[data-s="%s"]{--ink:%s;--shd:%s}'%t for t in INK)
inks_light="\n".join('[data-s="%s"]{--ink:%s;--shd:%s}'%(n,{'#3fd08f':'#0d4a30','#33cfa8':'#0b4539','#3fc4bd':'#0a4340','#78cc92':'#1b4a2c','#a8cf78':'#2e4018','#c2c07a':'#393917','#c3cdca':'#2c3432'}[i],{'#0c3a29':'#bcd9cb','#0a3a31':'#b6d8d0','#0b3836':'#b4d8d6','#153a26':'#c3d9c8','#263a18':'#d3dcc0','#33351a':'#dcdcc4','#2a3230':'#d2d8d6'}[j]) for n,i,j in INK)

CSS = """
/* ================= DOOM SKIN (local) ================= */
""" + bars + """
""" + inks + """
:root{
 --iron1:#e6ece9;--iron2:#b3bfbb;--iron3:#798683;--iron4:#39423f;
 --gold:#b3bfbb;--gold2:#7f8b88;--tick:rgba(180,198,190,.32);
 --em:#2fa86a;--em2:#5ad79c;
}
@media(prefers-color-scheme:dark){
 :root{
  --bg:#040a07;--fg:#e9efea;--mut:#95a49b;
  --card:rgba(12,23,18,.80);--card2:rgba(16,29,23,.86);
  --line:rgba(176,196,186,.18);--line2:rgba(176,196,186,.08);--chip:#101d17;
  --glass:rgba(7,17,13,.52);--glass2:rgba(24,42,34,.34);
  --hair:rgba(170,188,178,.26);--hair2:rgba(170,188,178,.13);
  --inner:rgba(230,240,235,.15);
  --shadow:0 22px 48px -26px rgba(0,0,0,.92);
  --track:rgba(2,7,5,.80);--trackEdge:rgba(150,170,160,.34);
 }
 """ + inks + """
}
@media(prefers-color-scheme:light){
 :root{--bg:#dfe5e1;--fg:#111a16;--mut:#46534c;--chip:#eef1ee;
  --card:rgba(255,255,255,.62);--card2:rgba(255,255,255,.72);
  --line:rgba(30,50,40,.16);--hair:rgba(40,64,52,.22);--inner:rgba(255,255,255,.9);
  --track:rgba(20,50,36,.16);--trackEdge:rgba(60,90,74,.40);--tick:rgba(50,80,64,.28);}
 """ + inks_light + """
}
body{background:var(--bg);color:var(--fg)}
/* ---------- backdrop: keep the photo, Latverian scrim ---------- */
#bg{background:#040a07}
#bg .base{background:radial-gradient(120% 80% at 50% 8%,#0b2018 0%,#050f0b 55%,#030806 100%)}
#bg .photo{opacity:1;filter:saturate(1.10) brightness(1.08) contrast(1.02)}
#bg .wash{background:linear-gradient(180deg,rgba(2,8,5,0) 27%,rgba(2,8,5,.40) 39%,rgba(2,8,5,.40) 55%,rgba(2,8,5,0) 67%),linear-gradient(180deg,rgba(2,8,5,.50) 0%,rgba(3,10,7,.25) 14%,rgba(3,10,7,.15) 46%,rgba(2,8,5,.34) 82%,rgba(1,5,4,.66) 100%)}
#bg .vig{background:radial-gradient(120% 92% at 50% 50%,transparent 22%,rgba(1,6,4,.20) 58%,rgba(1,5,3,.54) 100%)}
@media(prefers-color-scheme:light){
 #bg{background:#dfe5e1}
 #bg .base{background:radial-gradient(120% 80% at 50% 8%,#f2f5f1 0%,#e2e8e3 56%,#cfd8d2 100%)}
 #bg .photo{opacity:1;filter:saturate(.72) brightness(1.30) contrast(.90)}
 #bg .wash{background:linear-gradient(180deg,rgba(244,247,243,.88) 0%,rgba(240,245,240,.62) 16%,rgba(238,244,238,.50) 52%,rgba(232,239,232,.66) 84%,rgba(226,234,227,.88) 100%)}
 #bg .vig{background:radial-gradient(120% 92% at 50% 52%,transparent 22%,rgba(120,140,128,.14) 58%,rgba(90,112,98,.28) 100%)}
}
/* ---------- cards: iron plate + rivets ---------- */
.sc{background:linear-gradient(180deg,var(--glass2),var(--glass));border:1px solid var(--hair);
 box-shadow:inset 0 1px 0 var(--inner),inset 0 -1px 0 rgba(0,0,0,.55),var(--shadow)}
.sc::after{content:"";position:absolute;inset:0;border-radius:inherit;pointer-events:none;z-index:2;
 background-image:
  radial-gradient(circle at 10px 10px,rgba(226,238,232,.55) 0 1px,rgba(0,0,0,.6) 1.5px,transparent 2.6px),
  radial-gradient(circle at calc(100% - 10px) 10px,rgba(226,238,232,.55) 0 1px,rgba(0,0,0,.6) 1.5px,transparent 2.6px),
  radial-gradient(circle at 10px calc(100% - 10px),rgba(226,238,232,.45) 0 1px,rgba(0,0,0,.6) 1.5px,transparent 2.6px),
  radial-gradient(circle at calc(100% - 10px) calc(100% - 10px),rgba(226,238,232,.45) 0 1px,rgba(0,0,0,.6) 1.5px,transparent 2.6px),
  repeating-linear-gradient(90deg,rgba(255,255,255,.028) 0 1px,transparent 1px 3px);
 opacity:.75}
@media(prefers-color-scheme:light){.sc::after{opacity:.5;
 background-image:
  radial-gradient(circle at 10px 10px,rgba(90,110,98,.55) 0 1px,rgba(255,255,255,.9) 1.5px,transparent 2.6px),
  radial-gradient(circle at calc(100% - 10px) 10px,rgba(90,110,98,.55) 0 1px,rgba(255,255,255,.9) 1.5px,transparent 2.6px),
  radial-gradient(circle at 10px calc(100% - 10px),rgba(90,110,98,.45) 0 1px,rgba(255,255,255,.9) 1.5px,transparent 2.6px),
  radial-gradient(circle at calc(100% - 10px) calc(100% - 10px),rgba(90,110,98,.45) 0 1px,rgba(255,255,255,.9) 1.5px,transparent 2.6px),
  repeating-linear-gradient(90deg,rgba(0,0,0,.03) 0 1px,transparent 1px 3px)}}
.sh{background:linear-gradient(180deg,rgba(47,168,106,.10),rgba(47,168,106,.01));border-bottom:1px solid rgba(170,188,178,.10)}
.sh b{letter-spacing:.02em}
/* ---------- bars: steel channel, green core ---------- */
.pb{height:8px;border-radius:3px;background:linear-gradient(180deg,#1a2422,#0a1210);
 box-shadow:inset 0 0 0 1px rgba(160,180,170,.30),inset 0 1px 0 rgba(0,0,0,.6),inset 0 -1px 0 rgba(255,255,255,.05)}
.pb i{border-radius:2px;background-image:linear-gradient(90deg,var(--b1) 0%,var(--b2) 58%,var(--b3) 100%);
 box-shadow:0 0 8px color-mix(in srgb,var(--b2) 40%,transparent),inset 0 1px 0 rgba(255,255,255,.35),inset 0 -1px 0 rgba(0,0,0,.35),inset -2px 0 0 rgba(226,238,232,.9)}
.pb::after{content:"";position:absolute;inset:0;border-radius:3px;pointer-events:none;
 background-image:linear-gradient(90deg,var(--tick),var(--tick)),linear-gradient(90deg,var(--tick),var(--tick)),linear-gradient(90deg,var(--tick),var(--tick));
 background-size:1px 100%;background-position:25% 0,50% 0,75% 0;background-repeat:no-repeat}
/* ---------- bar tip: no marker, the fill end is the end ---------- */
/* ---------- hero: iron plate, gothic arch ---------- */
.hero{background:radial-gradient(120% 150% at 50% -10%,#16332a 0%,#0b1e18 46%,#050d0a 100%);
 border:1px solid rgba(170,188,178,.24);
 box-shadow:0 18px 44px -18px rgba(0,0,0,.9),inset 0 1px 0 rgba(255,255,255,.10),inset 0 0 0 1px rgba(0,0,0,.35)}
.hero:before{background:radial-gradient(58% 88% at 92% 116%,rgba(47,168,106,.16),transparent 72%),radial-gradient(62% 92% at 2% 112%,rgba(28,107,70,.24),transparent 72%)}
.hero:after{opacity:.45;
 background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 200 120' fill='none' stroke='%23cfe0d6' stroke-width='2' stroke-linecap='square'><path d='M40 118V54c0-26 26-42 60-42s60 16 60 42v64' stroke-opacity='.70'/><path d='M100 12v106' stroke-opacity='.45'/><path d='M56 118V58c0-20 19-32 44-32s44 12 44 32v60' stroke-opacity='.22'/></svg>") center 44%/78% no-repeat}
/* ---------- type ---------- */
h1.mt{display:flex;flex-direction:column;align-items:flex-end;gap:6px;flex:0 0 auto;padding:0;margin:0;
 font-size:0;line-height:0;color:transparent;overflow:visible}
h1.mt .wmk{display:block;width:120px;height:48px;background-image:var(--wm);background-size:contain;
 background-position:left center;background-repeat:no-repeat;filter:drop-shadow(0 1px 1px rgba(0,0,0,.55))}
h1.mt .wmt{display:block;width:80%;text-align:center;font-family:ui-sans-serif,system-ui,-apple-system,sans-serif;
 font-size:8px;line-height:1;font-weight:800;letter-spacing:.34em;text-indent:.34em;text-transform:uppercase;
 color:#5ada9c;padding:3.5px 0 3px;border-top:1px solid rgba(228,240,234,.74);border-bottom:1px solid rgba(228,240,234,.74)}
.hft span{letter-spacing:.18em}
.sc .sh b{font-family:"Cinzel Decorative","Avengeance Heroic",serif}
/* ---------- rows ---------- */
.n{background:rgba(180,200,190,.10);border:1px solid rgba(170,188,178,.20);border-radius:4px;color:#d3dcd8}
.r{border-top:1px solid rgba(170,188,178,.12)}
.sc.done .dn{color:#cfd8d4;font-size:9px;letter-spacing:.18em;padding:2px 6px 1px;border:1px solid rgba(200,214,208,.5);
 border-radius:2px;transform:rotate(-6deg);background:rgba(8,18,14,.45)}
.sc.done .chev{opacity:.45;border-color:rgba(190,205,198,.5)}
/* ---------- controls: iron ---------- */
.ft button,.em button{background:linear-gradient(180deg,#2a3431,#141b19);border:1px solid rgba(170,188,178,.30);color:#d6dfdb;
 box-shadow:inset 0 1px 0 rgba(255,255,255,.12),inset 0 -1px 0 rgba(0,0,0,.6),0 1px 2px rgba(0,0,0,.45);
 letter-spacing:.08em;text-transform:uppercase;font-size:11px;font-weight:800}
.q{background:rgba(8,18,14,.62);border:1px solid rgba(170,188,178,.26);color:var(--fg)}
.sw span{color:#f0f6f2;text-shadow:0 1px 2px rgba(0,0,0,.55)}
.sw input{border-radius:4px;background:linear-gradient(180deg,#0d1613,#050b09);border:1px solid rgba(170,188,178,.32);
 box-shadow:inset 0 0 0 1px rgba(0,0,0,.55)}
.sw input:after{border-radius:2px;background:linear-gradient(180deg,#c9d3cf,#78847f);box-shadow:0 1px 2px rgba(0,0,0,.55)}
.sw input:checked{background:linear-gradient(180deg,#1c6b46,#0d3b28);border-color:#5ad79c}
.sw input:checked:after{background:linear-gradient(180deg,#e2fbef,#5ad79c);box-shadow:0 0 6px rgba(90,215,156,.55)}
@media(prefers-color-scheme:light){
 .ft button,.em button{background:linear-gradient(180deg,#f2f5f2,#dfe5e1);border-color:rgba(40,64,52,.28);color:#16211c}
 .q{background:rgba(255,255,255,.72);border-color:rgba(40,64,52,.22)}
 .n{background:rgba(30,60,44,.10);border-color:rgba(40,64,52,.20);color:#17251d}
 .sc.done .dn{color:#2a3a32;border-color:rgba(50,74,60,.45);background:rgba(255,255,255,.5)}
 .sw input{background:linear-gradient(180deg,#e6ebe7,#d2dad5);border-color:rgba(40,64,52,.28)}
 .sw input:checked{background:linear-gradient(180deg,#1f7a4f,#12583a);border-color:#1f7a4f}
 .hero{background:radial-gradient(120% 150% at 50% -10%,#f4f7f4 0%,#e6ebe7 46%,#d5ddd7 100%);border-color:rgba(40,64,52,.22)}
 h1.mt{color:#16241c;text-shadow:0 -1px 0 rgba(255,255,255,.85),2px 2px 0 var(--shd),0 0 14px rgba(31,122,79,.14)}
 .pb{background:linear-gradient(180deg,#cfd8d2,#b9c4bd);box-shadow:inset 0 0 0 1px rgba(60,90,74,.28)}
}

/* ================= TITLE + ARMOUR LIGHT + SMALL SCREEN ================= */
:root{--wm:url("data:image/png;base64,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" )}

@media(prefers-color-scheme:light){
 body,#bg{background:#a5b3ac}
 #bg .base{background:radial-gradient(120% 80% at 50% 8%,#e8ece9 0%,#cbd4d0 58%,#aeb9b4 100%)}
 #bg .photo{opacity:.38;filter:saturate(.20) brightness(.84) contrast(1.10)}
 #bg .wash{background:linear-gradient(180deg,rgba(208,216,212,.88) 0%,rgba(201,210,205,.72) 16%,rgba(198,207,202,.64) 52%,rgba(189,199,193,.76) 84%,rgba(174,186,179,.92) 100%)}
 #bg .vig{background:radial-gradient(120% 92% at 50% 52%,transparent 22%,rgba(90,104,96,.20) 58%,rgba(58,74,66,.38) 100%)}
 .sc{background:linear-gradient(180deg,#f8fbf9 0%,#d8e5de 34%,#9db2a7 100%);border:1px solid #4e5c56;
  box-shadow:inset 0 1px 0 rgba(255,255,255,.95),inset 0 -2px 0 rgba(90,106,98,.35),0 14px 26px -18px rgba(26,44,36,.55)}
 .sc::after{opacity:1}
 .sh{background:linear-gradient(180deg,rgba(255,255,255,.58),rgba(132,166,148,.62));border-bottom:1px solid rgba(18,50,36,.46)}
 .hero{background:linear-gradient(180deg,#fbfdfc 0%,#d4e2da 40%,#93a89d 100%);border:1px solid #4e5c56;
  box-shadow:inset 0 1px 0 rgba(255,255,255,.95),inset 0 -2px 0 rgba(90,106,98,.32),0 18px 34px -22px rgba(26,44,36,.55)}
 .hero:after{opacity:.26}
 .pb{background:linear-gradient(180deg,#aeb9b3,#8b9791);box-shadow:inset 0 0 0 1px rgba(40,64,52,.42),inset 0 1px 0 rgba(255,255,255,.5)}
 .n{background:linear-gradient(180deg,#f8faf9,#c9d3ce);border-color:#68766f;color:#12241b;box-shadow:inset 0 1px 0 rgba(255,255,255,.9)}
 .ft button,.em button{background:linear-gradient(180deg,#f6f8f6,#c6cfca);border:1px solid #6d7b75;color:#0f2418;
  box-shadow:inset 0 1px 0 rgba(255,255,255,.95),inset 0 -2px 0 rgba(80,96,88,.35),0 2px 3px rgba(26,44,36,.22)}
 .q{background:linear-gradient(180deg,#ffffff,#e8eeea);border:1px solid #7e8c85;color:#101d16;box-shadow:inset 0 1px 2px rgba(40,64,52,.18)}
 .sw input{background:linear-gradient(180deg,#cdd6d1,#9daba4);border:1px solid #5b6963}
 .sw span{color:#0f2018}
 .gt{color:#0d1e16;text-shadow:0 1px 0 rgba(255,255,255,.55)}
 .nm{color:#0d1e16;border-bottom-color:rgba(18,50,36,.45)}
 .hft{color:#173026}
 .sw input:checked{background:linear-gradient(180deg,#1f7a4f,#0f4a2e);border-color:#0d3f28}
 .sc.done .dn{color:#0f3d29;border-color:rgba(20,70,48,.55);background:rgba(255,255,255,.6)}
 .r{border-top:1px solid rgba(40,64,52,.16)}
 h1.mt{background:linear-gradient(180deg,#1c362e,#0a1712);padding:7px 10px 8px;border:1px solid #4e5c56;
  border-radius:7px;box-shadow:inset 0 1px 0 rgba(255,255,255,.16),0 3px 8px rgba(18,34,26,.35)}
 h1.mt .wmt{color:#6ee7ac;border-top-color:rgba(226,240,232,.72);border-bottom-color:rgba(226,240,232,.72)}
 .hmk{filter:drop-shadow(0 1px 1px rgba(12,40,28,.5))}
}

/* ---------- subject headings: heavy serif, engraved silver ---------- */
@font-face{font-family:"DoomHead";font-style:normal;font-weight:700;font-display:swap;
 src:url(data:font/woff2;base64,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) format("woff2")}
.sc .sh b{
 font-family:"DoomHead","DejaVu Serif",serif;font-weight:700;letter-spacing:0;
 color:transparent;
 background-image:linear-gradient(180deg,#ffffff 0%,#fafdfb 28%,#e9f1ee 62%,#d5ded9 100%);
 -webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;
 -webkit-text-stroke:0;
 text-shadow:none;
 filter:drop-shadow(0 1px 0 rgba(0,0,0,.9)) drop-shadow(0 1px 2px rgba(0,0,0,.45));
}
@media(prefers-color-scheme:light){
 .sc .sh b{
  background-image:linear-gradient(180deg,#ffffff 0%,#e4ece8 8%,#9daba5 25%,#75847e 53%,#56645e 84%,#4d5b55 100%);
  -webkit-text-stroke:0;
  text-shadow:none;
  filter:drop-shadow(0 1px 0 rgba(8,26,18,.72)) drop-shadow(0 1px 1.5px rgba(8,26,18,.34));
 }
}
/* hero + subject progress bars: green into silver, one metal across the page */
@media(prefers-color-scheme:dark){
.hpct{background:linear-gradient(98deg,#1fbd77 0%,#9ae0b4 42%,#8b9490 86%,#6d7874 100%);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent}
@supports not ((-webkit-background-clip:text) or (background-clip:text)){.hpct{color:#8b9490;-webkit-text-fill-color:#8b9490;background:none}}
.hb i:after{display:none}
}
.hb i{background:linear-gradient(90deg,#0a6b46 0%,#17a86a 32%,#3fbd88 50%,#6b7672 68%,#8b9490 85%,#76817d 94%,#5f6a66 100%);
 box-shadow:0 0 12px rgba(31,189,119,.40),0 0 22px rgba(139,148,144,.14),inset -2px 0 0 rgba(139,148,144,.55)}
.sbl i{background:linear-gradient(90deg,#0a6b46 0%,#17a86a 38%,#3fbd88 54%,#6b7672 72%,#8b9490 88%,#5f6a66 100%)}
@media(prefers-color-scheme:light){
 .hb i{background:linear-gradient(90deg,#0a6b46 0%,#17a86a 34%,#3fae86 52%,#7f9a8e 74%,#9fb0a8 88%,#bcc9c3 100%);
  box-shadow:0 0 10px rgba(31,189,119,.30),inset -2px 0 0 rgba(110,128,120,.9)}
 .sbl i{background:linear-gradient(90deg,#0a6b46 0%,#17a86a 40%,#3fae86 58%,#7f9a8e 76%,#9fb0a8 90%,#bcc9c3 100%)}
}
/* heading fit: the heavy serif runs wide, so give the title column room and cap the size */
.sc .sh{--shfs:clamp(13px,4vw,15.6px);grid-template-columns:10.2em minmax(0,1fr) 2.95em auto;column-gap:10px}
.sc .sh b{width:10.2em;letter-spacing:0}
@media(max-width:380px){
 .top{gap:14px}
 .gt{font-size:12px;letter-spacing:0;flex:1 1 auto;padding-left:8px}
}
@media(max-width:359.98px){
 .top{gap:18px}
 .gt{font-size:11px;padding-left:6px}
}
@media(max-width:359.98px){
 .hst{flex-wrap:nowrap;gap:6px;font-size:9.5px;letter-spacing:.03em}
 .hst .hs{display:none!important}
 .hst .gd,.hst .gm{padding:2px 7px}
 .hst .gm{margin-right:5px;gap:2px}
 .hst .gm i{width:10px}
 #strk{min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
}
@media(max-width:339.98px){
 .sc::after{opacity:0;background-image:none}
 .sc{border-color:var(--hair);box-shadow:inset 0 1px 0 var(--inner),var(--shadow)}
}

/* ---------- per-subject tinted glass: one hue per section, frost kept ---------- */
[data-s="Anatomy"]{--t:#ef4444}
[data-s="Embryology"]{--t:#d946ef}
[data-s="Physiology"]{--t:#60a5fa}
[data-s="Histology"]{--t:#fbbf24}
[data-s="Biochemistry"]{--t:#4ade80}
[data-s="Genetics"]{--t:#fb923c}
[data-s="PCM"]{--t:#94a3b8}
.sc{
 background-image:
  linear-gradient(180deg,color-mix(in srgb,var(--t) 11%,transparent) 0%,color-mix(in srgb,var(--t) 4%,transparent) 44%,color-mix(in srgb,var(--t) 7%,transparent) 100%),
  linear-gradient(180deg,var(--glass2),var(--glass));
 border-color:color-mix(in srgb,var(--t) 32%,var(--hair))}
.sc .sh{
 background-image:linear-gradient(180deg,color-mix(in srgb,var(--t) 27%,transparent),color-mix(in srgb,var(--t) 8%,transparent));
 border-bottom-color:color-mix(in srgb,var(--t) 32%,rgba(170,188,178,.10))}
.pb i{background-image:linear-gradient(90deg,color-mix(in srgb,var(--t) 50%,#05100a) 0%,color-mix(in srgb,var(--t) 92%,#0d2a1c) 36%,color-mix(in srgb,var(--t) 52%,#5f6a66) 58%,#8b9490 76%,#78837f 89%,#5f6a66 100%);

}
@media(prefers-color-scheme:dark){.pb i{
 box-shadow:0 0 8px color-mix(in srgb,var(--t) 40%,transparent),inset 0 1px 0 rgba(255,255,255,.18),inset 0 -1px 0 rgba(0,0,0,.40),inset -2px 0 0 rgba(139,148,144,.85)}
.tk circle{stroke:color-mix(in srgb,var(--t) 45%,rgba(201,168,80,.55))}
.tk input:checked~svg circle{fill:color-mix(in srgb,var(--t) 78%,#08160f);stroke:color-mix(in srgb,var(--t) 45%,#ffffff)}
.sc .row .n{border-color:color-mix(in srgb,var(--t) 46%,rgba(170,188,178,.20));background:color-mix(in srgb,var(--t) 14%,rgba(180,200,190,.10));color:color-mix(in srgb,var(--t) 52%,var(--fg))}
.sc .row.d .n{border-color:color-mix(in srgb,var(--t) 52%,rgba(170,188,178,.22));background:color-mix(in srgb,var(--t) 24%,rgba(180,200,190,.12));color:color-mix(in srgb,var(--t) 58%,var(--fg))}
.sc .r{border-top-color:color-mix(in srgb,var(--t) 15%,rgba(170,188,178,.12))}
.sc .r.d .t{color:#9caaa1}
@media(prefers-color-scheme:light){
 [data-s="Anatomy"]{--t:#b91c1c}
 [data-s="Embryology"]{--t:#a21caf}
 [data-s="Physiology"]{--t:#1d4ed8}
 [data-s="Histology"]{--t:#a16207}
 [data-s="Biochemistry"]{--t:#14713a}
 [data-s="Genetics"]{--t:#c2410c}
 [data-s="PCM"]{--t:#475569}
 .sc{
  background-image:
   linear-gradient(180deg,color-mix(in srgb,var(--t) 14%,transparent) 0%,color-mix(in srgb,var(--t) 5%,transparent) 44%,color-mix(in srgb,var(--t) 9%,transparent) 100%),
   linear-gradient(180deg,var(--glass2),var(--glass));
  border-color:color-mix(in srgb,var(--t) 28%,var(--hair))}
 .sc .sh{background-image:linear-gradient(180deg,color-mix(in srgb,var(--t) 25%,transparent),color-mix(in srgb,var(--t) 7%,transparent))}
 .pb i{background-image:linear-gradient(90deg,color-mix(in srgb,var(--t) 70%,#0a1a12) 0%,var(--t) 38%,color-mix(in srgb,var(--t) 55%,#75837d) 58%,#b3c0bb 76%,#e2e9e6 90%,#ffffff 100%)}
 .tk input:checked~svg circle{fill:var(--t);stroke:color-mix(in srgb,var(--t) 40%,#ffffff)}
 .sc .row .n{border-color:color-mix(in srgb,var(--t) 40%,rgba(40,64,52,.20));background:color-mix(in srgb,var(--t) 10%,rgba(255,255,255,.55));color:color-mix(in srgb,var(--t) 62%,var(--fg))}
 .sc .row.d .n{border-color:color-mix(in srgb,var(--t) 46%,rgba(40,64,52,.24));background:color-mix(in srgb,var(--t) 18%,rgba(255,255,255,.5));color:color-mix(in srgb,var(--t) 66%,var(--fg))}
 .sc .r{border-top-color:color-mix(in srgb,var(--t) 14%,rgba(40,64,52,.16))}
 .sc .r.d .t{color:#3c4842}
}

"""
s=re.sub(r"var HELM='[\s\S]*?';", '', s, count=1)
assert 'hmk' not in s and 'HELM' not in s, 'marker remnants'
i=s.rfind('</style>')
s=s[:i]+CSS+s[i:]
open(OUT,'w').write(s)
print('wrote',OUT,len(s))

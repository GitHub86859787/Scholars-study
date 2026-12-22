import os
f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../history.html'); s=open(f,encoding='utf8').read()
def r(a,b):
    global s; assert s.count(a)==1,(a[:70],s.count(a)); s=s.replace(a,b)
r("""    var rect = container.parentElement.getBoundingClientRect();
    var maxX = rect.width*(scale-1)/2;
    var maxY = rect.height*(scale-1)/2;
""","""    // 按地图本身的大小算，不能把地图拖出屏幕露出黑底
    var stage = container.parentElement, img = document.getElementById('map-image');
    var maxX = Math.max(0, (img.offsetWidth*scale - stage.clientWidth)/2);
    var maxY = Math.max(0, (img.offsetHeight*scale - stage.clientHeight)/2);
""")
r("""  function applyTransform() {
    if(!container) return; // init() 会在 setup() 之前调用 setEra，此时还没有容器
    container.style.transform = 'translate('+posX+'px,'+posY+'px) scale('+scale+')';
    updateMapDetail(scale);
  }
""","""  var frame = 0, drawnScale = 0;
  function applyTransform() {
    if(!container || frame) return; // init() 会在 setup() 之前调用 setEra，此时还没有容器
    frame = requestAnimationFrame(function() { // 每帧最多画一次；只拖动时不必重算文字
      frame = 0;
      container.style.transform = 'translate('+posX+'px,'+posY+'px) scale('+scale+')';
      if(scale !== drawnScale) { drawnScale = scale; updateMapDetail(scale); }
    });
  }
  // 转屏或改变窗口大小后，重新收回到边界内
  window.addEventListener('resize', function() { if(container) { clampPos(); drawnScale = 0; applyTransform(); } });
""")
r("scale=1; posX=0; posY=0; _origSetEra(id); applyTransform(); };","scale=1; posX=0; posY=0; _origSetEra(id); drawnScale=0; applyTransform(); };")
r("  transition: transform 0.1s linear;\n","")
r("  transition: opacity 0.9s cubic-bezier(0.4,0,0.2,1), transform 0.9s cubic-bezier(0.4,0,0.2,1);\n  opacity: 1; transform: scale(1);\n","  background-size: 100% 100%;\n")
r("#map-image.fade-out { opacity: 0; transform: scale(1.02); }\n","")
r("position:absolute; white-space:nowrap; opacity:0; transition:opacity 0.3s ease;","position:absolute; white-space:nowrap; opacity:0; visibility:hidden; transition:opacity 0.3s ease;")
r(".geo-label.show { opacity:1; }",".geo-label.show { opacity:1; visibility:visible; }")
r("  background: rgba(10,9,8,0.9);\n  opacity: 0; pointer-events: none;\n  transition: opacity 0.4s ease;\n  backdrop-filter: blur(8px);\n","  background: radial-gradient(ellipse at center, rgba(10,9,8,0.6) 0%, rgba(10,9,8,0.15) 60%, transparent 100%);\n  opacity: 0; pointer-events: none;\n  transition: opacity 0.4s ease;\n")
r(".era-transition.active { opacity: 1; pointer-events: auto; }",".era-transition.active { opacity: 1; }")
r("let _mapScale = 1;\n","""// 新图完全准备好才换上，换的瞬间用旧图垫底，不会闪黑
let _wantSrc = null, _shownSrc = null;
async function showMapImage(src) {
  if (_wantSrc === src) return;
  _wantSrc = src;
  const pre = new Image();
  pre.src = src;
  try { await pre.decode(); } catch (e) {}
  if (_wantSrc !== src) return; // 期间又换了别的图
  if (!pre.naturalWidth) { _wantSrc = _shownSrc; showToast('地图没有加载出来，请检查网络后再试', 2500); return; }
  const img = document.getElementById('map-image');
  img.style.backgroundImage = `url("${img.getAttribute('src')}")`;
  img.src = src;
  _shownSrc = src;
  setTimeout(() => { if (_shownSrc === src) img.style.backgroundImage = ''; }, 600); // 垫底的旧图用完就放掉，省内存
  syncOverlay();
  applyMapDetail();
}

let _mapScale = 1;
""")
r("(!big || !!detail.ready)","(!big || _shownSrc === detail.src)")
a=s.index("  const img = document.getElementById('map-image');\n  if (detail && detail.ready) {"); b=s.index("  if (!detail || scale < 1.4 || detail.loading) return;",a)
s=s[:a]+"  if (detail && detail.ready) showMapImage(scale < 1.2 ? eras.find(e => e.id === currentEraId).src : detail.src);\n"+s[b:]
a=s.index("  // Fade map\n"); b=s.index("  renderHotspots(eraId);\n",a)
s=s[:a]+"  // 换地图：旧图留在屏幕上，直到新图准备好\n  showMapImage(era.src);\n\n"+s[b:]
open(f,'w',encoding='utf8').write(s)

// Pin only the visible end of long panels, so every field remains reachable.
const scenes = document.querySelectorAll('.overlap-page > section:not(:last-child),.services-scenes .service-panel');
const observer = new ResizeObserver(measureScenes);
function measureScenes(){
  for(const panel of scenes){
    panel.style.setProperty('--scene-top',Math.min(0,innerHeight-panel.offsetHeight)+'px');
  }
}
scenes.forEach(el=>observer.observe(el));
addEventListener('resize',measureScenes);
measureScenes();

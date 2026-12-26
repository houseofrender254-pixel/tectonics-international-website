(() => {
  const container = document.getElementById('office-map');
  const help = document.getElementById('map-instructions');
  const reset = document.getElementById('office-reset');
  const status = document.getElementById('tile-status');
  function init() {
    if (!window.L) { status.hidden = false; return; }
    const pin = container.dataset.pin.split(',').map(Number);
    const map = L.map(container, {
      zoomControl:false,zoomAnimation:false,markerZoomAnimation:false,fadeAnimation:false, scrollWheelZoom:false, dragging:!L.Browser.mobile,
      minZoom:3, maxZoom:19, attributionControl:true, touchZoom:true
    }).setView(pin,16);
    map.attributionControl.setPrefix(false);
    L.control.zoom({position:'bottomleft'}).addTo(map);
    const tiles = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
      maxZoom:19, attribution:'© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>'
    });
    let loaded = false;
    tiles.on('tileload',()=>{ loaded = true; status.hidden = true; });
    tiles.on('tileerror',()=>{if (!loaded) status.hidden = false;});
    tiles.addTo(map);
    const title = 'Tectonics International Kenya';
    const icon = L.divIcon({className:'hq-pin', iconSize:[22,22], html:'<i></i>'});
    const marker = L.marker(pin,{icon,title,alt:title}).addTo(map);
    marker.bindTooltip('<strong>TECTONICS INTERNATIONAL KENYA</strong><br>Langata Road, Nairobi',{direction:'top',offset:[0,-18],permanent:true,className:'office-label'});
    const center = () => map.setView(pin,16,{animate:false});
    reset.hidden=false; reset.onclick=center;
    marker.on('click',()=>map.setView(pin,18,{animate:false}));
    container.addEventListener('wheel',event=>{
      if(!event.ctrlKey && !event.metaKey) return;
      event.preventDefault();
      map.setZoomAround(map.mouseEventToContainerPoint(event),map.getZoom()+(event.deltaY<0?1:-1),{animate:false});
    },{passive:false});
    // Preserve normal page scrolling with one finger. Pinch and translate with two.
    let gesture;
    const touch = e => {
      const [first,last] = e.touches;
      return {mid:L.point((first.clientX+last.clientX)/2,(first.clientY+last.clientY)/2),
        distance:Math.max(1,Math.hypot(first.clientX-last.clientX,first.clientY-last.clientY))};
    };
    map.touchZoom.disable();
    map.dragging.disable();
    if (!matchMedia('(pointer:coarse)').matches) map.dragging.enable();
    container.addEventListener('touchstart',e=>{
      if(e.touches.length!==2)return;
      gesture={...touch(e),zoom:map.getZoom(),center:map.getCenter()};
    },{passive:true});
    container.addEventListener('touchmove',e=>{
      if (!gesture||e.touches.length!==2)return;
      if(e.cancelable)e.preventDefault();
      const now=touch(e);
      const z=Math.min(19,Math.max(3,Math.round(gesture.zoom+Math.log2(now.distance/gesture.distance))));
      map.setView(map.unproject(map.project(gesture.center,z).add(gesture.mid.subtract(now.mid)),z),z,{animate:false});
    },{passive:false});
    for(const type of ['touchend','touchcancel'])container.addEventListener(type,()=>gesture=null);
    new ResizeObserver(()=>map.invalidateSize()).observe(container);
    help.textContent=matchMedia('(pointer:coarse)').matches?'Use two fingers to move or zoom the map.':'Drag to move the map. Use Ctrl + scroll or the zoom buttons to zoom.';
  }
  if(!('IntersectionObserver' in window)){init();return;}
  const observer=new IntersectionObserver(entries=>{
    if(!entries.some(item=>item.isIntersecting))return;
    observer.disconnect();init();
  },{rootMargin:'500px'});
  observer.observe(container);
})();

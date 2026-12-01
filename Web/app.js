
const icons = {
 brand:'<path d="M4 17a8 8 0 0 1 16 0M3 17h18v3H3zM10 14V6h4v8M7 7l-1 3m11-3 1 3"/>',
 building:'<path d="M4 21h16M7 21V5l9-2v18M16 9h3v12M10 8h2m-2 4h2m-2 4h2"/>',
 grid:'<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>',
 shield:'<path d="M12 22s7-3.8 7-10V5l-7-3-7 3v7c0 6.2 7 10 7 10Zm0-14v4m0 4h.01"/>',
 video:'<rect x="3" y="5" width="13" height="14" rx="2"/><path d="m16 10 5-3v10l-5-3"/>',
 chart:'<path d="M4 4v16h16M8 15v-3m5 3V8m5 7V5"/>',
 network:'<rect x="8" y="3" width="8" height="5" rx="1"/><path d="M12 8v4m-7 4v-4h14v4"/><rect x="2" y="16" width="6" height="5" rx="1"/><rect x="16" y="16" width="6" height="5" rx="1"/>',
 calendar:'<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 3v4m10-4v4M3 10h18"/>',
 bell:'<path d="M18 8a6 6 0 0 0-12 0c0 7-2 8-2 8h16s-2-1-2-8m-8 12a2 2 0 0 0 4 0"/>',
 sidebar:'<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M9 4v16"/>',
 menu:'<path d="M4 6h16M4 12h16M4 18h16"/>',
 download:'<path d="M12 3v12m-4-4 4 4 4-4M4 16v4h16v-4"/>',
 activity:'<path d="M2 12h4l3-7 4 14 3-7h6"/>',
 queue:'<rect x="4" y="4" width="16" height="5" rx="1"/><rect x="4" y="11" width="16" height="5" rx="1"/><path d="M7 6.5h.01M7 13.5h.01M6 20h12"/>',
 vest:'<path d="M7 3 3 8v13h18V8l-4-5-5 6-5-6Zm5 6v12M3 16h18"/>',
 search:'<circle cx="10.5" cy="10.5" r="5.5"/><path d="m15 15 4 4"/>',
 close:'<path d="m6 6 12 12M18 6 6 18"/>',
 check:'<path d="m5 12 4 4L19 6"/>',
 image:'<rect x="3" y="3" width="18" height="18" rx="2"/><path d="m4 16 6-6 4 5 3-3 4 5M16 7h.01"/>',
 refresh:'<path d="M20 7v5h-5M4 17v-5h5m-4-3a8 8 0 0 1 13-3l2 4M4 14l2 4a8 8 0 0 0 13-3"/>'
};
const icon = name => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${icons[name] ?? ''}</svg>`;
document.querySelectorAll('[data-i]').forEach(node => { node.innerHTML = icon(node.dataset.i); });
const main = document.querySelector('#content');
const modal = document.querySelector('dialog');
const sidebar = document.querySelector('.sidebar');
const shell = document.querySelector('.shell');
const sidebarToggle = document.querySelector('#menu');
const mobileLayout = window.matchMedia('(max-width: 710px)');
const sidebarKey = 'sitewatch-sidebar-collapsed' + (location.protocol === 'file:' ? ':' + location.pathname : '');
let collapsed = false;
try { collapsed = localStorage.getItem(sidebarKey) === 'true'; } catch {}
function syncSidebar() {
 const mobile = mobileLayout.matches;
 const expanded = mobile ? sidebar.classList.contains('open') : !collapsed;
 const label = mobile ? (expanded ? 'Close navigation' : 'Open navigation') : (expanded ? 'Collapse sidebar' : 'Expand sidebar');
 shell.classList.toggle('rail-collapsed', !mobile && collapsed);
 sidebarToggle.setAttribute('aria-expanded', String(expanded));
 sidebarToggle.setAttribute('aria-label', label);
 sidebarToggle.title = label;
 sidebarToggle.innerHTML = icon(mobile ? 'menu' : 'sidebar');
}
mobileLayout.addEventListener('change', () => {
 sidebar.classList.remove('open');
 syncSidebar();
});

const demoDay = '2026-11-19';
let simDay = demoDay;
const siteImage = './assets/site-camera.jpg';
// Crop and exposure presets for the original construction image used in this simulation.
const channelPresets = [
 ['Work Zone A',       50, 50, 1.03, 1.00, 'online',  '16:42:08', 30, 14],
 ['Materials Storage',46, 48, 1.32, 0.89, 'online',  '16:42:05', 30, 16],
 ['Site Entrance',    13, 47, 1.14, 1.00, 'offline', '15:57:41',  0,  0],
 ['Crane Bay',        91, 16, 1.30, 1.09, 'online',  '16:42:02', 25, 17],
 ['Rebar Laydown',    21, 85, 1.38, 1.02, 'online',  '16:42:04', 25, 16],
 ['North Scaffold',   98, 35, 1.26, 0.85, 'online',  '16:42:06', 30, 15],
 ['Concrete Deck',    54,  9, 1.25, 1.13, 'online',  '16:42:08', 30, 14],
 ['Access Lane',      58, 56, 1.37, 0.98, 'online',  '16:42:07', 30, 15],
 ['Loading Dock',     92, 66, 1.47, 0.96, 'online',  '16:42:04', 24, 17],
 ['West Perimeter',    8, 42, 1.29, 1.06, 'online',  '16:42:06', 25, 16],
 ['Service Gate',     16, 60, 1.20, 1.00, 'offline', '15:48:11',  0,  0],
 ['Formwork Bay',     44, 34, 1.51, 0.82, 'online',  '16:42:03', 24, 18],
 ['Upper Walkway',    76, 11, 1.39, 1.11, 'online',  '16:42:05', 30, 15],
 ['South Staging',    79, 88, 1.28, 0.94, 'online',  '16:42:07', 25, 17],
 ['Site Office',       9, 31, 1.34, 1.00, 'offline', '15:52:39',  0,  0],
 ['East Scaffold',    71, 36, 1.55, 0.88, 'online',  '16:42:02', 30, 15]
];
const cameras = channelPresets.map(([zone,x,y,zoom,exposure,status,last,rate,latency],index)=>{
 const channel=String(index+1).padStart(2,'0');
 return {id:'CAM-'+channel,node:'EDGE-'+channel,zone,x,y,zoom,exposure,status,last,rate,
  fps:rate?rate+' FPS':'—',runtime:'YOLOv8-PPE',latency};
});
const layouts = {1:'Single view (1×1)',4:'Quad view (2×2)',9:'Nine cameras (3×3)',16:'Sixteen cameras (4×4)'};
// Coordinates are in pixels on the 1200×675 source. These are simulated detections.
const detectionPresets = {
 'CAM-01':[[448,270,39,104,'NO_HELMET',94],[522,269,55,104,'NO_VEST',89],[674,280,50,121,'PPE_OK',98]],
 'CAM-02':[[522,269,55,104,'NO_VEST',91],[674,280,50,121,'PPE_OK',98]],
 'CAM-08':[[674,280,50,121,'NO_HELMET',93]]
};
const compliantBoxes = [[522,269,55,104,'PPE_OK',98]];
const kinds = {no_helmet:{label:'Missing hard hat',icon:'brand',tone:''},no_vest:{label:'Missing safety vest',icon:'vest',tone:'vest'}};
const statuses = {pending:'Pending review',confirmed:'Confirmed',dismissed:'False alarm'};
const deliveries = {ack:'Acknowledged',buffered:'Buffered locally',retry:'Awaiting retry'};
const rangeLabels = {1:'Today',7:'7 days',30:'30 days'};
const pages = {overview:'Overview',events:'PPE Violations',cameras:'Cameras & Devices',reports:'Reports',transmission:'Event Delivery'};
const protocol = {
 MQTT:{mode:'Publish/subscribe',ack:'Application ACK matched by message_id',note:'Test disconnection and retry after reconnecting.'},
 HTTP:{mode:'Request/response',ack:'HTTP response matched by message_id',note:'Compare using the same event workload and network conditions.'},
 CoAP:{mode:'Confirmable message',ack:'Protocol ACK and application response',note:'Compare compact UDP messages under the same test conditions.'}
};
const recent = [
 ['16:38:24',0,'no_helmet',.96,'pending','ack'],['16:24:11',1,'no_vest',.91,'pending','buffered'],
 ['15:57:32',2,'no_helmet',.94,'confirmed','retry'],['15:31:08',0,'no_vest',.89,'confirmed','ack'],
 ['14:21:42',1,'no_helmet',.87,'pending','retry'],['13:52:08',0,'no_vest',.77,'dismissed','ack'],
 ['12:32:05',1,'no_helmet',.92,'confirmed','ack'],['11:22:31',0,'no_helmet',.90,'confirmed','ack'],
 ['10:13:21',0,'no_vest',.91,'confirmed','ack'],['09:51:23',2,'no_helmet',.95,'confirmed','ack'],
 ['08:22:37',0,'no_helmet',.88,'confirmed','ack'],['07:48:12',1,'no_vest',.91,'confirmed','ack']
];
let sequence = 149;
function fixture(day,time,cam,kind,confidence,status,delivery) {
 return {id:`PPE-${String(sequence--).padStart(4,'0')}`,day,time,cam:cameras[cam].id,kind,confidence,status,delivery,note:''};
}
const events = recent.map(row => fixture(simDay,...row));
const periodTotals = [5,7,4,9,6,10];
periodTotals.forEach((total,index) => {
 const day = `2026-11-${13+index}`;
 for(let i=0;i<total;i++) events.push(fixture(day,`${String(8+i).padStart(2,'0')}:${i*4+10}:22`,(i+index)%3,(i+index)%3 ? 'no_helmet':'no_vest',(.85+(i%10)*.01),i===3&&index>2?'pending':i===2?'dismissed':'confirmed','ack'));
});
for(let day=21;day<=31;day++) {
 for(let i=0;i<2+(day%4);i++) events.push(fixture(`2026-10-${day}`,`${10+i}:24:13`,i%3,i%2?'no_helmet':'no_vest',.92,'confirmed','ack'));
}
for(let day=1;day<=12;day++) {
 for(let i=0;i<3+(day%3);i++) events.push(fixture(`2026-11-${String(day).padStart(2,'0')}`,`${10+i}:30:18`,i%3,(day+i)%3?'no_helmet':'no_vest',.91,'confirmed','ack'));
}
// Append new channel events after the original fixtures so stored review IDs remain stable.
events.push(fixture(simDay,'16:40:27',7,'no_helmet',.93,'pending','ack'));
events.push(fixture('2026-11-18','11:19:42',4,'no_vest',.88,'confirmed','ack'));
const ordered = () => [...events].sort((first,second) => `${second.day}${second.time}`.localeCompare(`${first.day}${first.time}`));
const storageKey = 'sitewatch-ppe-reviews-v1' + (location.protocol === 'file:' ? ':' + location.pathname : '');
let stored = {};
try {
 const saved = JSON.parse(localStorage.getItem(storageKey) || '{}');
 if(saved && typeof saved === 'object' && !Array.isArray(saved)) stored = saved;
} catch {}
events.forEach(event => {
 const saved = stored[event.id];
 if(!saved || typeof saved !== 'object') return;
 if(Object.hasOwn(statuses,saved.status)) event.status = saved.status;
 if(Object.hasOwn(deliveries,saved.delivery)) event.delivery = saved.delivery;
 if(typeof saved.note === 'string') event.note = saved.note;
});
function persist(event) {
 stored[event.id] = {status:event.status,delivery:event.delivery,note:event.note};
 try { localStorage.setItem(storageKey,JSON.stringify(stored)); return true; } catch { return false; }
}
const escape = input => String(input).replace(/[&<>"']/g,char => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[char]);
const state = {page:'overview',overview:'7',report:'7',query:'',status:'',kind:'',cam:'',eventPage:1,protocol:'MQTT',camera:'CAM-01',layout:1,inbox:'pending',inboxCamera:'',inboxKind:'',deviceStatus:'all',protocolsOpen:false};
const dates = days => Array.from({length:days},(_,index) => {
 const date = new Date(simDay);
 date.setUTCDate(date.getUTCDate()-days+1+index);
 return date.toISOString().slice(0,10);
});
const forRange = days => { const allowed = new Set(dates(Number(days))); return ordered().filter(event=>allowed.has(event.day)); };
const shortDateFormat = new Intl.DateTimeFormat('en-GB',{day:'numeric',month:'short',timeZone:'UTC'});
const fullDateFormat = new Intl.DateTimeFormat('en-GB',{day:'numeric',month:'short',year:'numeric',timeZone:'UTC'});
const shortDate = day => shortDateFormat.format(new Date(day));
const fullDate = day => fullDateFormat.format(new Date(day));
const countEvents = count => count === 1 ? '1 event' : `${count} events`;
const cameraFor = id => cameras.find(camera=>camera.id===id);
const button = (action,label,ico='',tone='secondary') => `<button type="button" class="button ${tone}" data-action="${action}">${ico?icon(ico):''}${label}</button>`;
const select = (key,label,options,current) => `<select data-setting="${key}" aria-label="${label}">${Object.entries(options).map(([value,name])=>`<option value="${value}" ${value===current?'selected':''}>${name}</option>`).join('')}</select>`;
const heading = (title,description,actions='') => `<div class="page-head"><div><h1>${title}</h1>${description?`<p>${description}</p>`:''}</div>${actions?`<div class="actions">${actions}</div>`:''}</div>`;
const panelHead = (title,description='',actions='') => `<div class="panel-head"><div><h2>${title}</h2>${description?`<p>${description}</p>`:''}</div>${actions}</div>`;
const kpi = (name,value,description,ico,tone='')=>`<article class="kpi"><div class="kpi-top"><span>${name}</span><span class="kpi-icon ${tone}">${icon(ico)}</span></div><div class="kpi-value">${value}</div><div class="kpi-bottom">${description}</div></article>`;
const statusTag = status=>`<span class="tag ${status}">${statuses[status]}</span>`;
const deliveryTag = delivery=>`<span class="tag ${delivery==='buffered'?'pending':delivery}">${deliveries[delivery]}</span>`;
const cameraTag = camera=>`<span class="tag ${camera.status}"><span class="status-dot ${camera.status==='offline'?'offline':''}"></span>${camera.status==='online'?'Online':'Offline'}</span>`;

const cameraOptions = Object.fromEntries(cameras.map(camera=>[camera.id,camera.id+' · '+camera.zone]));
const kindOptions = Object.fromEntries(Object.entries(kinds).map(([id,kind])=>[id,kind.label]));
function detectionOverlay(camera) {
 return `<svg class="detections" viewBox="0 0 1200 675" aria-hidden="true">${(detectionPresets[camera.id]??compliantBoxes).map(([x,y,width,height,label,score])=>{
  const caption=`${label} · ${score}%`;
  const labelWidth=Math.ceil(caption.length*10.5)+12;
  const captionX=camera.id==='CAM-01'&&x===448?x+width-labelWidth:x;
  return `<g class="detection ${label==='PPE_OK'?'compliant':'violation'}">
    <rect class="detection-rect" x="${x}" y="${y}" width="${width}" height="${height}"/>
    <rect class="detection-caption" x="${captionX}" y="${y-23}" width="${labelWidth}" height="23"/>
    <text x="${captionX+6}" y="${y-7}">${caption}</text>
   </g>`;
 }).join('')}</svg>`;
}
function frame(camera, details=true, interactive=false) {
 const available=camera.status==='online';
 const alert=available && Object.hasOwn(detectionPresets,camera.id);
 const tag=interactive?'button':'div';
 return `<${tag} class="camera-frame ${available?'':'offline-frame'} ${alert?'camera-alert':''}" ${interactive?`type="button" data-camera="${camera.id}" aria-label="Open ${camera.id} · ${camera.zone}${alert?' · PPE alert':''}${available?'':' · offline'}"`:''}>
  ${available?`<span class="camera-scene" style="--crop-x:${camera.x}%;--crop-y:${camera.y}%;--zoom:${camera.zoom};--exposure:${camera.exposure}">
   <img src="${siteImage}" alt="Construction site simulation" width="1200" height="675">${detectionOverlay(camera)}</span>`:
   `<span class="signal-lost"><strong>OFFLINE · NO SIGNAL</strong>${details?`<small>Last signal at ${camera.last} ICT</small>`:''}</span>`}
  <span class="frame-top"><span class="frame-tag ${available?'live':'off'}"><i class="status-dot"></i><span class="hud-status">${available?'DEMO':'OFFLINE'} · </span><strong>${camera.id}</strong>${details?`<span class="hud-zone"> · ${camera.zone}</span>`:''}</span>${alert?'<span class="alert-badge">ALERT</span>':''}</span>
  ${available&&details?`<span class="frame-bottom"><span class="frame-time">1920×1080 · ${camera.fps} · ${camera.runtime} · ${camera.latency}ms</span></span>`:''}
 </${tag}>`;
}
function cameraMatrix() {
 const selected=cameras.findIndex(camera=>camera.id===state.camera);
 const first=Math.min(Math.floor(selected/state.layout)*state.layout,cameras.length-state.layout);
 const channels=cameras.slice(first,first+state.layout);
 return `<section class="panel monitor-panel">
  <div class="panel-head camera-toolbar">
   <div class="monitor-title"><h2>Camera Matrix</h2><span class="monitor-range">${channels[0].id}${channels.length>1?' – '+channels.at(-1).id:''}</span></div>
   <div class="camera-controls">
    ${select('monitorCamera','Select monitor camera',cameraOptions,state.camera)}
    <div class="layout-switch" role="group" aria-label="Camera layout">${Object.entries(layouts).map(([size,label])=>`<button type="button" data-layout="${size}" aria-label="${label}" title="${label}" aria-pressed="${state.layout===Number(size)}">${size}</button>`).join('')}</div>
   </div>
  </div>
  <div class="camera-matrix" data-layout-size="${state.layout}" style="--columns:${Math.sqrt(state.layout)}">${channels.map(camera=>frame(camera,state.layout<=4,state.layout>1)).join('')}</div>
 </section>`;
}
function chart(days) {
 const dayCount = Number(days);
 const labels = dayCount===1?Array.from({length:PpeBackend.enabled?12:7},(_,i)=>i*2+(PpeBackend.enabled?0:6)):dates(dayCount);
 const rangeEvents = forRange(days);
 const counts = labels.map(label=>{
  const group = rangeEvents.filter(event=>dayCount===1?Math.floor(Number(event.time.slice(0,2))/2)*2===label:event.day===label);
  return {helmet:group.filter(e=>e.kind==='no_helmet').length,vest:group.filter(e=>e.kind==='no_vest').length,label:dayCount===1?`${String(label).padStart(2,'0')}:00`:shortDate(label)};
 });
 const max = Math.max(4,Math.ceil(Math.max(...counts.map(d=>Math.max(d.helmet,d.vest)))/2)*2);
 const right=660, left=33, top=12, bottom=135;
 const x = index => left+(right-left)*index/(counts.length-1);
 const y = value => bottom-(bottom-top)*value/max;
 const layers=Array.from({length:max/2+1},(_,i)=>i*2).map(value=>
  `<line class="gridline" x1="${left}" x2="${right}" y1="${y(value)}" y2="${y(value)}"></line><text x="21" y="${y(value)+4}" text-anchor="end">${value}</text>`
 ).join('');
 const series = ['helmet','vest'].map(kind=>{
  const points=counts.map((data,index)=>`${x(index)},${y(data[kind])}`).join(' ');
  const dots=counts.map((data,index)=>{
   const label=`${data.label} · ${kinds['no_'+kind].label} · ${countEvents(data[kind])}`;
   return `<circle class="point" cx="${x(index)}" cy="${y(data[kind])}" r="6" tabindex="0" aria-label="${label}" data-chart-label="${label}"><title>${label}</title></circle>`;
  }).join('');
  const area=kind==='helmet'?`<polygon points="${left},${bottom} ${points} ${right},${bottom}" fill="url(#helmet-fill)"></polygon>`:'';
  return `<g class="series ${kind}">${area}<polyline pathLength="100" points="${points}"></polyline>${dots}</g>`;
 }).join('');
 const ticks=counts.map((data,index)=>(dayCount!==30||index%6===0||index===counts.length-1)?`<text x="${x(index)}" y="157" text-anchor="middle">${data.label}</text>`:'').join('');
 return `<div class="chart-body"><div class="legend"><span><i></i>Missing hard hat</span><span><i class="vest"></i>Missing safety vest</span></div><svg class="chart" viewBox="0 0 684 167" role="group" aria-label="PPE event counts" preserveAspectRatio="none"><defs><linearGradient id="helmet-fill" x1="0" x2="0" y1="0" y2="1"><stop stop-color="#ff5500" stop-opacity=".22"/><stop offset="1" stop-color="#ff5500" stop-opacity=".01"/></linearGradient></defs>${layers}${series}${ticks}</svg><div class="chart-note" data-chart-summary="${rangeEvents.length} detections · ICT">${rangeEvents.length} detections · ICT</div></div>`;
}

function eventSnapshot(event) {
 // The demo uses illustrative crops of the original construction photograph.
 const crop=event.cam==='CAM-08'?[64,45]:event.kind==='no_helmet'?[34,42]:[46,46];
 return `<span class="event-snapshot" title="Illustrative crop from the simulation image" style="--snapshot-x:${crop[0]}%;--snapshot-y:${crop[1]}%"><img src="${siteImage}" alt="" loading="lazy" width="44" height="30"></span>`;
}
function eventTable(rows) {
 return `<div class="table-scroll" tabindex="0" role="region" aria-label="Violation event table">
 <table class="events-table event-log">
  <thead><tr><th scope="col">Snapshot</th><th scope="col">Time</th><th scope="col">Violation type</th><th scope="col">Location</th><th scope="col">Confidence</th><th scope="col">Review</th><th scope="col">Delivery</th><th scope="col">Details</th></tr></thead>
  <tbody>${rows.length?rows.map(event=>{
   const kind=kinds[event.kind];
   return `<tr data-event-row="${event.id}" data-review-status="${event.status}">
    <td>${eventSnapshot(event)}</td>
    <td><span class="log-date">${shortDate(event.day)}</span><time class="log-number" datetime="${event.day}T${event.time}+07:00">${event.time}</time></td>
    <td>${kind.label}</td><td>${cameraFor(event.cam).zone}</td>
    <td class="log-number">${Math.round(event.confidence*100)}%</td>
    <td class="log-review">${statusTag(event.status)}</td><td>${deliveryTag(event.delivery)}</td>
    <td><button class="table-action" type="button" data-event="${event.id}" aria-label="View event ${event.id}">Details <span aria-hidden="true">→</span></button></td>
   </tr>`;
  }).join(''):'<tr><td colspan="8"><div class="empty">No matching events.</div></td></tr>'}</tbody>
 </table></div>`;
}
function overview() {
 const today=forRange('1');
 const inboxEvents = ordered().filter(event=>
  (!state.inboxCamera || state.inboxCamera===event.cam) && (!state.inboxKind || state.inboxKind===event.kind));
 const pending=inboxEvents.filter(event=>event.status==='pending');
 const recent=inboxEvents.filter(event=>event.day===simDay);
 const active=cameras.filter(camera=>camera.status==='online').length;
 const backlog=events.filter(event=>event.delivery!=='ack').length;
 const delivered=today.filter(event=>event.delivery==='ack').length;
 const ackRate=today.length?Math.round(100*delivered/today.length):0;
 const rangeStart=shortDate(dates(Number(state.overview))[0]);
 return heading('Site Monitoring','',button('export','Export CSV','download'))
 + `<div class="dashboard-grid">
  ${cameraMatrix()}
  <section class="panel inbox-panel">${panelHead('PPE Events','',button('pending','Review Queue','','signal'))}
   <div class="inbox-tabs" role="group" aria-label="Event list">
    <button type="button" data-inbox="pending" aria-pressed="${state.inbox==='pending'}">Needs review <span>${pending.length}</span></button>
    <button type="button" data-inbox="recent" aria-pressed="${state.inbox==='recent'}">Recent</button>
   </div>
   <div class="inbox-filters">
    ${select('inboxCamera','Filter PPE events by camera',{'':'All cameras',...cameraOptions},state.inboxCamera)}
    ${select('inboxKind','Filter PPE events by type',{'':'All PPE types',...kindOptions},state.inboxKind)}
   </div>
   <div class="inbox-list">${inboxRows(state.inbox==='pending'?pending:recent)}</div>
   <div class="inbox-footer">${button('events','View violation log','','subtle')}</div>
  </section>
  <section class="panel ack-panel">
   ${panelHead('Event Delivery','',button('transmission','Delivery details','','subtle'))}
   <div class="delivery-summary"><span><strong>${ackRate}%</strong> acknowledged</span><span>${delivered}/${today.length} delivered · ${backlog} queued</span></div>
   <progress class="delivery-progress" value="${ackRate}" max="100" aria-label="Acknowledged events today"></progress>
  </section>
  <section class="panel connection-panel">
   ${panelHead('Device Connectivity','',button('cameras','All devices','','subtle'))}
   <div class="connectivity-summary"><span><i class="status-dot"></i><strong>${active}</strong> online</span><span class="offline"><i class="status-dot"></i><strong>${cameras.length-active}</strong> offline</span></div>
  </section>
  <section class="panel trends-panel">${panelHead('Detection Trends',state.overview==='1'?fullDate(simDay)+' · by time of day':rangeStart+' – '+fullDate(simDay),select('overview','Chart date range',rangeLabels,state.overview))}${chart(state.overview)}</section>
 </div>`;
}
function inboxRows(rows) {
 if(!rows.length) return '<div class="empty inbox-empty">No events match these filters.</div>';
 return rows.slice(0,6).map(event=>{
  const kind=kinds[event.kind];
  const time=event.day===simDay?event.time.slice(0,5):shortDate(event.day);
  return `<button class="inbox-row" data-review-status="${event.status}" type="button" data-event="${event.id}" aria-label="View event ${event.id} · ${kind.label}"><span class="event-glyph ${kind.tone}">${icon(kind.icon)}</span><span class="inbox-title"><strong>${kind.label}</strong><small>${cameraFor(event.cam).zone} <span>· ${event.id}</span></small></span><span class="inbox-time"><time datetime="${event.day}T${event.time}+07:00">${time}</time>${state.inbox==='recent'?statusTag(event.status):''}</span></button>`;
 }).join('');
}
const normalize = value => value.toLocaleLowerCase('en').normalize('NFD').replace(/\p{Diacritic}/gu,'').replace(/đ/g,'d');
function filteredEvents() {
 const query=normalize(state.query.trim());
 return ordered().filter(e=>(!state.status||state.status===e.status)&&(!state.kind||state.kind===e.kind)&&(!state.cam||state.cam===e.cam)&&(!query||normalize(`${e.id} ${e.cam} ${cameraFor(e.cam).zone} ${kinds[e.kind].label} ${e.day} ${e.time}`).includes(query)));
}
const perPage=12;
function eventResults() {
 const data=filteredEvents(),max=Math.max(1,Math.ceil(data.length/perPage));
 state.eventPage=Math.min(max,state.eventPage);
 const start=(state.eventPage-1)*perPage,rows=data.slice(start,start+perPage);
 return eventTable(rows)+`<div class="table-footer"><span>${data.length?`${start+1}–${start+rows.length} / ${data.length} events`:'0 events'}</span><div class="actions"><button class="button" type="button" data-action="prev" ${state.eventPage===1?'disabled':''}>Previous</button><span aria-label="Current page">${state.eventPage} / ${max}</span><button class="button" type="button" data-action="next" ${state.eventPage===max?'disabled':''}>Next</button></div></div>`;
}
function eventPage() {
 return heading(pages.events,'Search PPE detections and record review decisions.',button('export','Export CSV','download','primary'))
 + `<section class="panel table-panel"><div class="filters">
 <label class="search">${icon('search')}<input type="search" id="event-search" aria-label="Search by event ID, location, or violation type" placeholder="Search event ID, location…" value="${escape(state.query)}"></label>
 ${select('status','Review status',{'':'All statuses',...statuses},state.status)}
 ${select('kind','Violation type',{'':'All PPE types',...Object.fromEntries(Object.entries(kinds).map(([id,v])=>[id,v.label]))},state.kind)}
 ${select('cam','Camera location',{'':'All cameras',...Object.fromEntries(cameras.map(c=>[c.id,c.zone]))},state.cam)}
 ${button('clear','Clear filters','','subtle')}</div><div id="event-results">${eventResults()}</div></section>`;
}
// Use the latest timestamp in the demo for relative connection ages.
const simulationClock = Math.max(...cameras.map(camera=>Date.parse(`${demoDay}T${camera.last}+07:00`)));
function minutesOffline(camera) {
 const heartbeat=Date.parse(`${demoDay}T${camera.last}+07:00`);
 const minutes=Math.max(0,Math.floor((simulationClock-heartbeat)/60000));
 return minutes ? `${minutes}m ago` : 'Just now';
}
function cameraPage() {
 const online=cameras.filter(camera=>camera.status==='online').length;
 const filters=[
  ['all','All cameras',cameras.length],
  ['online','Online',online],
  ['offline','Offline',cameras.length-online]
 ];
 const visible=cameras.filter(camera=>state.deviceStatus==='all'||camera.status===state.deviceStatus);
 return heading(pages.cameras,'Simulated camera feeds and edge telemetry.')
 + `<section class="panel devices-panel" aria-label="Camera list">
  <div class="device-toolbar" role="group" aria-label="Filter cameras by connection">
   ${filters.map(([id,label,count])=>`<button type="button" data-device-status="${id}" aria-pressed="${state.deviceStatus===id}">${label} <span>${count}</span></button>`).join('')}
  </div>
  <div class="table-scroll" tabindex="0" role="region" aria-label="Camera inventory">
   <table class="events-table device-table">
    <thead><tr><th scope="col">Preview</th><th scope="col">Camera &amp; Zone</th><th scope="col">Edge Node &amp; IP</th><th scope="col">Stream &amp; Inference</th><th scope="col">Connection</th><th scope="col">Action</th></tr></thead>
    <tbody>${visible.map(camera=>{
     const online=camera.status==='online';
     const ip='192.168.1.'+(100+Number(camera.id.slice(-2)));
     return `<tr data-camera-row="${camera.id}">
      <td>${online?`<span class="device-preview"><img src="${siteImage}" alt="" loading="lazy" width="64" height="36" style="--crop-x:${camera.x}%;--crop-y:${camera.y}%;--zoom:${camera.zoom}"></span>`:'<span class="device-preview no-signal">NO SIGNAL</span>'}</td>
      <td><strong class="device-camera-id">${camera.id}</strong><span class="device-secondary">${camera.zone}</span></td>
      <td><strong>${camera.node}</strong><span class="device-secondary device-readout">${ip}</span></td>
      <td class="device-readout">${online?`<span>1080p · ${camera.fps}</span><span class="device-secondary">${camera.runtime} · ${camera.latency}ms</span>`:'—'}</td>
      <td><span class="connection-status ${camera.status}" title="Last heartbeat: ${camera.last} ICT"><i class="status-dot" aria-hidden="true"></i>${online?'Online':'Offline · '+minutesOffline(camera)}</span></td>
      <td><button class="table-action" type="button" data-open-feed="${camera.id}" aria-label="Open feed for ${camera.id}">Open Feed <span aria-hidden="true">→</span></button></td>
     </tr>`;
    }).join('')}</tbody>
   </table>
  </div>
 </section>`;
}
function reports() {
 const data=forRange(state.report), size=data.length;
 const pct=value=>size?Math.round(100*value/size):0;
 const areaCounts=new Map();
 const typeCounts={no_helmet:0,no_vest:0};
 const hourly=Array(24).fill(0);
 for(const event of data) {
  areaCounts.set(event.cam,(areaCounts.get(event.cam)??0)+1);
  typeCounts[event.kind]++;
  hourly[Number(event.time.slice(0,2))]++;
 }
 const zones=cameras.filter(camera=>areaCounts.has(camera.id)).sort((a,b)=>areaCounts.get(b.id)-areaCounts.get(a.id));
 const inactive=cameras.length-zones.length;
 const peakCount=Math.max(...hourly);
 const peakHour=hourly.indexOf(peakCount);
 const formatHour=hour=>String(hour%24).padStart(2,'0')+':00';
 const peakLabel=peakCount?`${formatHour(peakHour)}–${formatHour(peakHour+1)} ICT`:'—';
 const helmetShare=pct(typeCounts.no_helmet);
 const vestShare=size?100-helmetShare:0;
 return heading(pages.reports,'Review recorded PPE events by area and outcome.',`${select('report','Reporting period',rangeLabels,state.report)}${button('export','Export CSV','download','primary')}`)
 + `<section class="kpis report-kpis" aria-label="Report metrics">${kpi('Recorded events',size,rangeLabels[state.report],'shield','alert')}
 ${kpi('Confirmed',data.filter(e=>e.status==='confirmed').length,'Verified violations','check')}
 ${kpi('Pending review',data.filter(e=>e.status==='pending').length,'Awaiting operator review','queue','warm')}
 ${kpi('False alarms',data.filter(e=>e.status==='dismissed').length,'Dismissed after review','activity')}</section>
 <div class="analysis-grid">
  <div class="report-stack">
   <section class="panel">${panelHead('Violation Trends',rangeLabels[state.report])}${chart(state.report)}</section>
   <section class="panel report-breakdown">${panelHead('Violation Breakdown &amp; Peak Window')}
    <div class="report-mix">
     <div class="report-ratio" role="img" aria-label="${helmetShare}% missing hard hat, ${vestShare}% missing safety vest"><span style="width:${helmetShare}%"></span><span style="width:${vestShare}%"></span></div>
     <ul class="report-ratio-labels">
      <li><span>Missing hard hat</span><strong>${typeCounts.no_helmet} · ${helmetShare}%</strong></li>
      <li><span>Missing safety vest</span><strong>${typeCounts.no_vest} · ${vestShare}%</strong></li>
     </ul>
    </div>
    <div class="peak-window"><span>Peak 1-hour window</span><strong>${peakLabel}</strong><small>${countEvents(peakCount)} across the selected period${peakCount&&hourly.filter(count=>count===peakCount).length>1?' · earliest tied window':''}</small></div>
   </section>
  </div>
  <section class="panel report-areas">${panelHead('Events by Area','Share of recorded events in the selected period')}
   <div class="breakdown">${zones.length?zones.map(camera=>{
    const count=areaCounts.get(camera.id);
    return `<div class="breakdown-row"><strong>${camera.zone}</strong><span>${countEvents(count)} · ${pct(count)}%</span><div class="progress-track"><i style="width:${count*100/size}%"></i></div></div>`;
   }).join(''):'<p class="empty">No events in this period.</p>'}</div>
   ${inactive?`<p class="inactive-zones">+ ${inactive} inactive ${inactive===1?'zone':'zones'} with 0 events</p>`:''}
  </section>
 </div>`;
}
function transmission() {
 const queue=ordered().filter(e=>e.delivery!=='ack');
 const today=forRange('1'), delivered=today.filter(e=>e.delivery==='ack').length;
 const current=protocol[state.protocol];
 return heading(pages.transmission,'Track whether PPE alerts reach the backend.')
 + `<p class="callout delivery-explainer">An acknowledgment (ACK) means the backend received an alert. If a connection drops, the edge device stores the alert locally and retries when it reconnects. ${PpeBackend.enabled?'Delivery status comes from the backend.':'This page simulates that process.'}</p>
 <section class="kpis delivery-metrics" aria-label="Event delivery metrics">
  ${kpi('Received today',`${delivered} / ${today.length}`,'Backend confirmed receipt','check')}
  ${kpi('Stored locally',queue.filter(e=>e.delivery==='buffered').length,'Waiting for a connection','queue')}
  ${kpi('Awaiting retry',queue.filter(e=>e.delivery==='retry').length,'Previous send failed','refresh')}
 </section>
 <section class="panel section-gap">${panelHead('Delivery Queue','Alerts waiting for a backend acknowledgment',queue.length&&!PpeBackend.enabled?button('retry','Simulate retry','refresh','primary'):'')}
 <div class="table-scroll" tabindex="0" role="region" aria-label="Delivery Queue"><table class="events-table"><thead><tr><th scope="col">Snapshot</th><th scope="col">Message ID</th><th scope="col">Time</th><th scope="col">Device</th><th scope="col">Status</th></tr></thead><tbody>${queue.length?queue.map(e=>`<tr><td>${eventSnapshot(e)}</td><td>${e.id}</td><td><span class="log-date">${shortDate(e.day)}</span><time class="log-number" datetime="${e.day}T${e.time}+07:00">${e.time}</time></td><td>${cameraFor(e.cam).node}</td><td>${deliveryTag(e.delivery)}</td></tr>`).join(''):'<tr><td colspan="5"><div class="empty">The queue is empty. All events have been acknowledged.</div></td></tr>'}</tbody></table></div></section>
 <details id="delivery-protocols" class="panel protocol-details" ${state.protocolsOpen?'open':''}>
 <summary>Protocol test details <span>HTTP / MQTT / CoAP</span></summary>
 <div class="protocols">${Object.keys(protocol).map(name=>`<button type="button" class="button" data-protocol="${name}" aria-pressed="${name===state.protocol}">${name}</button>`).join('')}</div>
 <div class="breakdown"><div class="breakdown-row"><strong>Mechanism</strong><span>${current.mode}</span></div><div class="breakdown-row"><strong>Acknowledgment</strong><span>${current.ack}</span></div><p class="chart-note">${current.note}</p></div></details>`;
}
pages.accounts='Users & Access';
const views = {accounts:accountsView,overview,events:eventPage,cameras:cameraPage,reports,transmission};
function render(motion='') {
 document.querySelector('#crumb').textContent=pages[state.page];
 document.querySelectorAll('[data-page]').forEach(link=>{
  if(link.dataset.page===state.page) link.setAttribute('aria-current','page');
  else link.removeAttribute('aria-current');
 });
 const pending=events.filter(e=>e.status==='pending').length;
 document.querySelector('#nav-count').textContent=pending;
 document.querySelector('.bell i').hidden=!pending;
 main.dataset.motion=motion;
 main.dataset.page=state.page;
 main.innerHTML=views[state.page]();
 if(state.page==="accounts") loadAccounts();
}
function updateResults() { document.querySelector('#event-results').innerHTML=eventResults(); }
function closeNav() {
 sidebar.classList.remove('open');
 syncSidebar();
}
function navigate() {
 const hash=location.hash.slice(1);
 if(hosted && !session) return;
 state.page=Object.hasOwn(pages,hash)?hash:'overview';
 if((state.page==='accounts' && session?.role!=='admin') || (hosted && state.page==='transmission' && session?.role!=='admin')) state.page='overview';
 closeNav();
 render('page');
 if(location.hash && location.hash!=='#content') { main.focus({preventScroll:true}); window.scrollTo(0,0); }
}
function go(page) { if(location.hash===`#${page}`) navigate(); else location.hash=page; }
window.addEventListener('hashchange',navigate);
document.querySelector('.skip').addEventListener('click',e=>{e.preventDefault();main.focus();});
let toastTimer;
function notify(message) {
 document.querySelector('#toast').textContent=message;
 clearTimeout(toastTimer);
 toastTimer=setTimeout(()=>{document.querySelector('#toast').textContent='';},3400);
}
async function exportCsv(rows) {
 if(!rows.length){notify('No events to export.');return;}
 const cell = input => {
  let value=String(input??'');
  if(/^[\s]*[=+\-@]/.test(value)||/^[\t\r\n]/.test(value)) value="'"+value;
  return '"'+value.replace(/"/g,'""')+'"';
 };
 const records=[['message_id','date','time_ict','camera','area','class_name','confidence','review_status','delivery_status','notes','source'],...rows.map(e=>[e.id,e.day,e.time,e.cam,cameraFor(e.cam).zone,e.kind,e.confidence,statuses[e.status],deliveries[e.delivery],e.note,PpeBackend.enabled?'backend':'simulation'])];
 const blob=new Blob(['\ufeff'+records.map(row=>row.map(cell).join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'});
 let download=blob;
 if(hosted){try{download=await (await request('/api/export',{ids:rows.map(row=>row.id)})).blob();}catch(error){notify(error.message);return;}}
 const url=URL.createObjectURL(download),link=document.createElement('a');
 link.href=url;
 link.download=`an-phuc-${state.page}-${simDay}.csv`;
 link.click();
 setTimeout(()=>URL.revokeObjectURL(url),1000);
 notify(`Exported ${countEvents(rows.length)}.`);
}
let activeEvent, returnEvent;
function showDetail(event) {
 if(!event) return;
 activeEvent=event;
 returnEvent=event.id;
 modal.innerHTML=`<div class="dialog-head"><div><span class="time-id">${event.id} · ${PpeBackend.enabled?'Backend':'Simulation'}</span><h2 id="detail-title">${kinds[event.kind].label}</h2></div><button class="icon-button" type="button" data-action="close" aria-label="Close details" autofocus>${icon('close')}</button></div>
 <div class="dialog-body">
 <div class="callout">${PpeBackend.enabled?(event.snapshot?`<img class="evidence" src="/api/snapshot/${event.id}" alt="Snapshot captured for ${event.id}">`:'Snapshot unavailable. Camera previews are illustrative.'):'This is a simulated detection. Open the camera in Overview to see its simulated feed.'}</div>
 <dl class="description-list"><div><dt>Timestamp</dt><dd>${fullDate(event.day)} · ${event.time}</dd></div><div><dt>Camera</dt><dd>${event.cam} · ${cameraFor(event.cam).zone}</dd></div><div><dt>Confidence</dt><dd>${Math.round(event.confidence*100)}%</dd></div><div><dt>Detection class</dt><dd class="time-id">${event.kind}</dd></div><div><dt>Review</dt><dd>${statusTag(event.status)}</dd></div><div><dt>Delivery</dt><dd>${deliveryTag(event.delivery)}</dd></div></dl>
 ${event.reviewer?`<p>Last review · ${escape(event.reviewer)} · ${escape(event.reviewed_at)}</p>`:''}<label class="review-label" for="note">Review notes</label><textarea ${session?.role==='viewer'?'readonly':''} id="note" class="review-note" maxlength="500" placeholder="Add a review note…">${escape(event.note)}</textarea></div>
 <div class="dialog-foot" ${session?.role==='viewer'?'hidden':''}>${button('note','Save note')}${button(event.status==='pending'?'dismiss':'reopen',event.status==='pending'?'Mark as false alarm':'Reopen review','','danger')}${event.status==='pending'?button('confirm','Confirm violation','check','primary'):''}</div>`;
 modal.showModal();
}
async function saveReview(action) {
 if(hosted){
  const event=activeEvent;
  try{
   const status=({confirm:'confirmed',dismiss:'dismissed',reopen:'pending'})[action] || event.status;
   const updated=await (await request('/api/review',{id:event.id,status,note:document.querySelector('#note').value.trim(),version:event.version})).json();
   Object.assign(event,updated);modal.close();render();notify('Review saved.');
  }catch(error){if(session){modal.close();await startDashboard();}notify(error.message);}
  return;
 }
 const outcome={confirm:'confirmed',dismiss:'dismissed',reopen:'pending'};
 activeEvent.note=document.querySelector('#note').value.trim();
 if(outcome[action]) activeEvent.status=outcome[action];
 const saved=persist(activeEvent);
 modal.close();
 render();
 notify(saved?(action==='note'?'Note saved.':`Updated ${activeEvent.id}.`):'Updated for this session. The browser could not save your changes.');
}
modal.addEventListener('close',()=>{
 const previous=document.querySelector(`[data-event="${returnEvent}"]`);
 if(previous) previous.focus({preventScroll:true});
 else main.focus({preventScroll:true});
});
function openFeed(camera) {
 Object.assign(state,{camera,inboxCamera:camera,layout:1});
 go('overview');
}
document.addEventListener('click',e=>{
 if(sidebar.classList.contains('open')&&!sidebar.contains(e.target)&&!e.target.closest('#menu')) closeNav();
 const action=e.target.closest('button');
 if(!action) {
  const row=e.target.closest('tr[data-event-row]');
  if(row) showDetail(events.find(event=>event.id===row.dataset.eventRow));
  const cameraRow=e.target.closest('tr[data-camera-row]');
  if(cameraRow) openFeed(cameraRow.dataset.cameraRow);
  return;
 }
 if(action===sidebarToggle) {
  if(mobileLayout.matches) {
   const open=sidebar.classList.toggle('open');
   if(open) sidebar.querySelector('[aria-current]')?.focus();
   else sidebarToggle.focus();
  } else {
   collapsed=!collapsed;
   try { localStorage.setItem(sidebarKey,String(collapsed)); } catch {}
  }
  syncSidebar();
  return;
 }
 if(action.id==='alerts') {
  Object.assign(state,{query:'',status:'pending',kind:'',cam:'',eventPage:1});
  go('events');return;
 }
 if(action.dataset.event) { showDetail(events.find(item=>item.id===action.dataset.event));return; }
 if(action.dataset.layout) {
  state.layout=Number(action.dataset.layout);
  render('matrix');
  main.querySelector('[data-layout="'+state.layout+'"]')?.focus({preventScroll:true});
  return;
 }
 if(action.dataset.deviceStatus) {
  state.deviceStatus=action.dataset.deviceStatus;
  render();
  main.querySelector('[data-device-status="'+state.deviceStatus+'"]')?.focus({preventScroll:true});
  return;
 }
 if(action.dataset.openFeed) {
  openFeed(action.dataset.openFeed);
  return;
 }
 if(action.dataset.camera) {
  Object.assign(state,{camera:action.dataset.camera,inboxCamera:action.dataset.camera,layout:1});
  render('matrix');
  main.querySelector('[data-setting="monitorCamera"]')?.focus({preventScroll:true});
  return;
 }
 if(action.dataset.inbox) {
  state.inbox=action.dataset.inbox;
  render();
  main.querySelector('[data-inbox="'+state.inbox+'"]').focus();
  return;
 }
 if(action.dataset.protocol) {
  state.protocol=action.dataset.protocol;
  state.protocolsOpen=true;
  render();
  main.querySelector('[data-protocol="'+state.protocol+'"]').focus();
  return;
 }
 switch(action.dataset.action) {
  case 'events': Object.assign(state,{query:'',status:'',kind:state.inboxKind,cam:state.inboxCamera,eventPage:1});go('events'); break;
  case 'cameras': go('cameras'); break;
  case 'transmission': go('transmission'); break;
  case 'pending': Object.assign(state,{query:'',status:'pending',kind:state.inboxKind,cam:state.inboxCamera,eventPage:1});go('events');break;
  case 'export': exportCsv(state.page==='events'?filteredEvents():forRange(state.page==='reports'?state.report:state.overview));break;
  case 'clear': Object.assign(state,{query:'',status:'',kind:'',cam:'',eventPage:1});render();document.querySelector('#event-search').focus();break;
  case 'prev': case 'next': {
   const step=action.dataset.action==='prev'?-1:1;
   state.eventPage+=step;
   updateResults();
   const nextButton=main.querySelector('[data-action="'+action.dataset.action+'"]:not(:disabled)')||main.querySelector('.table-footer button:not(:disabled)');
   nextButton?.focus();
   break;
  }
  case 'retry': {
   if(PpeBackend.enabled) break;
   const queue=events.filter(item=>item.delivery!=='ack');
   let saved=true;
   queue.forEach(item=>{item.delivery='ack';saved=persist(item)&&saved;});
   render();main.focus({preventScroll:true});
   notify(`Simulation acknowledged ${countEvents(queue.length)}.${saved?'':' Changes apply to this session only.'}`);
   break;
  }
  case 'close': modal.close();break;
  case 'note': case 'confirm': case 'dismiss': case 'reopen': saveReview(action.dataset.action);break;
 }
});
document.addEventListener('toggle',e=>{
 if(e.target.id==='delivery-protocols') state.protocolsOpen=e.target.open;
},true);
document.addEventListener('input',e=>{
 if(e.target.id==='event-search'){state.query=e.target.value;state.eventPage=1;updateResults();}
});
document.addEventListener('change',e=>{
 const key=e.target.dataset.setting;
 if(!key) return;
 if(key==='monitorCamera') {
  state.camera=e.target.value;
  state.inboxCamera=state.camera;
  render('matrix');
  main.querySelector('[data-setting="monitorCamera"]')?.focus({preventScroll:true});
  return;
 }
 state[key]=e.target.value;
 if(state.page==='events'){state.eventPage=1;updateResults();return;}
 render('chart');
 main.querySelector(`[data-setting="${key}"]`)?.focus();
});
function chartFeedback(e) {
 const point=e.target.closest('[data-chart-label]');
 if(point) point.closest('.chart-body').querySelector('.chart-note').textContent=point.dataset.chartLabel;
}
document.addEventListener('focusin',chartFeedback);
document.addEventListener('pointerover',chartFeedback);
function clearChartFeedback(event) {
 const point=event.target.closest('[data-chart-label]');
 if(!point || event.relatedTarget?.closest?.('[data-chart-label]')) return;
 const note=point.closest('.chart-body').querySelector('[data-chart-summary]');
 note.textContent=note.dataset.chartSummary;
}
document.addEventListener('pointerout',clearChartFeedback);
document.addEventListener('focusout',clearChartFeedback);
document.addEventListener('keydown',e=>{
 if(e.key==='Escape'&&sidebar.classList.contains('open')){ closeNav();document.querySelector('#menu').focus(); }
});
async function startDashboard() {
 if(!PpeBackend.enabled) { navigate(); return; }
 const badge=document.querySelector('.demo-note');
 badge.textContent='Connecting to event API…';
 events.splice(0);
 try {
  const {as_of,events:received}=await PpeBackend.loadEvents(cameras.map(camera=>camera.id));
  simDay=as_of;
  for(const event of received) events.push(event);
  const date=document.querySelector('.top-time time');
  date.dateTime=simDay;
  date.textContent=fullDate(simDay);
  badge.textContent='Backend events · Demo cameras';
 } catch(error) {
  console.error('PPE event API:',error);
  badge.textContent='Event API unavailable';
  notify('Could not load events. Check the endpoint, then reload.');
 }
 navigate();
}

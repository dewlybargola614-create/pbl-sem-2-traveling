// Passport photo: camera, guide, countdown and background removal. Everything stays on this iPad.
(()=>{
const PW=714,PH=900,g=i=>document.getElementById(i);
document.body.insertAdjacentHTML('beforeend',`<div id="cam" role="dialog" aria-label="Passport photo"><div class="cbox">
<div class="cv"><video id="cvid" playsinline muted autoplay></video><canvas id="cres" width="${PW}" height="${PH}"></canvas>
<svg id="cgd" viewBox="0 0 714 900" aria-hidden="true"><defs><mask id="cm"><rect width="714" height="900" fill="#fff"/><path d="M357 130c118 0 176 92 176 208 0 122-74 232-176 232S181 460 181 338c0-116 58-208 176-208z" fill="#000"/><path d="M40 900c0-150 84-222 210-262 24-8 38-24 42-60v-60h130v60c4 36 18 52 42 60 126 40 210 112 210 262z" fill="#000"/></mask></defs><rect width="714" height="900" fill="#0d1a2ecc" mask="url(#cm)"/><path d="M357 130c118 0 176 92 176 208 0 122-74 232-176 232S181 460 181 338c0-116 58-208 176-208z" fill="none" stroke="#fff" stroke-width="6" stroke-dasharray="18 12"/><path d="M150 338h62M502 338h62" stroke="#ffd23f" stroke-width="8" stroke-linecap="round"/></svg><div id="cnum"></div></div>
<div class="cs"><h2 id="ct"></h2><ul id="ctip"><li>Put your face inside the line.<span>把臉放在線裡面</span></li><li>Put your eyes between the yellow lines.<span>眼睛對準黃線</span></li><li>Look at the camera.<span>看鏡頭</span></li><li>No hat or mask.<span>不要戴帽子或口罩</span></li><li>Stand alone, in bright light.<span>一個人拍，站在明亮的地方</span></li></ul><p id="cmsg" role="status"></p>
<button type="button" class="save" id="cgo"></button><button type="button" class="c2" id="cre">Try again 重拍</button><label class="c2" id="cfile">Use the iPad camera app 用相機拍照<input type="file" accept="image/*" capture="user" hidden></label><button type="button" class="c2" id="cno">Cancel 取消</button></div></div></div>`);
const box=g('cam'),v=g('cvid'),res=g('cres'),rx=res.getContext('2d');let stream=null,seg=null,loading=null,done=null,mode='live',busy=false;
const msg=t=>g('cmsg').innerHTML=t||'';
const load=()=>loading||(loading=(async()=>{const m=await import('./seg/vision_bundle.mjs'),fs=await m.FilesetResolver.forVisionTasks(new URL('seg',location.href.split('#')[0]).href);seg=await m.ImageSegmenter.createFromOptions(fs,{baseOptions:{modelAssetPath:'seg/selfie.tflite',delegate:'CPU'},runningMode:'IMAGE',outputConfidenceMasks:true,outputCategoryMask:false})})().catch(e=>{loading=null;console.warn(e)}));
const stop=()=>{if(stream)stream.getTracks().forEach(t=>t.stop());stream=null;v.srcObject=null};
function show(m){mode=m;box.dataset.m=m;g('ct').innerHTML=m==='done'?'Is this photo OK?<span>這張可以嗎？</span>':'Take your passport photo<span>拍護照大頭照</span>';g('cgo').textContent=m==='done'?'Use this photo 使用這張':'Take photo 拍照';g('cgo').disabled=m==='none'}
async function start(){show('live');msg('Starting the camera… 開啟相機中');g('cgo').disabled=true;stop();
 try{if(!navigator.mediaDevices)throw 0;stream=await navigator.mediaDevices.getUserMedia({audio:false,video:{facingMode:'user',width:{ideal:1280},height:{ideal:960}}});if(!box.classList.contains('on')){stop();return}v.srcObject=stream;await v.play().catch(()=>{});g('cgo').disabled=false;msg('')}
 catch(e){show('none');msg('The camera is off. Tap “Allow” when the iPad asks, or use the button below.<br>相機沒有開啟。請按「允許」，或用下面的按鈕。')}}
function crop(src,w,h){const c=document.createElement('canvas');c.width=PW;c.height=PH;const s=Math.max(PW/w,PH/h);c.getContext('2d').drawImage(src,(PW-w*s)/2,(PH-h*s)/2,w*s,h*s);return c}
async function cut(shot){ // returns person on white, or null when nobody is found
 await Promise.race([load(),new Promise(r=>setTimeout(r,30000))]);const o=document.createElement('canvas');o.width=PW;o.height=PH;const c=o.getContext('2d');
 if(!seg){c.drawImage(shot,0,0);return{o,ok:false}}
 const r=seg.segment(shot),mk=r.confidenceMasks[r.confidenceMasks.length-1],mw=mk.width,mh=mk.height,a=mk.getAsFloat32Array().slice();r.close&&r.close();
 let sum=0;const m=document.createElement('canvas');m.width=mw;m.height=mh;const d=m.getContext('2d').createImageData(mw,mh);
 for(let i=0;i<a.length;i++){let k=(a[i]-.35)/.45;k=k<0?0:k>1?1:k;k=k*k*(3-2*k);sum+=k;d.data[i*4+3]=k*255}
 if(sum/a.length<.08)return null;m.getContext('2d').putImageData(d,0,0);
 c.imageSmoothingQuality='high';c.filter='blur(1.2px)';c.drawImage(m,0,0,PW,PH);c.filter='none';c.globalCompositeOperation='source-in';c.drawImage(shot,0,0);
 c.globalCompositeOperation='destination-over';c.fillStyle='#fff';c.fillRect(0,0,PW,PH);return{o,ok:true}}
async function use(shot){busy=true;g('cgo').disabled=true;stop();rx.clearRect(0,0,PW,PH);rx.drawImage(shot,0,0);show('done');g('cgo').disabled=true;msg('Making the background white… 背景變白中');
 let q;try{q=await cut(shot)}catch(e){console.warn(e);const o=crop(shot,PW,PH);q={o,ok:false}}busy=false;
 if(!q){await start();msg('We can’t see you. Move closer and try again.<br>看不到你，請靠近一點再拍一次。');return}
 rx.drawImage(q.o,0,0);done=q.o;g('cgo').disabled=false;msg(q.ok?'':'The background could not be changed. Try in front of a white wall.<br>背景無法變白，請站在白牆前再拍一次。')}
g('cgo').onclick=async()=>{if(busy)return;if(mode==='done'){close();window.onPassportPhoto(done);return}
 busy=true;g('cgo').disabled=true;load();for(const n of[3,2,1]){g('cnum').textContent=n;await new Promise(r=>setTimeout(r,800))}g('cnum').textContent='';if(!stream||!v.videoWidth){busy=false;return}use(crop(v,v.videoWidth,v.videoHeight))};
g('cre').onclick=()=>{if(!busy)start()};
g('cfile').querySelector('input').onchange=async e=>{const f=e.target.files[0];e.target.value='';if(!f)return;const i=new Image();i.src=URL.createObjectURL(f);try{await i.decode();use(crop(i,i.naturalWidth,i.naturalHeight))}catch(_){msg('Please try another photo. 請換一張照片')}finally{URL.revokeObjectURL(i.src)}};
const close=()=>{box.classList.remove('on');stop();g('cnum').textContent=''};g('cno').onclick=close;
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();else if(box.classList.contains('on')&&mode==='live'&&!busy)start()});
window.openCam=()=>{box.classList.add('on');done=null;start();load()};
})();

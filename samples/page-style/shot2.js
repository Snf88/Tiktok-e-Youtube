const {chromium}=require('playwright'),{spawn}=require('child_process'),path=require('path');
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const full=process.argv[2]=='full';const a=full?+process.argv[3]:0,z=full?+process.argv[4]:0;
const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log(''+e));await p.goto('file://'+path.resolve('page2.html'));await p.evaluate(()=>{draw(1);return document.fonts.ready});await p.waitForTimeout(300);
if(!full){for(const t of process.argv.slice(2)){await p.evaluate(t=>draw(t),+t);await p.screenshot({path:`h_${t}.jpg`,type:'jpeg',quality:80})}}
else{const ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',`q_${a}.mp4`]);for(let f=a;f<z;f++){await p.evaluate(t=>draw(t),f/30);const s=await p.screenshot({type:'jpeg',quality:93});if(!ff.stdin.write(s))await new Promise(r=>ff.stdin.once('drain',r))}ff.stdin.end();await new Promise(r=>ff.on('close',r))}
await b.close()})()

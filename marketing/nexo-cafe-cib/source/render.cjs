const {chromium}=require('playwright');const {spawn}=require('child_process');
(async()=>{
 const mode=process.argv[2]; const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1080,height:1920}});
 await p.goto('file://'+__dirname+'/'+(process.env.HTML||'video.html')); await p.evaluate(()=>document.fonts.ready); await p.waitForFunction(()=>window.READY!==false); await p.waitForTimeout(300);
 if(mode==='preview'){ for(const t of process.argv.slice(3)){ await p.evaluate(t=>seek(t),+t); await p.screenshot({path:`prev_${t}.png`}); } await b.close(); return; }
 const fps=30, D=await p.evaluate(()=>DURATION), N=Math.round(D*fps);
 const ff=spawn('ffmpeg',['-y','-f','image2pipe','-framerate',''+fps,'-c:v','mjpeg','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-preset','medium','-movflags','+faststart',(process.env.OUT||'out.mp4')],{stdio:['pipe','ignore','inherit']});
 for(let i=0;i<N;i++){ await p.evaluate(t=>seek(t),i/fps); const buf=await p.screenshot({type:'jpeg',quality:95}); if(!ff.stdin.write(buf)) await new Promise(r=>ff.stdin.once('drain',r)); }
 ff.stdin.end(); await new Promise(r=>ff.on('close',r)); await b.close();
})();

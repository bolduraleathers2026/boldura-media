const {chromium}=require('playwright');const fs=require('fs');
(async()=>{
 const b=await chromium.launch({executablePath:'/usr/bin/google-chrome'});
 const pg=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
 await pg.goto('file://'+__dirname+'/reel.html');await pg.evaluate(()=>document.fonts.ready);await pg.waitForFunction(()=>[...document.images].every(i=>i.complete&&i.naturalWidth>0));await pg.waitForTimeout(300);
 const ev=await pg.evaluate(()=>window.EVENTS);const dur=await pg.evaluate(()=>window.DUR);
 fs.writeFileSync('events.json',JSON.stringify({dur,ev}));
 const only=process.argv[2];fs.mkdirSync('frames',{recursive:true});
 const N=Math.round(dur*30);
 const list=only?only.split(',').map(Number).map(s=>Math.round(s*30)):[...Array(N).keys()];
 for(const f of list){await pg.evaluate(t=>render(t),f/30);
  await pg.screenshot({path:only?`stills/s_${(f/30).toFixed(2)}.png`:`frames/f${String(f).padStart(4,'0')}.png`,type:'png'});}
 await b.close();})();

const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const L=process.argv.slice(2);
const one=async e=>{for(const [k,d] of [['lo',1],['hi',2]]){const p=await b.newPage({viewport:{width:2172,height:1629},deviceScaleFactor:d});await p.goto(`file://${__dirname}/era/${e}_${k}.html`);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);await p.screenshot({path:`${__dirname}/era/${e}_${k}.jpg`,type:'jpeg',quality:k=='lo'?87:82});await p.close()}};
for(let i=0;i<L.length;i+=3)await Promise.all(L.slice(i,i+3).map(one));await b.close()})()

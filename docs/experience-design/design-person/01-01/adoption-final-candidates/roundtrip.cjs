/* Exercise the Blockbench project's real load/serialize/reload path in the official web app. */
const fs=require('node:fs'), path=require('node:path'), crypto=require('node:crypto');
const {chromium}=require(require.resolve('playwright',{paths:[process.cwd(),'/opt/codex/runtimes/codex-primary-runtime/dependencies/node/node_modules']}));
const config={executablePath:process.env.CHROME_BIN,headless:true,
 proxy:process.env.HTTPS_PROXY?{server:process.env.HTTPS_PROXY}:undefined,
 args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']};
const out=process.env.BB_OUT||'/tmp/bb-final-evidence';
fs.mkdirSync(out,{recursive:true});
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
(async()=>{
 const b=await chromium.launch(config);
 try {
  const list=process.argv.slice(2).sort(), results=[];
  const initial=async()=>{const p=await b.newPage({ignoreHTTPSErrors:true,viewport:{width:1000,height:750}});await p.goto('https://web.blockbench.net/',{waitUntil:'commit',timeout:65000});await p.waitForFunction(()=>window.Blockbench?.version&&window.Codecs?.project,{},{timeout:65000});return p;};
  const page=await initial();
  const version=await page.evaluate(()=>Blockbench.version);
  if(version!=='5.2.4')throw Error('unexpected version '+version);
  for(const file of list){
    const n=path.basename(file), source=fs.readFileSync(file,'utf8');const p=page;
    const open=async (name,body)=>p.evaluate(({name,body})=>{
        const m=JSON.parse(body);
        Codecs.project.load(m,{path:name,name,content:body});
        if(Cube.all.length!==m.elements.length)throw Error('cube count: '+Cube.all.length+' versus '+m.elements.length);
        return {cubes:Cube.all.length,textures:Texture.all.length};
    },{name,body});
    try{
     const first=await open(n,source);
     const saved=await page.evaluate(async ()=>{
         // Wait for actual image decode before invoking the standard project serializer.
         await Promise.all(Texture.all.map(t=>t.img?.decode?.().catch(()=>{})));
         if(Texture.all.some(t=>!t.img?.naturalWidth))throw Error('Texture did not decode');
         const file=Codecs.project.compile();
         Project.saved=true;
         const didClose=await Project.close();
         if(didClose===false)throw Error('project did not close');
         return file;
     });
     const pf=path.join(out,n.replace('.bbmodel','--saved.bbmodel'));
     fs.writeFileSync(pf,saved);
     const reload=fs.readFileSync(pf,'utf8');
     const reopened=await open(path.basename(pf),reload);
     const again=await page.evaluate(async ()=>{
        await Promise.all(Texture.all.map(t=>t.img?.decode?.().catch(()=>{})));
        if(Texture.all.some(t=>!t.img?.naturalWidth))throw Error('Texture did not decode on reopen');
        return Codecs.project.compile();
     });
     if(!results.length) await page.screenshot({path:path.join(out,'blockbench-pilot.png')});
     await page.evaluate(async()=>{Project.saved=true;if(await Project.close()===false)throw Error('reopened project did not close');});
     const af=pf.replace('--saved','--reopened');fs.writeFileSync(af,again);
     results.push({file,sha:hash(source),saved_sha:hash(saved),reopened_sha:hash(again),saved:pf,reopened:af,first,reopened_view:reopened,version,status:'OPEN_SAVED_REOPENED'});
    }catch(e){results.push({file,version,status:'FAILED',error:e.message});console.error(n,e.message.slice(0,330));break;}
    console.log(results.at(-1).status,n);
    fs.writeFileSync(path.join(out,'results.json'),JSON.stringify(results,null,2)+'\n');
  }
  fs.writeFileSync(path.join(out,'results.json'),JSON.stringify(results,null,2)+'\n');
  if(results.length!==list.length||results.some(x=>x.status==='FAILED'))process.exitCode=1;
 } finally {await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});

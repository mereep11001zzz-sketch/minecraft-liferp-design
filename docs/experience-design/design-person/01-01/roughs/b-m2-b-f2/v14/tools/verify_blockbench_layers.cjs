/**
 * Execute the pinned official Blockbench TextureLayer load/save and Texture
 * compositing methods in a headless Canvas host. This is a source-method test,
 * not a claim that the full Blockbench GUI was launched.
 *
 * Usage: node verify_blockbench_layers.cjs --reference /path/to/reference
 * Cache these unmodified official files under the reference directory:
 * layers.ts, property.ts, textures.js, bbmodel.js, generic.ts, from the URLs
 * recorded in proof/blockbench-compatibility.json. The source SHA is pinned.
 * Requires Node >=24 and @napi-rs/canvas. The node:module TypeScript stripper
 * removes type syntax only; runtime methods are not reimplemented.
 */
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const crypto = require('node:crypto');
const {stripTypeScriptTypes} = require('node:module');
const {createCanvas, Image, ImageData, loadImage} = require('@napi-rs/canvas');
const VERSION = 'a9603c8f144de07ef2fad03102fe0ef648ff014e';
const V = path.resolve(__dirname, '..');
const refArg = process.argv.indexOf('--reference');
if (refArg < 0) throw new Error('Pass --reference DIR containing the pinned official sources.');
const REF = path.resolve(process.argv[refArg + 1]);
const sourcePaths = {
  'layers.ts': 'js/texturing/layers.ts',
  'property.ts': 'js/util/property.ts',
  'textures.js': 'js/texturing/textures.js',
  'bbmodel.js': 'js/formats/bbmodel.js',
  'generic.ts': 'js/formats/generic.ts',
};
const sha256 = b => crypto.createHash('sha256').update(b).digest('hex');
const sources = Object.fromEntries(Object.keys(sourcePaths).map(n => [n, fs.readFileSync(path.join(REF,n),'utf8')]));
const gitBlob = b => crypto.createHash('sha1').update(Buffer.concat([Buffer.from('blob '+Buffer.byteLength(b)+'\0'),Buffer.from(b)])).digest('hex');
const EXPECTED_GIT_BLOBS = {
  'layers.ts': '30442f49ef7fb9253a2719ba202d44566d2c4a55',
  'property.ts': '0de595efb8e316d8b9b7a0be888bb66e08b84449',
  'textures.js': 'c7b11f9cda590e773042c6b3f7cdc147b91dded4',
  'bbmodel.js': '66ccb9124a7157e700a743c729e68e9082e30eb0',
  'generic.ts': '6729669140308357ee5ea76f539d7d4096ea9061',
};
for (const [n,expected] of Object.entries(EXPECTED_GIT_BLOBS)) {
  if (expected && gitBlob(sources[n]) !== expected) throw new Error('Official source Git blob differs: '+n);
}
function tsRuntime(code) {
  return stripTypeScriptTypes(code.replace(/^import .*$/gm,'').replace(/^export /gm,''), {mode:'strip'});
}
function nativeMethod(name) {
  const lines=sources['textures.js'].split('\n');
  const start=lines.findIndex(l=>l.startsWith('\t'+name+'('));
  if(start<0) throw new Error('Missing native method '+name);
  let end=start+1;
  while(end<lines.length && !/^\t(?:[A-Za-z_$][\w$]*\(|get |set )/.test(lines[end])) end++;
  return lines.slice(start,end).join('\n');
}
const sandbox={
  console, structuredClone, Image, ImageData,
  document:{createElement(tag){if(tag!=='canvas')throw new Error('Unexpected DOM request '+tag);return createCanvas(1,1);}},
  isUUID:v=>typeof v==='string'&&/^[0-9a-f-]{36}$/.test(v), guid:()=>crypto.randomUUID(),
  Condition:()=>true,
  Merge:{
    string(i,d,k,valid){if(typeof d[k]==='string'&&(!valid||valid(d[k])))i[k]=d[k];},
    number(i,d,k){if(typeof d[k]==='number')i[k]=d[k];},
    boolean(i,d,k,valid){if(typeof d[k]==='boolean'&&(!valid||valid(d[k])))i[k]=d[k];},
  },
  isApp:false, Format:{image_editor:true}, UVEditor:{vue:{}},
  Painter:{getBlendModeCompositeOperation(mode){if(mode!=='default')throw new Error('Test only supports source-over default layers');return 'source-over';}},
  pathToExtension:p=>path.extname(p).slice(1),
};
sandbox.window=sandbox;
const context=vm.createContext(sandbox);
vm.runInContext(`Array.prototype.replace=function(values){this.splice(0,this.length,...values);return this;};
Array.prototype.empty=function(){this.length=0;return this;};
Array.prototype.remove=function(value){let i=this.indexOf(value);if(i>=0)this.splice(i,1);return this;};`,context);
const propertyRuntime=tsRuntime(sources['property.ts']);
vm.runInContext(propertyRuntime,context,{filename:'official-property.ts'});
const layerPrefix=sources['layers.ts'].split("TextureLayerItem.registerType('pixel_layer', TextureLayer);")[0];
const layerProperties=sources['layers.ts'].split('\n').filter(l=>l.startsWith('new Property(TextureLayer,')).join('\n');
vm.runInContext(tsRuntime(layerPrefix)+'\n'+layerProperties+`\nTextureLayerItem.registerType('pixel_layer', TextureLayer);\nthis.TextureLayer=TextureLayer; this.TextureLayerItem=TextureLayerItem;`,context,{filename:'official-layers.ts'});
const textureMethods=['getSaveCopy','extend','updateLayerChanges','getDataURL','updateImageFromCanvas'].map(nativeMethod).join('\n');
const textureProperties=sources['textures.js'].split('\n').filter(l=>/^\tnew Property\(Texture,/.test(l)).join('\n');
vm.runInContext(`class Texture {
 constructor(data) {
  this.uuid=data.uuid; this.layers=[]; this.layers_enabled=false; this.source='';
  this.canvas=document.createElement('canvas'); this.ctx=this.canvas.getContext('2d');
  this.img=new Image(); this.visible=true; this.internal=true; this.saved=true;
  for(let key in Texture.properties) Texture.properties[key].reset(this);
  this.extend(data);
 }
 ${textureMethods}
}
${textureProperties}
this.Texture=Texture;`,context,{filename:'official-texture-methods.js'});
function instantiate(data) {
  context.inputJSON=JSON.stringify(data);
  return vm.runInContext('new Texture(JSON.parse(inputJSON))',context);
}
async function ready(tex) {
  await Promise.all(tex.layers.map(layer=>layer.img.decode()));
}
async function imagePixels(url) {
  const im=await loadImage(url);const c=createCanvas(im.width,im.height);c.getContext('2d').drawImage(im,0,0);
  return {width:im.width,height:im.height,data:Buffer.from(c.getContext('2d').getImageData(0,0,im.width,im.height).data)};
}
function ensure(ok,message){if(!ok)throw new Error(message);}
async function main(){
 const results=[];
 const files=fs.readdirSync(path.join(V,'models')).filter(n=>n.endsWith('.bbmodel')).sort();
 ensure(files.length===12,'Expected 12 v14 editable models');
 for(const file of files){
  const raw=fs.readFileSync(path.join(V,'models',file));const model=JSON.parse(raw);
  const result={model:'models/'+file,sha256:sha256(raw),textures:[]};
  for(const source of model.textures){
   if(!source.layers_enabled)continue;
   const native=instantiate(source);await ready(native);
   ensure(native.layers.length===source.layers.length,'Layer count changed');
   native.updateLayerChanges(true);
   const composited=await imagePixels(native.source);const saved=await imagePixels(source.source);
   ensure(composited.width===saved.width&&composited.height===saved.height,'Composite dimensions differ');
   ensure(composited.data.equals(saved.data),'Native composite RGBA differs: '+file+' '+source.name);
   const editChecks=[];
   for (const feature of ['eyes','brows','mouth']) {
    const layer=native.layers.find(l=>l.name===feature);ensure(!!layer,'Missing editable feature '+feature);
    const originalPixels=layer.ctx.getImageData(0,0,layer.width,layer.height);
    layer.visible=false;native.updateLayerChanges(true);
    const hidden=await imagePixels(native.source);let hiddenChanges=0;
    for(let y=0;y<saved.height;y++)for(let x=0;x<saved.width;x++){
     const i=(y*saved.width+x)*4;
     if(!hidden.data.subarray(i,i+4).equals(saved.data.subarray(i,i+4))){
      hiddenChanges++;
      ensure(x>=layer.offset[0]&&x<layer.offset[0]+8&&y>=layer.offset[1]&&y<layer.offset[1]+8,'Visibility altered another face');
     }
    }
    ensure(hiddenChanges>0,'Feature visibility had no visible effect');
    layer.visible=true;layer.ctx.fillStyle='#ff00ff';layer.ctx.fillRect(0,0,1,1);native.updateLayerChanges(true);
    const edited=await imagePixels(native.source);let editedChanges=0;
    for(let y=0;y<saved.height;y++)for(let x=0;x<saved.width;x++){
     const i=(y*saved.width+x)*4;
     if(!edited.data.subarray(i,i+4).equals(saved.data.subarray(i,i+4))){
      editedChanges++;
      ensure(x===layer.offset[0]&&y===layer.offset[1],'One-pixel edit altered another coordinate');
     }
    }
    ensure(editedChanges===1,'Expected exactly one composited pixel from one-pixel edit');
    layer.ctx.putImageData(originalPixels,0,0);native.updateLayerChanges(true);
    ensure((await imagePixels(native.source)).data.equals(saved.data),'Restoring editable pixels failed');
    editChecks.push({layer:feature,visibility_changed_pixels:hiddenChanges,single_pixel_edit_changed_pixels:editedChanges,changed_only_expected_face_pixel:true,restored_identical:true});
   }
   const roundtrip=native.getSaveCopy(true);
   const reloaded=instantiate(roundtrip);await ready(reloaded);reloaded.updateLayerChanges(true);
   const again=await imagePixels(reloaded.source);
   ensure(again.data.equals(saved.data),'Native save/reload composite differs');
   const layers=[];
   for(let i=0;i<native.layers.length;i++){
    const a=native.layers[i],b=reloaded.layers[i];
    for(const key of ['name','offset','scale','opacity','visible','blend_mode','parent_uuid'])ensure(JSON.stringify(a[key])===JSON.stringify(b[key]),'Roundtrip field '+key);
    const ap=await imagePixels(a.canvas.toDataURL('image/png'));const bp=await imagePixels(b.canvas.toDataURL('image/png'));
    ensure(ap.data.equals(bp.data),'Layer pixel roundtrip differs');
    layers.push({name:a.name,type:a.type,size:[a.width,a.height],offset:Array.from(a.offset),scale:Array.from(a.scale),opacity:a.opacity,visible:a.visible,blend_mode:a.blend_mode,rgba_sha256:sha256(ap.data)});
   }
   result.textures.push({name:source.name,size:[native.width,native.height],layer_count:layers.length,layers,rgba_sha256:sha256(saved.data),composite_identical:true,native_save_reload_identical:true,editable_feature_checks:editChecks});
  }
  ensure(result.textures.length>=1,'No editable native layer texture '+file);
  results.push(result);
 }
 const proof={edition:'v14',passed:true,method:'Execute official TextureLayer constructor/extend/getSaveCopy and Texture.extend/getSaveCopy/updateLayerChanges/getDataURL/updateImageFromCanvas under a minimal host with real Canvas rasterization. Reopen each saved layer and recomposite after a native save/reload.',limitations:'Headless native-method verification. The full Blockbench GUI and complete project codec were not launched. Host stubs replace UI-only services; real official property and native layer runtime code is executed.',blockbench_commit:VERSION,blockbench_version:'5.2.4',node_version:process.version,layer_order:'array order bottom to top; source-over at 100% opacity; nearest sampling',reference_sources:Object.entries(sourcePaths).map(([name,p])=>({path:p,url:'https://github.com/JannisX11/blockbench/blob/'+VERSION+'/'+p,git_blob:gitBlob(sources[name]),sha256:sha256(sources[name])})),codec_inspection:{parse:'bbmodel.js creates new Texture(tex, tex.uuid) then loads source data URL; face texture indices resolved to texture UUIDs',save:'bbmodel.js calls tex.getSaveCopy and embeds tex.getDataURL; getSaveCopy serializes native layers',format:'Generic/free supports per-texture UV dimensions and optional Box UV; layers are Texture properties and do not need geometry.'},models:results};
 fs.mkdirSync(path.join(V,'proof'),{recursive:true});fs.writeFileSync(path.join(V,'proof','blockbench-compatibility.json'),JSON.stringify(proof,null,2)+'\n');
 console.log(JSON.stringify({passed:true,models:results.length,native_layer_textures:results.reduce((n,r)=>n+r.textures.length,0),proof:'proof/blockbench-compatibility.json'}));
}
main().catch(error=>{console.error(error.stack);process.exitCode=1;});

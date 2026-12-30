const fs=require('fs'),vm=require('vm'),assert=require('assert')
const path='Sketch MeaXure Stacks 3.5.6.sketchplugin/Contents/'
const src=fs.readFileSync(path+'Sketch/mark_bundle.js','utf8')
const env={}
vm.runInNewContext(src.replace('n(n.s=31)','globalThis.mods=e')+';__skpm_run("slice",{})',env)
const types=new Proxy({},{get:(o,k)=>k})
const stubs={0:{sketch:{Types:types,Style:{FillType:types}}},3:{toHTMLEncode:x=>x,emojiToEntities:x=>x},7:{tempLayers:{exists:()=>false}},26:{applyMasks:(l,r)=>r,updateMaskStackBeforeLayer(){}},27:{getSlice(){}},28:{renameIfIsMarker(){}},55:{getTextFragment(){}},56:{makeNote(){}},57:{},58:{getFlow(){}}}
function load(id){
 if(!stubs[id])env.mods[id]({},stubs[id]={},load)
 return stubs[id]
}
const api=load(env.mods.findIndex(f=>String(f).includes('t.getLayerData=function')))
function layer(id,parent,type='Group',extra={}){
 let x={id,name:id,parent,type,exportFormats:[],transform:{rotation:0},frame:{width:180,height:36,x:0,y:0,changeBasis(){return this}},style:{opacity:1,shadows:[],innerShadows:[],fills:[],borders:[]},...extra}
 if(parent)(parent.layers??=[]).push(x)
 return x
}
function run(root){
 let data={layers:[]}
 for(const x of load(10).getChildrenForExport(root)[0])api.getLayerData(root,x,data,false)
 return data.layers
}
let root=layer('root',null,'Artboard'),outer=layer('outer',root,'Group',{isFrame:true}),g=layer('stack',outer,'Group',{stackLayout:{}})
const fill=color=>({enabled:true,fillType:'Color',color})
g.style.fills=[fill('#ffffffff')]
g.style.borders=[{...fill('#eaeef1ff'),thickness:1}]
g.style.corners={radii:[8]}
layer('icon',g,'ShapePath').style.fills=[fill('#01020309')]
layer('plain',root)
layer('hidden',root,'Group',{hidden:true,isFrame:true})
layer('slice',root,'Group',{isFrame:true,exportFormats:[{}]})
let result=run(root)
assert.deepEqual(result.map(x=>x.name),['outer','stack','icon','plain','slice'])
let [,frame,icon,plain,slice]=result
assert.equal(frame.rect.width,180);assert.equal(frame.rect.height,36)
assert.equal(frame.type,'shape');assert.deepEqual(frame.radius,[8])
assert.equal(frame.borders[0].thickness,1);assert.equal(frame.borders[0].color['rgba-hex'],'#EAEEF1FF')
assert.equal(frame.fills[0].color['rgba-hex'],'#FFFFFFFF')
assert.equal(icon.fills[0].color['argb-hex'],'#09010203')
assert.equal(plain.type,'group');assert.equal(slice.type,'slice')
root.stackLayout={}
assert.equal(run(root)[0].name,'root')
const html=fs.readFileSync(path+'Resources/template.html','utf8')
const handler=html.match(/if\(e.altKey&&document.elementsFromPoint[\s\S]*?return i.state.selectedIndex=n.getIndex\(o\)/)[0]
const hits=[2,1,0].map(id=>({id,classList:{contains:()=>true}}))
const cycle=new Function('e','document','n','i','o',handler)
for(const [selectedIndex,next] of [[undefined,1],[2,1],[1,0],[0,2]])assert.equal(cycle({altKey:true},{elementsFromPoint:()=>hits},{getIndex:x=>x.id},{state:{selectedIndex}},hits[0]),next)
console.log('PASS')
const gradient={...fill('#000000ff'),fillType:'Gradient',sketchObject:{contextSettings:()=>({opacity:()=>0.1})},gradient:{gradientType:'Linear',stops:['#24d0f5ff','#2c8ef5ff','#ffffff80','#ffffff00'].map((color,i)=>({color,position:i/3}))}}
g.style.fills=[gradient,{...fill('#ffffff80'),opacity:0.5},{...fill('#ffffffFF'),opacity:0}]
g.style.corners.radii=[3.402823466385289e38]
g.frame.height=38;g.frame.width=132
g.style.opacity=0.6
const item=run(root).find(x=>x.name==='stack')
assert.deepEqual(item.radius,[19])
assert.equal(item.opacity,.6)
assert.deepEqual(item.fills[0].gradient.colorStops.map(s=>s.color['css-rgba']),['rgba(36,208,245,0.1)','rgba(44,142,245,0.1)','rgba(255,255,255,0.05)','rgba(255,255,255,0)'])
assert.equal(item.fills[1].color['css-rgba'],'rgba(255,255,255,0.25)')
assert.equal(item.fills[2].color.alpha,0)
const renderer={}
new Function('t','o',html.match(/t.renderFills=void 0;.*?return n.propertyType\("FILLS",t.join\(""\)\)}/)[0])(renderer,id=>id?{colorItem:x=>x['css-rgba'],propertyType:(k,v)=>v}:{localize:k=>k})
const output=renderer.renderFills(item)
assert(output.includes('Gradient 10%')&&output.includes('rgba(36,208,245,0.1)'))
console.log('PASS opacity, max radius, inspector')
// Exercise all marker style factories, including reuse of shared styles.
class MarkerStyle {
 constructor(type){this.styleType=type}
}
const markerSketch={
 Text:class {constructor(){this.style=new MarkerStyle('Text')}},
 ShapePath:class {constructor(){this.style=new MarkerStyle('Layer')}},
 Style:{FillType:types,BorderPosition:types},
 SharedStyle:{fromStyle({name,document,style}){
   assert(style instanceof MarkerStyle)
   assert(!('blur' in style))
   const shared={name,style}
   document['shared'+style.styleType+'Styles'].push(shared)
   return shared
 }}
}
Object.assign(markerSketch.Text,{Alignment:types,VerticalAlignment:types})
const markerModule={}
env.mods.find(f=>String(f).includes('t.MeaxureStyles=class'))({},markerModule,()=>({sketch:markerSketch}))
const doc={sharedLayerStyles:[],sharedTextStyles:[]}
const markers=new markerModule.MeaxureStyles(doc)
for(const key of ['size','spacing','coordinate','overlay','property','note']){
 const pair=markers[key]
 assert(pair.background.style.fills[0].color)
 assert.equal(pair.foreground.style.fontSize,12)
 assert.equal(pair.foreground.style.textColor,key==='note'?'#555555FF':'#FFFFFFFF')
 assert.strictEqual(markers[key].background,pair.background)
 assert.strictEqual(markers[key].foreground,pair.foreground)
}
assert.equal(markers.note.background.style.borders[0].thickness,1)
assert.equal(doc.sharedLayerStyles.length,6)
assert.equal(doc.sharedTextStyles.length,6)
assert(!/\.style=Object\.assign\(\{\},[^)]*\.style/.test(src))
console.log('PASS six marker styles and reuse')
const panel=fs.readFileSync(path+'Resources/panel/export.html','utf8')
for(const [,code] of panel.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g))new vm.Script(code)
assert(panel.includes('id="preview-scale"')&&panel.includes("previewScale: $('#preview-scale').val()"))
const scales=[]
const files={exportImage:(b,opt)=>scales.push(opt.scale),exportImageToBuffer:(b,opt)=>{scales.push(opt.scale);return Buffer.from('')},writeFile(){},buildTemplate(){}}
const preview=src.slice(src.indexOf('function mxPreviewScale('),src.indexOf('t.stopwatch=c.newStopwatch()',src.indexOf('function mxPreviewScale(')))
const [folder,embedded]=new Function('u',preview+';return [_,k]')(files)
for(const [width,resolution,mode,expected] of [[1920,1,'auto',1],[390,1,'auto',2],[1024,1,'auto',1],[780,2,'auto',1],[1920,1,'2',2],[390,1,'1',1],[3840,2,'auto',0.5]]){
 const board={frame:{width}},project={resolution,artboards:[{slug:'test',name:'test',width}]}
 folder(board,project,'',0,mode)
 embedded(board,project,0,'','',mode)
 assert.deepEqual(scales.splice(0),[expected,0.5,expected])
 assert.equal(project.artboards[0].width,width)
}
console.log('PASS preview scale in both export modes')
// Run bundled slice and file modules with an in-memory Sketch export destination.
const disk=new Map()
env.nil=null
env.NSFileManager={defaultManager:()=>({createDirectoryAtPath_withIntermediateDirectories_attributes_error(){}})}
env.NSData={dataWithContentsOfFile:file=>disk.get(file)}
stubs[17]={assetsPath:'assets'}
stubs[2]={context:{sketchObject:{}}}
stubs[0].sketch.export=(layer,options)=>{
 const bytes=layer.render(options.scales)
 if(options.output===null)return {toNSData:()=>({isEqualToData:file=>bytes.equals(file)})}
 const file='assets/'+layer.name+load(25).getScaleSuffix(Number(options.scales))+'.'+options.formats
 assert(!disk.has(file))
 disk.set(file,bytes)
}
delete stubs[27]
const slices=load(27)
function emit(id,render,name='背景',sizes=['1x','2x']){
 const target={}
 slices.getSlice({id,name,render,exportFormats:sizes.map(size=>({size,fileFormat:'png'}))},target)
 assert.equal(target.objectID,id)
 for(const asset of target.exportable)assert(disk.has('assets/'+decodeURI(asset.path)))
 return target.exportable.map(asset=>asset.path)
}
const render=scale=>Buffer.from('base'+scale)
const original=emit('original',render)
assert.deepEqual(emit('copy',render),original)
const diff=scale=>scale==='1'?render(scale):Buffer.from('changed')
const variant=emit('123456789',diff)
assert.equal(variant[0],original[0])
assert.notEqual(variant[1],original[1])
assert.deepEqual(emit('copy2',diff),variant)
assert.equal(disk.size,3)
assert.notDeepEqual(emit('other',render,'other'),original)
slices.clearSliceCache()
disk.clear()
assert.deepEqual(emit('original',render),original)
console.log('PASS PNG reuse, variants, references, cache reset')
const page356={type:'Page'},stack356={type:'Group',parent:page356}
let removed356=0
const sdk356=stubs[0].sketch
sdk356.Rectangle=class{constructor(x,y,width,height){Object.assign(this,{x,y,width,height})}}
const symbol356={type:'SymbolInstance',parent:stack356,frame:{width:16,height:16},name:'icon',id:'i',exportFormats:[],master:{id:'master',name:'icon',exportFormats:[{fileFormat:'svg',size:'1x'}]},duplicate(){return {...this,remove(){removed356++}}}}
sdk356.export=(x,opt)=>{
 assert.equal(x.parent,page356)
 assert.equal(x.frame.width,16)
 assert.notEqual(x,symbol356)
 assert.equal(opt.formats,'svg')
}
const svg356={}
slices.getSlice(symbol356,svg356)
assert.equal(svg356.exportable[0].path,'icon.svg')
assert.equal(removed356,1)
assert.equal(symbol356.parent,stack356)
slices.clearSliceCache()
sdk356.export=()=>{throw Error('forced export failure')}
assert.throws(()=>slices.getSlice(symbol356,{}),/forced export failure/)
assert.equal(removed356,2)
console.log('PASS SVG symbol isolation and cleanup')

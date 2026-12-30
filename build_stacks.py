from pathlib import Path
import json, shutil, zipfile
base=Path('Sketch MeaXure 2026.2.1 Fixed Slice Size.sketchplugin')
out=Path('Sketch MeaXure Stacks 3.5.6.sketchplugin')
shutil.copytree(base,out,dirs_exist_ok=True)
js=out/'Contents/Sketch/mark_bundle.js'
html=out/'Contents/Resources/template.html'
s=js.read_text()
def patch(a,b,num=1):
    global s
    assert s.count(a)==num,a
    s=s.replace(a,b)
patch('globalThis.context=context;', '''globalThis.context=context;
function mxFrame(g){
    if(!g || (g.type!=="Group" && g.type!=="Artboard")) return false;
    if(g.isFrame || g.isGraphicFrame || g.stackLayout) return true;
    return g.isFrame===undefined && (g.groupBehavior===1 || g.groupBehavior===2);
}
var mxStart=new Map();
''')
# Preserve post-order for masks, symbols and tints. Record the insertion point before children.
patch('let i=r.getTintInfo(o);','''if(mxFrame(o)){
    let start=new i;
    start.frameID=o.id;
    t.push(start);
}
let iTint=r.getTintInfo(o);''')
patch('i&&t.push(i);o.layers','iTint&&t.push(iTint);o.layers')
patch('i+=r,o.push({artboard:e,children:n})','i+=n.length,o.push({artboard:e,children:n})')
patch('t.getLayerData=function(e,t,n,y,b){','''t.getLayerData=function(e,t,n,y,b){
if(t instanceof m.LayerPlaceholder && t.frameID){
    mxStart.set(t.frameID,n.layers.length);
    return;
}
''')
patch('if(!function(e){return e.type==o.sketch.Types.Text||e.type==o.sketch.Types.Group','if(!function(e){return (e.type==="Artboard"&&!!e.stackLayout)||e.type==o.sketch.Types.Text||e.type==o.sketch.Types.Group')
patch('e.type==o.sketch.Types.Group?r.SMType.group','e.type==o.sketch.Types.Group&&!mxFrame(e)?r.SMType.group')
patch('if(n.layers.push(_),h.getFlow(t,_)','''if(mxFrame(t)&&mxStart.has(t.id)){
    _.isFrame=true;
    n.layers.splice(mxStart.get(t.id),0,_);
    mxStart.delete(t.id);
}else n.layers.push(_);
if(h.getFlow(t,_)''')
patch('if(t!=r.SMType.slice){let t=e.style','if(t!=r.SMType.slice||mxFrame(e)){let t=e.style')
patch('e.type!==o.sketch.Types.Group){n.radius','e.type!==o.sketch.Types.Group||mxFrame(e)){n.radius')
patch('n.css=e.CSSAttributes.filter','n.css=(e.CSSAttributes||[]).filter')
patch('if(e.type!==o.sketch.Types.ShapePath)return;let t=c(e.radius);','''if(e.type!==o.sketch.Types.ShapePath&&!mxFrame(e))return;
let corners=e.style&&e.style.corners;
if(corners&&corners.radii&&corners.radii.length)return c(Array.from(corners.radii));
if(mxFrame(e))return;
let t=c(e.radius);''')
patch('if(e.type!==r.sketch.Types.Group||!e.style.fills','if(mxFrame(e)||e.type!==r.sketch.Types.Group||!e.style.fills')
patch('if(e.type==r.sketch.Types.Group)return;let n=a[0]', 'if(e.type==r.sketch.Types.Group&&!mxFrame(e))return;let n=a[0]')
patch('if(n.style&&n.style.fills&&n.style.fills.length){let e=n.style.fills.filter(e=>e.enabled);if(!e.length)continue;t=e[0]}','if(!mxFrame(n)&&n.style&&n.style.fills&&n.style.fills.length){let e=n.style.fills.filter(e=>e.enabled);if(e.length)t=e[0]}')
patch('if(e.type==l.sketch.Types.Group||e.type==l.sketch.Types.SymbolInstance)return','if(e.type==l.sketch.Types.Group&&!mxFrame(e)||e.type==l.sketch.Types.SymbolInstance)return',2)
patch('if(e.type!==l.sketch.Types.ShapePath)return;let d=c.getLayerRadius','if(e.type!==l.sketch.Types.ShapePath&&!mxFrame(e))return;let d=c.getLayerRadius')
patch('if(!e)return{};let t=parseInt(e.substr','if(!e)return{};if(e.length===7)e+="ff";let t=parseInt(e.substr')
patch('o.toString(16).toUpperCase()+a.substr','("0"+o.toString(16)).slice(-2).toUpperCase()+a.substr')
patch('${r.toString(16)}','${("0"+r.toString(16)).slice(-2)}')
# Fill opacity is independent of both layer opacity and stop alpha.
patch('t.getBordersFromStyle=function(e){','''function paintOpacity(p){
    try{
        const settings=l(p.sketchObject,"contextSettings")||p.contextSettings;
        const value=settings?l(settings,"opacity"):p.opacity;
        if(value!=null&&isFinite(value))return Math.max(0,Math.min(1,Number(value)));
    }catch(error){}
    return 1;
}
function paintColor(hex,opacity){
    if(opacity===1||!hex)return a(hex);
    const byte=hex.length===9?parseInt(hex.slice(7),16):255;
    const alpha=Math.round(byte*opacity);
    return a(hex.slice(0,7)+("0"+alpha.toString(16)).slice(-2));
}
t.getBordersFromStyle=function(e){''')
patch('function s(e){return{type:e.gradientType','function s(e,opacity=1){return{type:e.gradientType')
patch('position:e.position,color:a(e.color)','position:e.position,color:paintColor(e.color,opacity)')
patch('switch(e){case o.sketch.Style.FillType.Color:r.color=a(n.color);break;case o.sketch.Style.FillType.Gradient:r.gradient=s(n.gradient);','r.opacity=paintOpacity(n);switch(e){case o.sketch.Style.FillType.Color:r.color=paintColor(n.color,r.opacity);break;case o.sketch.Style.FillType.Gradient:r.gradient=s(n.gradient,r.opacity);',2)
patch('return c(Array.from(corners.radii))','return c(Array.from(corners.radii).map(v=>v>1e30&&e.frame?Math.min(e.frame.width,e.frame.height)/2:v))')
# Use native Style wrappers. Plain copies include unsupported keys (blur)
# and omit actual style values implemented by prototype accessors.
start=s.index('function l(e,t,n,o){let i="layer"==o?')
end=s.index('t.MeaxureStyles=class',start)
s=s[:start]+'''function l(e,t,n,o){
    const owner=o==="text"?new r.sketch.Text({text:"Label"}):new r.sketch.ShapePath();
    const style=owner.style;
    Object.assign(style,{fills:[],borders:[],opacity:1,shadows:[],innerShadows:[]});
    if(o==="text")Object.assign(style,{
        alignment:r.sketch.Text.Alignment.center,verticalAlignment:r.sketch.Text.VerticalAlignment.center,
        fontFamily:"Helvetica Neue",fontSize:12,fontWeight:5,lineHeight:12,kerning:0
    });
    Object.assign(style,n);
    return r.sketch.SharedStyle.fromStyle({name:t,document:e,style:style});
}'''+s[end:]
for key in ('o','n'):
    patch('let '+key+'=t&&t.style?Object.assign({},t.style):new r.sketch.Style;',
          'if(t&&t.style)e.style=t.style;let '+key+'=e.style;')
patch(']),e.style=o}function u','])}function u')
patch('||"Helvetica Neue",e.style=n}(a,t.foreground)','||"Helvetica Neue"}(a,t.foreground)')
patch('e.style=Object.assign({},e.style,{textColor:"#FFFFFFFF"})','e.style.textColor="#FFFFFFFF"')
patch('g.style=Object.assign({},r.context.meaxureStyles.coordinate.background.style)','g.style=r.context.meaxureStyles.coordinate.background.style')
patch('l.style=Object.assign({},r.style)','l.style=r.style')
# Keep the document resolution and slice presets independent of preview rasterization.
patch('function _(e,t,n,r){t.artboards[r].imagePath','''function mxPreviewScale(board,resolution,mode){
    const density=Number(resolution)>0?Number(resolution):1;
    const wide=board.frame.width/density>=1024;
    const factor=mode==="1"||mode==="2"?Number(mode):(wide?1:2);
    return factor/density;
}
function _(e,t,n,r,mode){t.artboards[r].imagePath''')
patch('function k(e,t,n,r,o){let i=JSON.parse(JSON.stringify(t.artboards[n]))','function k(e,t,n,r,o,mode){let i=JSON.parse(JSON.stringify(t.artboards[n]))')
patch('scale:2/t.resolution','scale:mxPreviewScale(e,t.resolution,mode)',2)
patch('advancedMode:r.exportOption','previewScale:r.previewScale,advancedMode:r.exportOption')
patch('_(s,T,t.savePath,o):k(s,T,o,t.savePath,w)','_(s,T,t.savePath,o,n.previewScale):k(s,T,o,t.savePath,w,n.previewScale)')
panel=html.parent/'panel/export.html'
body=panel.read_text().replace('class="list">','class="list" style="height:328px">',1)
idx=body.index("var data = {",body.index("$('#submit').click"))
idx=body.index('order:',idx)
body=body[:idx]+"""previewScale: $('#preview-scale').val(),
                        """+body[idx:]
idx=body.index("""'<button id="submit" """)
body=body[:idx]+"""'<label style="display:flex;align-items:center;justify-content:space-between;height:32px;margin-bottom:8px">' + _('Preview scale'),
                    '<select id="preview-scale" style="width:174px;height:26px;font-size:12px">',
                    '<option value="auto">' + _('Auto (1x at 1024px+)') + '</option>',
                    '<option value="1">1×</option><option value="2">2×</option></select></label>',
                    """+body[idx:]
panel.write_text(body)
for locale,title,option in [('zh-cn','预览图倍率','自动（宽 ≥ 1024px 用 1×）'),('zh-tw','預覽圖倍率','自動（寬 ≥ 1024px 用 1×）')]:
    file=html.parent/'i18n'/(locale+'.json')
    table=json.loads(file.read_text())
    table.update({'Preview scale':title,'Auto (1x at 1024px+)':option})
    file.write_text(json.dumps(table,ensure_ascii=False,indent=2))
# Compare PNGs before allocating a collision suffix. Keep each layer's own ID.
idx=s.index('let s=[],l={},c={};function u(e)')
end=s.index('function u(e)',idx)
s=s[:idx]+'''let s=[],l={},c={},variants=new Map();
function mxMatch(layer,format,entries){
    if(!entries)return;
    try{
        const buffer=o.exportImageToBuffer(layer,format);
        const bytes=buffer.toNSData();
        for(const asset of entries){
            const file=NSData.dataWithContentsOfFile(r.assetsPath+"/"+decodeURI(asset.path));
            if(file&&bytes.isEqualToData(file))return asset;
        }
    }catch(err){
        console.log("MeaXure: exporting separate slice",String(err));
    }
}
'''+s[end:]
patch('t.clearSliceCache=function(){s=[],l={},c={}}','t.clearSliceCache=function(){s=[],l={},c={},variants.clear()}')
start=s.index('let t=d(e.prefix),a=e.suffix||"",s=f(n,a),c=h(')
end=s.index('}finally{u!==e',start)
s=s[:start]+'''const prefix=d(e.prefix),spec=f(n,e.suffix||"");
const key=JSON.stringify([prefix,spec.name,spec.suffix,e.format,e.scale]);
const png=String(e.format).toLowerCase()==="png";
const entries=variants.get(key);
const same=mxMatch(u,e,entries);
if(same){l.push(same);continue}
const name=h(spec.name,i,prefix,spec.suffix,e.format,e.scale);
const display=p(name,prefix,spec.suffix,e.scale);
const path=o.exportImage(u,{scale:e.scale,prefix,suffix:spec.suffix,format:e.format},r.assetsPath,"",name);
const asset={name:display,displayName:display,format:e.format,path:path.replace(/^[/]/,"")};
l.push(asset);
if(png){
    if(entries)entries.push(asset);
    else variants.set(key,[asset]);
}
}'''+s[end:]
# Isolate symbol SVGs from ancestor clipping and stack transforms.
patch('function mxMatch(layer,format,entries){','''function mxWrite(layer,options,dir,name){
    const write=target=>o.exportImage(target,options,dir,"",name);
    if(layer.type!==i.sketch.Types.SymbolInstance||String(options.format).toLowerCase()!=="svg")return write(layer);
    let page=layer.parent;
    while(page&&page.type!==i.sketch.Types.Page)page=page.parent;
    if(!page||layer.parent===page)return write(layer);
    const width=layer.frame.width,height=layer.frame.height;
    const copy=layer.duplicate();
    try{
        copy.parent=page;
        copy.hidden=false;
        copy.frame=new i.sketch.Rectangle(0,0,width,height);
        return write(copy);
    }finally{
        copy.remove();
    }
}
function mxMatch(layer,format,entries){''')
patch('const path=o.exportImage(u,{scale:e.scale,prefix,suffix:spec.suffix,format:e.format},r.assetsPath,"",name);','const path=mxWrite(u,{scale:e.scale,prefix,suffix:spec.suffix,format:e.format},r.assetsPath,name);')
js.write_text(s)
s=html.read_text()
patch('return i.state.selectedIndex=n.getIndex(o),','''if(e.altKey&&document.elementsFromPoint){
    const hits=document.elementsFromPoint(e.clientX,e.clientY).filter(el=>el.classList.contains("layer"));
    const current=hits.findIndex(el=>n.getIndex(el)==i.state.selectedIndex);
    if(hits.length>1)o=hits[(Math.max(0,current)+1)%hits.length];
}
return i.state.selectedIndex=n.getIndex(o),''')
patch('i.localize(a.fillType)+','i.localize(a.fillType)+(a.opacity<1?" "+Math.round(a.opacity*10000)/100+"%":"")+')
patch('i.localize(r.fillType)+','i.localize(r.fillType)+(r.opacity<1?" "+Math.round(r.opacity*10000)/100+"%":"")+')
patch('let i=e.borders[t];o.push','let i=e.borders[t];if(!i.color)return arguments[1];o.push')
html.write_text(s)
manifest=js.with_name('manifest.json')
data=json.loads(manifest.read_text())
data.update(version='3.5.6',name='Sketch MeaXure Stacks')
data['menu']['title']='Sketch MeaXure Stacks 3.5.6'
manifest.write_text(json.dumps(data,ensure_ascii=False,indent=2))
with zipfile.ZipFile(str(out)+'.zip','w',zipfile.ZIP_DEFLATED) as z:
    for f in out.rglob('*'):
        if f.is_file() and f.name!='.DS_Store':z.write(f)

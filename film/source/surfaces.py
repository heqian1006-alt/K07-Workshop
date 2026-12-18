# Photographic surfaces, triplanar coordinates in metres. All inputs packed on save.
from pathlib import Path
mapdir=Path('/content/maps') if bpy.app.background else base/'maps'
def scan(mtname,asset,span,dark):
    m=mt[mtname];g=m.node_tree;n=g.nodes;link=g.links.new
    p=next(o for o in n if o.type=='BSDF_PRINCIPLED')
    def nn(k,x,y):
        a=n.new('ShaderNode'+k);a.location=(x,y);return a
    xyz=nn('NewGeometry',-1940,580)
    sc=nn('VectorMath',-1730,580);sc.operation='SCALE';sc.inputs['Scale'].default_value=1/span;link(xyz.outputs[0],sc.inputs[0])
    def img(tag,y):
        tex=nn('TexImage',-1510,y)
        tex.image=b.images.load(str(mapdir/(asset+'_'+tag+'.jpg')),check_existing=True)
        if tag!='Diffuse':tex.image.colorspace_settings.name='Non-Color'
        tex.projection='BOX';tex.projection_blend=.055;link(sc.outputs[0],tex.inputs[0]);return tex.outputs[0]
    def mathn(a,b,fn,x,y):
        op=nn('Math',x,y);op.operation=fn;link(a,op.inputs[0])
        if type(b)==float:op.inputs[1].default_value=b
        else:link(b,op.inputs[1])
        return op.outputs[0]
    color=img('Diffuse',970);rough=img('Rough',620);height=img('Displacement',260)
    tint=nn('VectorMath',-1000,950);tint.operation='MULTIPLY';tint.inputs[1].default_value=dark
    link(color,tint.inputs[0]);link(tint.outputs[0],p.inputs['Base Color'])
    if mtname=='macadam':
        p.inputs['Metallic'].default_value=.094;p.inputs['Coat Weight'].default_value=.96;p.inputs['Coat IOR'].default_value=1.334
        wet=next(a for a in n if a.type=='MAP_RANGE');wet.inputs[1].default_value=.406;wet.inputs[2].default_value=.57
        wet.inputs[3].default_value=.018;wet.inputs[4].default_value=.36
        mod=mathn(rough,.41,'MULTIPLY',-1170,560)
        rr=mathn(mod,wet.outputs[0],'ADD',-228,433);link(rr,p.inputs['Roughness'])
        bump=nn('Bump',-415,-648);bump.inputs[0].default_value=.57;bump.inputs[1].default_value=.079
        link(height,bump.inputs['Height']);fineb=next(a for a in n if a.type=='BUMP' and a!=bump)
        link(bump.outputs[0],fineb.inputs['Normal']);fineb.inputs[1].default_value=.033
        drops=nn('TexNoise',-1190,-732);link(xyz.outputs[0],drops.inputs[0]);drops.inputs['Scale'].default_value=1.48;drops.inputs['Detail'].default_value=6;drops.inputs['Roughness'].default_value=.69
        ripple=nn('Bump',-507,-972);ripple.inputs[0].default_value=.41;ripple.inputs[1].default_value=.045
        link(drops.outputs[0],ripple.inputs['Height']);link(ripple.outputs[0],p.inputs['Coat Normal'])
    else:
        p.inputs['Coat Weight'].default_value=.38
        link(mathn(rough,.71,'MULTIPLY',-747,580),p.inputs['Roughness'])
        bump=nn('Bump',-518,298);bump.inputs[0].default_value=.6;bump.inputs[1].default_value=.068
        link(height,bump.inputs['Height']);link(bump.outputs[0],p.inputs['Normal'])
scan('macadam','worn_asphalt',3.75,(.37,.375,.39))
scan('granite','concrete',4.3,(.19,.21,.24))
for nm,c,a in [('sodium',(1,.48,.16),2.2),('fluor',(.73,.87,1),4.6),('brake',(1,.015,.002),11),('tail',(.54,.002,.0005),1.27),('projector',(.82,.935,1),64),('indicator',(1,.24,.024),8),('plate',(.48,.36,.118),.2)]:
    mat(nm,c,.17,.282,a)
for nm,c in [('plum',(.106,.005,.007)),('oxblood',(.29,.017,.006)),('ink',(.008,.012,.022)),('pewter',(.085,.105,.126)),('cream',(.37,.36,.34)),('cabglass',(.003,.007,.013)),('nitrile',(.009,.008,.009)),('nickel',(.29,.29,.28))]:
    g,p=mat(nm,c,.77 if nm!='nitrile' else .01,.236 if nm!='nitrile' else .526)
    p.inputs['Coat Weight'].default_value=.91 if nm!='nitrile' else .13
    p.inputs['Coat Roughness'].default_value=.078
    grain=g.nodes.new('ShaderNodeTexNoise');grain.location=(-500,-100);grain.inputs['Scale'].default_value=176;grain.inputs['Detail'].default_value=3
    bump=g.nodes.new('ShaderNodeBump');bump.location=(-238,-139);bump.inputs['Strength'].default_value=.16;bump.inputs['Distance'].default_value=.0021
    g.links.new(grain.outputs[0],bump.inputs['Height']);g.links.new(bump.outputs[0],p.inputs['Coat Normal'])

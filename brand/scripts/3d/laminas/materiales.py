"""materiales.py [x.blend salida.blend] : acabado de materiales sobre las texturas horneadas (no vuelve a hornear).
Piel: flocado mate con brillo rasante y un poco de luz que entra. Ojos con cornea, nariz humeda. Felpa con pelusa. Cuero con capa. Se usa suelto o con `import materiales; materiales.mejora()`."""
import bpy
def mejora():
    hechos=[]
    for m in bpy.data.materials:
        if not m.use_nodes or not m.name.startswith('Weima') or m.get('acabado'): continue
        nt=m.node_tree; N=nt.nodes; L=nt.links; p=next((n for n in N if n.type=='BSDF_PRINCIPLED'),None)
        if not p: continue
        I=p.inputs; k=m.name[6:]; nm=next((n for n in N if n.type=='NORMAL_MAP'),None)
        def ruido(esc,det=3):
            c=N.new('ShaderNodeTexCoord'); q=N.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=esc; q.inputs['Detail'].default_value=det; L.new(c.outputs['Object'],q.inputs['Vector']); return q.outputs['Fac']
        def lin(src,a,b):      # a + b*src
            x=N.new('ShaderNodeMath'); x.operation='MULTIPLY_ADD'; L.new(src,x.inputs[0]); x.inputs[1].default_value=b; x.inputs[2].default_value=a; x.use_clamp=True; return x.outputs[0]
        if k in('Piel','Oreja','Cuerpo','CuerpoDesnudo'):
            L.new(lin(ruido(70),.56,.14),I['Roughness']); I['Sheen Weight'].default_value=.24; I['Sheen Roughness'].default_value=.42; I['Sheen Tint'].default_value=(1,.94,.88,1)
            I['Subsurface Weight'].default_value=.14; I['Subsurface Radius'].default_value=(.9,.55,.4); I['Subsurface Scale'].default_value=.012
            if nm: nm.inputs['Strength'].default_value=1.2
        elif k=='Cara':
            r=I['Roughness'].links[0].from_socket if I['Roughness'].links else None
            if r:
                d=N.new('ShaderNodeMath'); d.operation='SUBTRACT'; L.new(r,d.inputs[0]); d.inputs[1].default_value=.46; ab=N.new('ShaderNodeMath'); ab.operation='ABSOLUTE'; L.new(d.outputs[0],ab.inputs[0]); nar=lin(ab.outputs[0],1,-22)      # mascara de la nariz por su rugosidad
                rr=N.new('ShaderNodeMath'); rr.operation='MULTIPLY_ADD'; L.new(nar,rr.inputs[0]); rr.inputs[1].default_value=-.17; L.new(r,rr.inputs[2]); L.new(rr.outputs[0],I['Roughness'])
                ojo=lin(r,1,-5.5); co=N.new('ShaderNodeMath'); co.operation='MULTIPLY_ADD'; L.new(nar,co.inputs[0]); co.inputs[1].default_value=.45; L.new(ojo,co.inputs[2]); co.use_clamp=True; L.new(co.outputs[0],I['Coat Weight'])
            I['Coat Roughness'].default_value=.04; I['Coat IOR'].default_value=1.45
        elif k in('Capucha','Ropa','Playera','Pantalon'):
            I['Sheen Weight'].default_value=.3; I['Sheen Roughness'].default_value=.5
            if nm: nm.inputs['Strength'].default_value=1.15
        elif k=='Tenis':
            I['Coat Weight'].default_value=.16; I['Coat Roughness'].default_value=.22
            if nm: nm.inputs['Strength'].default_value=1.15
        # microdetalle: relieve fino encima del relieve horneado (poro, pelusa, grano de cuero)
        micro={'Piel':(950,.10,.0005,'r'),'Oreja':(950,.10,.0005,'r'),'Cuerpo':(950,.10,.0005,'r'),'CuerpoDesnudo':(950,.10,.0005,'r'),'Capucha':(1500,.32,.0009,'r'),'Ropa':(1500,.32,.0009,'r'),'Playera':(1900,.22,.0006,'r'),'Pantalon':(1300,.3,.0008,'r'),'Tenis':(620,.2,.0006,'v')}.get(k)
        if micro and nm:
            esc,fu,di,tipo=micro; c=N.new('ShaderNodeTexCoord')
            if tipo=='v': q=N.new('ShaderNodeTexVoronoi'); q.inputs['Scale'].default_value=esc; sal=q.outputs['Distance']
            else: q=N.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=esc; q.inputs['Detail'].default_value=2; sal=q.outputs['Fac']
            L.new(c.outputs['Object'],q.inputs['Vector']); bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=fu; bu.inputs['Distance'].default_value=di; L.new(sal,bu.inputs['Height']); L.new(nm.outputs[0],bu.inputs['Normal']); L.new(bu.outputs[0],I['Normal'])
        # oclusion ambiental en el render: asienta pliegues y uniones, encima de la que va horneada en el color
        bc=I['Base Color']
        if bc.links:
            src=bc.links[0].from_socket; ao=N.new('ShaderNodeAmbientOcclusion'); ao.samples=8; ao.inputs['Distance'].default_value=.045; L.new(src,ao.inputs['Color']); mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=.5
            L.new(src,mx.inputs[6]); L.new(ao.outputs['AO'],mx.inputs[7]); L.new(mx.outputs[2],bc)
        # borde fresnel: el canto que mira de lado se enciende un poco, como contraluz en vinil
        if k!='Cara':
            lw=N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value=.18; pw=N.new('ShaderNodeMath'); pw.operation='POWER'; L.new(lw.outputs['Facing'],pw.inputs[0]); pw.inputs[1].default_value=3.2
            fz=N.new('ShaderNodeMath'); fz.operation='MULTIPLY'; L.new(pw.outputs[0],fz.inputs[0]); fz.inputs[1].default_value={'Capucha':.20,'Ropa':.16}.get(k,.26); oc=N.new('ShaderNodeAmbientOcclusion'); oc.samples=8; oc.inputs['Distance'].default_value=.3; op=N.new('ShaderNodeMath'); op.operation='POWER'; L.new(oc.outputs['AO'],op.inputs[0]); op.inputs[1].default_value=2.2; fo=N.new('ShaderNodeMath'); fo.operation='MULTIPLY'; L.new(fz.outputs[0],fo.inputs[0]); L.new(op.outputs[0],fo.inputs[1])      # en lo tapado (bajo la oreja, dentro del gorro) el borde se apaga: si no, brilla en la sombra
            L.new(fo.outputs[0],I['Emission Strength']); I['Emission Color'].default_value=(1,.95,.88,1)
        m['acabado']=3; hechos.append(k)
    return hechos
if __name__=='__main__':
    import sys,os; bpy.ops.wm.open_mainfile(filepath=os.path.abspath(sys.argv[1])); print('acabado en',mejora()); bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[2]),compress=True)

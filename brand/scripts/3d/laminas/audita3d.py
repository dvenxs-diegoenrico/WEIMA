"""audita3d.py a.blend [b.blend ...] : revisa en cada archivo las tecnicas de render pedidas y dice cuales tiene.
Con MEJORA=1 aplica antes el acabado de materiales.mejora(), que es como se renderiza Weima."""
import bpy,sys,os; sys.path.insert(0,'.')
def nodos(nt,acc):
    for n in nt.nodes:
        acc.append(n)
        if n.type=='GROUP' and n.node_tree: nodos(n.node_tree,acc)
for f in sys.argv[1:]:
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(f)); N=[]
    if os.environ.get('MEJORA'):
        import materiales; materiales.mejora()
    for m in bpy.data.materials:
        if m.use_nodes: nodos(m.node_tree,N)
    for w in bpy.data.worlds:
        if w.use_nodes: nodos(w.node_tree,N)
    P=[n for n in N if n.type=='BSDF_PRINCIPLED']; ent=lambda n,k: n.inputs[k].default_value if k in n.inputs else 0; lig=lambda n,k: k in n.inputs and n.inputs[k].is_linked
    car=sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH'); sub=sum(1 for o in bpy.data.objects for m in getattr(o,'modifiers',[]) if m.type in('SUBSURF','MULTIRES'))
    L=[o for o in bpy.data.objects if o.type=='LIGHT']
    r={'ruido procedural':any(n.type in('TEX_NOISE','TEX_VORONOI','TEX_MUSGRAVE','TEX_WAVE') for n in N),
       'mapa de normales':any(n.type in('NORMAL_MAP','BUMP') for n in N),
       'oclusion ambiental':any(n.type=='AMBIENT_OCCLUSION' for n in N),
       'capa transparente (coat)':any(ent(n,'Coat Weight')>0 or lig(n,'Coat Weight') for n in P),
       'mapa de rugosidad':any(lig(n,'Roughness') for n in P),
       'dispersion bajo la superficie':any(ent(n,'Subsurface Weight')>0 or lig(n,'Subsurface Weight') for n in P),
       'piso que refleja':any((not lig(n,'Roughness') and ent(n,'Roughness')<.25) for n in P),
       'niebla volumetrica':any(n.type in('VOLUME_SCATTER','PRINCIPLED_VOLUME') for n in N),
       'luz emisiva':any(n.type=='EMISSION' or ent(n,'Emission Strength')>0 for n in N),
       'borde fresnel':any(n.type in('FRESNEL','LAYER_WEIGHT') for n in N),
       'causticas':any(l.data.cycles.is_caustics_light for l in L),
       'luces':f"{len(L)} ({','.join(sorted(set(o.data.type for o in L)))})",
       'malla':f'{car} caras, {sub} objetos con subdivision',
       'imagenes':', '.join(sorted(i.name for i in bpy.data.images if i.size[0]>0))[:160]}
    print('\n==',f); [print(f'  {k:32s}',v) for k,v in r.items()]

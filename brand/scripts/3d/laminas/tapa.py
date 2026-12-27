import bpy,bmesh,os
bpy.ops.wm.open_mainfile(filepath='f18.blend'); me=bpy.data.objects['Capucha'].data; b=bmesh.new(); b.from_mesh(me); uv=b.loops.layers.uv.active
E=[e for e in b.edges if e.is_boundary]; print('abiertas',len(E),[tuple(round(c*1302) for c in e.verts[0].co) for e in E])
sig={}
for e in E: l=e.link_loops[0]; sig[l.link_loop_next.vert]=(l.vert,l[uv].uv.copy())      # recorrido inverso al de la cara vecina
U={v2:u for _,(v2,u) in sig.items()}; vis=set(); nuevas=0
for v0 in list(sig):
    if v0 in vis: continue
    L=[v0]; vis.add(v0); v=sig[v0][0]
    while v!=v0: L.append(v); vis.add(v); v=sig[v][0]
    print('hoyo de',len(L))
    while len(L)>=3:
        q=L[:4]; f=b.faces.new(q); f.smooth=True; f.material_index=0; nuevas+=1
        for l in f.loops: l[uv].uv=U[l.vert]
        L=[L[0]]+L[3:]
print('caras nuevas',nuevas,'abiertas ahora',sum(e.is_boundary for e in b.edges),'no-manifold',sum(len(e.link_faces)>2 for e in b.edges)); b.normal_update(); b.to_mesh(me); b.free(); print('deslizador',[k.name for k in me.shape_keys.key_blocks]); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('f19.blend'))

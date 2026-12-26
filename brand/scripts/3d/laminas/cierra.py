"""cierra.py a.blend ... : tapa hoyos chicos de la malla con cuadros, sin mover puntos (conserva UV, pesos y deslizadores)"""
import bpy,bmesh,sys,os
for p in sys.argv[1:]:
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(p))
    for o in bpy.data.objects:
        if o.type!='MESH': continue
        b=bmesh.new(); b.from_mesh(o.data); e=[x for x in b.edges if x.is_boundary]
        if e:
            c=[tuple(round(v) for v in (x.verts[0].co.x*1302,450-x.verts[0].co.y*1302,40+(1-x.verts[0].co.z)*1302)) for x in e]; n0=len(b.faces); nue=bmesh.ops.holes_fill(b,edges=e,sides=12)['faces']; u=b.loops.layers.uv.active
            for f in list(nue):
                f.smooth=True; f.material_index=f.edges[0].link_faces[0].material_index
                for l in f.loops:
                    q=[k for k in l.vert.link_loops if k.face not in nue]
                    if u and q: l[u].uv=q[0][u].uv
                vs=list(f.verts)
                if len(vs)==6: bmesh.utils.face_split(f,vs[0],vs[3])
            print(p,o.name,'hoyo en (X,D,Z)',c,'caras nuevas',len(b.faces)-n0,'abiertas ahora',sum(x.is_boundary for x in b.edges),'cuadros',all(len(f.verts)==4 for f in b.faces)); b.to_mesh(o.data)
        b.free()
    bpy.ops.wm.save_mainfile(compress=True)

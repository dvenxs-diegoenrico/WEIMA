# Proyecta las vistas del giro sobre la malla como color por vértice.
import bpy, bmesh, sys, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from PIL import Image
blend, sprite, out = sys.argv[1:4]
bpy.ops.wm.open_mainfile(filepath=blend)
ob = [o for o in bpy.data.objects if o.type == 'MESH'][0]
me = ob.data
# más resolución para el color: subdividir no, la malla ya tiene ~72k caras
sp = np.array(Image.open(sprite).convert('RGBA')).astype(np.float32) / 255
FW = sp.shape[1] // 8
# vista: (cuadro, dirección hacia la cámara, eje u)
VIEWS = [(0, Vector((0, -1, 0)), lambda p: p.x),
         (4, Vector((0, 1, 0)), lambda p: -p.x),
         (2, Vector((-1, 0, 0)), lambda p: -p.y),
         (6, Vector((1, 0, 0)), lambda p: p.y)]
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
tree = BVHTree.FromBMesh(bm)
co = [v.co.copy() for v in bm.verts]; nr = [v.normal.copy() for v in bm.verts]
N = len(co); acc = np.zeros((N, 3)); wsum = np.zeros(N)
for f, d, U in VIEWS:
    img = sp[:, f * FW:(f + 1) * FW]
    a = img[..., 3] > .5; ys, xs = np.nonzero(a)
    top, bot = ys.min(), ys.max(); cxi = (xs.min() + xs.max()) / 2
    us = np.array([U(c) for c in co]); cxm = (us.min() + us.max()) / 2
    s = (bot - top) / 1.0  # altura del modelo = 1
    for i in range(N):
        w = nr[i].dot(d)
        if w <= .05: continue
        hit = tree.ray_cast(co[i] + d * 1e-3, d, 5)
        if hit[0] is not None: continue
        px = cxi + (us[i] - cxm) * s; py = bot - co[i].z * s
        xi, yi = int(round(px)), int(round(py))
        if not (0 <= xi < FW and 0 <= yi < img.shape[0]) or img[yi, xi, 3] < .5: continue
        ww = w ** 3
        acc[i] += img[yi, xi, :3] * ww; wsum[i] += ww
print('sin color:', int((wsum == 0).sum()), 'de', N)
col = np.zeros((N, 3)); has = wsum > 0; col[has] = acc[has] / wsum[has, None]
# vértices sin color: promedio de vecinos, varias pasadas
adj = [[e.other_vert(v).index for e in v.link_edges] for v in bm.verts]
for _ in range(30):
    miss = np.nonzero(~has)[0]
    if not len(miss): break
    for i in miss:
        nb = [j for j in adj[i] if has[j]]
        if nb: col[i] = col[nb].mean(0); has[i] = True
np.save(out + '_raw.npy', col)
ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
lin = np.where(col <= .04045, col / 12.92, ((col + .055) / 1.055) ** 2.4)
for i, c in enumerate(lin): ca.data[i].color = (*c, 1)
mat = me.materials[0]; nt = mat.node_tree
attr = nt.nodes.new('ShaderNodeVertexColor'); attr.layer_name = 'Col'
bsdf = nt.nodes['Principled BSDF']; nt.links.new(attr.outputs['Color'], bsdf.inputs['Base Color'])
bsdf.inputs['Roughness'].default_value = .55
bpy.ops.wm.save_as_mainfile(filepath=out + '.blend')

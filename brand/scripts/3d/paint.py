import bpy, bmesh, sys, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, '.')
from seg2d import seg, PAL, FW
blend, out = sys.argv[1:3]
bpy.ops.wm.open_mainfile(filepath=blend)
ob = [o for o in bpy.data.objects if o.type == 'MESH'][0]; me = ob.data
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); tree = BVHTree.FromBMesh(bm)
co = np.array([v.co[:] for v in bm.verts]); nr = np.array([v.normal[:] for v in bm.verts]); N = len(co)
K = 7; votes = np.zeros((N, K))
VIEWS = [(0, (0, -1, 0), lambda p: p[:, 0]), (1, (-.7071, -.7071, 0), None), (2, (-1, 0, 0), lambda p: -p[:, 1]),
         (3, (-.7071, .7071, 0), None), (4, (0, 1, 0), lambda p: -p[:, 0]), (5, (.7071, .7071, 0), None),
         (6, (1, 0, 0), lambda p: p[:, 1]), (7, (.7071, -.7071, 0), None)]
for f, d, _ in VIEWS:
    d = np.array(d); lab = seg(f); a = lab >= 0
    ys, xs = np.nonzero(a); top, bot = ys.min(), ys.max(); cxi = (xs.min() + xs.max()) / 2
    right = np.cross(-d, [0, 0, 1])  # eje u en pantalla
    u = co @ right; cxm = (u.min() + u.max()) / 2; s = bot - top
    w = nr @ d
    for i in np.nonzero(w > .1)[0]:
        if tree.ray_cast(Vector(co[i] + d * 1e-3), Vector(d), 5)[0] is not None: continue
        xi = int(round(cxi + (u[i] - cxm) * s)); yi = int(round(bot - co[i, 2] * s))
        if 0 <= xi < lab.shape[1] and 0 <= yi < lab.shape[0] and lab[yi, xi] >= 0:
            votes[i, lab[yi, xi]] += w[i] ** 2
import heapq
adj = [[e.other_vert(v).index for e in v.link_edges] for v in bm.verts]
tot = votes.sum(1); share = np.where(tot > 0, votes.max(1) / np.maximum(tot, 1e-9), 0)
L = np.where((tot > .05) & (share > .6), votes.argmax(1), -1)
z = co[:, 2]
# rellenar desde las semillas: Dijkstra con costo alto en pliegues
dist = np.full(N, np.inf); heap = []
for i in np.nonzero(L >= 0)[0]: dist[i] = 0; heap.append((0., i))
heapq.heapify(heap)
while heap:
    d0, i = heapq.heappop(heap)
    if d0 > dist[i]: continue
    for j in adj[i]:
        c = np.linalg.norm(co[i] - co[j]) * (1 + 40 * (1 - max(0, nr[i] @ nr[j])))
        if d0 + c < dist[j]: dist[j] = d0 + c; L[j] = L[i]; heapq.heappush(heap, (d0 + c, j))
L[L < 0] = 0
# zonas por altura: arrugas oscuras de la sudadera son azul, no tinta
L[(L == 3) & (z > .3) & (z < .5)] = 2
for it in range(4):
    L2 = L.copy()
    for i in range(N):
        c = np.bincount([L[j] for j in adj[i]] + [L[i]], minlength=K)
        if L[i] in (3, 5, 6) and c[L[i]] >= 2: continue
        L2[i] = c.argmax()
    L = L2
np.save(out + '_labels.npy', L)
print('conteo', np.bincount(L, minlength=K))
ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
srgb = np.array([PAL[k] for k in range(K)]) / 255; lin = np.where(srgb <= .04045, srgb / 12.92, ((srgb + .055) / 1.055) ** 2.4)
for i in range(N): ca.data[i].color = (*lin[L[i]], 1)
mat = me.materials[0]; nt = mat.node_tree
attr = nt.nodes.new('ShaderNodeVertexColor'); attr.layer_name = 'Col'
bsdf = nt.nodes['Principled BSDF']; nt.links.new(attr.outputs['Color'], bsdf.inputs['Base Color'])
bsdf.inputs['Roughness'].default_value = .5
bpy.ops.wm.save_as_mainfile(filepath=out + '.blend')

import bpy, sys, math, mathutils
glb, out = sys.argv[1], sys.argv[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
ob = [o for o in bpy.context.scene.objects if o.type == 'MESH'][0]
bpy.context.view_layer.objects.active = ob; ob.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = float(sys.argv[3]) if len(sys.argv) > 3 else .25
bpy.ops.object.modifier_apply(modifier='d')
vs = [ob.matrix_world @ v.co for v in ob.data.vertices]
mn = mathutils.Vector([min(v[i] for v in vs) for i in range(3)]); mx = mathutils.Vector([max(v[i] for v in vs) for i in range(3)])
print('bounds', mn, mx, 'faces', len(ob.data.polygons))
h = mx.z - mn.z; s = 1 / h
ob.location = (-(mn.x + mx.x) / 2 * s, -(mn.y + mx.y) / 2 * s, -mn.z * s); ob.scale = (s, s, s)
bpy.ops.object.transform_apply(location=True, scale=True)
for p in ob.data.polygons: p.use_smooth = True
mat = bpy.data.materials.new('clay'); mat.use_nodes = True
mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.55, .53, .5, 1)
ob.data.materials.clear(); ob.data.materials.append(mat)
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.cycles.device = 'CPU'
sc.render.resolution_x = 360; sc.render.resolution_y = 480; sc.render.film_transparent = True
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 1.15
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 3; sun.rotation_euler = (math.radians(50), 0, math.radians(30))
for k, a in enumerate([0, 90, 180, 270]):
    r = math.radians(a)
    cam.location = (math.sin(r) * 4, -math.cos(r) * 4, .5); cam.rotation_euler = (math.radians(90), 0, r)
    sc.render.filepath = f'{out}_{a}.png'; bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=out + '.blend')

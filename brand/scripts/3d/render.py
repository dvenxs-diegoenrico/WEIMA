# Render con luz de estudio fija: render.py archivo.blend salida W H muestras ángulo1 ángulo2 ...
import bpy, sys, math
blend, out, W, H, S = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
angles = [float(a) for a in sys.argv[6:]]
bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene
for o in list(sc.objects):
    if o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
ob = [o for o in sc.objects if o.type == 'MESH'][0]
sc.render.engine = 'CYCLES'; sc.cycles.samples = S; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.film_transparent = True
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
sc.world.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1)
sc.world.node_tree.nodes['Background'].inputs[1].default_value = .25
def area(name, loc, energy, size):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.size = size
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc
    c = o.constraints.new('TRACK_TO'); c.target = ob; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    return o
# la luz gira con la cámara: cada vista se ve igual de iluminada
rig = bpy.data.objects.new('rig', None); sc.collection.objects.link(rig)
for o in (area('key', (-2.2, -3, 2.6), 260, 2.5), area('fill', (2.8, -2.2, 1.2), 70, 3), area('rim', (1.5, 3, 2.4), 160, 2)):
    o.parent = rig
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 1.06 * max(1, W / H); cam.parent = rig
cam.location = (0, -4, .5); cam.rotation_euler = (math.radians(90), 0, 0)
for a in angles:
    rig.rotation_euler = (0, 0, math.radians(a))
    sc.render.filepath = f'{out}_{int(round(a * 10)):04d}.png'
    bpy.ops.render.render(write_still=True)

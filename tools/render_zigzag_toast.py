"""Render the profile toast using the existing CHRISW rig in Blender 4.3+.

Run from the repository root:
  blender -b -t 4 -P tools/render_zigzag_toast.py -- /tmp/zigzag-frames
Add --still after the output directory to render only the raised-glass frame.
"""
from pathlib import Path
import math
import json
import struct
import sys

import bpy
from mathutils import Quaternion, Vector

out, *flags = sys.argv[sys.argv.index("--") + 1:]
out = Path(out).resolve()
out.mkdir(parents=True, exist_ok=True)
root = Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(root / "assets/pine-gap-boogie/pine-gap-boogie.glb"))
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
hero = bpy.data.objects["Christopher Woodyard"]
rig.animation_data_clear()
for obj in list(bpy.data.objects):
    if obj not in (rig, hero):
        bpy.data.objects.remove(obj, do_unlink=True)

bones = rig.pose.bones
for bone in bones:
    bone.rotation_mode = "QUATERNION"


def mat(name, color, rough=.45, metal=0):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    p = material.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    return material


def box(name, pos, scale, material, bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(material)
    if bevel:
        mod = obj.modifiers.new("Soft edges", "BEVEL")
        mod.width, mod.segments = bevel, 3
        obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return obj


def ring(name, pos, radius, thickness, material, grip=None):
    bpy.ops.mesh.primitive_torus_add(major_segments=48, minor_segments=10, location=pos,
                                     major_radius=radius, minor_radius=thickness)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(material)
    for face in obj.data.polygons:
        face.use_smooth = True
    obj.parent = grip
    return obj


# A short, plain shot glass, modeled with an actual lip and inner well.
bpy.ops.object.empty_add(type="PLAIN_AXES")
grip = bpy.context.object
grip.name = "Toast glass"
glass = mat("Smoked amber glass", (.14, .055, .022), .22, .18)
rim = mat("Glass edge highlights", (.38, .22, .105), .21, .38)
liquid = mat("Amber reflection inside", (.28, .092, .024), .19, .23)
profile = [(0, -.037), (.034, -.037), (.040, -.030), (.044, .035),
           (.044, .039), (.039, .039), (.037, -.019), (0, -.019)]
sides = 48
verts = [(radius * math.cos(i * math.tau / sides), radius * math.sin(i * math.tau / sides), z)
         for radius, z in profile for i in range(sides)]
faces = [(j*sides+i, j*sides+(i+1)%sides, (j+1)*sides+(i+1)%sides, (j+1)*sides+i)
         for j in range(len(profile)-1) for i in range(sides)]
mesh = bpy.data.meshes.new("Shot glass profile")
mesh.from_pydata(verts, [], faces)
obj = bpy.data.objects.new("Shot glass", mesh)
bpy.context.collection.objects.link(obj)
obj.parent = grip
obj.data.materials.append(glass)
for face in obj.data.polygons:
    face.use_smooth = True
ring("Catchlight on the lip", (0, 0, .038), .042, .0026, rim, grip)
ring("Heavy glass base", (0, 0, -.031), .0365, .002, rim, grip)
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=.038, depth=.002, location=(0, 0, .002))
obj = bpy.context.object
obj.name = "Liquid surface"
obj.data.materials.append(liquid)
obj.parent = grip


def aim(bone_name, child_name, direction):
    bone = bones[bone_name]
    rest_vec = bones[child_name].bone.head_local - bone.bone.head_local
    rest = bone.bone.matrix_local.to_quaternion()
    parent = bone.parent
    inherited = (parent.matrix.to_quaternion() @ parent.bone.matrix_local.to_quaternion().inverted()
                 if parent else Quaternion())
    current = inherited @ rest
    target = (inherited @ rest_vec).rotation_difference(Vector(direction).normalized()) @ current
    bone.rotation_quaternion = current.inverted() @ target
    bpy.context.view_layer.update()


def turn(name, axis, radians):
    bone = bones[name]
    rest = bone.bone.matrix_local.to_quaternion()
    bone.rotation_quaternion = Quaternion(rest.inverted() @ Vector(axis), radians)
    bpy.context.view_layer.update()


def pose(lift, salute):
    turn("Spine1", (0, 0, 1), -.07 + lift*.14)
    turn("Head", (1, 0, 0), .10*(1-lift) + salute*.16)
    aim("L UpperArm", "L ForeArm", (.28, -.03, -1))
    aim("L ForeArm", "L Hand", (-.14, -.12, -1))
    aim("L Hand", "L Finger", (-.04, -.03, -1))
    aim("R UpperArm", "R ForeArm", (-.38 - .34*lift, -.24 - .15*lift, -1 + .53*lift))
    aim("R ForeArm", "R Hand", (.23 - .20*lift, -1 + .08*lift, .24 + 1.5*lift))
    aim("R Hand", "R Finger", (.24 + .32*lift, -.71, .16 + .07*lift))
    aim("R Finger", "Rfinger01", (.83, -.30, .26))
    turn("Rfinger01", (0, 0, 1), -.45)
    hand = bones["R Hand"].head
    finger = bones["R Finger"].head
    grip.location = hand.lerp(finger, .88) + Vector((.024, -.016, .021))
    grip.rotation_euler = (.04 + .11*lift, -.08*lift, 0)


# Slow lift, a small nod at the top, then an unhurried return.
def transition(frame, start, end):
    t = min(max((frame - start) / (end - start), 0), 1)
    return t*t*(3 - 2*t)


for frame in range(1, 53):
    lift = transition(frame, 5, 17) - transition(frame, 33, 46)
    salute = transition(frame, 19, 24) - transition(frame, 24, 30)
    pose(lift, salute)
    for name in ["Spine1","Head","L UpperArm","L ForeArm","L Hand","R UpperArm",
                 "R ForeArm","R Hand","R Finger","Rfinger01"]:
        bones[name].keyframe_insert("rotation_quaternion", frame=frame, group=name)
    grip.keyframe_insert("location", frame=frame)
    grip.keyframe_insert("rotation_euler", frame=frame)
rig.animation_data.action.name = "A Toast to the Zigzag Idiot"
grip.animation_data.action.name = "Raise the glass"

scene = bpy.context.scene
scene.frame_start, scene.frame_end, scene.render.fps = 1, 52, 12
scene.frame_set(24)
for obj in bpy.context.selected_objects:
    obj.select_set(False)
for obj in (rig,hero,grip,*grip.children):
    obj.select_set(True)
bpy.context.view_layer.objects.active = rig
glb = out / "zigzag-toast.glb"
bpy.ops.export_scene.gltf(filepath=str(glb), use_selection=True,
                          export_animation_mode="SCENE", export_anim_single_armature=True)
# Blender emits separate scene actions. Keep them on one timeline so a GLB
# viewer plays the prop and the character together, not as competing clips.
raw = glb.read_bytes()
length, kind = struct.unpack_from("<II", raw, 12)
gltf = json.loads(raw[20:20 + length])
merged = {"name": "A Toast to the Zigzag Idiot", "channels": [], "samplers": []}
for animation in gltf["animations"]:
    offset = len(merged["samplers"])
    merged["samplers"].extend(animation["samplers"])
    merged["channels"].extend(
        dict(channel, sampler=channel["sampler"] + offset) for channel in animation["channels"]
    )
gltf["animations"] = [merged]
blob = json.dumps(gltf, separators=(",", ":")).encode()
blob += b" " * (-len(blob) % 4)
binary = raw[20 + length:]
glb.write_bytes(raw[:8] + struct.pack("<III", 20 + len(blob) + len(binary), len(blob), kind) + blob + binary)
for obj in bpy.context.selected_objects:
    obj.select_set(False)

wall = mat("Indigo plaster", (.017, .019, .042), .76)
wood = mat("Dark walnut", (.073, .033, .022), .62)
brass = mat("Antique brass inlay", (.22, .12, .052), .42, .45)
box("Wall", (0, 1.52, 1.6), (9,.10,4), wall)
box("Credenza", (0, 1.12, .59), (6,.64,.78), wood, .035)
box("Credenza cap", (0, 1.10, .98), (6.04,.67,.045), wood, .020)
for x in (-1.32, -.90, .94, 1.36):
    box("Panel seam", (x, 1.45, 2.0), (.013,.02,3), brass, .003)
box("Floor", (0, 0, -.06), (10,12,.11), wall)
# The foreground table stays beneath the hand and outside its path.
box("Table edge", (.0, -.76, .86), (4,.45,.065), wood, .026)
box("Table apron", (.0, -.73, .78), (4,.28,.14), wood, .021)


def orient(obj, target):
    obj.rotation_euler = (Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()


def light(name, position, target, watts, color, size):
    data = bpy.data.lights.new(name, "AREA")
    data.energy, data.color, data.shape, data.size = watts, color, "DISK", size
    obj = bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(obj)
    obj.location = position
    orient(obj, target)


light("Warm table lamp", (-2.2,-3.0,3.1), (0,0,1.3), 230, (1,.73,.51), 2.0)
light("Cool window fill", (1.8,-2,2.9), (0,0,1.3), 160, (.53,.66,1), 2.6)
light("Warm rim", (.25,.65,3.25), (.0,-.12,1.35), 250, (1,.55,.31), 1.45)
light("Indigo wall wash", (-2.1,.85,2.6), (-1.35,1.48,1.65), 30, (.42,.53,1), 1.75)
bpy.ops.object.camera_add(location=(-.52,-4.42,1.99))
camera = bpy.context.object
orient(camera, (-.04,-.05,1.42))
camera.data.type = "ORTHO"
camera.data.ortho_scale = 2.23
scene.camera = camera
scene.world = bpy.data.worlds.new("Room ambience")
scene.world.color = (.12,.12,.12)
scene.render.engine = "CYCLES"
scene.cycles.samples = 28
scene.cycles.use_denoising = False
scene.render.resolution_x, scene.render.resolution_y = 720, 350
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = "AgX"
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = str(out / "frame")
if "--still" in flags:
    scene.render.filepath = str(out / "still.png")
    bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)

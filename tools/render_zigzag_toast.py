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
import bmesh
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


def dress_avatar():
    # Reuse the game mesh and UVs. Change only the wardrobe, not the portrait
    # textures, glasses, hair, skin, or the animation rig.
    body = hero.data.materials["chrisw_body"]
    mapping = body.node_tree.nodes
    node = next(n for n in mapping if n.type == "TEX_IMAGE")
    original = node.image
    w, h = original.size
    rgba = list(original.pixels)
    colored = []
    for y in range(h):
        v = y / h
        for x in range(w):
            u = x / w
            i = (y*w+x)*4
            source = sum(rgba[i:i+3])/3
            weave = .012*math.sin((x+y*.58)*math.tau/.62) + .009*math.sin((x*.19-y)*math.tau/.74)
            if v < .34 and u < .38:
                # Old mint undershirt becomes a warm, unpatterned poplin shirt.
                gray = .26 + .29*source
                rgb = (gray + .1, gray + .055, gray - .019)
            elif v < .215 and u > .75:
                rgb = (.086+.09*source,.038+.062*source,.022+.049*source)
            elif v < .40 and .50 < u < .75 and v > .35:
                # Existing oral geometry is also part of the body atlas.
                rgb = rgba[i:i+3]
            elif v < .34:
                gray = .043+.19*source + weave*.62
                rgb = (gray*1.07,gray*.95,gray*.81)
            else:
                # Muted tobacco wool covers jacket, cuffs and sleeves. Ignore
                # chroma so the contemporary turquoise emblem disappears.
                gray = .077 + .10*min(source,.22) + weave
                rgb = (gray*1.32,gray*.94,gray*.64)
            colored.extend((*rgb,rgba[i+3]))
    palette = bpy.data.images.new("Tobacco wool and ivory poplin", width=w, height=h)
    palette.pixels.foreach_set(colored)
    palette.pack()
    node.image = palette
    mapping.get("Principled BSDF").inputs["Roughness"].default_value = .78

    # Remove the logo patch and pendant geometry below the collar. Preserve
    # every face above the neckline, including the glasses and hairstyle.
    deco = hero.data.materials.find("chrisw_acc")
    mesh = bmesh.new()
    mesh.from_mesh(hero.data)
    remove = [f for f in mesh.faces if f.material_index == deco and
              all(v.co.z < 1.58 for v in f.verts)]
    bmesh.ops.delete(mesh, geom=remove, context="FACES")
    mesh.to_mesh(hero.data)
    mesh.free()
    hero.data.update()

    wool = mat("Wool lapel, tobacco", (.094,.057,.032), .83)
    stitch = mat("Lapel edge stitching", (.118,.073,.04), .87)
    poplin = mat("Turned ivory collar", (.63,.51,.36), .73)
    horn = mat("Old dark horn buttons", (.043,.025,.014), .42)
    recess = mat("Button thread", (.104,.067,.035), .65)
    verts, faces, indices = [], [], []

    def patch(coords, material):
        start = len(verts)
        verts.extend(coords)
        faces.append(tuple(range(start,len(verts))))
        indices.append(material)

    # Rest-space panels bind to the existing chest joint. The open collar,
    # notch, and visible button holes do the period work without a costume.
    for side in [-1,1]:
        def contour(points):
            coords=[(side*x,y,z) for x,y,z in points]
            return coords if side > 0 else list(reversed(coords))
        patch(contour([(.034,-.063,1.532),(.081,-.078,1.510),(.119,-.090,1.464),
                       (.080,-.115,1.463),(.050,-.144,1.306),(.041,-.139,1.405)]),0)
        patch(contour([(.119,-.091,1.464),(.080,-.117,1.463),(.050,-.145,1.306),
                       (.055,-.143,1.315),(.083,-.116,1.459),(.120,-.091,1.462)]),1)
        patch(contour([(.013,-.081,1.534),(.037,-.078,1.534),(.059,-.117,1.483),
                       (.032,-.135,1.460),(.018,-.121,1.502)]),2)
    for z,y in [(1.257,-.134),(1.128,-.13)]:
        x=.053
        for radius, depth, material in [(.0105,y,3),(.003,y-.001,4)]:
            patch([(x+radius*math.cos(i*math.tau/12),depth,z+radius*math.sin(i*math.tau/12))
                   for i in range(12)], material)
    tailoring = bpy.data.meshes.new("Fitted notched lapels")
    tailoring.from_pydata(verts, [], faces)
    obj = bpy.data.objects.new("Open ivory collar and tweed lapels",tailoring)
    bpy.context.collection.objects.link(obj)
    for material in (wool,stitch,poplin,horn,recess):
        tailoring.materials.append(material)
    for face,index in zip(tailoring.polygons,indices):
        face.material_index=index
    joint = obj.vertex_groups.new(name="Spine1")
    joint.add(list(range(len(verts))),1,"REPLACE")
    arm = obj.modifiers.new("Follow CHRISW", "ARMATURE")
    arm.object = rig
    obj.parent = rig
    return obj


tailoring = dress_avatar()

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
for obj in (rig,hero,tailoring,grip,*grip.children):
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


# A fictional Rue des Colonels-Renard supper, not a survey of the real flat.
paper = mat("Faded warm wallpaper", (.28,.246,.172), .91)
pnode = paper.node_tree.nodes.get("Principled BSDF")
tree = paper.node_tree
tex = tree.nodes.new("ShaderNodeTexCoord")
noise = tree.nodes.new("ShaderNodeTexNoise")
noise.inputs["Scale"].default_value = 36
noise.inputs["Detail"].default_value = 3
tree.links.new(tex.outputs["Object"],noise.inputs["Vector"])
ramp = tree.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].color = (.17,.139,.09,1)
ramp.color_ramp.elements[1].color = (.37,.322,.235,1)
tree.links.new(noise.outputs["Fac"],ramp.inputs[0])
tree.links.new(ramp.outputs[0],pnode.inputs["Base Color"])
walnut = mat("Old dark walnut", (.11,.055,.025), .62)
oak = mat("Honey oak", (.19,.102,.052), .69)
umber = mat("Dark wood trim", (.068,.036,.021), .71)
ivory = mat("Worn painted frame", (.35,.31,.233), .72)
linen = mat("Unbleached table linen", (.44,.36,.25), .93)
napkin = mat("Used pale napkin", (.55,.47,.33), .91)
ceramic = mat("Ivory glazed stoneware", (.55,.44,.31), .28)
green = mat("Old olive green bottle", (.047,.078,.038), .27)
dark = mat("Dark Bordeaux bottle", (.045,.032,.027), .24)
gold = mat("Warm tarnished brass", (.26,.16,.053), .36, .6)
burgundy = mat("Oxblood buckram", (.124,.035,.026), .77)
indigo = mat("Dusty blue buckram", (.070,.094,.121), .80)
night = mat("Night through old window", (.048,.080,.136), .38)
copper = mat("Copper kettle", (.27,.10,.038), .31, .5)
pasta = mat("Leftovers", (.24,.119,.031), .8)
shade = mat("Parchment lampshade", (.55,.317,.123), .87)
shade.node_tree.nodes.get("Principled BSDF").inputs["Emission Color"].default_value = (.82,.40,.11,1)
shade.node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"].default_value = .39

def lathe(name,profile,at,material):
    n=40
    verts=[(r*math.cos(i*math.tau/n),r*math.sin(i*math.tau/n),z) for r,z in profile for i in range(n)]
    faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
           for j in range(len(profile)-1) for i in range(n)]
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    o=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(o)
    o.location=at
    o.data.materials.append(material)
    for face in mesh.polygons: face.use_smooth=True
    return o

# Wall sections leave a real inset for the window instead of painting it on.
box("Rear wall right",(.90,1.21,1.59),(2.30,.14,3.18),paper)
box("Rear wall left",(-1.74,1.21,1.59),(.92,.14,3.18),paper)
box("Window wall top",(-.79,1.21,2.79),(.99,.14,.78),paper)
box("Window wall under sill",(-.79,1.21,.64),(.99,.14,1.28),paper)
box("Window night backing",(-.79,1.40,1.86),(1.03,.035,1.25),night)
box("Left return",(-1.37,.08,1.58),(.12,2.80,3.17),paper)
box("Dark skirting",(0,1.12,.09),(4,.09,.17),umber,.014)
box("Old plank floor",(0,0,-.06),(6,7,.1),umber)
for x in [-1.275,-.79,-.30]:
    box("Window stiles",(x,1.09,1.865),(.046,.11,1.19),ivory,.007)
for z in [1.29,1.88,2.44]:
    box("Window crosspieces",(-.79,1.09,z),(1.02,.11,.049),ivory,.007)
box("Window ledge",(-.79,1.015,1.27),(1.09,.29,.066),ivory,.009)
# Folded curtain, clipped by the frame edge, with a loose hem and soft drape.
curtain=[]
for j in range(20):
    for i in range(26):
        u=i/25; v=j/19
        curtain.append((-1.34+u*(.29+.085*v), .99+.04*math.sin(u*math.tau*4+.35*v),
                        2.49-v*1.21+.014*v*math.cos(u*math.tau*2)))
cm=bpy.data.meshes.new("Folded linen curtain")
cm.from_pydata(curtain,[],[(j*26+i,j*26+i+1,(j+1)*26+i+1,(j+1)*26+i)
                          for j in range(19) for i in range(25)])
co=bpy.data.objects.new("Folded linen curtain",cm)
bpy.context.collection.objects.link(co)
co.data.materials.append(linen)
for f in cm.polygons: f.use_smooth=True
co.modifiers.new("Linen thickness","SOLIDIFY").thickness=.002

# A small, slightly askew print behind the sideboard. Its motif is modeled
# as flat inlays, not external artwork.
frame=box("Small walnut picture frame",(.70,1.097,1.755),(.304,.043,.354),walnut,.017)
frame.rotation_euler.y=.047
card=box("Old print paper",(.70,1.071,1.755),(.260,.009,.310),ivory,.005)
card.rotation_euler.y=.047
field=mat("Faded ink on old print",(.16,.144,.112),.90)
ink=mat("Muted sepia lines",(.064,.067,.056),.90)
box("Printed landscape field",(.702,1.062,1.757),(.196,.006,.225),field,.002)
for x,z,w,a in [(.701,1.690,.166,-.045),(.723,1.724,.136,-.16),
                (.682,1.754,.122,.31),(.665,1.787,.101,-.43),
                (.699,1.817,.065,-.61),(.731,1.803,.062,.34)]:
    patch=box("A line of sepia ink",(x,1.057,z),(w,.003,.004),ink,.001)
    patch.rotation_euler.y=a

side_z=.933
box("Short sideboard",(.78,.88,.53),(1.08,.45,.76),walnut,.023)
box("Sideboard top",(.78,.88,.91),(1.14,.50,.045),oak,.016)
for x in (.53,1.035):
    box("Cabinet door",(x,.642,.49),(.46,.035,.59),walnut,.022)
    box("Inset cabinet panel",(x,.618,.49),(.37,.012,.49),umber,.015)
    ring("Drawer pull",(x,.611,.65),.022,.004,gold).rotation_euler[0]=math.pi/2

def book(name,x,y,z,w,d,h,angle,cover):
    for k,(dz,t,m) in enumerate([(-h*.485,.007,cover),(0,h*.89,linen),(h*.485,.007,cover)]):
        box(name,(x,y,z+dz),(w if k!=1 else w*.965,d if k!=1 else d*.93,t),m,.002).rotation_euler.z=angle

for i,(x,y,w,d,h,angle,cover) in enumerate([(.54,.82,.24,.16,.055,.12,indigo),
                                           (.53,.84,.218,.15,.036,-.19,burgundy),
                                           (.56,.81,.206,.143,.044,.21,walnut)]):
    book("Used book",x,y,side_z+[.0275,.073,.113][i],w,d,h,angle,cover)
lathe("Copper kettle",[(0,0),(.077,0),(.096,.06),(.095,.115),(.066,.15),(.052,.158),(.055,.174),
                         (.023,.186),(.017,.203),(0,.205)],(.90,.82,side_z),copper)
handle=ring("Kettle handle",(.90,.825,1.062),.097,.009,umber)
handle.rotation_euler[0]=math.pi/2
lathe("Lamp foot and stem",[(0,0),(.093,0),(.093,.014),(.033,.038),(.019,.26),(.034,.28)],
      (1.15,.88,side_z),gold)
lathe("Parchment shade",[(.143,.24),(.140,.265),(.071,.425),(.062,.427)],
      (1.15,.88,side_z),shade)

# A small supper table with a rumpled runner, imperfect spacing, and dishes.
box("Dinner table",(0,-.83,.882),(3.2,.65,.063),walnut,.022)
box("Table runner",(-.13,-.78,.918),(2.2,.55,.012),linen,.012).rotation_euler.z=-.008
def plate(name,x,y):
    return lathe(name,[(0,0),(.084,0),(.097,.009),(.135,.022),(.136,.025),
                       (.124,.025),(.090,.012),(0,.012)],(x,y,.925),ceramic)
def bottle(name,x,y,color):
    return lathe(name,[(0,0),(.044,0),(.048,.022),(.045,.186),(.029,.21),(.016,.235),
                       (.015,.296),(.020,.300),(.020,.311),(.013,.311),(.012,.286)],
                 (x,y,.925),color)
plate("Partly cleared plate",(-.66),-.86)
plate("Mismatched side plate",.72,-.94).scale=(.79,.79,1)
bottle("Open wine bottle",-.84,-.68,dark)
bottle("Green glass on table",.83,-.70,green).scale=(.8,.8,.83)
for i,(x,y) in enumerate([(-.64,-.88),(-.65,-.86),(-.58,-.852),(-.678,-.82)]):
    box("A few crumbs",(x,y,.944),(.016-.001*i,.009,.004),pasta,.002).rotation_euler.z=.91*i
box("Creased napkin",(.48,-.83,.938),(.22,.17,.017),napkin,.011).rotation_euler.z=.15
box("Fold at the napkin edge",(.47,-.84,.952),(.153,.037,.009),napkin,.005).rotation_euler.z=.25
for x,y,angle in [(-.50,-.87,.36),(.35,-.9,-.22)]:
    box("Resting cutlery",(x,y,.935),(.015,.20,.010),gold,.004).rotation_euler.z=angle
lathe("Empty glass",[(0,0),(.034,0),(.035,.013),(.029,.019),(.035,.092),(.029,.092),(.027,.024),(0,.023)],
      (.25,-.68,.925),glass)

def orient(obj, target):
    obj.rotation_euler = (Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()


def light(name, position, target, watts, color, size):
    data = bpy.data.lights.new(name, "AREA")
    data.energy, data.color, data.shape, data.size = watts, color, "DISK", size
    obj = bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(obj)
    obj.location = position
    orient(obj, target)


light("Warm practical bounce", (-1.7,-2.45,2.9), (0,0,1.34), 164, (1,.75,.52), 1.75)
light("Window wash", (-.9,.84,2.1), (.03,-.14,1.44), 75, (.51,.66,1), 1.22)
light("Table fill", (1.25,-2.05,2.2), (0,0,1.28), 65, (1,.79,.61), 2)
light("Lamp pool", (1.13,.56,1.39), (.81,.92,.86), 18, (1,.64,.30), .33)
bpy.ops.object.camera_add(location=(-.16,-4.42,2.12))
camera = bpy.context.object
orient(camera, (-.025,-.13,1.323))
camera.data.type = "ORTHO"
camera.data.ortho_scale = 2.32
scene.camera = camera
scene.world = bpy.data.worlds.new("Room ambience")
scene.world.color = (.09,.09,.09)
scene.render.engine = "CYCLES"
scene.cycles.samples = 32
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

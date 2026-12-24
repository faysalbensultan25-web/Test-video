import bpy
import math
import os

# ১. আগের সব ডিফল্ট অবজেক্ট মুছে ফেলা
bpy.ops.wm.read_factory_settings(use_empty=True)

scene = bpy.context.scene
# GPU ছাড়া ক্লাউড সার্ভারে ক্র্যাশ এড়াতে CPU-ভিত্তিক CYCLES ব্যবহার
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 8  # খুব দ্রুত রেন্ডারের জন্য
scene.cycles.use_denoising = False

scene.render.resolution_x = 540
scene.render.resolution_y = 960
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 360  # ১৫ সেকেন্ড (24 FPS * 15s) - দ্রুত রেন্ডারের জন্য

os.makedirs("frames", exist_ok=True)
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = os.path.abspath("frames/frame_")

# ২. ৩ডি ম্যাটেরিয়াল (রঙ) তৈরির ফাংশন
def make_mat(name, color, roughness=0.5):
    mat = bpy.data.materials.new(name=name)
    if not mat.use_nodes:
        mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    return mat

mat_ground = make_mat("Ground", (0.28, 0.55, 0.22), 0.8)
mat_courtyard = make_mat("Courtyard", (0.72, 0.56, 0.38), 0.9)
mat_skin = make_mat("Skin", (0.95, 0.72, 0.58), 0.4)
mat_pink = make_mat("PinkDress", (0.95, 0.25, 0.55), 0.5)
mat_yellow = make_mat("YellowShirt", (0.98, 0.80, 0.10), 0.5)
mat_blue = make_mat("BlueShorts", (0.12, 0.35, 0.85), 0.6)
mat_hair = make_mat("Hair", (0.05, 0.04, 0.04), 0.4)
mat_pot = make_mat("Pot", (0.65, 0.25, 0.12), 0.7)
mat_plant = make_mat("Plant", (0.15, 0.75, 0.20), 0.4)
mat_flower = make_mat("Flower", (1.0, 0.20, 0.30), 0.3)
mat_butterfly = make_mat("Butterfly", (1.0, 0.55, 0.05), 0.3)
mat_banana = make_mat("BananaLeaf", (0.18, 0.62, 0.15), 0.5)

# ৩. আকাশ ও উষ্ণ সূর্যের আলো
world = bpy.data.worlds.new("VillageWorld")
scene.world = world
if not world.use_nodes:
    world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.45, 0.78, 1.0, 1.0)
bg.inputs[1].default_value = 1.2

bpy.ops.object.light_add(type='SUN', location=(5, -5, 10))
sun = bpy.context.active_object
sun.data.energy = 3.5
sun.rotation_euler = (math.radians(45), math.radians(15), math.radians(30))

# ৪. ক্যামেরা সেটআপ (9:16 Vertical)
bpy.ops.object.camera_add(location=(0, -7.5, 2.2))
cam = bpy.context.active_object
cam.rotation_euler = (math.radians(80), 0, 0)
scene.camera = cam

# ৫. গ্রামের সবুজ মাঠ ও উঠান
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
ground = bpy.context.active_object
ground.data.materials.append(mat_ground)

bpy.ops.mesh.primitive_cylinder_add(radius=3.5, depth=0.04, location=(0, 0, 0.01))
courtyard = bpy.context.active_object
courtyard.data.materials.append(mat_courtyard)

# কলাগাছ (3D Banana Trees)
def create_banana_tree(x, y):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.15, depth=3.2, location=(x, y, 1.6))
    trunk = bpy.context.active_object
    trunk.data.materials.append(mat_banana)
    for i in range(5):
        angle = i * (2 * math.pi / 5)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x + math.cos(angle)*0.8, y + math.sin(angle)*0.8, 3.1))
        leaf = bpy.context.active_object
        leaf.scale = (1.2, 0.35, 0.05)
        leaf.rotation_euler = (0, math.radians(25), angle)
        leaf.data.materials.append(mat_banana)

create_banana_tree(-2.4, 2.5)
create_banana_tree(2.4, 2.2)

# ৬. ৩ডি মিম (Mim)
bpy.ops.object.empty_add(location=(-1.1, 0, 0))
mim_root = bpy.context.active_object

bpy.ops.mesh.primitive_cone_add(radius1=0.45, radius2=0.22, depth=0.9, location=(0, 0, 0.85))
mim_body = bpy.context.active_object
mim_body.data.materials.append(mat_pink)
mim_body.parent = mim_root

bpy.ops.mesh.primitive_uv_sphere_add(radius=0.35, location=(0, 0, 1.62))
mim_head = bpy.context.active_object
mim_head.data.materials.append(mat_skin)
mim_head.parent = mim_root

for side in [-1, 1]:
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.16, location=(side * 0.38, 0.05, 1.75))
    pony = bpy.context.active_object
    pony.data.materials.append(mat_hair)
    pony.parent = mim_root

# ৭. ৩ডি রাফি (Rafi)
bpy.ops.object.empty_add(location=(1.1, 0, 0))
rafi_root = bpy.context.active_object

bpy.ops.mesh.primitive_cylinder_add(radius=0.28, depth=0.4, location=(0, 0, 0.6))
rafi_shorts = bpy.context.active_object
rafi_shorts.data.materials.append(mat_blue)
rafi_shorts.parent = rafi_root

bpy.ops.mesh.primitive_cylinder_add(radius=0.30, depth=0.55, location=(0, 0, 1.05))
rafi_shirt = bpy.context.active_object
rafi_shirt.data.materials.append(mat_yellow)
rafi_shirt.parent = rafi_root

bpy.ops.mesh.primitive_uv_sphere_add(radius=0.36, location=(0, 0, 1.68))
rafi_head = bpy.context.active_object
rafi_head.data.materials.append(mat_skin)
rafi_head.parent = rafi_root

# ৮. মাটির টব ও চারাগাছ
bpy.ops.mesh.primitive_cone_add(radius1=0.22, radius2=0.32, depth=0.45, location=(0, -0.3, 0.225))
pot = bpy.context.active_object
pot.data.materials.append(mat_pot)

bpy.ops.mesh.primitive_cylinder_add(radius=0.04, depth=0.6, location=(0, -0.3, 0.65))
stem = bpy.context.active_object
stem.data.materials.append(mat_plant)

bpy.ops.mesh.primitive_uv_sphere_add(radius=0.14, location=(0, -0.3, 0.98))
flower = bpy.context.active_object
flower.data.materials.append(mat_flower)

# ৯. উড়ন্ত প্রজাপতি
bpy.ops.mesh.primitive_cube_add(size=0.25, location=(0, -0.5, 1.8))
butterfly = bpy.context.active_object
butterfly.scale = (1.2, 0.8, 0.05)
butterfly.data.materials.append(mat_butterfly)

# ১০. অ্যানিমেশন কি-ফ্রেম (0-15 সেকেন্ড)
for f in range(1, 361, 4):
    t = f / 24.0
    butterfly.location = (math.sin(t * 2) * 1.4, -0.5 + math.cos(t * 2) * 0.5, 1.7 + math.sin(t * 5) * 0.25)
    butterfly.rotation_euler = (0, math.sin(t * 20) * 0.4, t * 2)
    butterfly.keyframe_insert(data_path="location", frame=f)
    butterfly.keyframe_insert(data_path="rotation_euler", frame=f)

    if t < 8.5:
        stem.rotation_euler = (0, math.radians(40), 0)
        flower.scale = (0.1, 0.1, 0.1)
        mim_root.location.z = abs(math.sin(t * 2)) * 0.03
        rafi_root.location.z = abs(math.cos(t * 2)) * 0.03
    else:
        grow = min(1.0, (t - 8.5) / 1.5)
        stem.rotation_euler = (0, math.radians(40 * (1 - grow)), 0)
        flower.scale = (grow, grow, grow)
        mim_root.location.z = abs(math.sin(t * 7)) * 0.25
        rafi_root.location.z = abs(math.sin(t * 6.5 + 1)) * 0.28

    stem.keyframe_insert(data_path="rotation_euler", frame=f)
    flower.keyframe_insert(data_path="scale", frame=f)
    mim_root.keyframe_insert(data_path="location", frame=f)
    rafi_root.keyframe_insert(data_path="location", frame=f)

bpy.ops.render.render(animation=True)
print("All 3D PNG frames rendered successfully!")

"""Run from Blender's Scripting workspace. Set MODEL_DIR if necessary."""
import bpy, os, math
from mathutils import Vector
MODEL_DIR = os.path.dirname(bpy.data.filepath) if bpy.data.filepath else os.path.expanduser('~/Downloads')
# If the script is opened from a file, prefer its directory.
if '__file__' in globals() and os.path.isfile(__file__): MODEL_DIR=os.path.dirname(__file__)
path=os.path.join(MODEL_DIR,'M3M_Jacob_Co_Sector97.glb')
if not os.path.isfile(path): raise FileNotFoundError('Set MODEL_DIR to the extracted package directory: '+path)
# Keep existing scene intact; import into a dedicated collection.
prior=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=path);new=[o for o in bpy.data.objects if o not in prior]
root=bpy.data.collections.new('M3M Jacob & Co | Concept model');bpy.context.scene.collection.children.link(root)
collections={}
for obj in new:
 if obj.type!='MESH':continue
 key=obj.name.split('_')[0] if obj.name.startswith(('T1_','T2_','T3_','T4_')) else 'Podium and site'
 if key not in collections:
  c=bpy.data.collections.new(key);root.children.link(c);collections[key]=c
 for c in list(obj.users_collection):c.objects.unlink(obj)
 collections[key].objects.link(obj)
scene=bpy.context.scene;scene.unit_settings.system='METRIC';scene.render.engine='CYCLES';scene.cycles.samples=96;scene.cycles.use_denoising=True
scene.render.resolution_x=2200;scene.render.resolution_y=1600;scene.render.resolution_percentage=100
world=bpy.data.worlds.new('Architectural sky');scene.world=world;world.use_nodes=True;n=world.node_tree.nodes;n.clear();sky=n.new('ShaderNodeTexSky');sky.sky_type='NISHITA';sky.sun_elevation=math.radians(32);sky.sun_rotation=math.radians(230);bg=n.new('ShaderNodeBackground');bg.inputs['Strength'].default_value=.35;out=n.new('ShaderNodeOutputWorld');world.node_tree.links.new(sky.outputs['Color'],bg.inputs['Color']);world.node_tree.links.new(bg.outputs[0],out.inputs['Surface'])
def aim(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def camera(name,loc,target,scale):
 d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);root.objects.link(o);o.location=loc;aim(o,target);d.type='ORTHO';d.ortho_scale=scale;d.clip_end=2000;return o
scene.camera=camera('Hero camera',(180,-460,220),(0,-4,76),274);camera('Aerial camera',(200,-380,380),(0,0,69),286)
# Optional render ground, separate from the imported web geometry.
bpy.ops.mesh.primitive_plane_add(size=1500,location=(0,0,-2.06));ground=bpy.context.object;ground.name='Studio ground (optional)';mat=bpy.data.materials.new('Warm studio ground');mat.diffuse_color=(.55,.56,.53,1);ground.data.materials.append(mat)
try:scene.view_settings.view_transform='AgX'
except:pass
scene.render.filepath=os.path.join(MODEL_DIR,'M3M_Jacob_Co_Render.png')
print('Imported. Save as .blend, or press F12 to render.')

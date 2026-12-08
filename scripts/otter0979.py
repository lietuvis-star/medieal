import bpy, json, pathlib, math
root = pathlib.Path.cwd()
out = root / "output"
out.mkdir(exist_ok=True)
def inspect():
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    rigs = [o for o in bpy.context.scene.objects if o.type == "ARMATURE"]
    return dict(meshes=len(meshes), vertices=sum(len(o.data.vertices) for o in meshes),
                bones=sum(len(o.data.bones) for o in rigs),
                actions=sorted(a.name for a in bpy.data.actions),
                skinned=sum(any(m.type=="ARMATURE" and m.object for m in o.modifiers) for o in meshes))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(root / "assets/Otter_material0974.glb"))
before = inspect()
assert before["bones"] >= 15 and before["skinned"] >= 1 and len(before["actions"]) >= 5, before
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out / "Otter0979.blend"))
fbx = out / "Otter0979.fbx"
bpy.ops.export_scene.fbx(filepath=str(fbx), object_types={'ARMATURE','MESH'},
    add_leaf_bones=False, bake_anim=True, bake_anim_use_all_actions=True,
    bake_anim_use_nla_strips=False, bake_anim_simplify_factor=0.0,
    path_mode='COPY', embed_textures=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(fbx))
after = inspect()
report = dict(blender=bpy.app.version_string, source=before, roundtrip=after,
              unreal_import_verified=False)
(out / "validation.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
assert after["bones"] == before["bones"] and after["skinned"] >= 1 and len(after["actions"]) >= 5, report
print("LWA0979_ROUNDTRIP_PASS", json.dumps(report))

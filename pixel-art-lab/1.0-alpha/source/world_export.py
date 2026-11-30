"""Self-contained Godot 4.3 project. The engine itself serializes TileSet and scenes.
Runtime exports contain no production-engine dependency or absolute asset reference.
"""
import json,shutil,subprocess
from pathlib import Path
from .environment import ROOT,LAB,dump,load,mask_at
from .world import OLD,draw_map,validate_map
from .world_assets import build_assets
from .godot_export import export_tres
GODOT=LAB/'tools/Godot.app/Contents/MacOS/Godot'

def export_world(ids=None):
    out=ROOT/'Godot Environment Demo';out.mkdir(exist_ok=True)
    for name in ['maps','assets','characters','effects','tiles','scenes']:(out/name).mkdir(exist_ok=True)
    assets=build_assets()['assets'];dump(out/'assets/index.json',assets)
    for n in assets:shutil.copy2(ROOT/'Editable Sources/world_kit/sprites'/f'{n}.png',out/'assets'/f'{n}.png')
    names=ids or ['medieval_village','forest','dungeon','tavern','mining_cave']
    maps=[]
    for name in names:
        m=load(ROOT/'Generated Environments'/name/'map.json')
        if not validate_map(m)['ok']:raise ValueError('cannot export invalid map '+name)
        t=m['tile_size'];tile_dir=out/'tiles'/str(t);tile_dir.mkdir(exist_ok=True)
        for fn in ['atlas.png','tileset.json']:shutil.copy2(ROOT/'Tileset Library'/str(t)/fn,tile_dir/fn)
        m['tile_cells']=[]
        for y,row in enumerate(m['terrain']):
            for x,mat in enumerate(row):
                v=(x*73856093^y*19349663^m['seed'])%4
                key=f'{mat}:base:{v}';overlay=None
                if mat in ['dirt','shallow_water','wood'] and m['biome'] in ['village','forest']:
                    key=f"{'grass' if mat!='wood' else 'shallow_water'}:base:{v}"
                    overlay=f'{mat}:blob:{mask_at(m["terrain"],x,y,mat)}'
                if m['biome'] in ['cave','dungeon'] and mat=='stone' and m['blocked'][y][x]:
                    kind='front' if y+1<len(m['terrain']) and not m['blocked'][y+1][x] else 'solid'
                    key=f'wall:{kind}:0'
                if m['biome']=='tavern' and (x in [0,len(row)-1] or y==0):key='wall:front:0'
                m['tile_cells'].append({'position':[x,y],'key':key,'overlay':overlay})
        # Ground image preserves wall faces/shoreline exactly; real TileMapLayer retained for editing.
        draw_map(m,assets,hidden=['vegetation','building','objects','effects','character'],actor=False).save(out/'maps'/f'{name}_ground.png')
        dump(out/'maps'/f'{name}.json',m);maps.append(name)
    chars=['knight','ranger','rogue','merchant','blacksmith']
    for cid in chars:
        for ext in ['png','json']:shutil.copy2(OLD/f'Generated Characters/{cid}/{cid}.{ext}',out/'characters'/f'{cid}.{ext}')
        export_tres(out/'characters'/f'{cid}.png',out/'characters'/f'{cid}.json',out/'characters'/f'{cid}.tres',atlas_res_path=f'{cid}.png')
    effects=load(ROOT/'Animated Effects/index.json') if (ROOT/'Animated Effects/index.json').exists() else {}
    for name,meta in effects.items():
        source=ROOT/'Animated Effects'/name/'out'
        # Repack in source recipe order; lexical sorting scrambles frame-4 after frame-28.
        recipe=load(ROOT/'Animated Effects'/name/'recipe.json');ims=[];frames={}
        from PIL import Image
        for i,f in enumerate(recipe['frames']):
            p=source/'frames'/f"{f['name']}.png"
            im=Image.open(p).convert('RGBA');ims.append(im)
            frames[f'{name}_s_{i}']={'frame':{'x':i*im.width,'y':0,'w':im.width,'h':im.height},'duration':f.get('duration',100)}
        sheet=Image.new('RGBA',(ims[0].width*len(ims),ims[0].height))
        for i,im in enumerate(ims):sheet.paste(im,(i*im.width,0))
        sheet.save(out/'effects'/f'{name}.png');dump(out/'effects'/f'{name}.json',{'frames':frames})
        export_tres(out/'effects'/f'{name}.png',out/'effects'/f'{name}.json',out/'effects'/f'{name}.tres',atlas_res_path=f'{name}.png',loop_anims={name})
    dump(out/'manifest.json',{'maps':maps,'characters':chars,'effects':effects})
    (out/'project.godot').write_text('''config_version=5
[application]
config/name="Pixel Art Lab — Environment Explorer"
run/main_scene="res://main.tscn"
[display]
window/size/viewport_width=1152
window/size/viewport_height=800
[rendering]
renderer/rendering_method="gl_compatibility"
textures/canvas_textures/default_texture_filter=0
environment/defaults/default_clear_color=Color(0.12,0.11,0.17,1)
''')
    (out/'main.tscn').write_text('[gd_scene load_steps=2 format=3]\n[ext_resource type="Script" path="res://explorer.gd" id="1"]\n[node name="Explorer" type="Node2D"]\nscript = ExtResource("1")\n')
    (out/'build_resources.gd').write_text(BUILDER)
    (out/'explorer.gd').write_text(EXPLORER)
    logs=[]
    for args in [['--editor','--import','--quit'],['--script','build_resources.gd']]:
        r=subprocess.run([str(GODOT),'--headless','--path',str(out)]+args,capture_output=True,text=True,timeout=90);logs.append(r.stdout+r.stderr)
        if r.returncode or 'SCRIPT ERROR' in logs[-1] or 'Parse Error' in logs[-1]:raise RuntimeError(logs[-1][-3000:])
    (ROOT/'Validation/godot_build.log').write_text('\n'.join(logs))
    return str(out)

BUILDER=r'''extends SceneTree
var assets: Dictionary
var manifest: Dictionary
func read_json(path):
    return JSON.parse_string(FileAccess.get_file_as_string(path))
func own(node, root):
    for child in node.get_children():
        child.owner = root
        if child.scene_file_path.is_empty():own(child, root)
func pack(node, path):
    own(node,node)
    var scene=PackedScene.new()
    assert(scene.pack(node)==OK)
    assert(ResourceSaver.save(scene,path)==OK)
func _initialize():
    assets=read_json("res://assets/index.json")
    manifest=read_json("res://manifest.json")
    for name in assets:
        var root=Node2D.new();root.name=name
        var meta=assets[name]
        var sprite=Sprite2D.new();sprite.texture=load("res://assets/"+name+".png")
        sprite.centered=false;sprite.position=-Vector2(meta.anchor[0],meta.anchor[1]);root.add_child(sprite)
        if meta.collision.size()==4:
            var foot=meta.collision
            var body=StaticBody2D.new();root.add_child(body)
            var shape=CollisionShape2D.new();var box=RectangleShape2D.new()
            box.size=Vector2(foot[2],foot[3]);shape.shape=box
            shape.position=Vector2(foot[0]+foot[2]/2.0,foot[1]+foot[3]/2.0);body.add_child(shape)
        pack(root,"res://scenes/"+name+".tscn");root.free()
    for name in manifest.maps:
        var m=read_json("res://maps/"+name+".json");var t=int(m.tile_size)
        var desc=read_json("res://tiles/%d/tileset.json"%t)
        var tiles=TileSet.new();tiles.tile_size=Vector2i(t,t)
        tiles.add_terrain_set();tiles.set_terrain_set_mode(0,TileSet.TERRAIN_MODE_MATCH_CORNERS_AND_SIDES)
        var materials=[]
        for key in desc.tiles:
            var mat=key.split(":")[0]
            if not mat in materials:
                materials.append(mat);tiles.add_terrain(0);tiles.set_terrain_name(0,materials.size()-1,mat)
        var source=TileSetAtlasSource.new();source.texture=load("res://tiles/%d/atlas.png"%t);source.texture_region_size=Vector2i(t,t)
        tiles.add_source(source,0)
        var peers={1:12,2:0,4:4,8:8,16:15,32:3,64:7,128:11}
        for key in desc.tiles:
            var xy=desc.tiles[key];var pos=Vector2i(xy[0],xy[1]);source.create_tile(pos)
            var td=source.get_tile_data(pos,0);var parts=key.split(":");var terrain=materials.find(parts[0])
            td.terrain_set=0;td.terrain=terrain
            var mask=int(parts[2]) if parts[1]=="blob" else 255
            for bit in peers:td.set_terrain_peering_bit(peers[bit],terrain if mask&bit else -1)
        assert(ResourceSaver.save(tiles,"res://tiles/%d/terrain.tres"%t)==OK)
        var scene=Node2D.new();scene.name=name
        var layer=TileMapLayer.new();layer.name="EditableTerrain";layer.tile_set=tiles
        scene.add_child(layer)
        var overlays=TileMapLayer.new();overlays.name="TerrainTransitions";overlays.tile_set=tiles;scene.add_child(overlays)
        for cell in m.tile_cells:
            var xy=desc.tiles[cell.key];layer.set_cell(Vector2i(cell.position[0],cell.position[1]),0,Vector2i(xy[0],xy[1]))
            if cell.overlay:
                var oxy=desc.tiles[cell.overlay];overlays.set_cell(Vector2i(cell.position[0],cell.position[1]),0,Vector2i(oxy[0],oxy[1]))
        var depth=Node2D.new();depth.name="Depth";depth.y_sort_enabled=true;scene.add_child(depth)
        for obj in m.placements:
            var prop=load("res://scenes/"+obj.asset+".tscn").instantiate()
            prop.position=Vector2(obj.position[0],obj.position[1]);depth.add_child(prop)
            if assets[obj.asset].layer=="ground_decorations":prop.z_index=-1
        # Grid boundaries, terrain solids and footprint cells match navigation exactly.
        var collision=StaticBody2D.new();collision.name="NavigationCollision";scene.add_child(collision)
        for y in m.blocked.size():
            for x in m.blocked[y].size():
                if not m.blocked[y][x]:continue
                var shape=CollisionShape2D.new();var box=RectangleShape2D.new();box.size=Vector2(t,t);shape.shape=box
                shape.position=Vector2((x+.5)*t,(y+.5)*t);collision.add_child(shape)
        for effect in m.effects:
            if not manifest.effects.has(effect.asset):continue
            var meta=manifest.effects[effect.asset];var sprite=AnimatedSprite2D.new()
            sprite.sprite_frames=load("res://effects/"+effect.asset+".tres");sprite.centered=false
            sprite.position=Vector2(effect.position[0]-meta.anchor[0],effect.position[1]-meta.anchor[1])
            sprite.autoplay=effect.asset+"_s";sprite.z_index=2;scene.add_child(sprite)
        pack(scene,"res://maps/"+name+".tscn");scene.free()
        print("BUILT ",name," tiles=",m.tile_cells.size()," objects=",m.placements.size())
    for cid in manifest.characters:
        var sf=load("res://characters/"+cid+".tres") as SpriteFrames
        assert(sf!=null and sf.has_animation("walk_s") and sf.get_frame_count("walk_s")==8)
        for anim in sf.get_animation_names():
            for i in sf.get_frame_count(anim):assert(sf.get_frame_texture(anim,i)!=null)
    print("PASS: all maps, SpriteFrames and texture references loaded")
    quit()
'''

EXPLORER=r'''extends Node2D
var manifest: Dictionary
var map_index=0
var character_index=0
var world: Node2D
var player: CharacterBody2D
var sprite: AnimatedSprite2D
var heading="s"
var working=false
var label: Label
var automated=false
var ticks=0
var capture_name=""
func read_json(path):return JSON.parse_string(FileAccess.get_file_as_string(path))
func _ready():
    manifest=read_json("res://manifest.json")
    var canvas=CanvasLayer.new();add_child(canvas)
    label=Label.new();label.position=Vector2(12,8);canvas.add_child(label)
    automated="--smoke-test" in OS.get_cmdline_user_args()
    for arg in OS.get_cmdline_user_args():
        if arg.begins_with("--capture="):capture_name=arg.trim_prefix("--capture=")
    switch_map(maxi(0,manifest.maps.find(capture_name)))
    if capture_name!="":
        var m=read_json("res://maps/"+capture_name+".json")
        player.position=Vector2((m.map_size[0]/2-4)*m.tile_size,(m.map_size[1]/2+.5)*m.tile_size)
        capture.call_deferred()
func capture():
    for i in 8:await get_tree().process_frame
    await RenderingServer.frame_post_draw
    DirAccess.make_dir_recursive_absolute("res://captures")
    get_viewport().get_texture().get_image().save_png("res://captures/"+capture_name+".png")
    finish_test()
func switch_map(index):
    if world:
        remove_child(world);world.queue_free()
    working=false
    map_index=posmod(index,manifest.maps.size())
    var name=manifest.maps[map_index]
    world=load("res://maps/"+name+".tscn").instantiate();add_child(world)
    var m=read_json("res://maps/"+name+".json")
    player=CharacterBody2D.new();world.get_node("Depth").add_child(player)
    player.position=Vector2((m.entries[0][0]+.5)*m.tile_size,(m.entries[0][1]+.5)*m.tile_size)
    var collision=CollisionShape2D.new();var shape=CircleShape2D.new();shape.radius=5;collision.shape=shape;collision.position=Vector2(0,-4);player.add_child(collision)
    sprite=AnimatedSprite2D.new();sprite.centered=false;sprite.position=Vector2(-32,-54);player.add_child(sprite)
    character_index=manifest.characters.find(m.character)
    apply_character()
    var camera=Camera2D.new();camera.position=Vector2(0,-60);camera.zoom=Vector2(2,2);player.add_child(camera)
    camera.limit_left=0;camera.limit_top=0;camera.limit_right=m.map_size[0]*m.tile_size;camera.limit_bottom=m.map_size[1]*m.tile_size
    update_label()
func finish_test():
    set_physics_process(false)
    world.free();world=null;player=null;sprite=null
    await get_tree().process_frame
    get_tree().quit()
func apply_character():
    var cid=manifest.characters[character_index]
    sprite.sprite_frames=load("res://characters/"+cid+".tres");sprite.play("idle_"+heading)
func update_label():label.text=manifest.maps[map_index]+"  ·  "+manifest.characters[character_index]+"\nWASD / arrows: walk   Shift: run   C: character   Tab: environment   1–5: select map   E: work"
func _unhandled_key_input(event):
    if not event.pressed or event.echo:return
    if event.keycode==KEY_TAB:switch_map(map_index+1)
    elif event.keycode==KEY_E:working=not working
    elif event.keycode==KEY_C:
        character_index=(character_index+1)%manifest.characters.size();apply_character();update_label()
    elif event.keycode>=KEY_1 and event.keycode<=KEY_5:switch_map(event.keycode-KEY_1)
func _physics_process(_delta):
    var direction=Vector2(float(Input.is_physical_key_pressed(KEY_D) or Input.is_physical_key_pressed(KEY_RIGHT))-float(Input.is_physical_key_pressed(KEY_A) or Input.is_physical_key_pressed(KEY_LEFT)),float(Input.is_physical_key_pressed(KEY_S) or Input.is_physical_key_pressed(KEY_DOWN))-float(Input.is_physical_key_pressed(KEY_W) or Input.is_physical_key_pressed(KEY_UP)))
    if automated:
        ticks+=1;direction=Vector2(1,0)
        if manifest.maps[map_index]=="mining_cave":working=true;direction=Vector2.ZERO
        if ticks%60==0:
            print("SMOKE ",manifest.maps[map_index]," position=",player.position," animation=",sprite.animation)
            if map_index==manifest.maps.size()-1:
                set_physics_process(false);call_deferred("finish_test");return
            switch_map(map_index+1)
    var running=Input.is_physical_key_pressed(KEY_SHIFT)
    if direction.length()>0:
        heading=["e","se","s","sw","w","nw","n","ne"][posmod(roundi(direction.angle()/(PI/4)),8)]
    if direction.length()>0:working=false
    player.velocity=direction.normalized()*(110.0 if running else 65.0);player.move_and_slide()
    var anim=("run" if running else "walk") if direction.length()>0 else "idle"
    if not sprite.sprite_frames.has_animation(anim+"_"+heading):anim="walk" if direction.length()>0 else "idle"
    if working and sprite.sprite_frames.has_animation("work_"+heading):anim="work"
    sprite.play(anim+"_"+heading)
'''
if __name__=='__main__':print(export_world())

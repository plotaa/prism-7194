"""Independent test for Prism BA-218. Run on a clean copy only. Writes to a NEW folder."""
import bpy,sys,os,math,json,hashlib
from pathlib import Path
from mathutils import Vector
D=bpy.data
S=bpy.context.scene
O=S.objects
HERE=Path(D.filepath).resolve()
args=sys.argv[sys.argv.index('--')+1:]
out=Path(args[0]).resolve()
mode=args[1]
def ensure(test,why):
    if not test:raise RuntimeError(why)
def report(name,data):
    with (out/name).open('x',encoding='utf-8') as f:json.dump(data,f,ensure_ascii=False,indent=2)
def currentcolor():
    return D.materials['Prism / charge pulse'].node_tree.nodes['Principled BSDF'].inputs['Emission Color']
def paths():
    return [s for s in bpy.utils.blend_paths(absolute=True) if s]
def graph(tree):return [[l.from_node.type,l.to_node.type] for l in tree.links if l.is_valid and not l.is_muted]
def group(prefix):return [o for o in O if o.name.startswith(prefix)]
def save_copy(n):
    dest=out/n
    ensure(not dest.exists(),'separate output directory required')
    rv=bpy.ops.wm.save_as_mainfile(filepath=str(dest),check_existing=True,compress=True,copy=True)
    ensure(rv=={'FINISHED'} and dest.is_file(),'copy not saved')
if mode=='audit':
    ensure(HERE.name=='Prism.blend' and hashlib.sha256(HERE.read_bytes()).hexdigest()=='acbf21400980a05b5af5242f1035cb955951a519af0c21d7a87b362d4595c6d1','unexpected source revision')
    out.mkdir(parents=True,exist_ok=False)
    bpy.context.preferences.filepaths.save_version=0
    r={'version':bpy.app.version_string,'frames':[S.frame_start,S.frame_end],'fps':S.render.fps,'objects':len(O),'materials':len(D.materials),'actions':len(D.actions),
       'missing_files_operator':sorted(bpy.ops.file.report_missing_files()),'external_paths':len(paths()),'linked_libraries':len(D.libraries),
       'file_images':len([i for i in D.images if i.source in ('FILE','MOVIE','SEQUENCE','TILED')]),'external_fonts':len([f for f in D.fonts if f.filepath and f.filepath!='<builtin>']),
       'cache_files':len(D.cache_files),'movieclips':len(D.movieclips),'audio_files':len(D.sounds),'volumes':len(D.volumes),'text_modules':len([t for t in D.texts if t.use_module]),
       'external_driver_scripts':sum(1 for o in O if o.animation_data for f in o.animation_data.drivers if f.driver.type=='SCRIPTED'),
       'relative_render_output':S.render.filepath.startswith('//'),'cameras':[m.frame for m in sorted(S.timeline_markers,key=lambda a:a.frame) if m.camera],
       'compositor':graph(S.node_tree),'charge_material':graph(D.materials['Prism / charge pulse'].node_tree)}
    for key in ('external_paths','linked_libraries','file_images','external_fonts','cache_files','movieclips','audio_files','volumes','text_modules','external_driver_scripts'):
        ensure(r[key]==0,'unexpected dependency '+key)
    ensure(r['relative_render_output'] and r['cameras']==[1,45,81,116,152],'routing')
    ensure(['BSDF_PRINCIPLED','OUTPUT_MATERIAL'] in r['charge_material'],'shader disconnected')
    ensure(['R_LAYERS','GLARE'] in r['compositor'] and ['GLARE','COMPOSITE'] in r['compositor'],'glare disconnected')
    rig=O['Dawn / Rig']
    skin=[k for k in rig.children if k.type=='MESH']
    r.update(bones=len(rig.data.bones),skinned_meshes=len(skin),weighted_vertices=sum(len(m.data.vertices) for m in skin),
             multibone_vertices=sum(sum(g.weight>1e-6 for g in v.groups)>1 for o in skin for v in o.data.vertices),
             sockets={name:O[name].parent_bone for name in ['FX / Grip.L','FX / Nock.R']},
             bow_constraint=O['Bow | Root'].constraints['Grip socket'].target.name)
    ensure(r['multibone_vertices']>0 and r['skinned_meshes']==83 and r['bones']==15,'skin')
    ensure(r['sockets']=={'FX / Grip.L':'hand.L','FX / Nock.R':'hand.R'} and r['bow_constraint']=='FX / Grip.L','sockets')
    r['curves']={p:len(group(p)) for p in ['Prism fan','Shattering seal','Fan / ','Tail / ','Impact / ','Seal / ','Sun splinter','Dial pulse']}
    print('PRISM FX',r['curves'],flush=True)
    ensure(list(r['curves'].values())==[3,4,7,7,7,7,63,7],'FX inventory')
    def at(t):
        S.frame_set(t)
        bpy.context.view_layer.update()
    def pos(obj):return obj.matrix_world.translation.copy()
    at(1)
    start=pos(O['FX / Nock.R'])
    at(75)
    r['hand_travel_m']=round((pos(O['FX / Nock.R'])-start).length,6)
    ensure(r['hand_travel_m']>.05,'right hand static')
    at(82)
    ensure(all(o.scale.x>.4 for o in group('Prism fan')) and O['Bowflash'].data.energy>1,'charge inactive')
    at(106)
    r['split_max_error_m']=max((pos(o)-pos(O['Arrow | Primary'])).length for o in group('Fan / '))
    ensure(r['split_max_error_m']<.0001,'split')
    at(107)
    ensure(all(o.scale.x>.1 for o in group('Shattering seal')) and O['Prism flash'].data.energy>300,'split effect')
    at(133)
    r['fan_separation_m']=min((pos(a)-pos(b)).length for a in group('Fan / ') for b in group('Fan / ') if a.name!=b.name)
    ensure(r['fan_separation_m']>.01 and all(o.data.bevel_depth>.01 for o in group('Tail / ')),'arcs')
    r['impacts']=[]
    for i in range(7):
        hit=153+3*i
        seal,ring,tip=[O[n+' / %02d'%i] for n in ('Seal','Impact','Fan')]
        at(hit-1)
        ensure(seal.scale.x<.01 and ring.scale.x<.01,'premature impact')
        at(hit)
        target=pos(seal)-Vector((0,0,.005))
        err=(pos(tip)-target).length
        ensure(seal.scale.x>.1 and ring.scale.x>.1 and err<.0001,'miss')
        debris=[o for o in group('Sun splinter') if (pos(o)-target).length<.01]
        lamp=min(group('Dial pulse'),key=lambda ob:(pos(ob)-target).length)
        ensure(len(debris)==9 and (pos(lamp)-target).length<.3,'impact FX')
        at(hit+1)
        power=lamp.data.energy
        at(hit+2)
        flying=sum(o.scale.x>.5 and (pos(o)-target).length>.01 for o in debris)
        ensure(power>60 and flying==9,'pulse or debris did not fire')
        r['impacts'].append(dict(index=i,frame=hit,error_m=err,fragments=flying,pulse_energy=power))
    at(73)
    cam=S.camera.data
    before=cam.lens
    orig=list(currentcolor().default_value)
    currentcolor().default_value=(1,.012,.05,1)
    changed=list(currentcolor().default_value)
    r['edit']={'frame':73,'camera':S.camera.name,'original_mm':before,'original_emission_rgba':orig,'edited_emission_rgba':changed,'edited_mm':before-8}
    save_copy('Colour.blend')
    cam.lens=before-8
    save_copy('ColourAndLens.blend')
    cam.lens=before
    currentcolor().default_value=orig
    at(153)
    wrong=O['Seal / 06']
    wrong.scale=(1,1,1)
    wrong.keyframe_insert(data_path='scale',frame=153)
    save_copy('Early.blend')
    report('scene.json',r)
    print('PRISM AUDIT PASS',r['bones'],r['skinned_meshes'],r['multibone_vertices'],r['compositor'],flush=True)
elif mode in ('Colour','ColourAndLens'):
    ensure(HERE==out/(mode+'.blend'),'must reopen edited copy')
    record=json.loads((out/'scene.json').read_text('utf8'))
    at=record['edit']
    S.frame_set(at['frame'])
    ensure(not paths() and abs(S.camera.data.lens-at['edited_mm' if mode=='ColourAndLens' else 'original_mm'])<.001,'lens on disk')
    ensure(all(abs(x-y)<.00001 for x,y in zip(currentcolor().default_value,at['edited_emission_rgba'])),'charge color on disk')
    S.cycles.device='CPU'
    S.render.filepath=str(out/(mode+'.png'))
    ensure(not Path(S.render.filepath).exists(),'edited picture exists')
    ensure(bpy.ops.render.render(write_still=True)=={'FINISHED'},'render')
    print('PRISM EDIT PASS',mode,'frame',S.frame_current,'lens',S.camera.data.lens,'emission',list(currentcolor().default_value),flush=True)
else:raise ValueError('audit | Colour | ColourAndLens')

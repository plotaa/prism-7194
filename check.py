"""Blender 4.5.10. Evaluate the actual armature, sockets, drawn arrow and impacts."""
import bpy,csv,json,hashlib,math
from math import cos,sin,pi
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
D=bpy.data
s=bpy.context.scene
o=s.objects
loc=Path(D.filepath)
assert (s.frame_start,s.frame_end,s.render.fps,s.render.fps_base)==(1,192,24,1)
assert s.unit_settings.system=='METRIC' and s.unit_settings.scale_length==1.0
assert not D.libraries and not any(bpy.utils.blend_paths(absolute=True))
assert s.render.engine=='CYCLES' and s.cycles.samples==20
assert s.render.image_settings.color_depth=='16' and s.render.image_settings.file_format=='PNG'
assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(1280,720,100)
assert abs(s.view_settings.exposure+.28)<.00001 and s.view_settings.view_transform=='AgX'
cam=sorted(k.frame for k in s.timeline_markers if k.camera)
assert cam==[1,45,81,116,152]
marks={k.name:k.frame for k in s.timeline_markers if not k.camera}
assert marks['Release']==82 and marks['Split']==106
rig=o['Dawn / Rig']
assert len(rig.data.bones)==15 and rig.animation_data.action
skin=[k for k in rig.children if k.type=='MESH']
assert skin and all(any(m.type=='ARMATURE' and m.object==rig for m in k.modifiers) for k in skin)
blended=sum(len(k.vertex_groups)>1 for k in skin)
assert blended>=4
for k in skin:
    assert all(g.name in rig.pose.bones for g in k.vertex_groups)
    assert all(abs(sum(p.weight for p in v.groups)-1)<.0001 for v in k.data.vertices),k.name
for side,key in [('L','FX / Grip.L'),('R','FX / Nock.R')]:
    obj=o[key]
    assert obj.parent==rig and obj.parent_type=='BONE' and obj.parent_bone=='hand.'+side
assert o['Bow | Root'].constraints['Grip socket'].target==o['FX / Grip.L']
assert s.use_nodes and any(n.type=='GLARE' for n in s.node_tree.nodes)
intensity=D.materials['Prism / charge pulse'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
P=Vector((1.30,-.104,3.08))
def pad(i):
    return Vector((5.11+1.48*cos((i-3)*pi*.28),2.17*sin((i-3)*pi*.156),.472+.062*(i%2)))
def pos(k):return o[k].matrix_world.translation
def xyz(spline,k):return spline.matrix_world@spline.data.splines[0].points[k].co.xyz
before=s.frame_current
hits=[153+i*3 for i in range(7)]
active=[]
rows=[]
best=1
for t in range(1,193):
    s.frame_set(t)
    camera='SH0%d0'%sum(t>=k for k in cam)
    assert s.camera.name.startswith(camera),(t,camera)
    grip=pos('FX / Grip.L')
    nock=pos('FX / Nock.R')
    string=o['Bowstring']
    assert (grip-pos('Bow | Root')).length<.0001
    assert all((xyz(string,j)-grip-Vector((-.128,0,z))).length<.0001 for j,z in [(0,-.818),(2,.818)])
    center=xyz(string,1)
    arrow=o['Arrow | Primary']
    tip=pos(arrow.name)
    nock_delta=(nock-center).length
    tail_delta=(arrow.matrix_world@Vector((-1,0,0))-center).length
    if t<=82:assert max(nock_delta,tail_delta)<.0001,(t,nock_delta,tail_delta)
    if t in [75,82]:assert (grip-nock).length>.875
    if t==83:assert tail_delta>.02
    if t==86:assert nock_delta>.01
    if t==106:assert (tip-P).length<.0001
    assert (arrow.scale.x>.01)==(t<=106)
    last=0
    margins=[]
    for i,end in enumerate(hits):
        target=pad(i)
        mark='Seal.%02d'%i
        assert marks[mark]==end
        seal=o['Seal / %02d'%i]
        fan=o['Fan / %02d'%i]
        assert (pos(seal.name)-target-Vector((0,0,.005))).length<.0001
        assert (seal.scale.x>.01)==(t>=end),(t,i,seal.scale.x)
        if t==106:assert (pos(fan.name)-P).length<.0001
        if t==120:assert fan.scale.x>.68 and o['Tail / %02d'%i].data.bevel_depth>.01
        if t==end-1:assert (pos(fan.name)-target).length>.02
        if t==end:
            assert (pos(fan.name)-target).length<.0001 and o['Impact / %02d'%i].scale.x>.1
            assert fan.scale.x>.68
            active.append(t)
        last+=int(seal.scale.x>.01)
        if t>=152:
            for j in range(12):
                ang=j*pi/6
                pt=target+Vector((.394*cos(ang),.394*sin(ang),-.14))
                x,y,z=world_to_camera_view(s,s.camera,pt)
                assert z>0
                margins.append(min(x,1-x,y,1-y))
    assert last==sum(t>=f for f in hits)
    if margins:
        best=min(best,min(margins))
        assert best>0,(t,best)
    rows.append([t,camera,*[round(x,5) for x in ((grip-nock).length,nock_delta,tail_delta,intensity.default_value)],last,round(min(margins),5) if margins else ''])
s.frame_set(before)
assert active==hits and rows[82][5]>rows[78][5]>rows[10][5]
print('Checked',len(rows),'frames,',len(skin),'weighted meshes,',blended,'blended, impacts at',active,'min rim margin',best,flush=True)
with loc.with_name('events.csv').open('w',encoding='utf-8',newline='') as f:
    w=csv.writer(f)
    w.writerow(['frame','camera','draw_m','right_to_string_m','arrow_tail_to_string_m','charge_strength','lit_targets','min_target_base_margin_fraction'])
    w.writerows(rows)
meta=dict(sha256=hashlib.sha256(loc.read_bytes()).hexdigest(),frames=len(rows),markers=cam,bones=15,
    skinned=len(skin),multi_weight=blended,external_files=0,release=82,split=106,hit_frames=active,target_base_margin=round(best,5))
loc.with_name('verification.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')

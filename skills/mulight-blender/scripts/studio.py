"""Build an editable dial lighting exercise in a fresh, background-only Blender."""
from pathlib import Path
from math import sin, cos, pi
import bpy
import sys
from mathutils import Vector


def build():
    if not bpy.app.background or bpy.data.filepath or "--" not in sys.argv:
        raise RuntimeError("Start a fresh background session with --factory-startup and pass a new directory after --")
    args = sys.argv[sys.argv.index("--")+1:]
    if len(args) != 1:
        raise ValueError("Expected one new output directory")
    output = Path(args[0]).resolve()
    output.mkdir(parents=True, exist_ok=False)
    scene = bpy.context.scene
    for obj in list(scene.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = .01
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = 1600, 900
    scene.render.resolution_percentage = 100
    scene.frame_start, scene.frame_end, scene.render.fps = 1, 96, 24
    scene.render.filepath = "//renders/dial-"
    scene.world.use_nodes = True
    scene.world.node_tree.nodes.get("Background").inputs[0].default_value = (.04,.055,.08,1)

    def mat(name,color,metal,rough,glow=0):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        shader=m.node_tree.nodes.get("Principled BSDF")
        for key,val in {"Base Color":(*color,1),"Metallic":metal,"Roughness":rough}.items():
            shader.inputs[key].default_value=val
        if glow:
            shader.inputs["Emission Color"].default_value=(*color,1)
            shader.inputs["Emission Strength"].default_value=glow
        return m

    floor=mat("Slate",(.014,.023,.032),.24,.42)
    dark=mat("Graphite",(.023,.035,.046),.8,.28)
    rim=mat("Brushed silver",(.45,.51,.56),.94,.25)
    top=mat("Blue steel",(.08,.13,.17),.81,.31)
    signal=mat("Citrus",(.61,1,.075),.18,.28,1.4)
    paint=mat("Markings",(.65,.73,.74),.1,.39)
    mount=bpy.data.objects.new("DIAL - rotate Z",None)
    scene.collection.objects.link(mount)
    mount.empty_display_size=.4

    def finish(n,m,bevel=0,moving=False):
        obj=bpy.context.object
        obj.name=n
        obj.data.materials.append(m)
        if bevel:
            b=obj.modifiers.new("Edge reflection","BEVEL")
            b.width=bevel
            b.segments=4
            obj.modifiers.new("Weighted surface","WEIGHTED_NORMAL")
        if moving:
            obj.parent=mount
        return obj

    def disc(n,r,z,h,m,edge=.02,moving=False):
        bpy.ops.mesh.primitive_cylinder_add(vertices=160,radius=r,depth=h,location=(0,0,z))
        finish(n,m,edge,moving)

    def mark(n,angle,r,z,length,width,depth,m,moving=False):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(cos(angle)*r,sin(angle)*r,z))
        obj=bpy.context.object
        obj.dimensions=(length,width,depth)
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        obj.rotation_euler.z=angle
        finish(n,m,min(width,depth)*.21,moving)

    bpy.ops.mesh.primitive_plane_add(size=200)
    finish("Stage",floor)
    disc("Base",2.78,.11,.22,dark,.06)
    disc("Scale",2.69,.23,.04,floor,.012)
    disc("Seal",2.03,.33,.17,dark)
    disc("Pilot ring",1.95,.425,.045,signal,.008)
    disc("Knob",1.93,.94,1,dark,.056,True)
    for i in range(104):
        mark("Grip",2*pi*i/104,1.936,.94,.062,.062,.78,top,True)
    disc("Polished lip",1.9,1.456,.061,rim,.02,True)
    disc("Cap",1.844,1.5,.053,top,.017,True)
    for radius in (1.58,1.61,1.64):
        bpy.ops.mesh.primitive_torus_add(major_segments=160,minor_segments=8,major_radius=radius,minor_radius=.006,location=(0,0,1.527))
        finish("Machined ring",dark,0,True)
    mark("Indicator",0,1.36,1.535,.74,.085,.021,signal,True)
    for i in range(41):
        a=(-150+i*7.5)*pi/180
        mark("Scale tick",a,2.36,.26,.30 if i%5==0 else .14,.039 if i%5==0 else .022,.02,signal if i==10 else paint)
    for frame,angle in ((1,-135),(15,-135),(46,-71),(54,-75),(96,-75)):
        mount.rotation_euler.z=angle*pi/180
        mount.keyframe_insert(data_path="rotation_euler",frame=frame)
    def aim(obj,target):
        obj.rotation_euler=(Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()
    def light(n,power,loc,size,height,color):
        data=bpy.data.lights.new(n,"AREA")
        data.shape="RECTANGLE"
        data.energy=power
        data.size=size
        data.size_y=height
        data.color=color
        obj=bpy.data.objects.new(n,data)
        scene.collection.objects.link(obj)
        obj.location=loc
        aim(obj,(0,0,.65))
    light("Key",780,(-4,-3,6),5,2.2,(.73,.87,1))
    light("Warm edge",880,(4,3,4),4,.7,(1,.70,.42))
    light("Long strip",550,(-2,4,3),5,.65,(.65,.88,1))
    light("Fill",180,(3,-4,2),2.7,2,(.64,.8,1))
    bpy.ops.object.camera_add(location=(5,-9,8))
    cam=scene.camera=bpy.context.object
    cam.data.lens=45
    aim(cam,(0,0,.68))
    scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(output/"Dial.blend"))


if __name__=="__main__":
    build()

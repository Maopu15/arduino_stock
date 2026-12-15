"""Parametric two-print case for Silicon Labs BRD2207A. Units are mm."""
import cadquery as cq
from math import hypot, degrees, atan2

import zipfile
import xml.etree.ElementTree as ET
import trimesh

W,L = 30,53
PCB,SWITCH = 1.6,2.50
BUTTONS = [(-5.1,-7.75),(5.4,-7.75)]  # BTN1, BTN0. MCU USB faces +Y.
GAP = .40         # nominal gap between relaxed tab and switch
SIDE = .35        # clearance per PCB edge
SLIP = .22        # tray to lid skirt, before friction ribs
RIB = .28         # local inward protrusion
FLOOR,SEAT = 1.6,6.4
WALL,SKIRT = 2,1.8
ROOF,SPACE = 1.6,5.2
H = SEAT+PCB+SPACE
X,Y = W+2*SIDE+2*WALL,L+2*SIDE+2*WALL
R = 3.2
A,B = X+2*(SLIP+SKIRT),Y+2*(SLIP+SKIRT)
D = 4.8
def block(x,y,z,w,l,h,r=0):
    b=cq.Workplane('XY').box(w,l,h,centered=(True,True,False))
    if r: b=b.edges('|Z').fillet(r)
    return b.translate((x,y,z))

def ports(part,z):
    # USB overmould and front power switch share open-top notches.
    for y,x,w in [(Y/2,0,16),(-Y/2,-.25,26.5)]:
        part=part.cut(block(x,y,z,w,12,22))
    return part

def tray():
    shell=block(0,0,0,X,Y,H,R).edges('<Z').chamfer(.65)
    cavity=block(0,0,FLOOR,X-2*WALL,Y-2*WALL,H,R-WALL)
    shell=ports(shell.cut(cavity),SEAT-1.6)
    for s in (-1,1):
        # Carry the PCB along its breakout edges, clear of underside components.
        shell=shell.union(block(s*(W/2-.55),0,FLOOR-.1,2.1,46,SEAT-FLOOR+.1,.45))
    return shell

def line(x,y,x2,y2,width,z,h):
    dx,dy=x2-x,y2-y
    return (cq.Workplane('XY').slot2D(hypot(dx,dy)+width,width,degrees(atan2(dy,dx)))
            .extrude(h).translate(((x+x2)/2,(y+y2)/2,z)))

def cover():
    # Build upright, then flip for printing.
    c=block(0,0,H-D,A,B,D+ROOF,R+SLIP+SKIRT).edges('>Z').chamfer(.65)
    c=c.cut(block(0,0,H-D-1,X+2*SLIP,Y+2*SLIP,D+1,R+SLIP))
    # Matching skirt openings terminate at the underside of the roof.
    for y,x,w in [(Y/2,0,16),(-Y/2,-.25,26.5)]:
        c=c.cut(block(x,y,H-D-1,w,12,D+1))
    for s in (-1,1):
        for y in (-15,15):
            # Rounded, lightly interfering contact lines, with tapered starts.
            a=X/2+SLIP+.65-RIB
            rib=(cq.Workplane('XY').circle(.65).extrude(D+.05)
                 .edges('<Z').chamfer(.4).translate((s*a,y,H-D)))
            c=c.union(rib)
        for y in (-18,0,18):
            c=c.union(block(s*14.15,y,H-SPACE+.20,1.4,6,SPACE-.1,.5))
    for i,(x,y) in enumerate(BUTTONS):
        # U slot with a rounded free end and circular relief at each root.
        end=y-5.3
        # Longer PLA spring reduces strain for the same switch travel.
        root=y+23.5
        span=root-end+5
        outer=block(x,end+span/2,H-.2,9.0,span,ROOF+.4,3.8)
        inner=block(x,end+span/2+1,H-.4,7.0,span,ROOF+.8,2.8)
        slot=outer.cut(inner).intersect(block(x,root-20,H-.5,14,40,3))
        c=c.cut(slot)
        for sign in (-1,1):
            c=c.cut(cq.Workplane('XY').circle(.95).extrude(3).translate((x+4.0*sign,root,H-.3)))
        height=SPACE-SWITCH-GAP
        c=c.union(block(x,y,H-height,3.2,2.4,height+.15,1.0))
        # Upright from the debug end. Recesses span two 0.20 mm print layers.
        if i==0:
            marks=[(-2,2,2,2),(0,2,0,-2)]
            width=1.0
        else:
            marks=[(-2.4,2,-2.4,-2),(-.8,2,-.8,-2),(-2.4,0,-.8,0),
                   (.8,2,.8,-1.45),(2.4,2,2.4,-1.45),
                   (.8,-1.45,1.35,-2),(1.35,-2,1.85,-2),(1.85,-2,2.4,-1.45)]
            width=.8
        for a,b,d,e in marks:
            c=c.cut(line(x+a,y+b,x+d,y+e,width,H+ROOF-.4,.65))
    return c

def three_mf(meshes):
    ns='http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
    root=ET.Element('model',unit='millimeter',xmlns=ns)
    resources=ET.SubElement(root,'resources')
    build=ET.SubElement(root,'build')
    for idx,(name,m) in enumerate(meshes.items(),1):
        ob=ET.SubElement(resources,'object',id=str(idx),type='model',name=name)
        mesh=ET.SubElement(ob,'mesh')
        vs=ET.SubElement(mesh,'vertices')
        for v in m.vertices:
            ET.SubElement(vs,'vertex',**dict(zip('xyz',map(str,v))))
        fs=ET.SubElement(mesh,'triangles')
        for f in m.faces:
            ET.SubElement(fs,'triangle',**dict(zip(('v1','v2','v3'),map(str,f))))
        ET.SubElement(build,'item',objectid=str(idx),transform=f'1 0 0 0 1 0 0 0 1 {65 if idx==1 else 115} 90 0')
    with zipfile.ZipFile('GG12-A1-mini.3mf','w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr('3D/3dmodel.model',ET.tostring(root,encoding='utf-8',xml_declaration=True))

if __name__=='__main__':
    base,lid=tray(),cover()
    print('Tray/lid interference volume (friction ribs)',base.intersect(lid).val().Volume())
    pcb=block(0,0,SEAT,W,L,PCB,1)
    for x,y in BUTTONS: pcb=pcb.union(block(x,y,SEAT+PCB,5,3.5,SWITCH,.6))
    for part in (base,lid):
        assert part.intersect(pcb).val().Volume()<1e-5
    cq.exporters.export(cq.Compound.makeCompound([base.val(),lid.val()]),'GG12.step')
    meshes={}
    for name,obj in [('Tray',base),('Lid',lid.rotate((0,0,0),(1,0,0),180).translate((0,0,H+ROOF)))]:
        assert obj.val().isValid() and len(obj.solids().vals())==1
        file=name+'.stl'
        cq.exporters.export(obj,file,tolerance=.025,angularTolerance=.15)
        m=trimesh.load(file)
        print(name,m.extents,m.volume,m.is_volume)
        assert m.is_volume and m.bounds[0,2]>-.001
        meshes[name]=m
    three_mf(meshes)

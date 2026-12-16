"""Two-piece PLA enclosure for the Thunderboard GG12. Dimensions in mm.
MCU USB is +Y. Z=0 is the old tray datum, above the new base underside.
"""
from math import hypot, degrees, atan2
import zipfile
import xml.etree.ElementTree as ET

import cadquery as cq
import trimesh

W, L = 30, 53
PCB, SWITCH = 1.6, 2.50
BUTTONS = [(-5.1, -7.75), (5.4, -7.75)]  # left BTN1, right BTN0
GAP = .40
SIDE, SLIP = .35, .22
FLOOR, SEAT = 1.6, 6.4
WALL, SKIRT = 2, 1.8
ROOF, SPACE = 1.6, 5.2
H = SEAT + PCB + SPACE
X, Y = W + 2*SIDE + 2*WALL, L + 2*SIDE + 2*WALL
R = 3.2
A, B = X + 2*(SLIP + SKIRT), Y + 2*(SLIP + SKIRT)
BASE_W, BASE_L, DROP = 56, 72, 4.4
D = 11.4              # lid skirt length
BUMP = 1.6
TOP = H + ROOF + BUMP
HOOK = .52            # reach from inner skirt, including SLIP
PAD_W, PAD_L = 11.6, 14.8
ARM, ROOT = 6.4, 19.25
CY = BUTTONS[0][1]

def block(x, y, z, w, l, h, r=0):
    b = cq.Workplane('XY').box(w, l, h, centered=(True, True, False))
    if r:
        b = b.edges('|Z').fillet(r)
    return b.translate((x, y, z))

def ports(part, z, height):
    for y, x, w in [(Y/2, 0, 16), (-Y/2, -.25, 26.5)]:
        part = part.cut(block(x, y, z, w, 12, height))
    return part

def side_prism(s, points, width):
    """X,Z profile measured outwards from the tray wall on either side."""
    return (cq.Workplane('XZ').polyline([(s*(X/2+x), z) for x,z in points])
            .close().extrude(width/2, both=True))

def tray():
    foot = (block(0, 0, -DROP, BASE_W, BASE_L, DROP+.8, 8)
            .edges('<Z').chamfer(.6).edges('>Z').chamfer(2.4))
    shell = block(0, 0, 0, X, Y, H, R).union(foot)
    cavity = block(0, 0, FLOOR, X-2*WALL, Y-2*WALL, H, R-WALL)
    shell = ports(shell.cut(cavity), SEAT-1.6, 22)
    for s in (-1, 1):
        # The original PCB rails, port floors and switch positions are unchanged.
        shell = shell.union(block(s*(W/2-.55), 0, FLOOR-.1, 2.1, 46, SEAT-FLOOR+.1, .45))
        # Taper the pocket roof for printing. Upper ramp matches the hook,
        # with 0.16 mm vertical play before it starts to lift the latch.
        pocket = [(.3, 2.15), (-.60, 2.15), (-.60, 3.48), (0, 4.08), (.3, 4.08)]
        shell = shell.cut(side_prism(s, pocket, 9.2))
    return shell

def latch(part, s):
    # Slotted vertical spring. Reduce only its outer face to leave 1.2 mm.
    for y in (-5.6, 5.6):
        part = part.cut(block(s*X/2, y, H-D-.2, 6, 1.2, D-.85))
        relief = cq.Workplane('YZ').center(y, H-1.05).circle(.85).extrude(6, both=True)
        part = part.cut(relief.translate((s*X/2, 0, 0)))
    outer = SLIP + SKIRT
    face = [(outer-.6, 1.5), (outer-.6, 11.2), (outer, 11.8),
            (outer+1, 11.8), (outer+1, 1.5)]
    part = part.cut(side_prism(s, face, 11.2))
    # Lead-in below the ridge, then a short land and a release ramp.
    tip = SLIP-HOOK
    ridge = [(SLIP+.15, 2.3), (SLIP, 2.3), (tip, 3.12),
             (tip, 3.92+tip), (SLIP, 3.92+SLIP), (SLIP+.15, 3.92+SLIP)]
    return part.union(side_prism(s, ridge, 8))

def line(x, y, x2, y2, width):
    dx, dy = x2-x, y2-y
    return (cq.Workplane('XY').slot2D(hypot(dx,dy)+width, width, degrees(atan2(dy,dx)))
            .extrude(.8).translate(((x+x2)/2, (y+y2)/2, TOP-.6)))

def engrave(pad, x, is_chart):
    if is_chart:
        paths = [[(-3.45,3.55), (-3.45,-3.45), (3.45,-3.45)],
                 [(-1.97,-1.12), (-.37,.68), (.8,-.25), (3.35,2.88)],
                 [(1.48,2.82), (3.35,2.88), (3.38,1.02)]]
    else:
        paths = [[(2.25,2.21), (1.34,2.96), (-1.12,2.96), (-2.03,2.52),
                  (-2.44,1.63), (-2.17,.77), (-1.32,.30), (1.32,-.30),
                  (2.17,-.77), (2.44,-1.63), (2.03,-2.52), (1.12,-2.96),
                  (-1.34,-2.96), (-2.25,-2.21)], [(0,4.34),(0,2.96)], [(0,-2.96),(0,-4.34)]]
    for path in paths:
        for (u,v), (a,b) in zip(path, path[1:]):
            pad = pad.cut(line(x+u, CY+v, x+a, CY+b, 1.0 if is_chart else 1.1))
    return pad

def cover():
    # The rim and both key tops share the print plane. Sloped edges form
    # a finger recess without lifting the whole lid off the print bed.
    c = block(0, 0, H-D, A, B, D+ROOF+BUMP, R+SLIP+SKIRT).edges('>Z').chamfer(.85)
    c = c.cut(block(0, 0, H-D-1, X+2*SLIP, Y+2*SLIP, D+1, R+SLIP))
    c = ports(c, H-D-1, D+1)
    c = c.cut(block(0, CY, H-.1, 26.2, 16.8, 5, 4.1))
    rim = cq.selectors.BoxSelector((-13.2, CY-8.5, TOP-.01), (13.2, CY+8.5, TOP+.01))
    c = c.edges(rim).chamfer(BUMP)
    for s in (-1, 1):
        c = latch(c, s)
        for y in (-18, 0, 18):
            c = c.union(block(s*14.15, y, H-SPACE+.20, 1.4, 6, SPACE-.1, .5))

    for i, (sx, sy) in enumerate(BUTTONS):
        # Broader contact faces are offset outward. The underside pushers
        # stay directly above the original onboard switch centers.
        x = (-1 if i == 0 else 1)*6.35
        c = c.cut(block(x, ROOT/2, H-.3, ARM+2, ROOT, 5))
        for sign in (-1,1):
            c = c.cut(cq.Workplane('XY').circle(1).extrude(5)
                      .translate((x+sign*(ARM/2+.5), ROOT, H-.3)))
        pad = block(x, sy, H, PAD_W, PAD_L, TOP-H, 3.35).edges('>Z').chamfer(1.2)
        pad = engrave(pad, x, i == 0)
        # Neck ramps into the back of the pad. The spring's working
        # section stays 1.6 mm thick and prints along the bed.
        profile = [(-2, H), (0, H), (1.6, H+BUMP), (ROOT+1, H+BUMP),
                   (ROOT+1, TOP), (1.5, TOP), (-.1, TOP-BUMP), (-2, TOP-BUMP)]
        arm = (cq.Workplane('YZ').polyline(profile).close()
               .extrude(ARM/2, both=True).translate((x, 0, 0)))
        height = SPACE-SWITCH-GAP
        pusher = block(sx, sy, H-height, 3.2, 2.4, height+.15, 1.0)
        c = c.union(arm).union(pad).union(pusher)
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
        ET.SubElement(build,'item',objectid=str(idx),transform=f'1 0 0 0 1 0 0 0 1 {62 if idx==1 else 118} 90 0')
    with zipfile.ZipFile('GG12-A1-mini.3mf','w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr('3D/3dmodel.model',ET.tostring(root,encoding='utf-8',xml_declaration=True))

if __name__ == '__main__':
    base, lid = tray(), cover()
    pcb = block(0, 0, SEAT, W, L, PCB, 1)
    for x, y in BUTTONS:
        pcb = pcb.union(block(x, y, SEAT+PCB, 5, 3.5, SWITCH, .6))
    for part in (base, lid):
        assert part.intersect(pcb).val().Volume() < 1e-5
    # Sample the path of a rigid lid. As it slides over the tray, only the
    # two latch tips should intrude, by at most HOOK - SLIP on either side.
    for lift in (0, .1, .6, 5, 9.5, 11.6):
        clash = base.intersect(lid.translate((0, 0, lift)))
        print('Lift', lift, 'mm, rigid overlap', round(clash.val().Volume(), 4), 'mm³')
        if lift <= .1 or lift >= D:
            assert clash.val().Volume() < 1e-5
        else:
            assert clash.val().Volume() > 0
            for solid in clash.solids().vals():
                box = solid.BoundingBox()
                assert min(abs(box.xmin), abs(box.xmax)) >= X/2 - (HOOK-SLIP) - .001
                assert box.ymin >= -4.001 and box.ymax <= 4.001
    for x, y in BUTTONS:
        switch = block(x, y, SEAT+PCB, 5, 3.5, SWITCH, .6)
        assert abs(lid.val().distance(switch.val()) - GAP) < .001
    cq.exporters.export(cq.Compound.makeCompound([base.val(), lid.val()]), 'GG12.step')
    meshes = {}
    print_tray = base.translate((0, 0, DROP))
    print_lid = lid.rotate((0,0,0), (1,0,0), 180).translate((0,0,TOP))
    for name, obj in [('Tray', print_tray), ('Lid', print_lid)]:
        assert obj.val().isValid() and len(obj.solids().vals()) == 1
        file = name+'.stl'
        cq.exporters.export(obj, file, tolerance=.025, angularTolerance=.12)
        m = trimesh.load(file)
        print(name, m.extents, m.volume, m.is_volume, m.body_count)
        assert m.is_volume and m.body_count == 1 and abs(m.bounds[0,2]) < .001
        meshes[name] = m
    three_mf(meshes)

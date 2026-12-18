"""GG12 desktop keypad, rev 3. Run from this directory. Units are mm.
+Y is MCU USB. The PCB and all switch coordinates use the original tray datum.
"""
from math import hypot, degrees, atan2
import zipfile
import xml.etree.ElementTree as ET

import cadquery as cq
import trimesh

W, L, PCB, SWITCH = 30, 53, 1.6, 2.5
BUTTONS = [(-5.1, -7.75), (5.4, -7.75)]
CY = BUTTONS[0][1]
SEAT, FLOOR, GAP, SIDE = 6.4, 1.6, .4, .35
DROP = 4.4
H = 13.2                  # underside of spring carrier
SPRING = 1.6
DECK = H + SPRING         # base of faceplate
ROOF = 4.4
FACE = DECK + ROOF
TOP = FACE + 1.8          # key tops
EDGE = 19.6               # half-width of faceplate
GUIDE = EDGE + .30        # inside of rim and latch
REACH = 1.20              # ear beyond the plate edge
EAR = 1.6                 # ear thickness
PLAY = .20                # vertical clearance above each ear
LATCH = 1.6               # isolated side spring thickness
KEY_X = 7.5               # keycap center from centerline
ARM = 6.4
ROOT = 19.25

def block(x, y, z, w, l, h, r=0):
    b = cq.Workplane('XY').box(w, l, h, centered=(True, True, False))
    if r:
        b = b.edges('|Z').fillet(r)
    return b.translate((x, y, z))

def clip(s):
    # The window's lintel has a horizontal underside. Only the upper
    # edge is ramped. A vertical pull cannot cam the tab out of its seat.
    a = GUIDE
    b = GUIDE + LATCH
    profile = [(a-.75, .55), (b, .55), (b, FACE-.2),
               (a+1.25, FACE-.2), (a, FACE-1.6),
               (a, 2.6), (a-.75, 1.85)]
    spring = (cq.Workplane('XZ').polyline([(s*x,z) for x,z in profile])
              .close().extrude(7.5, both=True))
    opening = block(s*a, 0, DECK-.4, 5, 9.2, EAR+PLAY+.4)
    return spring.cut(opening)

def tray():
    base = (block(0, 0, -DROP, 56, 72, DROP+.8, 8)
            .edges('<Z').chamfer(.6).edges('>Z').chamfer(2.4))
    shell = block(0, 0, 0, 43.4, 63.8, DECK+1.2, 6.6)
    shell = shell.cut(block(0, 0, FLOOR, W+2*SIDE, L+2*SIDE, 20, 1.2))
    shell = shell.cut(block(0, 0, H, 35, 50.2, 10, 2.4))
    shell = shell.cut(block(0, 0, DECK, 2*GUIDE, 60.8, 8, 4.8))
    # Cut through the entire rim, including the side facing the cable.
    for y, x, w in [(29, 0, 16), (-29, -.25, 26.5)]:
        shell = shell.cut(block(x, y, SEAT-1.6, w, 16, 22))
    for s in (-1, 1):
        rail = block(s*(W/2-.55), 0, FLOOR-.1, 2.1, 46, SEAT-FLOOR+.1, .45)
        shell = shell.union(rail)
        # Isolate both long latch leaves from the electronics cavity.
        shell = shell.cut(block(s*21.35, 0, 0, 5.5, 17, 22))
    shell = base.union(shell)
    for s in (-1, 1):
        shell = shell.union(clip(s))
    return shell

def carrier():
    # Hidden, face-down spring plate. The PCB stops and both pushers
    # print pointing up. No top-face slots are needed on the lid.
    c = block(0, 0, H, 34.4, 49.6, SPRING, 2.15)
    c = c.cut(block(0, CY, H-.1, 27.8, 16.8, 2, 3.2))
    for i, (sx, sy) in enumerate(BUTTONS):
        sign = -1 if i == 0 else 1
        x = sign*6.8
        c = c.cut(block(x, ROOT/2, H-.3, ARM+2, ROOT, 3))
        for side in (-1, 1):
            c = c.cut(cq.Workplane('XY').circle(1).extrude(3)
                      .translate((x+side*(ARM/2+.5), ROOT, H-.3)))
        pad = block(x, sy, H, 12, 14.8, SPRING, 2.4)
        arm = block(x, (ROOT-1)/2, H, ARM, ROOT+3, SPRING)
        height = H-SEAT-PCB-SWITCH-GAP
        pusher = block(sx, sy, H-height, 3.2, 2.4, height+.15, 1)
        c = c.union(arm).union(pad).union(pusher)
        for y in (-19.6, 4, 19.6):
            c = c.union(block(sign*14.15, y, SEAT+PCB+.2, 1.4, 5, H-SEAT-PCB-.1, .5))
    return c

def cover(blank=False):
    # Flat underside. The stepped window runs up at 45 degrees inside,
    # capturing each cap by its wider flange with no unsupported ceiling.
    c = block(0, 0, DECK, 2*EDGE, 60.2, ROOF, 4.5).edges('>Z').fillet(1.35)
    for sign in (-1,1):
        if not blank:
            x = sign*KEY_X
            lower = block(x, CY, DECK-.2, 13.6, 17.6, 3.4, 3.9).edges('>Z').chamfer(1)
            upper = block(x, CY, DECK+2, 11.6, 15.6, 4, 2.9)
            c = c.cut(lower.union(upper))
        # Flat ear rests beneath the spring window's solid upper bar.
        ear = block(sign*(EDGE+REACH/2-.2), 0, DECK, REACH+.4, 8.4, EAR, .35)
        c = c.union(ear)
    return c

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

def keycap(i):
    x = (-1 if i == 0 else 1)*KEY_X
    # The foot touches only the moving spring. A 45-degree flare keeps
    # both caps printable upright. The wide flange stays under the lid.
    foot = block(x, CY, DECK, 12.8, 16.8, 2, 3.5).edges('<Z').chamfer(1.6)
    top = block(x, CY, DECK+1.8, 10.8, 14.8, TOP-DECK-1.8, 2.5)
    top = top.edges('>Z').fillet(.95)
    return engrave(foot.union(top), x, i == 0)

def three_mf(meshes, positions, file):
    ns='http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
    root=ET.Element('model',unit='millimeter',xmlns=ns)
    resources=ET.SubElement(root,'resources')
    build=ET.SubElement(root,'build')
    for idx, (name, m) in enumerate(meshes.items(), 1):
        x,y = positions[name]
        ob=ET.SubElement(resources,'object',id=str(idx),type='model',name=name)
        mesh=ET.SubElement(ob,'mesh')
        vs=ET.SubElement(mesh,'vertices')
        for v in m.vertices:
            ET.SubElement(vs,'vertex',**dict(zip('xyz',map(str,v))))
        fs=ET.SubElement(mesh,'triangles')
        for f in m.faces:
            ET.SubElement(fs,'triangle',**dict(zip(('v1','v2','v3'),map(str,f))))
        ET.SubElement(build,'item',objectid=str(idx),transform=f'1 0 0 0 1 0 0 0 1 {x} {y} 0')
    with zipfile.ZipFile(file,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr('3D/3dmodel.model',ET.tostring(root,encoding='utf-8',xml_declaration=True))

PLATE = {'Tray': (37,94), 'Carrier': (150,94), 'Lid': (97,94),
         'Chart': (85,42), 'Dollar': (109,42)}

def check(parts):
    base, spring, lid, chart, dollar = parts.values()
    pcb = block(0, 0, SEAT, W, L, PCB, 1)
    for x, y in BUTTONS:
        switch = block(x, y, SEAT+PCB, 5, 3.5, SWITCH, .6)
        assert abs(spring.val().distance(switch.val()) - GAP) < .001
        pcb = pcb.union(switch)
    for name,obj in parts.items():
        assert obj.val().isValid() and len(obj.solids().vals()) == 1, name
        assert obj.intersect(pcb).val().Volume() < 1e-5, name
        for other,part in parts.items():
            if other > name:
                v = obj.intersect(part).val().Volume()
                assert v < 1e-5, (name, other, v)
    for lift in (.1, .4, 1.8, 3.2, 4.6):
        clash = base.intersect(lid.translate((0, 0, lift)))
        print('Lift', lift, 'mm, rigid overlap', round(clash.val().Volume(), 4), 'mm³')
        if lift <= PLAY or lift >= ROOF:
            assert clash.val().Volume() < 1e-5
        else:
            assert len(clash.solids().vals()) == 2
            for solid in clash.solids().vals():
                box = solid.BoundingBox()
                assert min(abs(box.xmin),abs(box.xmax)) >= GUIDE-.001
                assert box.ymin >= -4.201 and box.ymax <= 4.201
    for cap in (chart, dollar):
        for press in (.4, .8, 1):
            assert cap.translate((0,0,-press)).intersect(lid).val().Volume() < 1e-5
        assert cap.translate((0,0,1)).intersect(lid).val().Volume() > 0

def print_mesh(name, obj, save=True):
    # Only the internal part has its working face on the plate.
    if name == 'Carrier':
        obj = obj.rotate((0,0,0), (1,0,0), 180)
    box = obj.val().BoundingBox()
    obj = obj.translate((-box.center.x, -box.center.y, -box.zmin))
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as tmp:
        file = ('' if save else tmp+'/') + name+'.stl'
        cq.exporters.export(obj, file, tolerance=.025, angularTolerance=.12)
        m = trimesh.load(file)
    print(name, m.extents, m.volume, m.is_volume, m.body_count)
    assert m.is_volume and m.body_count == 1 and abs(m.bounds[0,2]) < .001
    return m

def fit_sample(base):
    # Short section of the real pair, with the key openings filled and
    # excess bottom weight omitted. Both clips and both ears stay full size.
    band = block(0, 0, -1.6, 48, 22, 24)
    test = {'Clips': base.intersect(band), 'Bar': cover(blank=True).intersect(band)}
    assert test['Clips'].intersect(test['Bar']).val().Volume() < 1e-5
    meshes = {n: print_mesh(n, o, False) for n, o in test.items()}
    three_mf(meshes, {'Clips': (62,90), 'Bar': (118,90)}, 'Latch-test.3mf')

if __name__ == '__main__':
    parts = dict(Tray=tray(), Carrier=carrier(), Lid=cover(), Chart=keycap(0), Dollar=keycap(1))
    check(parts)
    cq.exporters.export(cq.Compound.makeCompound([o.val() for o in parts.values()]), 'GG12.step')
    meshes = {n: print_mesh(n, o) for n, o in parts.items()}
    three_mf(meshes, PLATE, 'GG12-A1-mini.3mf')
    fit_sample(parts['Tray'])

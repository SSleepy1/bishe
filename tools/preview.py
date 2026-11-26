# Q3 offline proposal: modifies the loaded scene in memory, never saves a .blend.
import bpy, math, random, re
from pathlib import Path
from shutil import copyfileobj
from tempfile import TemporaryDirectory
from mathutils import Vector

P = Path(__file__).resolve().parent / 'proposal-output'
if P.resolve() != P:
    raise SystemExit('Refusing redirected tools/proposal-output')
s = bpy.context.scene
r = s.render
R = random.Random(192)
if Path(bpy.data.filepath).name != 'Q3-BU-RepairRoom.blend' or not s.camera or s.camera.name != 'CAM Play | South to north':
    raise SystemExit('Open the formal Q3-BU-RepairRoom.blend with its original player camera')
output = P / 'game-proposal.png'
if output.exists():
    raise SystemExit('Refusing to overwrite tools/proposal-output/game-proposal.png')
if not (P / 'soil-overlay.png').is_file():
    raise SystemExit('Run tools/paint.py first to create tools/proposal-output/soil-overlay.png')
def sr(c):
 if isinstance(c,str): c=[int(c[i:i+2],16)/255 for i in (0,2,4)]
 return [v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4 for v in c]
def mat(n,c):
 m=bpy.data.materials.new(n);m.diffuse_color=(*sr(c),1);m.use_nodes=True;bs=next(z for z in m.node_tree.nodes if z.type=='BSDF_PRINCIPLED');bs.inputs['Base Color'].default_value=m.diffuse_color;bs.inputs['Roughness'].default_value=.89;return m
def mesh(n,v,f,ms,idx=None):
 me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new(n,me);s.collection.objects.link(o)
 for m in ms:me.materials.append(m)
 if idx:
  for face,mi in zip(me.polygons,idx):face.material_index=mi
 return o
# Render-only canopy editing: hidden alternate repetitions at the shoulders, rear screen geometry retained.
hidden=[]
for o in list(s.objects):
 name=o.name; match=re.search(r'wide color canopy (\d+)\.(\d+)',name)
 if match:
  i,j=map(int,match.groups());
  if (j==1 and i%3!=2) or (j==2 and i%2==0):o.hide_render=True;hidden.append(name)
 m=re.search(r'cluster (\d+)\.(\d+)',name)
 if m and any('03 · '+k in c.name for c in o.users_collection for k in ['North','West','East']) and int(m[2]) in (1,3):o.hide_render=True;hidden.append(name)
 # exposed twigs removed where their crown hidden
 m=re.search(r'canopy socket extension (\d+)\.(\d+)',name)
 if m and ((int(m[2])==1 and int(m[1])%3!=2) or (int(m[2])==2 and int(m[1])%2==0)):o.hide_render=True
# Rear material family only, cooler jade and lower contrast; do not recolour actors or room.
for m in bpy.data.materials:
 if not m.use_nodes or not any(k in m.name.lower() for k in ['deep canopy mass','far petal','folded leaf','folded blade','canopy shade','broadleaf','leaf ridge','leaf velvet']):continue
 for n in m.node_tree.nodes:
  if n.type=='VALTORGB':
   for e in n.color_ramp.elements:
    a,b,c,_=e.color;e.color=(a*.67,b*.81,min(1,c*1.35+.007),1)
# Old split, pale deadfall with exposed wood and a few shelves: one horizontal silhouette against vertical jungle.
barks=[mat('deadwood '+str(i),c) for i,c in enumerate(['72644b','665b4c','827151','938060','5b5543'])];sap=mat('weathered split interior','b39770');heart=mat('grain inside split','91744f');covered=mat('cool mossing','69804e');fungi=[mat('bracket ochre','b76c4a'),mat('bracket rim','ddaa76'),mat('bracket underside','a18463')]
def branch(n,points,radii,broken=True):
 axis=(Vector(points[-1])-Vector(points[0])).normalized();u=axis.cross(Vector((0,0,1))).normalized();v=axis.cross(u).normalized();verts=[];faces=[];mi=[];nn=13;randoms=[R.uniform(.88,1.12) for j in range(nn)];rings=[]
 for i,(p,rad) in enumerate(zip(points,radii)):
  ring=[]
  for j in range(nn):
   a=math.tau*j/nn;vec=u*math.cos(a)+v*math.sin(a);q=Vector(p)+rad*vec*randoms[j]+(axis*R.uniform(-.19,.18) if broken and i==len(points)-1 else Vector((0,0,0)));ring.append(len(verts));verts.append(q)
  rings.append(ring)
 for i in range(len(rings)-1):
  for j in range(nn):k=(j+1)%nn;faces.append((rings[i][j],rings[i][k],rings[i+1][k],rings[i+1][j]));mi.append(7 if 2<j<6 and R.random()<.63 else [0,1,2,3,4][(j+j//2)%5]);
 end=rings[-1];inner=[];center=Vector(points[-1]);
 for j in end:inner.append(len(verts));verts.append(center+(verts[j]-center)*.68-axis*.035)
 for j in range(nn):k=(j+1)%nn;faces.append((end[j],end[k],inner[k],inner[j]));mi.append(5)
 faces.append(tuple(inner));mi.append(6);return mesh(n,verts,faces,barks+[sap,heart,covered],mi)
branch('NW storm fall',[(-6.8,15.6,.42),(-6.18,15.25,.96),(-5.33,14.98,1.57),(-4.5,14.34,2.02),(-4.16,13.74,2.23)],[.69,.67,.57,.49,.46]);branch('NW short fork',[(-5.58,15.01,1.51),(-5.72,15.12,1.99),(-6.04,15.15,2.44)],[.31,.24,.13]);
# The broken end faces the player. Elliptical wood growth marks & two splits make it read as timber, not a rock.
end=Vector((-4.16,13.74,2.23));axis=Vector((.34,-.60,.21)).normalized();u=axis.cross(Vector((0,0,1))).normalized();vt=axis.cross(u).normalized();woodmark=mat('subtle exposed growth ring','9b794f');
for layer,rad in enumerate([.12,.22,.315]):
 pp=[];ff=[]
 for j in range(21):
  a=-.4+j*.27;dr=rad*(1+.065*math.cos(a*3));pp.extend([end+axis*.045+(u*math.cos(a)+vt*math.sin(a))*(dr+k) for k in (0,.013)])
  if j:ff.append((2*j-2,2*j-1,2*j+1,2*j))
 mesh('end grain crescent',pp,ff,[woodmark]);
for a in (.4,2.5,-1.8):
 dir=u*math.cos(a)+vt*math.sin(a);normal=u*-math.sin(a)+vt*math.cos(a);mesh('radial split',[end+axis*.053+dir*.11,end+axis*.053+dir*.37+normal*.028,end+axis*.053+dir*.37-normal*.024],[(0,1,2)],[heart]);
# Jagged bark tongues crest the break; a warm near/blue-green far juxtaposition, no signpost.
for a,t in [(1.5,.29),(2,.16)]:
 base=end+(.43*(u*math.cos(a)+vt*math.sin(a)));side=(u*-math.sin(a)+vt*math.cos(a))*.075;mesh('broken fibre',[base-side-axis*.12,base+side-axis*.12,base+axis*t+Vector((0,0,.045))],[(0,1,2)],[barks[2]])
def shelf(x,y,z,a,b):
 pts=[(x,y+.04,z+.14)];nn=11
 for layer in range(3):
  for j in range(nn):t=math.pi*j/(nn-1);pts.append((x+math.cos(t)*a*(.85 if layer==0 else 1),y-b*math.sin(t)*( .78 if layer==0 else 1),z+.10-.052*layer-.022*math.sin(t*4)))
 faces=[];indices=[]
 for j in range(nn-1):faces.extend([(0,1+j,2+j), (1+j,1+nn+j,2+nn+j,2+j),(1+nn+j,1+nn*2+j,2+nn*2+j,2+nn+j)]);indices.extend([0,0,1]);
 faces.append(tuple(range(1+2*nn,1+3*nn)));indices.append(2);mesh('fungus fan',pts,faces,fungi,indices)
for ar in [(-5.49,14.57,1.60,.49,.37),(-5.87,14.64,1.25,.35,.23),(-5.15,14.48,1.73,.24,.17),(-6.13,14.64,1.03,.19,.15)]:shelf(*ar)
# One hand-dyed cyan sash on the back-west fence; over the rail, clear of all entrances. Real folds, single broad palette.
ms=[mat('indigo cloth',c) for c in ['187e91','1d91a0','177482','ddd3a4']];v=[];f=[];ids=[];nw=20;ny=11
for iy in range(ny):
 t=iy/(ny-1)
 for j in range(nw):
  u=j/(nw-1);x=-6.88+2.58*u+.09*t;z=.90-(.62+.13*math.sin(2.5*u)+.10*u)*t+.025*math.sin(7*u);y=12.75-.18*math.sin(t*2.7)-.058*math.cos(u*math.pi*8+.7*t);v.append((x,y,z))
for i in range(ny-1):
 for j in range(nw-1):k=i*nw+j;f.append((k,k+1,k+1+nw,k+nw));ids.append(3 if j in (2,3) and 2<=i<=6 and (i+j)%5!=1 else 2 if j==0 or j==nw-2 else 1 if j in (6,12,15) else 0)
o=mesh('one worn peacock-blue service cloth',v,f,ms,ids);su=o.modifiers.new('soft textile folds','SUBSURF');su.levels=1;so=o.modifiers.new('hem','SOLIDIFY');so.thickness=.012
# Overlay sits above soil only. Its shadow & detail are graphic values, no geometry in the playable area needed in the proposed game.
m=mat('preview soil overlay','997b57');nt=m.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');n=nt.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(P/'soil-overlay.png'));nt.links.new(n.outputs['Color'],bs.inputs['Base Color']);nt.links.new(n.outputs['Alpha'],bs.inputs['Alpha']);sx=1200/70/2;sy=13.0;o=mesh('preview-only floor colour pass',[(-sx,-sy,.008),(sx,-sy,.008),(sx,sy,.008),(-sx,sy,.008)],[(0,1,2,3)],[m]);uv=o.data.uv_layers.new();
for i,val in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[i].uv=val
o.visible_shadow=False
r.resolution_x, r.resolution_y, r.resolution_percentage = 1440, 810, 100
r.image_settings.file_format = 'PNG'
s.cycles.samples = 30
s.cycles.use_denoising = True
s.cycles.device = 'CPU'
print('THINNED', len(hidden), flush=True)
# Render into a private run directory. Publish the PNG locally using exclusive creation.
with TemporaryDirectory(dir=P, prefix='render-') as folder:
    r.filepath = str(Path(folder) / output.name)
    bpy.ops.render.render(write_still=True)
    with Path(r.filepath).open('rb') as src, output.open('xb') as dest:
        copyfileobj(src, dest)
print(output)

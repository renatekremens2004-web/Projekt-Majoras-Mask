"""Bake the existing PAL tarantula walk cycle into a small F3DEX2 mesh bank."""
from pathlib import Path
from struct import pack, unpack_from
import sys
import numpy as np


def source(rom):
    """Decode the giant's segmented display list, dominant joints and walk clip."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'brundle-labor'))
    from build_native import Builder
    b = rom if hasattr(rom, 'r') else Builder(Path(rom).read_bytes())
    start, end = unpack_from('>2I', b.code, 0x109b20 + 0x56*32)
    base = b.r.entries[8][0]
    bank = memoryview(b.r.read(8))
    actor = bank[start-base:end-base]
    info = 16 + unpack_from('>h', actor, 18)[0]
    mesh, display, size, _, bones = unpack_from('>5I', actor, info)
    vertex, n, _, _, vertex2, n2 = unpack_from('>6I', actor, info+72)
    walk = unpack_from('>I', actor, info+24)[0]
    frames = unpack_from('>I', actor, info+44)[0]
    assert (frames, bones) == (16, 49)
    segments = {11:bank[mesh-base:mesh-base+size], 13:bank[vertex-base:vertex-base+n],
                15:bank[vertex2-base:vertex2-base+n2]}
    positions = {}
    faces = []
    def visit(pc):
        cache = [None]*32
        joint = None
        while True:
            cmd, addr = unpack_from('>II', segments[11], pc)
            pc += 8
            op, seg, offset = cmd>>24, addr>>24, addr & 0xFFFFFF
            if op == 0xDF:
                break
            if op == 0xDE:
                assert seg == 11
                visit(offset)
            elif op == 0xDA:
                assert seg == 12 and offset % 64 == 0
                joint = offset // 64
            elif op == 0x01:
                count = (cmd>>12) & 255
                last = (cmd>>1) & 127
                assert joint is not None and count <= last <= 32
                for j in range(count):
                    point = unpack_from('>3h', segments[seg], offset+16*j)
                    cache[last-count+j] = positions.setdefault((*point, joint), len(positions))
            elif op in (0x05, 0x06):
                for indices in ((cmd, addr) if op == 6 else (cmd,)):
                    tri = [cache[(indices>>k)&127] for k in (17,9,1)]
                    assert None not in tri
                    faces.append(tri)
    visit(display)
    assert len(faces) == 2128
    pos = np.asarray(list(positions))
    pose = np.frombuffer(bank, '>i2', frames*bones*12, walk-base).reshape(frames,bones,4,3).astype(float)
    pose[:,:,3,[0,2]] -= pose[:,0:1,3,[0,2]]
    pose[:,:,:3] /= 16384
    pose[:,:,3] /= 4
    return pos, np.array(faces), pose


def shells(pos, faces):
    """Each source leg has five shells, with two driven by its second bone."""
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import connected_components
    graph = csr_matrix((np.ones(faces.size), (faces.ravel(), np.roll(faces,1,1).ravel())),
                       shape=(len(pos),len(pos)))
    count, group = connected_components(graph, directed=False)
    assert count == 50
    regions = {}
    for j in range(count):
        ids = np.flatnonzero(group == j)
        joint = int(np.bincount(pos[ids,3]).argmax())
        regions.setdefault(joint, []).append(ids)
    return regions


def body_indices(points, budget):
    """Greedy hull simplification using only vertices of the full size spider."""
    from scipy.spatial import ConvexHull
    selected = list(np.unique(np.r_[points.argmax(0), points.argmin(0)]))
    while len(selected) < budget:
        eq = ConvexHull(points[selected]).equations
        dist = points @ eq[:,:3].T + eq[:,3]
        selected.append(int(dist.max(1).argmax()))
    return selected


def unit(x):
    return x / np.linalg.norm(x)


def limb_sections(pos, regions, root):
    """Identify the proximal and distal cross sections of each native segment."""
    parts = [ids for k in range(root,root+4) for ids in regions[k]]
    parts.sort(key=lambda idx: np.linalg.norm(pos[idx][:,[0,2]].mean(0)))
    # Proximal and distal supports are found in bind space. Carry those exact
    # indices through the native walk matrices before reconstructing rings.
    result = []
    for j, ids in enumerate(parts):
        points = pos[ids,:3].astype(float)
        axis = np.linalg.svd(points - points.mean(0), full_matrices=False)[2][0]
        expected = points.mean(0) if not j else points.mean(0) - pos[parts[j-1],:3].mean(0)
        if axis @ expected < 0:
            axis = -axis
        proj = points @ axis
        radius = np.linalg.norm(np.cross(points - points.mean(0), axis),axis=1)
        result.append((ids[proj < proj.min()+np.ptp(proj)*.18],
                       ids[proj > proj.max()-np.ptp(proj)*.18],
                       np.percentile(radius,85)))
    return result


def lod(pos, faces, pose):
    from scipy.spatial import ConvexHull
    regions = shells(pos,faces)
    # The low body, raised abdomen and both fangs keep independent surfaces.
    pose_idx = [0,4,8,12]
    points = np.column_stack((pos[:,:3],np.ones(len(pos))))
    frames = np.einsum('nk,fnkj->fnj',points,pose[pose_idx][:,pos[:,3]])
    groups = []
    for bone, count in [(0,14),(1,14)]:
        ids = regions[bone][0]
        if bone == 0:
            ids = ids[pos[ids,3] <= 2]
        ids = ids[body_indices(pos[ids,:3], count)]
        groups.append((frames[:,ids],ConvexHull(pos[ids,:3]).simplices))
    for base in (3,26):
        ids = np.flatnonzero((pos[:,3]>=base)&(pos[:,3]<=base+2))
        ids = ids[body_indices(pos[ids,:3],5)]
        groups.append((frames[:,ids],ConvexHull(pos[ids,:3]).simplices))

    # Each limb follows the actual joint trajectory. Reduce adjacent rings to
    # one triangular section so seams cannot show between parts at this scale.
    for root in (6,10,14,18,22,29,33,37,41,45):
        sections = limb_sections(pos,regions,root)
        n = len(sections)
        assert n in (4,5)
        rings = [0,1,2] + ([3] if n==5 else [])
        limbs = []
        for xyz in frames:
            def center(ids):
                return xyz[ids].mean(0)
            centers = [center(sections[0][0])]
            centers += [(center(b[0])+center(a[1]))*.5 for a,b in zip(sections,sections[1:])]
            distal = sections[-1][1]
            centers.append(xyz[distal[np.linalg.norm(xyz[distal]-centers[-1],axis=1).argmax()]])
            centers[-2] = .25*centers[-3] + .75*centers[-2]
            centers[0] = .76*centers[0] + .24*center(regions[0][0])
            axis = unit(np.cross(centers[1]-centers[0],centers[2]-centers[1]))
            vertices = []
            for j in rings:
                t = unit(centers[j+1]-centers[max(0,j-1)])
                normal = unit(np.cross(axis,t))
                axis = unit(np.cross(t,normal))
                # Compensate for the inscribed triangle vs the 8-sided source.
                radius = 1.20 * sections[j][2]
                for k in range(3):
                    a = k * (2*np.pi/3)
                    vertices.append(centers[j]+radius*(normal*np.cos(a)+axis*np.sin(a)))
            vertices.append(centers[-1])
            limbs.append(vertices)
        tris = [(0,1,2)]
        for j in range(0,len(vertices)-4,3):
            for k in range(3):
                a, b = j+k, j+(k+1)%3
                tris.extend([(a,b,b+3), (a,b+3,a+3)])
        j = len(vertices)-4
        tris.extend((j+k,j+(k+1)%3,j+3) for k in range(3))
        groups.append((np.array(limbs),np.array(tris)))
    return groups


def vertex_colors(points, triangles):
    # Prebaked graphite reflections on the tops of the carapace and joints.
    # Counterclockwise winding isn't needed for two-sided shading.
    a,b,c = points[triangles].transpose(1,0,2)
    normals = np.cross(b-a,c-a)
    normals /= np.linalg.norm(normals,axis=1)[:,None]
    normals *= np.where(np.sum(normals*(a+b+c-3*points.mean(0)),1)>0,1,-1)[:,None]
    v = np.zeros_like(points)
    for idx in triangles.T:
        np.add.at(v,idx,normals)
    v /= np.maximum(np.linalg.norm(v,axis=1),1e-8)[:,None]
    key = np.maximum(0,v@unit(np.array([.25,1,-.28])))
    value = (.35*key**2+.65*key**8)[:,None]
    return np.rint(value*[15,17,23] + [1,1,2]).astype(int)


def batches(groups):
    # Keep whole watertight components in each 32-entry vertex cache load.
    cache = []
    for points,faces in sorted(groups,key=lambda g:-g[0].shape[1]):
        bucket = next((b for b in cache if sum(g.shape[1] for g,_ in b)+points.shape[1]<=32),None)
        if bucket is None:
            bucket = []
            cache.append(bucket)
        bucket.append((points,faces))
    return cache


def encode(groups):
    blob = bytearray()
    offsets = []
    frames = np.concatenate([g for g,_ in groups],axis=1)
    lows = frames[:,:,1].min(1)
    def bits(tri):
        a,b,c = tri
        return (a<<17) | (b<<9) | (c<<1)
    for index in range(len(frames)):
        commands = []
        for batch in batches(groups):
            address = 0x0B000000 | len(blob)
            count = 0
            tris = []
            for group,faces in batch:
                pts = group[index].copy()
                pts[:,1] -= lows[index]
                colors = vertex_colors(pts,faces)
                verts = np.rint(pts).astype(int)
                a,b,c = verts[faces].transpose(1,0,2)
                assert np.all(np.any(np.cross(b-a,c-a),axis=1))
                for xyz,rgb in zip(verts,colors):
                    blob.extend(pack('>3h6x4B',*xyz,*rgb,255))
                tris.extend(bits(tri+count) for tri in faces)
                count += len(pts)
            assert count <= 32
            commands.append((0x01000000|(count<<12)|(count<<1), address))
            for j in range(0,len(tris)-1,2):
                commands.append((0x06000000|tris[j],tris[j+1]))
            if len(tris)&1:
                commands.append((0x05000000|tris[-1],0))
        commands.append((0xDF000000,0))
        offsets.append(len(blob))
        blob.extend(b''.join(pack('>2I',*pair) for pair in commands))
        blob.extend(bytes(-len(blob)%16))
    return bytes(blob), offsets


def build(rom):
    """Return one segment 0B bank, unsegmented DL offsets and build report.

    Accept either a path to the previous PAL build, or an existing Builder.
    The caller sets modelview, shade combine, no texture, no cull or lighting.
    """
    import hashlib
    pos, faces, pose = source(rom)
    groups = lod(pos,faces,pose)
    blob, offsets = encode(groups)
    assert len(set(offsets)) == 4 and len(blob) <= 16384
    report = dict(sourceTriangles=len(faces),sourceRigBones=pose.shape[1],
                  sourceWalkFrames=[0,4,8,12],trianglesPerFrame=sum(len(f) for _,f in groups),
                  verticesPerFrame=sum(p.shape[1] for p,_ in groups),
                  bytes=len(blob),displayOffsets=offsets,sha256=hashlib.sha256(blob).hexdigest())
    return blob, offsets, report


if __name__ == '__main__':
    import json
    blob, offsets, report = build(sys.argv[1])
    Path(sys.argv[2]).write_bytes(blob)
    print(json.dumps(report,indent=2))

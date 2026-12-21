"""Grid maze router that completes the connections Freerouting leaves open.

Freerouting 1.9 leaves a handful of short connections unrouted on this dense 2-layer board (pad necks next
to wide rail tracks).  This module reads KiCad's own DRC report, finds every 'unconnected_items' pair and
routes it with an A* search on a 0.05 mm grid (both copper layers, through vias), honouring track
clearance 0.2 mm, edge clearance, rule areas (antenna keep-out) and holes.  Rail nets are tried wide
first and narrowed only if no path exists.  The result is checked again by KiCad DRC (gen_pcb.py finish).
"""
import heapq
import math
import re

import numpy as np
import pcbnew
from PIL import Image, ImageDraw

import design

RES = 0.05                     # mm per grid cell
CLR = 0.21                     # copper clearance, mm
EDGE = 0.35                    # copper to board edge, mm
HOLE = 0.30                    # copper to hole edge, mm
MARGIN = 0.04                  # rasterisation safety margin, mm
VIA_D, VIA_DRILL = 0.6, 0.3
VIA_COST = 40                  # in cells (2 mm of track)
LAYERS = [pcbnew.F_Cu, pcbnew.B_Cu]

POWER = set(design.NETCLASS_POWER[0]) | set(design.NETCLASS_3V3[0])


def widths_for(net):
    if net in POWER:
        return [0.8, 0.6, 0.5, 0.4, 0.3, 0.25]
    return [0.25, 0.2]


class Grid:
    def __init__(self, board):
        bb = board.GetBoardEdgesBoundingBox()
        self.x0, self.y0 = pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop())
        self.x1, self.y1 = pcbnew.ToMM(bb.GetRight()), pcbnew.ToMM(bb.GetBottom())
        self.W = int(round((self.x1 - self.x0) / RES)) + 1
        self.H = int(round((self.y1 - self.y0) / RES)) + 1

    def to_px(self, x_mm, y_mm):
        return ((x_mm - self.x0) / RES, (y_mm - self.y0) / RES)

    def to_mm(self, ix, iy):
        return (self.x0 + ix * RES, self.y0 + iy * RES)


def capsule(x0, y0, x1, y1, r, n=12):
    a = math.atan2(y1 - y0, x1 - x0)
    pts = []
    for k in range(n + 1):                     # half circle around the end point
        t = a - math.pi / 2 + math.pi * k / n
        pts.append((x1 + r * math.cos(t), y1 + r * math.sin(t)))
    for k in range(n + 1):                     # half circle around the start point
        t = a + math.pi / 2 + math.pi * k / n
        pts.append((x0 + r * math.cos(t), y0 + r * math.sin(t)))
    return pts


def item_polys(item, layer, inflate_mm):
    cls = item.GetClass()
    if cls == "PCB_TRACK":
        s, e = item.GetStart(), item.GetEnd()
        r = pcbnew.ToMM(item.GetWidth()) / 2 + inflate_mm
        return [capsule(pcbnew.ToMM(s.x), pcbnew.ToMM(s.y), pcbnew.ToMM(e.x), pcbnew.ToMM(e.y), r)]
    if cls == "PCB_VIA":
        c = item.GetPosition()
        r = pcbnew.ToMM(item.GetWidth()) / 2 + inflate_mm
        return [capsule(pcbnew.ToMM(c.x), pcbnew.ToMM(c.y), pcbnew.ToMM(c.x), pcbnew.ToMM(c.y), r, 16)]
    ps = pcbnew.SHAPE_POLY_SET()
    if cls == "PAD":
        item.TransformShapeToPolygon(ps, layer, pcbnew.FromMM(inflate_mm), pcbnew.FromMM(0.005))
    else:                                        # rule-area zones: outline only (+ inflation via polygon offset)
        ps = pcbnew.SHAPE_POLY_SET(item.Outline())    # copy: never modify the board's own outline
        if inflate_mm > 0:
            ps.Inflate(pcbnew.FromMM(inflate_mm), 16)
    out = []
    for i in range(ps.OutlineCount()):
        ol = ps.Outline(i)
        out.append([(pcbnew.ToMM(ol.CPoint(j).x), pcbnew.ToMM(ol.CPoint(j).y)) for j in range(ol.PointCount())])
    return out


def copper_items(board):
    items = []
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            items.append(pad)
    for t in board.GetTracks():
        items.append(t)
    return items


def raster(grid, polys_by_layer):
    """polys_by_layer: [list of polygons (mm) per layer] -> bool array [2,H,W]"""
    out = np.zeros((2, grid.H, grid.W), dtype=bool)
    for li, polys in enumerate(polys_by_layer):
        img = Image.new("1", (grid.W, grid.H), 0)
        d = ImageDraw.Draw(img)
        for poly in polys:
            pts = [grid.to_px(x, y) for x, y in poly]
            if len(pts) >= 3:
                d.polygon(pts, fill=1, outline=1)
        out[li] = np.array(img, dtype=bool)
    return out


def obstacles(board, grid, netcode, half):
    """cells where a track centreline of half-width `half` (mm) for net `netcode` may NOT go"""
    infl = CLR + half + MARGIN
    polys = [[], []]
    for it in copper_items(board):
        is_pad = it.GetClass() == "PAD"
        if is_pad and it.GetDrillSizeX() > 0:              # holes (incl. NPTH mounting holes): both layers
            r = pcbnew.ToMM(max(it.GetDrillSizeX(), it.GetDrillSizeY())) / 2 + HOLE + half + MARGIN
            c = it.GetPosition()
            cx, cy = pcbnew.ToMM(c.x), pcbnew.ToMM(c.y)
            circ = [(cx + r * math.cos(a / 16 * math.pi), cy + r * math.sin(a / 16 * math.pi)) for a in range(32)]
            polys[0].append(circ)
            polys[1].append(circ)
        if it.GetNetCode() == netcode and netcode > 0:
            continue
        for li, L in enumerate(LAYERS):
            if it.IsOnLayer(L):
                if is_pad and it.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                    continue
                polys[li] += item_polys(it, L, infl)
    for z in board.Zones():
        if z.GetIsRuleArea() and (z.GetDoNotAllowTracks() or z.GetDoNotAllowVias()):
            for li, L in enumerate(LAYERS):
                if z.IsOnLayer(L):
                    polys[li] += item_polys(z, L, half + MARGIN)
    m = raster(grid, polys)
    e = int(math.ceil((EDGE + half) / RES))
    m[:, :e, :] = True
    m[:, -e:, :] = True
    m[:, :, :e] = True
    m[:, :, -e:] = True
    return m


def own_cells(board, grid, items):
    polys = [[], []]
    for it in items:
        for li, L in enumerate(LAYERS):
            if it.IsOnLayer(L):
                polys[li] += item_polys(it, L, 0.0)
    return raster(grid, polys)


def astar(grid, blocked, via_blocked, src, dst):
    H, W = grid.H, grid.W
    N = H * W
    ys, xs = np.nonzero(dst[0] | dst[1])
    if len(xs) == 0:
        return None
    tx0, tx1, ty0, ty1 = xs.min(), xs.max(), ys.min(), ys.max()

    def h(x, y):
        dx = max(tx0 - x, 0, x - tx1)
        dy = max(ty0 - y, 0, y - ty1)
        return math.hypot(dx, dy)

    g = {}
    prev = {}
    pq = []
    for li in (0, 1):
        sy, sx = np.nonzero(src[li] & ~blocked[li])
        for y, x in zip(sy.tolist(), sx.tolist()):
            s = li * N + y * W + x
            g[s] = 0.0
            prev[s] = -1
            heapq.heappush(pq, (h(x, y), 0.0, s))
    steps = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0),
             (1, 1, 1.4142), (1, -1, 1.4142), (-1, 1, 1.4142), (-1, -1, 1.4142)]
    while pq:
        f, gc, s = heapq.heappop(pq)
        if gc > g.get(s, 1e18):
            continue
        li, r = divmod(s, N)
        y, x = divmod(r, W)
        if dst[li, y, x]:
            path = []
            while s != -1:
                li, r = divmod(s, N)
                y, x = divmod(r, W)
                path.append((li, x, y))
                s = prev[s]
            return path[::-1]
        for dx, dy, c in steps:
            nx, ny = x + dx, y + dy
            if not (0 <= nx < W and 0 <= ny < H) or blocked[li, ny, nx]:
                continue
            if dx and dy and (blocked[li, y, nx] or blocked[li, ny, x]):
                continue
            ns = li * N + ny * W + nx
            ng = gc + c
            if ng < g.get(ns, 1e18):
                g[ns] = ng
                prev[ns] = s
                heapq.heappush(pq, (ng + h(nx, ny), ng, ns))
        if not via_blocked[y, x]:
            ol = 1 - li
            if not blocked[ol, y, x]:
                ns = ol * N + r
                ng = gc + VIA_COST
                if ng < g.get(ns, 1e18):
                    g[ns] = ng
                    prev[ns] = s
                    heapq.heappush(pq, (ng + h(x, y), ng, ns))
    return None


def emit(board, grid, path, net, width):
    """path -> tracks (collinear runs merged) and vias"""
    added = []
    runs = [[path[0]]]
    for p in path[1:]:
        if p[0] != runs[-1][-1][0]:
            v = pcbnew.PCB_VIA(board)
            x, y = grid.to_mm(p[1], p[2])
            v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y)))
            v.SetViaType(pcbnew.VIATYPE_THROUGH)
            v.SetWidth(pcbnew.FromMM(VIA_D))
            v.SetDrill(pcbnew.FromMM(VIA_DRILL))
            v.SetNet(net)
            board.Add(v)
            added.append(v)
            runs.append([p])
        else:
            runs[-1].append(p)
    for run in runs:
        if len(run) < 2:
            continue
        pts = [run[0]]
        for i in range(1, len(run) - 1):
            d0 = (run[i][1] - run[i - 1][1], run[i][2] - run[i - 1][2])
            d1 = (run[i + 1][1] - run[i][1], run[i + 1][2] - run[i][2])
            if d0 != d1:
                pts.append(run[i])
        pts.append(run[-1])
        for a, b in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(board)
            xa, ya = grid.to_mm(a[1], a[2])
            xb, yb = grid.to_mm(b[1], b[2])
            t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(xa), pcbnew.FromMM(ya)))
            t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(xb), pcbnew.FromMM(yb)))
            t.SetWidth(pcbnew.FromMM(width))
            t.SetLayer(LAYERS[a[0]])
            t.SetNet(net)
            board.Add(t)
            added.append(t)
    return added


ITEM_RE = re.compile(r"@\(([-\d.]+) mm, ([-\d.]+) mm\): (.*)")


def parse_unconnected(rpt):
    pairs = []
    lines = open(rpt).read().splitlines()
    for i, ln in enumerate(lines):
        if ln.startswith("[unconnected_items]"):
            its = []
            for k in range(i + 1, min(i + 5, len(lines))):
                m = ITEM_RE.search(lines[k])
                if m:
                    its.append((float(m.group(1)), float(m.group(2)), m.group(3)))
            if len(its) == 2:
                pairs.append(its)
    return pairs


def find_items(board, x, y, desc):
    pos = pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y))
    m = re.match(r"(?:PTH )?[Pp]ad (\S+) \[(.*?)\] of (\S+)", desc)
    if m:
        fp = board.FindFootprintByReference(m.group(3))
        return [p for p in fp.Pads() if p.GetNumber() == m.group(1) and p.GetPosition() == pos] or \
               [p for p in fp.Pads() if p.GetNumber() == m.group(1)]
    m = re.match(r"(Track|Via) \[(.*?)\]", desc)
    if m:
        net = m.group(2)
        best = None
        for t in board.GetTracks():
            if t.GetNetname() != net:
                continue
            d = min((t.GetStart() - pos).EuclideanNorm(), (t.GetEnd() - pos).EuclideanNorm()) \
                if t.GetClass() == "PCB_TRACK" else (t.GetPosition() - pos).EuclideanNorm()
            if t.HitTest(pos, pcbnew.FromMM(0.01)):
                d = 0
            if best is None or d < best[0]:
                best = (d, t)
        return [best[1]] if best else []
    raise ValueError(desc)


def connected_cluster(board, seed_items, netcode):
    """all copper of the net galvanically connected to seed_items (pads, tracks, vias; zones ignored)"""
    items = [p for fp in board.GetFootprints() for p in fp.Pads() if p.GetNetCode() == netcode]
    items += [t for t in board.GetTracks() if t.GetNetCode() == netcode]
    key = lambda it: it.m_Uuid.AsString() + (it.GetParent().GetReference() if it.GetClass() == "PAD" else "")
    seen = {key(it) for it in seed_items}
    out = list(seed_items)
    todo = list(seed_items)
    while todo:
        a = todo.pop()
        for b in items:
            if key(b) in seen:
                continue
            for L in LAYERS:
                if a.IsOnLayer(L) and b.IsOnLayer(L) and \
                   a.GetEffectiveShape(L).Collide(b.GetEffectiveShape(L), 0):
                    seen.add(key(b))
                    out.append(b)
                    todo.append(b)
                    break
    return out


def _key(it):
    return it.m_Uuid.AsString() + (it.GetParent().GetReference() if it.GetClass() == "PAD" else "")


def kicad_cluster(board, seeds):
    """cluster as KiCad's connectivity sees it (anchor based: an end point must lie inside the other item)"""
    conn = board.GetConnectivity()
    seen = {_key(s) for s in seeds}
    out, todo = list(seeds), list(seeds)
    while todo:
        a = todo.pop()
        for b in list(conn.GetConnectedTracks(a)) + list(conn.GetConnectedPads(a)):
            if _key(b) not in seen:
                seen.add(_key(b))
                out.append(b)
                todo.append(b)
    return out


def _centre_geom(it):
    """centre line of an item as a segment (pads and vias: a point)"""
    if it.GetClass() == "PCB_TRACK":
        s, e = it.GetStart(), it.GetEnd()
        return (pcbnew.ToMM(s.x), pcbnew.ToMM(s.y)), (pcbnew.ToMM(e.x), pcbnew.ToMM(e.y))
    c = it.GetPosition()
    p = (pcbnew.ToMM(c.x), pcbnew.ToMM(c.y))
    return p, p


def _closest(seg_a, seg_b):
    """closest points between two segments (brute force on a fine parameter grid; segments are short)"""
    best = None
    for i in range(41):
        ta = i / 40
        pa = (seg_a[0][0] + ta * (seg_a[1][0] - seg_a[0][0]), seg_a[0][1] + ta * (seg_a[1][1] - seg_a[0][1]))
        bx, by = seg_b[1][0] - seg_b[0][0], seg_b[1][1] - seg_b[0][1]
        L2 = bx * bx + by * by
        tb = 0 if L2 == 0 else max(0, min(1, ((pa[0] - seg_b[0][0]) * bx + (pa[1] - seg_b[0][1]) * by) / L2))
        pb = (seg_b[0][0] + tb * bx, seg_b[0][1] + tb * by)
        d = math.hypot(pa[0] - pb[0], pa[1] - pb[1])
        if best is None or d < best[0]:
            best = (d, pa, pb)
    return best


def bridge(board, ka, kb, net):
    """two items of the same net overlap without an anchor inside the other (e.g. tracks crossing mid-span):
    KiCad sees no connection.  Add a short track between their centre lines, inside the overlap."""
    for a in ka:
        for b in kb:
            for L in LAYERS:
                if not (a.IsOnLayer(L) and b.IsOnLayer(L)):
                    continue
                if not a.GetEffectiveShape(L).Collide(b.GetEffectiveShape(L), 0):
                    continue
                d, pa, pb = _closest(_centre_geom(a), _centre_geom(b))
                if d < 0.02:                       # centre lines cross: short stub along b from the crossing
                    sb = _centre_geom(b)
                    dx, dy = sb[1][0] - sb[0][0], sb[1][1] - sb[0][1]
                    n = math.hypot(dx, dy) or 1.0
                    pb = (pa[0] + 0.1 * dx / n, pa[1] + 0.1 * dy / n) if n > 0.2 else (pa[0] + 0.1, pa[1])
                w = min([pcbnew.ToMM(x.GetWidth()) for x in (a, b) if x.GetClass() == "PCB_TRACK"] or [0.25])
                t = pcbnew.PCB_TRACK(board)
                t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(pa[0]), pcbnew.FromMM(pa[1])))
                t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(pb[0]), pcbnew.FromMM(pb[1])))
                t.SetWidth(pcbnew.FromMM(min(w, 0.4)))
                t.SetLayer(L)
                t.SetNet(net)
                board.Add(t)
                return "bridged %s on %s (%.2f mm)" % (net.GetNetname(), board.GetLayerName(L), math.hypot(pa[0] - pb[0], pa[1] - pb[1]))
    return None


def split_nets(board, skip=("GND",)):
    """nets whose pads are not all in one connected group (KiCad anchor semantics; zones not counted).
    KiCad 7's DRC 'unconnected_items' list from the Python API proved unreliable on this board (it varies
    between runs and misses some open nets), so completeness is checked here independently."""
    board.BuildConnectivity()
    out = []
    pads_by_net = {}
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetNetCode() > 0 and p.GetNetname() not in skip:
                pads_by_net.setdefault(p.GetNetCode(), []).append(p)
    for code, pads in sorted(pads_by_net.items()):
        if len(pads) < 2:
            continue
        groups = []
        seen = set()
        for p in pads:
            if _key(p) in seen:
                continue
            cl = kicad_cluster(board, [p])
            seen |= {_key(x) for x in cl}
            groups.append(cl)
        if len(groups) > 1:
            out.append((pads[0].GetNet(), groups))
    return out


def complete_all(board):
    """route every split net: always join the first group to the nearest other group, until whole"""
    grid = Grid(board)
    log = []
    for _ in range(60):
        nets = split_nets(board)
        if not nets:
            break
        progress = False
        for net, groups in nets:
            ka, rest = groups[0], [x for g in groups[1:] for x in g]
            msg = bridge(board, ka, rest, net)
            if msg:
                log.append(msg)
                progress = True
                continue
            src, dst = own_cells(board, grid, ka), own_cells(board, grid, rest)
            done = False
            for w in widths_for(net.GetNetname()):
                blk = obstacles(board, grid, net.GetNetCode(), w / 2)
                vb = obstacles(board, grid, net.GetNetCode(), VIA_D / 2)
                path = astar(grid, blk, vb[0] | vb[1], src, dst)
                if path and len(path) > 1:
                    emit(board, grid, path, net, w)
                    log.append("routed %-10s w=%.2f  %.1f mm, %d vias" % (
                        net.GetNetname(), w, len(path) * RES,
                        sum(1 for p, q in zip(path, path[1:]) if p[0] != q[0])))
                    done = progress = True
                    break
            if not done:
                log.append("FAILED %s (%d groups)" % (net.GetNetname(), len(groups)))
        if not progress:
            break
    left = split_nets(board)
    log.append("open nets after patch: %s" % (", ".join("%s(%d)" % (n.GetNetname(), len(g)) for n, g in left) or "none"))
    return log


def complete(board, rpt):
    pairs = parse_unconnected(rpt)
    grid = Grid(board)
    log = []
    for a, b in pairs:
        ia, ib = find_items(board, *a), find_items(board, *b)
        if not ia or not ib:
            log.append("skip %s / %s (item not found)" % (a[2], b[2]))
            continue
        net = ia[0].GetNet()
        board.BuildConnectivity()
        ka, kb = kicad_cluster(board, ia), kicad_cluster(board, ib)
        if {_key(x) for x in ka} & {_key(x) for x in kb}:
            log.append("%s already connected" % net.GetNetname())
            continue
        msg = bridge(board, ka, kb, net)
        if msg:
            log.append(msg)
            continue
        ca = connected_cluster(board, ia, net.GetNetCode())
        cb = connected_cluster(board, ib, net.GetNetCode())
        if any(it in ca for it in ib):
            log.append("%s already connected" % net.GetNetname())
            continue
        src, dst = own_cells(board, grid, ca), own_cells(board, grid, cb)
        done = False
        for w in widths_for(net.GetNetname()):
            blk = obstacles(board, grid, net.GetNetCode(), w / 2)
            vb = obstacles(board, grid, net.GetNetCode(), VIA_D / 2)
            vblk = vb[0] | vb[1]
            path = astar(grid, blk, vblk, src, dst)
            if path:
                emit(board, grid, path, net, w)
                log.append("routed %-10s w=%.2f  %d cells, %d vias" % (
                    net.GetNetname(), w, len(path), sum(1 for p, q in zip(path, path[1:]) if p[0] != q[0])))
                done = True
                break
        if not done:
            log.append("FAILED %s (%s -> %s)" % (net.GetNetname(), a[2], b[2]))
    return log

#!/usr/bin/env python3
"""make_weave.py: a black woven-fabric material for the Garb of Mysteries' leggings, sleeves and shoes.

The Garb's mesh (the Sequin Dress, DressFSequin.nif) draws its legs and long sleeves as a SKIN shape (material
Actors\\Character\\BaseHumanFemale\\BaseHumanFemaleSkin.BGSM), so they show the player's skin. A material swap on the
Garb's armor addon can point that skin material at this one instead, which turns them into black cloth.

Everything here is made from nothing (no Bethesda texture is read except the DDS headers and one .bgsm used as the
template), so the textures are our own. The weave is one small tile (a plain weave, two threads over two under) repeated across
the whole texture: the tile is encoded once per mip level and the blocks are copied.

Run:  python3 -I make_weave.py OUTDIR [--lift 1.0] [--bump 1.0] [--period 8] [--name GarbBlackWeave]
Writes under OUTDIR:
    Textures/Clothes/GarbOfMysteries/<name>_d.dds   BC1, 2048 x 2048, 12 mips   (near black, the threads a shade lighter)
    Textures/Clothes/GarbOfMysteries/<name>_n.dds   BC5, 1024 x 1024, 11 mips   (the thread bumps)
    Textures/Clothes/GarbOfMysteries/<name>_s.dds   BC5,  512 x  512, 10 mips   (flat, low specular: no glitter)
    Materials/Clothes/GarbOfMysteries/<name>.BGSM   a copy of SequinDress.BGSM with the three paths changed
    preview/weave-x4.png                            a 192 x 192 crop of the diffuse, magnified
Needs baunpack (Alexandria memory/fo4-mod/fo4-archives.md).
"""
import os, struct, sys, tempfile, math, argparse, importlib.util

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('make_gold', os.path.join(here, 'make_gold.py'))
mg = importlib.util.module_from_spec(spec); spec.loader.exec_module(mg)

SS = 4     # supersampling of the height tile

def height_tile(period):
    """Plain weave heights on a period x period tile, supersampled SS times: values 0..1. Threads along x are 'warp'."""
    n = period * SS; c = n // 2
    H = [[0.0] * n for _ in range(n)]
    for y in range(n):
        for x in range(n):
            i, j = x // c, y // c
            fx, fy = ((x % c) + 0.5) / c, ((y % c) + 0.5) / c
            if (i + j) % 2 == 0:       # thread running along x lies on top: round across y, dips where it goes under at the cell ends
                h = 0.55 + 0.45 * math.sin(math.pi * fy) ** 0.8 * (0.70 + 0.30 * math.sin(math.pi * fx))
            else:                       # thread running along y lies on top
                h = 0.55 + 0.45 * math.sin(math.pi * fx) ** 0.8 * (0.70 + 0.30 * math.sin(math.pi * fy))
            H[y][x] = h
    return H

def gradients(H):
    n = len(H); gx = [[0.0] * n for _ in range(n)]; gy = [[0.0] * n for _ in range(n)]
    for y in range(n):
        for x in range(n):
            gx[y][x] = (H[y][(x + 1) % n] - H[y][(x - 1) % n]) * 0.5 * SS
            gy[y][x] = (H[(y + 1) % n][x] - H[(y - 1) % n][x]) * 0.5 * SS
    return gx, gy

def down(F, size):
    """Box-average a periodic square field to size x size (size may be 1)."""
    n = len(F); k = n // size
    return [[sum(F[y * k + b][x * k + a] for b in range(k) for a in range(k)) / (k * k) for x in range(size)] for y in range(size)]

def clamp8(v): return max(0, min(255, int(round(v))))

# ---- BC1 (diffuse) -------------------------------------------------------------------------------------------------
def bc1_block(px):
    lum = lambda p: 0.299 * p[0] + 0.587 * p[1] + 0.114 * p[2]
    lo = min(px, key=lum); hi = max(px, key=lum)
    c0 = mg.pack565(*hi); c1 = mg.pack565(*lo)
    if c0 == c1: return struct.pack('<HHI', c0, c1, 0)
    if c0 < c1: c0, c1 = c1, c0
    A, B = mg.rgb565(c0), mg.rgb565(c1)
    pal = [A, B, tuple((2 * x + y) // 3 for x, y in zip(A, B)), tuple((x + 2 * y) // 3 for x, y in zip(A, B))]
    idx = 0
    for k, p in enumerate(px):
        j = min(range(4), key=lambda i: sum((p[a] - pal[i][a]) ** 2 for a in range(3)))
        idx |= j << (2 * k)
    return struct.pack('<HHI', c0, c1, idx)

def diffuse_color(h, lift):
    """Near-black cloth: a cool charcoal-black, the thread tops a shade lighter."""
    return (clamp8((9 + 17 * h) * lift), clamp8((10 + 18 * h) * lift), clamp8((12 + 20 * h) * lift))

# ---- BC4 / BC5 -----------------------------------------------------------------------------------------------------
def bc4_block(vals):
    a0, a1 = max(vals), min(vals)
    if a0 == a1: return bytes([a0, a1]) + b'\x00' * 6
    pal = [a0, a1] + [((7 - i) * a0 + i * a1) // 7 for i in range(1, 7)]
    bits = 0
    for k, v in enumerate(vals):
        j = min(range(8), key=lambda i: abs(pal[i] - v))
        bits |= j << (3 * k)
    return bytes([a0, a1]) + bits.to_bytes(6, 'little')

def bc5_block(r, g): return bc4_block(r) + bc4_block(g)

# ---- one texture ---------------------------------------------------------------------------------------------------
def build_levels(size, tile_px_fn, encode, block_bytes):
    """tile_px_fn(m) -> a list of rows of pixel values for the repeating tile at mip m (tile side t, any size >= 1).
    Returns (bytes of all mip levels, the mip count)."""
    out = bytearray(); m = 0
    while True:
        s = max(1, size >> m)
        bw = bh = max(1, (s + 3) // 4)
        tile = tile_px_fn(m); t = len(tile)
        if t >= 4:
            tb = t // 4
            blocks = [[encode(tile, bx * 4, by * 4) for bx in range(tb)] for by in range(tb)]
        else:      # smaller than a block: every block is the one averaged colour
            tb = 1; blocks = [[encode_flat(tile, encode)]]
        for by in range(bh):
            for bx in range(bw): out += blocks[by % tb][bx % tb]
        m += 1
        if s == 1: break
    return bytes(out), m

def encode_flat(tile, encode):
    t = len(tile); big = [[tile[y % t][x % t] for x in range(4)] for y in range(4)]
    return encode(big, 0, 0)

def dds_header(template, w, h, mips, block_bytes):
    hd = bytearray(template[:148])
    struct.pack_into('<I', hd, 12, h); struct.pack_into('<I', hd, 16, w)
    struct.pack_into('<I', hd, 20, max(1, (w + 3) // 4) * max(1, (h + 3) // 4) * block_bytes)
    struct.pack_into('<I', hd, 28, mips)
    return bytes(hd)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('out')
    ap.add_argument('--lift', type=float, default=1.0, help='brightness of the cloth: 1.0 is near black (RGB 9-32); 2.0 is charcoal')
    ap.add_argument('--bump', type=float, default=1.0, help='strength of the thread bumps in the normal map')
    ap.add_argument('--period', type=int, default=8, help='weave period in texels of the 2048 diffuse (multiple of 4: 8 default, 16 = coarser)')
    ap.add_argument('--name', default='GarbBlackWeave')
    a = ap.parse_args(); out = os.path.abspath(a.out)
    if a.period % 4: raise SystemExit('--period must be a multiple of 4')
    for d in ('Textures/Clothes/GarbOfMysteries', 'Materials/Clothes/GarbOfMysteries', 'preview'): os.makedirs(os.path.join(out, d), exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='mkweave.') as tmp:
        mg.extract('Fallout4 - Textures*.ba2', 'clothes/slinkydress/slinkysequindress_', tmp)
        mg.extract('Fallout4 - Materials.ba2', 'clothes/slinkydress/sequindress.bgsm', tmp)
        td = open(os.path.join(tmp, 'textures/clothes/slinkydress/slinkysequindress_d.dds'), 'rb').read(148)
        tn = open(os.path.join(tmp, 'textures/clothes/slinkydress/slinkysequindress_n.dds'), 'rb').read(148)
        bgsm = open(os.path.join(tmp, 'materials/clothes/slinkydress/sequindress.bgsm'), 'rb').read()
    for t, f in ((td, 71), (tn, 83)):
        if t[:4] != b'DDS ' or t[84:88] != b'DX10' or struct.unpack('<I', t[128:132])[0] != f: raise SystemExit('unexpected template texture format')
    P = a.period
    H = height_tile(P); gx, gy = gradients(H)
    # diffuse tile at mip m: P >> m texels a side
    def d_tile(m):
        t = max(1, P >> m); h = down(H, t)
        return [[diffuse_color(h[y][x], a.lift) for x in range(t)] for y in range(t)]
    def d_enc(tile, x0, y0): return bc1_block([tile[y0 + j][x0 + i] for j in range(4) for i in range(4)])
    # the normal map has half the diffuse's size, so the same weave is P/2 texels a side
    NP = P // 2
    def n_tile(m):
        t = max(1, NP >> m); fx = down(gx, t); fy = down(gy, t)
        res = []
        for y in range(t):
            row = []
            for x in range(t):
                nx, ny = -fx[y][x] * a.bump * 0.9, -fy[y][x] * a.bump * 0.9
                l = math.sqrt(nx * nx + ny * ny + 1.0); row.append((nx / l * 127.5 + 127.5, ny / l * 127.5 + 127.5))
            res.append(row)
        return res
    def n_enc(tile, x0, y0):
        px = [tile[y0 + j][x0 + i] for j in range(4) for i in range(4)]
        return bc5_block([clamp8(p[0]) for p in px], [clamp8(p[1]) for p in px])
    # specular: flat and low (R specular, G smoothness); a faint rise on the thread tops only
    def s_tile(m):
        t = 1; return [[(22, 52)]]
    def s_enc(tile, x0, y0):
        px = [tile[y0 + j][x0 + i] for j in range(4) for i in range(4)]
        return bc5_block([p[0] for p in px], [p[1] for p in px])
    def encode_flat_n(tile, enc): pass
    # build; for tiles under 4 px the block is one averaged colour
    ds, dm = build_levels(2048, d_tile, d_enc, 8)
    ns, nm = build_levels(1024, n_tile, n_enc, 16)
    ss, sm = build_levels(512, s_tile, s_enc, 16)
    base = os.path.join(out, 'Textures/Clothes/GarbOfMysteries', a.name)
    open(base + '_d.dds', 'wb').write(dds_header(td, 2048, 2048, dm, 8) + ds)
    open(base + '_n.dds', 'wb').write(dds_header(tn, 1024, 1024, nm, 16) + ns)
    open(base + '_s.dds', 'wb').write(dds_header(tn, 512, 512, sm, 16) + ss)
    b = bgsm
    for old, new in (('Clothes/SlinkyDress/SlinkySequinDress_d.dds', 'Clothes/GarbOfMysteries/%s_d.dds' % a.name),
                     ('Clothes/SlinkyDress/SlinkySequinDress_n.dds', 'Clothes/GarbOfMysteries/%s_n.dds' % a.name),
                     ('Clothes/SlinkyDress/SlinkySequinDress_s.dds', 'Clothes/GarbOfMysteries/%s_s.dds' % a.name)):
        b = mg.patch_bgsm(b, old, new)
    open(os.path.join(out, 'Materials/Clothes/GarbOfMysteries/%s.BGSM' % a.name), 'wb').write(b)
    # preview: 48 x 48 texels of mip 0 (a few weave periods), magnified x4
    w = 2048; px = mg.decode_bc1_mip0(ds[:(w // 4) * (w // 4) * 8], w, w); S, Z = 48, 4
    big = bytearray()
    for y in range(S * Z):
        row = bytearray()
        for x in range(S * Z): row += px[((y // Z) * w + x // Z) * 3:((y // Z) * w + x // Z) * 3 + 3]
        big += row
    # lift the preview so a near-black cloth is visible on screen (the file is not changed)
    mx = max(big) or 1; big = bytearray(min(255, int(v * 255 / mx)) for v in big)
    mg.write_png(os.path.join(out, 'preview/weave-x4.png'), S * Z, S * Z, big)
    print('wrote', a.name, '- diffuse %d mips, normal %d, specular %d; period %d, lift %.2f, bump %.2f' % (dm, nm, sm, P, a.lift, a.bump))
    print('preview is stretched to full brightness (diffuse peak RGB %d,%d,%d)' % tuple(diffuse_color(1.0, a.lift)))
    for p in sorted(os.listdir(os.path.join(out, 'Textures/Clothes/GarbOfMysteries'))): print('  ', p)

if __name__ == '__main__': main()

#!/usr/bin/env python3
"""patch_garb_skin_swap.py: add the black-weave skin swaps to MoM_MSWP_GarbStripes in an already built RegaliaOfMystery.esp,
without an xEdit round. The same two substitutions are in xedit/BuildRegalia.pas, so a full rebuild gives the same result.

  python3 -I patch_garb_skin_swap.py PLUGIN.esp          (writes PLUGIN.esp.bak-skinswap first; does nothing if already patched)

The dress mesh draws the leggings and long sleeves as a skin shape; the swap points that skin material at GarbBlackWeave.BGSM
(art mod 'Garb of Mysteries Art', made by make_weave.py). Edits the record's data size and the MSWP group size, nothing else.
"""
import struct, sys, shutil

SUBS = [('Actors\\Character\\BaseHumanFemale\\BaseHumanFemaleSkin.BGSM', 'Clothes\\GarbOfMysteries\\GarbBlackWeave.BGSM'),
        ('Actors\\Character\\BaseHumanMale\\BaseHumanSkin.BGSM', 'Clothes\\GarbOfMysteries\\GarbBlackWeave.BGSM')]
EDID = b'MoM_MSWP_GarbStripes\x00'

def sub(tag, text):
    z = text.encode() + b'\x00'
    return tag + struct.pack('<H', len(z)) + z

def main():
    path = sys.argv[1]; d = bytearray(open(path, 'rb').read())
    p = 0; grp = None
    while p < len(d):
        sz = struct.unpack_from('<I', d, p + 4)[0]
        if d[p:p + 4] == b'GRUP':
            if d[p + 8:p + 12] == b'MSWP': grp = p
            p += sz
        else: p += 24 + sz
    if grp is None: raise SystemExit('no MSWP group')
    gsz = struct.unpack_from('<I', d, grp + 4)[0]; q = grp + 24; rec = None
    while q < grp + gsz:
        rsz = struct.unpack_from('<I', d, q + 4)[0]
        if d[q:q + 4] == b'MSWP' and EDID in d[q + 24:q + 24 + rsz]: rec = q; break
        q += 24 + rsz
    if rec is None: raise SystemExit('MoM_MSWP_GarbStripes not found')
    rsz = struct.unpack_from('<I', d, rec + 4)[0]
    if d[rec + 24:rec + 24 + rsz].count(b'BNAM') >= 1 + len(SUBS) and b'GarbBlackWeave' in d[rec + 24:rec + 24 + rsz]:
        print('already patched'); return
    add = b''.join(sub(b'BNAM', o) + sub(b'SNAM', n) for o, n in SUBS)
    shutil.copy(path, path + '.bak-skinswap')
    end = rec + 24 + rsz
    d[end:end] = add
    struct.pack_into('<I', d, rec + 4, rsz + len(add))
    struct.pack_into('<I', d, grp + 4, gsz + len(add))
    open(path, 'wb').write(d)
    print('patched: +%d bytes on the record and the MSWP group' % len(add))

if __name__ == '__main__': main()

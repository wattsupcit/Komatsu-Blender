def barrel(nm, x, y, s_=1.0):
    e = P(nm, (x, y, 0)); e.scale = (s_,) * 3
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=10, radius=1.0)
    for v in bm.verts:
        v.co.z = max(-0.72, min(0.72, v.co.z)); v.co.x *= 0.33; v.co.y *= 0.33; v.co.z = v.co.z * 0.6 + 0.44
    o = par(smooth(mesh_obj(nm + "_b", bm)), e); o.data.materials.append(M_WOOD)
    for z in (0.16, 0.44, 0.72):
        par(smooth(cyl(f"{nm}_h{z}", 0, 0, z - 0.02, z + 0.02, 0.335 if z == 0.44 else 0.3, M_ROPE, verts=20)), e)
    return e
def crate(nm, x, y, s_=0.6, rot=0.0, z=0.0):
    e = P(nm, (x, y, z)); e.rotation_euler = (0, 0, rot)
    par(rbox(nm + "_c", -s_ / 2, s_ / 2, -s_ / 2, s_ / 2, 0, s_, M_WOODP, r=0.015), e)
    for a in (-1, 1):
        par(rbox(f"{nm}_e{a}", -s_ / 2 - 0.012, s_ / 2 + 0.012, a * s_ / 2 - 0.02, a * s_ / 2 + 0.02, 0, s_ + 0.012, M_WOOD, r=0.008), e)
        par(rbox(f"{nm}_f{a}", a * s_ / 2 - 0.02, a * s_ / 2 + 0.02, -s_ / 2 - 0.012, s_ / 2 + 0.012, 0, s_ + 0.012, M_WOOD, r=0.008), e)
    return e

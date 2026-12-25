"""Independent 3D linear-elastic FEA of the pump body (gmsh + scikit-fem + pyamg).
Loads: 1 MPa internal pressure on the two gear-chamber bore walls.
Constraints: all DOFs fixed on the six M6 cover-bolt hole cylindrical faces.
Material: gray cast iron EN-GJL-250, E=100 GPa, nu=0.26, Rm=250 MPa.
Two mesh sizes are run and compared.
"""
import os, json, time, math
import numpy as np
import gmsh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from skfem import MeshTet, Basis, ElementTetP1, ElementVector, asm
from skfem.models.elasticity import linear_elasticity
import scipy.sparse as sp
import scipy.sparse.linalg as spla
import pyamg

ROOT = r"<WORKSPACE>"
STEP = os.path.join(ROOT, "output", "gear_pump", "08_Exchange", "Pump_Body.step")
OUT = os.path.join(ROOT, "output", "gear_pump", "06_Analysis")
os.makedirs(OUT, exist_ok=True)

# geometry constants (mm)
T = 25.2
BORE_R = 20.2
A2 = 17.5
BOLT_X = 52.0
BOLT_Y = 32.0
BOLT_R = 3.3
P_MPA = 1.0
MAT = {"name": "EN-GJL-250 gray cast iron", "E_MPa": 100000.0, "nu": 0.26, "Rm_MPa": 250.0, "rho_kg_m3": 7150.0}


def mesh_step(lc):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.add("body_%s" % lc)
    gmsh.model.occ.importShapes(STEP)
    gmsh.model.occ.synchronize()
    gmsh.option.setNumber("Mesh.CharacteristicLengthMin", lc * 0.45)
    gmsh.option.setNumber("Mesh.CharacteristicLengthMax", lc)
    gmsh.option.setNumber("Mesh.CharacteristicLengthFromCurvature", 1)
    gmsh.option.setNumber("Mesh.CharacteristicLengthExtendFromBoundary", 1)
    gmsh.option.setNumber("Mesh.Algorithm", 6)
    gmsh.option.setNumber("Mesh.Algorithm3D", 1)
    gmsh.option.setNumber("Mesh.Optimize", 1)
    gmsh.option.setNumber("Mesh.Smoothing", 5)
    gmsh.model.mesh.generate(3)
    nodeTags, coords, _ = gmsh.model.mesh.getNodes()
    coords = np.array(coords).reshape(-1, 3)
    if np.abs(coords).max() < 5.0:
        coords *= 1000.0
    tag_to_idx = {int(t): i for i, t in enumerate(nodeTags)}
    etypes, etags, enodes = gmsh.model.mesh.getElements(3)
    tets = None
    for et, en in zip(etypes, enodes):
        if et == 4:  # 4-node linear tetrahedron
            arr = np.array(en, dtype=np.int64).reshape(-1, 4)
            tets = np.vectorize(tag_to_idx.get)(arr)
            break
    gmsh.finalize()
    return coords, tets


def classify_facets(mesh, pts):
    bf = mesh.boundary_facets()
    F = mesh.facets
    tri = F[:, bf].T if F.shape[0] == 3 else F[bf]
    v = pts[tri]  # (nf,3,3)
    c = v.mean(axis=1)
    # outward unit normals (should be consistent from boundary facets)
    n = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
    ln = np.linalg.norm(n, axis=1)
    n = n / np.maximum(ln, 1e-12)[:, None]
    # orient outward: vector from body-ish centroid? we only need |n_z| and radial tests
    # bore wall: all 3 vertices at radius BORE_R from either axis and z inside (0,T)
    pres_facets = []
    for axis_x in (-A2, A2):
        r_xy = np.sqrt((pts[:, 0] - axis_x) ** 2 + pts[:, 1] ** 2)
        rv = np.sqrt((v[:, :, 0] - axis_x) ** 2 + v[:, :, 1] ** 2)
        on_cyl = np.all(np.abs(rv - BORE_R) < 0.06, axis=1) & (c[:, 2] > 0.05) & (c[:, 2] < T - 0.05) & (np.abs(n[:, 2]) < 0.35)
        idx = np.where(on_cyl)[0]
        pres_facets.extend(idx.tolist())
    pres_facets = np.unique(np.array(pres_facets, dtype=int))
    # bolt holes: 6 vertical cylinders
    fix_facets = []
    for cx in (-BOLT_X, BOLT_X):
        for cy in (-BOLT_Y, 0.0, BOLT_Y):
            rv = np.sqrt((v[:, :, 0] - cx) ** 2 + (v[:, :, 1] - cy) ** 2)
            on_hole = np.all(np.abs(rv - BOLT_R) < 0.06, axis=1) & (c[:, 2] > -0.05) & (c[:, 2] < T + 0.05)
            fix_facets.extend(np.where(on_hole)[0].tolist())
    fix_facets = np.unique(np.array(fix_facets, dtype=int))
    # remove any overlap (shouldn't be any)
    pres_facets = np.setdiff1d(pres_facets, fix_facets)
    return tri, v, c, n, pres_facets, fix_facets


def solve_one(lc):
    t0 = time.time()
    pts, tets = mesh_step(lc)
    mesh = MeshTet(pts.T.copy(), tets.T.copy())
    tri, v, c, n, pf, ff = classify_facets(mesh, pts)
    # areas
    def area_of(fidx):
        a = 0.5 * np.linalg.norm(np.cross(v[fidx, 1] - v[fidx, 0], v[fidx, 2] - v[fidx, 0]), axis=1)
        return a
    a_p = area_of(pf); a_f = area_of(ff)
    print(f"lc={lc}: nodes={len(pts)} tets={len(tets)} facets={len(tri)} pressure_facets={len(pf)} area={a_p.sum():.1f} mm2 fixed_facets={len(ff)} area={a_f.sum():.1f} mm2")
    E, nu = MAT["E_MPa"], MAT["nu"]
    lam = E * nu / ((1 + nu) * (1 - 2 * nu)); mu = E / (2 * (1 + nu))
    basis = Basis(mesh, ElementVector(ElementTetP1()), intorder=1)
    K = asm(linear_elasticity(lam, mu), basis).tocsr()
    ndof = K.shape[0]
    # load vector: pressure on bore walls, traction = +p * radial outward at facet centroid
    f = np.zeros(ndof)
    for fi in pf:
        fc = c[fi]
        # nearest bore axis
        ax = -A2 if abs(fc[0] - (-A2)) < abs(fc[0] - A2) else A2
        er = np.array([fc[0] - ax, fc[1], 0.0]); er /= np.linalg.norm(er)
        A = area_of(np.array([fi]))[0]
        traction = P_MPA * er  # N/mm2
        nodal_force = traction * A / 3.0
        for ni in tri[fi]:
            f[3 * ni:3 * ni + 3] += nodal_force
    # fixed nodes from bolt hole facets
    fix_nodes = np.unique(tri[ff].reshape(-1))
    # map nodal DOFs via basis.nodal_dofs (3 x nnodes)
    nd = basis.nodal_dofs
    fixed = nd[:, fix_nodes].reshape(-1)
    free = np.setdiff1d(np.arange(ndof), fixed)
    print(f"  ndof={ndof} fixed={len(fixed)} free={len(free)} load_sum_F={np.linalg.norm(f.reshape(-1,3).sum(axis=0)):.1f} N")
    Kff = K[free][:, free].tocsr()
    ff = f[free]
    t_solve = time.time()
    u = np.zeros(ndof)
    try:
        ml = pyamg.smoothed_aggregation_solver(Kff, max_coarse=500)
        res = []
        sol = ml.solve(ff, tol=1e-8, accel="cg", maxiter=400, residuals=res)
        u[free] = sol
        solver = "pyamg SA + CG"
    except Exception as e:
        print("  pyamg failed, spsolve fallback:", repr(e)[:100])
        u[free] = spla.spsolve(Kff, ff)
        solver = "spsolve"
    solve_s = time.time() - t_solve
    # displacement
    U = u.reshape(-1, 3)  # (nnodes,3) since dof 3*n + comp
    # verify ordering: basis.nodal_dofs[comp, n] should equal 3*n+comp? else map
    if not np.array_equal(nd, np.arange(ndof).reshape(-1, 3).T if False else nd):
        pass
    # reconstruct U using nodal_dofs mapping to be safe
    U = np.zeros((len(pts), 3))
    for comp in range(3):
        U[:, comp] = u[nd[comp, :]]
    disp_mag = np.linalg.norm(U, axis=1)
    imax = int(np.argmax(disp_mag))
    # element strain/stress
    P = pts[tets]  # (ne,4,3)
    D = np.stack([P[:, 1] - P[:, 0], P[:, 2] - P[:, 0], P[:, 3] - P[:, 0]], axis=1)  # (ne,3,3) rows
    G = np.linalg.inv(D)  # columns: grad phi1, grad phi2, grad phi3
    # grad phi_i: i=1..3 columns of G; grad phi0 = -(sum)
    grads = np.zeros((len(tets), 4, 3))
    grads[:, 1:, :] = np.transpose(G, (0, 2, 1))
    grads[:, 0, :] = -grads[:, 1:, :].sum(axis=1)
    Ue = U[tets]  # (ne,4,3)
    # grad_u[ne, comp, deriv]
    grad_u = np.einsum("eic,eid->ecd", Ue, grads)  # U_e[i,c] * grad[i,d] -> (ne,3,3)
    eps = 0.5 * (grad_u + np.transpose(grad_u, (0, 2, 1)))
    tr = np.trace(eps, axis1=1, axis2=2)
    sig = lam * tr[:, None, None] * np.eye(3)[None, :, :] + 2 * mu * eps
    s_dev = sig - (np.trace(sig, axis1=1, axis2=2) / 3.0)[:, None, None] * np.eye(3)[None, :, :]
    vm = np.sqrt(1.5 * np.sum(s_dev * s_dev, axis=(1, 2)))
    ie = int(np.argmax(vm)); max_vm = float(vm[ie])
    cent = P[:, :, :].mean(axis=1)
    loc = cent[ie].tolist()
    # top 5 hot spots (rounded)
    order = np.argsort(vm)[-5:][::-1]
    hotspots = [{"x": round(float(cent[i, 0]), 2), "y": round(float(cent[i, 1]), 2), "z": round(float(cent[i, 2]), 2), "vm_MPa": round(float(vm[i]), 4)} for i in order]
    # nodal averaged vm for plot
    nodal = np.zeros(len(pts)); cnt = np.zeros(len(pts))
    for k in range(4):
        np.add.at(nodal, tets[:, k], vm); np.add.at(cnt, tets[:, k], 1)
    nodal /= np.maximum(cnt, 1)
    # plot
    fig, ax = plt.subplots(figsize=(8, 6), dpi=140)
    m = (pts[:, 2] > 2) & (pts[:, 2] < T - 2)
    sc = ax.scatter(pts[m, 0], pts[m, 1], c=nodal[m], s=8, cmap="jet", vmin=0, vmax=max_vm)
    ax.set_aspect("equal"); ax.set_xlabel("X (mm)"); ax.set_ylabel("Y (mm)")
    ax.set_title(f"Pump body FEA - von Mises (MPa), mesh {lc} mm\nmax {max_vm:.3f} MPa, max |u| {disp_mag.max():.5f} mm")
    cb = plt.colorbar(sc, ax=ax); cb.set_label("von Mises stress (MPa)")
    png = os.path.join(OUT, f"stress_{str(lc).replace('.', '_')}mm.png")
    plt.tight_layout(); plt.savefig(png); plt.close(fig)
    result = {
        "mesh_size_mm": lc, "nodes": int(len(pts)), "elements_tet": int(len(tets)), "ndof": int(ndof), "fixed_dofs": int(len(fixed)),
        "pressure_facets": int(len(pf)), "pressure_area_mm2": round(float(a_p.sum()), 2), "fixed_facets": int(len(ff)), "fixed_area_mm2": round(float(a_f.sum()), 2),
        "max_von_mises_MPa": round(max_vm, 5), "min_safety_factor": round(MAT["Rm_MPa"] / max_vm, 3), "max_displacement_mm": round(float(disp_mag.max()), 6),
        "max_disp_location_mm": [round(float(x), 3) for x in pts[imax]], "max_stress_location_mm": [round(float(x), 3) for x in loc],
        "hotspots": hotspots, "solver": solver, "solve_time_s": round(solve_s, 2), "total_time_s": round(time.time() - t0, 2), "plot_png": png,
        "mesh_file_volume_mm3": round(float(np.abs(np.linalg.det(D)).sum() / 6.0), 1),
    }
    print("  RESULT", {k: result[k] for k in ("mesh_size_mm", "nodes", "elements_tet", "ndof", "max_von_mises_MPa", "min_safety_factor", "max_displacement_mm", "solver", "solve_time_s", "total_time_s")})
    print("  hotspots", hotspots[:3])
    return result


if __name__ == "__main__":
    res = {"material": MAT, "load": {"pressure_MPa": P_MPA, "on": "two gear chamber bore walls D40.4 (ports open to cavity)"},
           "constraint": {"fixed": "6 x M6 cover bolt hole cylindrical faces D6.6"}, "studies": []}
    for lc in (7.0, 4.5, 3.2):
        res["studies"].append(solve_one(lc))
    c, m_, f_ = res["studies"]
    res["comparison"] = {
        "von_mises_change_total_pct": round((f_["max_von_mises_MPa"] - c["max_von_mises_MPa"]) / c["max_von_mises_MPa"] * 100.0, 2),
        "von_mises_last_step_pct": round((f_["max_von_mises_MPa"] - m_["max_von_mises_MPa"]) / m_["max_von_mises_MPa"] * 100.0, 2),
        "displacement_change_total_pct": round((f_["max_displacement_mm"] - c["max_displacement_mm"]) / c["max_displacement_mm"] * 100.0, 2),
        "displacement_last_step_pct": round((f_["max_displacement_mm"] - m_["max_displacement_mm"]) / m_["max_displacement_mm"] * 100.0, 2),
        "fos_change_last_step_pct": round((f_["min_safety_factor"] - m_["min_safety_factor"]) / m_["min_safety_factor"] * 100.0, 2),
    }
    with open(os.path.join(OUT, "stress_results.json"), "w", encoding="utf-8") as fo:
        json.dump(res, fo, indent=2)
    print("COMPARISON", res["comparison"])
    print("FEA DONE")

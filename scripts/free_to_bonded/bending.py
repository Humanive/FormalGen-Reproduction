"""Independent C3D20R deck generation from the released live protocol (mm, N, MPa)."""

from math import cos, sin, pi, sqrt
import numpy as np

# Voigt order used internally: axial normal entries, then engineering shears.
PAIRS = [(0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2)]


def stiffness(E, nu, G):
    S = np.diag([1 / x for x in (*E, *G)])
    for (i, j), v in zip(PAIRS[3:], nu):
        S[i, j] = S[j, i] = -v / E[i]
    return np.linalg.inv(S)


def rotated_layer(layer, c, s):
    # Columns of R are fiber, transverse and radial axes in the cylindrical frame.
    R = np.array([[0, 0, 1], [s, -c, 0], [c, s, 0]])
    C = stiffness(
        [layer[k] for k in ("E1", "E2", "E3")],
        [layer[k] for k in ("nu12", "nu13", "nu23")],
        [layer[k] for k in ("G12", "G13", "G23")],
    )
    columns = []
    for i, j in PAIRS:
        strain = np.zeros((3, 3))
        strain[i, j] = strain[j, i] = 1 if i == j else 0.5
        local = R.T @ strain @ R
        stress = C @ [local[a, b] * (1 if a == b else 2) for a, b in PAIRS]
        tensor = np.zeros((3, 3))
        for (a, b), v in zip(PAIRS, stress):
            tensor[a, b] = tensor[b, a] = v
        global_stress = R @ tensor @ R.T
        columns.append([global_stress[a, b] for a, b in PAIRS])
    return np.array(columns).T


def groups(values, width):
    return [",".join(map(str, values[i : i + width])) for i in range(0, len(values), width)]


def deck(protocol, mesh):
    geometry, material = protocol["geometry"], protocol["material"]
    ri, rw, ro, length = [
        geometry[k] for k in ("inner_radius", "transition_radius", "outer_radius", "length")
    ]
    nr, nt, nz = [mesh[k] for k in ("radial", "circumferential", "axial")]
    nodes = {}
    model = ["*HEADING", "Bonded graded tube, prescribed end rotation", "*NODE"]

    def node(i, j, k):
        key = (i, j % (2 * nt), k)
        if key not in nodes:
            index = len(nodes) + 1
            nodes[key] = index
            r, t = ri + (ro - ri) * i / (2 * nr), pi * key[1] / nt
            model.append(f"{index},{r*cos(t):.10f},{r*sin(t):.10f},{length*k/(2*nz):.10f}")
        return nodes[key]

    corners = np.array(
        [(0, 0, 0), (2, 0, 0), (2, 2, 0), (0, 2, 0), (0, 0, 2), (2, 0, 2), (2, 2, 2), (0, 2, 2)]
    )
    edges = [
        (0, 1),
        (1, 2),
        (2, 3),
        (3, 0),
        (4, 5),
        (5, 6),
        (6, 7),
        (7, 4),
        (0, 4),
        (1, 5),
        (2, 6),
        (3, 7),
    ]
    offsets = [*corners, *((corners[a] + corners[b]) // 2 for a, b in edges)]
    sections = ["*ORIENTATION,NAME=CYL,SYSTEM=CYLINDRICAL", "0,0,0,0,0,1"]
    Em, v = (material["matrix"]["E"], material["matrix"]["nu"])
    matrix = stiffness([Em] * 3, [v] * 3, [Em / (2 * (1 + v))] * 3)
    c = material["fiber_direction_cosine_to_axis"]
    for i in range(nr):
        sections.append(f"*ELEMENT,TYPE=C3D20R,ELSET=L{i}")
        for j in range(nt):
            for k in range(nz):
                eid = (i * nt + j) * nz + k + 1
                ids = [node(2 * i + a, 2 * j + b, 2 * k + d) for a, b, d in offsets]
                row1, row2 = groups([eid, *ids], 16)
                sections.extend([row1 + ",", row2])
        r = ri + (i + 0.5) * (ro - ri) / nr
        g = (
            (r - ri) ** 2 / ((rw - ri) * (ro - ri))
            if r <= rw
            else 1 - (ro - r) ** 2 / ((ro - rw) * (ro - ri))
        )
        V = material["outer_fraction"] * g
        ply = rotated_layer(material["layer"], c, (-1) ** i * sqrt(1 - c * c))
        C = (1 - V) * matrix + V * ply
        assert np.allclose(C, C.T) and np.linalg.eigvalsh(C).min() > 0
        # CalculiX ANISO takes the upper triangle column by column, eight entries per line.
        vals = [f"{C[a,b]:.11g}" for b in range(6) for a in range(b + 1)]
        sections += [
            f"*MATERIAL,NAME=M{i}",
            "*ELASTIC,TYPE=ANISO",
            *groups(vals, 8),
            f"*SOLID SECTION,ELSET=L{i},MATERIAL=M{i},ORIENTATION=CYL",
        ]
    ref, rot = len(nodes) + 1, len(nodes) + 2
    return "\n".join(
        [
            *model,
            f"{ref},0,0,{length}",
            f"{rot},0,0,0",
            *sections,
            "*NSET,NSET=BASE",
            *groups([n for (_, _, k), n in nodes.items() if k == 0], 12),
            "*NSET,NSET=TIP",
            *groups([n for (_, _, k), n in nodes.items() if k == 2 * nz], 12),
            "*NSET,NSET=TIP_ROT",
            str(rot),
            f"*RIGID BODY,NSET=TIP,REF NODE={ref},ROT NODE={rot}",
            "*BOUNDARY",
            "BASE,1,3",
            "*STEP",
            "*STATIC",
            "*BOUNDARY",
            f"TIP_ROT,1,1,{protocol['loading']['tip_rotation_rad']}",
            "TIP_ROT,2,3",
            "*NODE PRINT,NSET=TIP_ROT",
            "RF,U",
            "*END STEP",
            "",
        ]
    )

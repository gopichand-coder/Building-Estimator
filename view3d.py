import plotly.graph_objects as go


def _box_mesh(x0, x1, y0, y1, z0, z1, color, name="", opacity=1.0, showlegend=False):
    x = [x0, x1, x1, x0, x0, x1, x1, x0]
    y = [y0, y0, y1, y1, y0, y0, y1, y1]
    z = [z0, z0, z0, z0, z1, z1, z1, z1]
    i = [7, 0, 0, 0, 4, 4, 6, 6, 4, 0, 3, 2]
    j = [3, 4, 1, 2, 5, 6, 5, 2, 0, 1, 6, 3]
    k = [0, 7, 2, 3, 6, 7, 1, 1, 5, 5, 7, 6]
    return go.Mesh3d(
        x=x, y=y, z=z, i=i, j=j, k=k,
        color=color, opacity=opacity, name=name,
        flatshading=True, showlegend=showlegend,
        hoverinfo="name",
    )


def build_3d_figure(d, mode="Outside 360°"):
    L = max(1.0, float(d["bldg_L"]))
    B = max(1.0, float(d["bldg_B"]))
    t = max(0.1, float(d["outer_t"]))
    ph = max(0.2, float(d["plinth_h"]))
    sh = max(1.5, float(d["super_h"]))
    sd = max(0.08, float(d["slab_d"]))
    prh = max(0.0, float(d["parapet_h"]))
    pt = max(0.08, float(d["parapet_t"])) if prh > 0 else 0.0
    has_ver = bool(d.get("has_verandah", False))
    n_pil = int(d.get("n_pillars", 0))
    pw = max(0.15, float(d.get("pillar_w", 0.30)))
    nc = int(d.get("n_cross", 0))

    inside = "Inside" in mode
    wall_op = 0.32 if inside else 0.96
    roof_op = 0.0 if inside else 0.92
    ver_depth = min(2.2, L * 0.36) if has_ver else 0.0
    room_x0 = ver_depth

    fig = go.Figure()

    # Ground plane
    fig.add_trace(_box_mesh(-1.5, L + 1.5, -1.5, B + 1.5, -0.08, 0.0, "#7c9473", "Ground", 0.6))

    # Foundation / Plinth block
    fig.add_trace(_box_mesh(-0.1, L + 0.1, -0.1, B + 0.1, 0.0, ph, "#8c8c8c", "Plinth / Basement", 1.0, True))

    # Internal Floor
    fig.add_trace(_box_mesh(t, L - t, t, B - t, ph, ph + 0.04, "#e6dcc8", "Floor", 1.0, True))

    # Outer Walls
    z0, z1 = ph, ph + sh
    fig.add_trace(_box_mesh(room_x0, L, B - t, B, z0, z1, "#d9b99b", "Walls", wall_op, True))
    fig.add_trace(_box_mesh(L - t, L, 0, B, z0, z1, "#d9b99b", "Walls", wall_op))
    fig.add_trace(_box_mesh(room_x0, L, 0, t, z0, z1, "#d9b99b", "Walls", wall_op))
    fig.add_trace(_box_mesh(room_x0, room_x0 + t, 0, B, z0, z1, "#cfa987", "Room Front Wall", 0.35 if inside else 0.96))

    # Internal Cross/Partition Walls
    if nc > 0 and not has_ver:
        for idx in range(nc):
            cx = room_x0 + (L - room_x0) * (idx + 1) / (nc + 1)
            fig.add_trace(_box_mesh(cx - t / 2, cx + t / 2, t, B - t, z0, z1, "#c49a74", "Partition Wall", 0.9, idx == 0))

    # Verandah Pillars & Steps
    if has_ver and n_pil > 0:
        for idx in range(n_pil):
            py = (B - pw) * (idx / max(1, n_pil - 1)) if n_pil > 1 else (B - pw) / 2
            fig.add_trace(_box_mesh(0.0, pw, py, py + pw, z0, z1, "#b87352", "Verandah Pillars", 1.0, idx == 0))
        for s_i in range(2):
            sx0 = -0.35 * (s_i + 1)
            sz1 = ph * (1 - 0.38 * (s_i + 1))
            fig.add_trace(_box_mesh(sx0, sx0 + 0.35, B * 0.3, B * 0.7, 0.0, max(0.12, sz1), "#9e9e9e", "Steps", 1.0, s_i == 0))

    # Doors
    nd = max(0, int(d.get("n_doors", 1)))
    dw = min(1.2, max(0.7, float(d.get("door_w", 1.0))))
    dh = min(sh - 0.2, max(1.8, float(d.get("door_h", 2.0))))
    for i in range(min(nd, 4)):
        dy = (B - dw) * ((i + 1) / (min(nd, 4) + 1))
        fig.add_trace(_box_mesh(room_x0 - 0.04, room_x0 + t + 0.04, dy, dy + dw, z0, z0 + dh, "#6b4226", "Doors", 0.95, i == 0))

    # Windows
    nw = max(0, int(d.get("n_windows", 2)))
    ww = min(1.5, max(0.6, float(d.get("win_w", 1.0))))
    wh = min(sh * 0.6, max(0.8, float(d.get("win_h", 1.2))))
    for i in range(min(nw, 6)):
        wx = room_x0 + 0.4 + ((L - room_x0 - ww - 0.8) * (i // 2) / max(1, (nw + 1) // 2 - 1 or 1))
        if i % 2 == 0:
            fig.add_trace(_box_mesh(wx, wx + ww, B - t - 0.04, B + 0.04, z0 + 0.9, z0 + 0.9 + wh, "#4fa3d1", "Windows", 0.85, i == 0))
        else:
            fig.add_trace(_box_mesh(wx, wx + ww, -0.04, t + 0.04, z0 + 0.9, z0 + 0.9 + wh, "#4fa3d1", "Windows", 0.85))

    # Roof Slab & Parapet
    if roof_op > 0:
        fig.add_trace(_box_mesh(-0.15, L + 0.15, -0.15, B + 0.15, z1, z1 + sd, "#b0b5ba", "RCC Roof Slab", roof_op, True))
        if prh > 0:
            pz0, pz1 = z1 + sd, z1 + sd + prh
            fig.add_trace(_box_mesh(0, L, 0, pt, pz0, pz1, "#cfd4d8", "Parapet Wall", 0.95, True))
            fig.add_trace(_box_mesh(0, L, B - pt, B, pz0, pz1, "#cfd4d8", "Parapet Wall", 0.95))
            fig.add_trace(_box_mesh(0, pt, 0, B, pz0, pz1, "#cfd4d8", "Parapet Wall", 0.95))
            fig.add_trace(_box_mesh(L - pt, L, 0, B, pz0, pz1, "#cfd4d8", "Parapet Wall", 0.95))

    if inside:
        cam = dict(eye=dict(x=-0.1, y=-0.1, z=0.45), center=dict(x=0.1, y=0.05, z=-0.05))
        title = "Inside 360° Cutaway View (Drag to spin • Pinch to zoom)"
    else:
        cam = dict(eye=dict(x=-1.45, y=-1.35, z=0.95), center=dict(x=0.0, y=0.0, z=-0.05))
        title = "Outside 360° Building View (Drag to spin • Pinch to zoom)"

    fig.update_layout(
        title=title,
        scene=dict(
            xaxis=dict(title="Length (m)", visible=False),
            yaxis=dict(title="Breadth (m)", visible=False),
            zaxis=dict(title="Height (m)", visible=False),
            aspectmode="data",
            camera=cam,
        ),
        margin=dict(l=0, r=0, t=40, b=0),
        height=460,
        legend=dict(orientation="h", yanchor="bottom", y=-0.05, xanchor="center", x=0.5),
    )
    return fig
                                    

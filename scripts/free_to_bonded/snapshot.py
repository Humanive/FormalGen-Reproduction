"""Numerical specialization of Supplementary Eq. 1, with fixed-light feedback."""

import numpy as np
from formalgen import composition


def integrate(n, x_light):
    # SI length, chosen time unit. Synthetic controls; these are not fitted plant data.
    L, U, Q, gain, R = 0.4, 0.4, 0.2, 1.0, 0.01
    t_end, z_light = 1.5, 0.8
    ds, dt = L / n, 1 / (2 * n)
    s = np.linspace(0, L, n + 1)
    delay = (L - s) / U
    # Grid places each transport delay at an integral number of time steps.
    lags = np.rint(delay / dt).astype(int)
    assert np.allclose(lags * dt, delay)
    steps = round(t_end / dt)
    history = np.empty(steps + 1)
    curvature = np.zeros(n + 1)
    for step in range(steps + 1):
        angles = np.r_[0.0, np.cumsum((curvature[1:] + curvature[:-1]) * ds / 2)]
        dx = x_light - np.trapezoid(np.sin(angles), s)
        dz = z_light - np.trapezoid(np.cos(angles), s)
        distance = np.hypot(dx, dz)
        assert distance > 0 and np.max(np.abs(curvature)) * R < 1
        history[step] = (dx * np.cos(angles[-1]) - dz * np.sin(angles[-1])) / distance
        if step < steps:
            curvature += dt * gain * np.exp(-Q * delay) * history[np.maximum(0, step - lags)]
    return float(angles[-1])


def study(case):
    records = []
    for x_light in [0.0, 0.8]:
        angles = [integrate(n, x_light) for n in [80, 160, 320]]
        assert abs(angles[-1] - angles[-2]) < 0.001
        p = case["point"]["parameters"]
        theta = angles[-1]
        stroke = p["eta"] * abs(2 * p["a"] * theta)
        enough = stroke >= 2 * p["l_u"] / 5
        assert enough == bool(x_light)
        # evaluate_path alone does not enforce the input predicate. Keep the on-axis
        # control outside the child unless the numerical snapshot meets its travel guard.
        outputs = None
        if enough:
            inputs = case["point"]["inputs"] | {"Theta_A": theta}
            values = composition.evaluate_path(case["candidate"], p, inputs)
            outputs = {k: values[k] for k in ["B_g_D", "B_g_A"]}
        records.append(
            dict(
                light_x_m=x_light,
                angles_rad=angles,
                stroke_m=stroke,
                required_m=2 * p["l_u"] / 5,
                admitted=enough,
                outputs=outputs,
            )
        )
    return dict(
        source="Supplementary Methods Eq. 1, Moulton fixed-light specialization",
        L_m=0.4,
        R_m=0.01,
        U=0.4,
        Q=0.2,
        eta=1,
        beta=1,
        b0=0,
        theta0=0,
        z_light_m=0.8,
        t_end=1.5,
        n_intervals=[80, 160, 320],
        states=records,
    )

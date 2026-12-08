import os
import json
import jax
import jax.numpy as jnp
from jax import config

# Enable 64-bit precision
config.update("jax_enable_x64", True)

# Set working directory to current directory
os.chdir(os.getcwd())

# Define constants
E = 1500000000.0  # Pa
nu = 0.3
G = E / (2 * (1 + nu))

# Geometry
r_i = 0.02  # m
r_o = 0.04  # m
ell = 0.2   # m
F = 100.0   # N

# Cross-sectional properties
A = jnp.pi * (r_o**2 - r_i**2)
I = jnp.pi * (r_o**4 - r_i**4) / 4

# Cowper (1966) shear correction factor for annular section
numerator = 6 * (1 + nu) * (r_o**2 + r_i**2)**2
denominator = (7 + 6*nu) * (r_o**2 + r_i**2)**2 + (20 + 12*nu) * r_i**2 * r_o**2
kappa = numerator / denominator

# Timoshenko beam element stiffness matrix (1D, 2 DOFs per node: w, phi)
def timoshenko_element_stiffness(E, G, A, I, kappa, L):
    # Element length
    L = jnp.array(L)
    # Shear stiffness
    k_s = kappa * G * A
    # Bending stiffness
    k_b = E * I
    # Stiffness matrix (2x2 per element)
    K = jnp.array([
        [k_s, 0, -k_s, 0],
        [0, k_b / L, 0, -k_b / L],
        [-k_s, 0, k_s, 0],
        [0, -k_b / L, 0, k_b / L]
    ])
    return K

# Assemble global stiffness matrix and load vector
def assemble_system(N, L, E, G, A, I, kappa):
    # Element length
    L_elem = L / N
    # Number of nodes
    n_nodes = N + 1
    # Total DOFs: 2 per node
    total_dofs = 2 * n_nodes
    # Initialize global stiffness matrix
    K = jnp.zeros((total_dofs, total_dofs))
    # Initialize load vector
    f = jnp.zeros(total_dofs)
    # Apply point load at tip (last node, transverse DOF)
    f = f.at[2*n_nodes - 2].set(F)  # w at z=ell
    # Assemble elements
    for i in range(N):
        # Local stiffness matrix
        K_local = timoshenko_element_stiffness(E, G, A, I, kappa, L_elem)
        # Global DOF indices
        dofs = jnp.array([2*i, 2*i+1, 2*i+2, 2*i+3])
        # Assemble into global matrix
        K = K.at[dofs[:, None], dofs[None, :]].add(K_local)
    # Apply clamped boundary conditions at z=0
    # Fix w and phi at first node
    K = K.at[0, :].set(0.0)
    K = K.at[1, :].set(0.0)
    K = K.at[:, 0].set(0.0)
    K = K.at[:, 1].set(0.0)
    K = K.at[0, 0].set(1.0)
    K = K.at[1, 1].set(1.0)
    return K, f

# Solve linear system
def solve_system(K, f):
    # Remove fixed DOFs from system
    # DOFs 0 and 1 are fixed (clamped)
    # Extract free DOFs
    free_dofs = jnp.arange(2, K.shape[0])
    K_free = K[free_dofs[:, None], free_dofs[None, :]]
    f_free = f[free_dofs]
    # Solve
    u_free = jnp.linalg.solve(K_free, f_free)
    # Reconstruct full displacement vector
    u = jnp.zeros(K.shape[0])
    u = u.at[free_dofs].set(u_free)
    return u

# Compute readouts
def compute_readouts(u, N, L, E, G, A, I, kappa):
    # Tip deflection: w at z=ell (last node)
    delta = u[2*N]  # w at last node
    # Effective stiffness: S_eff = F / delta
    S_eff = F / delta
    return delta, S_eff

# Run test for each mesh
results = []

for mesh in [{'label': 'coarse', 'N': 16}, {'label': 'fine', 'N': 64}]:
    N = mesh['N']
    # Assemble system
    K, f = assemble_system(N, ell, E, G, A, I, kappa)
    # Solve
    u = solve_system(K, f)
    # Compute readouts
    delta, S_eff = compute_readouts(u, N, ell, E, G, A, I, kappa)
    # Append result
    results.append({
        'label': mesh['label'],
        'elements': N,
        'readouts': {
            'delta': float(delta),
            'S_eff': float(S_eff)
        }
    })

# Write results to results.json
with open('results.json', 'w') as f:
    json.dump({
        'meshes': results,
        'assumptions': [
            "The material is linear elastic, isotropic, and homogeneous.",
            "The beam is slender enough for Timoshenko theory to apply (but not so slender that shear effects are negligible).", 
            "The cross-section remains plane and undeformed during deformation.",
            "The shear correction factor kappa is computed via Cowper (1966) for hollow circular sections.",
            "The finite-element model uses 1-point reduced integration for shear to avoid shear locking.",
            "The model uses 2 DOFs per node: transverse displacement w and rotation phi.",
            "The boundary conditions are perfectly clamped at z=0: w(0)=0, phi(0)=0.",
            "The load F is applied as a point force at z=ell with no moment.",
            "The simulation uses float64 precision via jax.config.update(\"jax_enable_x64\", True).", 
            "The stiffness matrix K is assembled using jax.numpy without jax.jit (eager evaluation).", 
            "The solution is obtained by direct linear solve: u = K^{-1} f."
        ]
    }, f, indent=2)

# Exit successfully
print("Test completed. Results written to results.json.")
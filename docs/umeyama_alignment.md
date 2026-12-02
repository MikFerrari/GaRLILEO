# Trajectory Alignment & Evaluation (Umeyama Alignment)

When evaluating GaRLILEO's estimated trajectory (`garlileo_output/poses.txt`) against ground truth (MoCap or Terrestrial Laser Scanner / LiDAR-inertial reference) with [`evo`](https://github.com/MichaelGrupp/evo), the two trajectories live in different coordinate frames and must be aligned first using **Umeyama alignment**.

---

## 1. Why Alignment Is Required (and What GaRLILEO Outputs)

GaRLILEO estimates continuous-time body velocity and orientation splines relative to its own local initialization frame (the initial IMU/world frame $I_0$, starting at position $(0, 0, 0)$ with arbitrary initial yaw).

In [`src/core/garlileo.cpp`](../src/core/garlileo.cpp):

- **`GaRLILEO::Save()`** (`src/core/garlileo.cpp`, lines 106–153) samples the velocity and $\mathrm{SO}(3)$ splines at 100 Hz ($\Delta t = 0.01\text{ s}$) and offsets timestamps by the dataset epoch when `Preference.OutputResultsWithTimeAligned: false` (or starts at `0.0` when `true` in [`dataset/GaRLILEO/config.yaml`](../dataset/GaRLILEO/config.yaml) / [`dataset/mocap/config.yaml`](../dataset/mocap/config.yaml)).
- **`GaRLILEO::save_pose_tum()`** (`src/core/garlileo.cpp`, lines 69–102) rotates the body orientation into the first-IMU reference frame (`R_wb = R_RefToW^T * so3`), integrates world-frame velocity `position += R_wb * vel_body * dt`, and writes TUM-format poses (`timestamp tx ty tz qx qy qz qw`) to `<OutputPath>/garlileo_output/poses.txt`.

Because ground truth is expressed in an external world frame (e.g., Leica RTC360 TLS map or MoCap room frame), comparing raw coordinates without frame alignment measures the static frame offset rather than odometry drift.

---

## 2. Umeyama Alignment Formulation

**Umeyama alignment** (S. Umeyama, *Least-Squares Estimation of Transformation Parameters Between Two Point Patterns*, IEEE TPAMI 1991) computes the closed-form least-squares rigid ($\mathrm{SE}(3)$) or similarity ($\mathrm{Sim}(3)$) transformation that aligns time-matched estimated positions $\{p_i\}_{i=1}^{N}$ to ground-truth positions $\{q_i\}_{i=1}^{N}$:

$$\min_{R \in \mathrm{SO}(3),\, t \in \mathbb{R}^3,\, s > 0} \sum_{i=1}^{N} \| q_i - (s R p_i + t) \|^2$$

### Algorithm (4 Steps)

1. **Center both trajectories** around their centroids $\mu_p = \frac{1}{N}\sum_i p_i$ and $\mu_q = \frac{1}{N}\sum_i q_i$:
   $$p'_i = p_i - \mu_p, \qquad q'_i = q_i - \mu_q$$
2. **Form the $3 \times 3$ cross-covariance matrix** and take its Singular Value Decomposition (SVD):
   $$\Sigma = \frac{1}{N} \sum_{i=1}^{N} q'_i {p'_i}^{\top} = U D V^{\top}$$
3. **Recover the optimal proper rotation** (reflection-free):
   $$R = U S V^{\top}, \qquad S = \mathrm{diag}\big(1,\; 1,\; \det(U)\det(V)\big)$$
   Enforcing $S$ guarantees $\det(R) = +1$ (preventing a mirror reflection when trajectories are noisy or nearly planar).
4. **Recover scale and translation:**
   - **Rigid $\mathrm{SE}(3)$ (`s = 1`, `evo_ape -a`):** Used for metric sensors (radar, IMU, leg kinematics) like GaRLILEO.
   - **Similarity $\mathrm{Sim}(3)$ (`evo_ape -as`):** Used for monocular visual SLAM where scale is unobservable, with $s = \frac{1}{\sigma_p^2}\mathrm{tr}(D S)$ where $\sigma_p^2 = \frac{1}{N}\sum_i \|p'_i\|^2$.
   - **Translation:** $t = \mu_q - s R \mu_p$.

---

## 3. Code Pointers

| Component | Source Location | Role |
|---|---|---|
| GaRLILEO TUM trajectory export | [`src/core/garlileo.cpp` (`save_pose_tum`, `Save`)](../src/core/garlileo.cpp) | Integrates spline velocity in the initial IMU frame and writes `garlileo_output/poses.txt` in TUM format |
| Timestamp epoch toggle | [`dataset/GaRLILEO/config.yaml`](../dataset/GaRLILEO/config.yaml), [`dataset/mocap/config.yaml`](../dataset/mocap/config.yaml) | `Preference.OutputResultsWithTimeAligned` (`false` = UNIX epoch timestamps, `true` = relative `0.0`-based timestamps) |
| `evo` Umeyama SVD solver | [`evo/core/geometry.py` (`umeyama_alignment`)](https://github.com/MichaelGrupp/evo/blob/master/evo/core/geometry.py) | Closed-form Umeyama $\mathrm{SE}(3)$ / $\mathrm{Sim}(3)$ solver (`R, t, c`) |
| `evo` trajectory alignment | [`evo/core/trajectory.py` (`PosePath3D.align`, `align_origin`)](https://github.com/MichaelGrupp/evo/blob/master/evo/core/trajectory.py) | Calls `geometry.umeyama_alignment` and transforms all trajectory poses |

---

## 4. Evaluating GaRLILEO with `evo`

Install `evo` if not already available:

```bash
pip install --break-system-packages evo
```

Compute the five metrics reported in Table 3 of the GaRLILEO paper (`APEt`, `APEr`, `APEz`, `RPEt`, `RPEr`):

```bash
GT=/path/to/<sequence>_gt.txt
EST=/path/to/<OutputPath>/garlileo_output/poses.txt

# APEt — translation RMSE (m), SE(3) Umeyama alignment (-a)
evo_ape tum "$GT" "$EST" -a -r trans_part -v -p --plot_mode xyz

# APEr — rotation RMSE (deg)
evo_ape tum "$GT" "$EST" -a -r angle_deg -v

# RPEt (m/m) and RPEr (deg/m) over 1 m intervals
evo_rpe tum "$GT" "$EST" -a -r trans_part -d 1 -u m -v
evo_rpe tum "$GT" "$EST" -a -r angle_deg -d 1 -u m -v

# APEz — vertical (z-axis) RMSE (m) using the exact same evo synchronization + SE(3) alignment
python3 -c "
import numpy as np
from evo.tools import file_interface
from evo.core import sync

gt = file_interface.read_tum_trajectory_file('$GT')
est = file_interface.read_tum_trajectory_file('$EST')
gt, est = sync.associate_trajectories(gt, est, max_diff=0.01)
est.align(gt, correct_scale=False, correct_only_scale=False)
dz = est.positions_xyz[:, 2] - gt.positions_xyz[:, 2]
print(f'APEz RMSE: {np.sqrt(np.mean(dz**2)):.4f} m | max: {np.max(np.abs(dz)):.4f} m | n={len(dz)}')
"
```

### Alignment Caveats

- **`-a` (full 6-DoF $\mathrm{SE}(3)$ Umeyama):** Fits one global $(R, t)$ across the whole trajectory. It is robust to noisy initial orientation, but because it optimizes all 6 DoF (including roll and pitch), it can slightly tilt the trajectory to absorb linear $z$-drift.
- **`--align_origin`:** Aligns only the first pose ($i = 0$). It exposes raw heading/tilt drift directly, but any small initial orientation error acts as a lever arm over the full path.
- **Benchmarking rule:** Keep the alignment flag identical (`-a`, $\mathrm{SE}(3)$, $s = 1$) across all compared estimators so metrics remain strictly comparable.

"""Metric implementation from SemPose-Fi, eaddc6e0dd187c3c08174ffe6fa95e423eaeaa19.
Source https://github.com/phucngvinuni/SemPose-Fi/blob/eaddc6e0dd187c3c08174ffe6fa95e423eaeaa19/code/utils.py
Git blob 0d876eb67f91d10ddecccf485e10f1593752ec28. Only seeding, random and torch imports omitted.

MIT License

Copyright (c) 2026 Phuc Hong Nguyen, Toan Gian, and Van-Dinh Nguyen

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

"""
import numpy as np

def compute_pck_pckh(dt_kpts, gt_kpts, thr, align=False, dataset='mmfi-csi'):
    """Compute torso-normalized PCK (Percentage of Correct Keypoints).

    Args:
        dt_kpts: predicted keypoints, shape [N, C, J].
        gt_kpts: ground-truth keypoints, shape [N, C, J].
        thr: normalized distance threshold (e.g., 0.5 for PCK@50).
        align: if True, root-align predictions to ground-truth joint 0.
        dataset: skeleton convention ('mmfi-csi', 'person-in-wifi-3d', 'wipose').

    Returns:
        Array of length J + 1 with per-joint PCK (%) in [0:J] and overall PCK (%) at [J].
    """
    dt = np.array(dt_kpts, dtype=np.float64)
    gt = np.array(gt_kpts, dtype=np.float64)

    if align:
        dt = dt.transpose(0, 2, 1)
        gt = gt.transpose(0, 2, 1)
        offset = gt[:, 0, :] - dt[:, 0, :]
        dt = (dt + offset[:, None, :]).transpose(0, 2, 1)
        gt = gt.transpose(0, 2, 1)

    assert dt.shape[0] == gt.shape[0]
    kpts_num = gt.shape[2]

    # Torso diagonal normalization (hip to opposite-side shoulder):
    # MM-Fi (Human3.6M 17-joint order): joint 1 = R_Hip, joint 11 = L_Shoulder
    if dataset == 'mmfi-csi':
        scale = np.sqrt(np.sum(np.square(gt[:, :, 1] - gt[:, :, 11]), axis=1))
    elif dataset == 'person-in-wifi-3d':
        scale = np.sqrt(np.sum(np.square(gt[:, :, 6] - gt[:, :, 4]), axis=1))
    elif dataset == 'wipose':
        scale = np.sqrt(np.sum(np.square(gt[:, :, 5] - gt[:, :, 8]), axis=1))
    else:
        raise ValueError(f"Unsupported dataset for PCK: {dataset}")

    valid = scale > 1e-12
    if not np.any(valid):
        return np.zeros(kpts_num + 1, dtype=np.float64)

    dist = np.sqrt(np.sum(np.square(dt[valid] - gt[valid]), axis=1)) / scale[valid, None]
    pck = np.zeros(kpts_num + 1, dtype=np.float64)
    for kpt_idx in range(kpts_num):
        pck[kpt_idx] = 100.0 * np.mean(dist[:, kpt_idx] <= thr)
    pck[kpts_num] = 100.0 * np.mean(dist <= thr)
    return pck


def compute_pck_torso(preds, gts, thresholds=(0.5, 0.4, 0.3, 0.2, 0.1),
                      align=False, dataset='mmfi-csi'):
    """Sample-exact torso-normalized PCK over full [N, J, 3] arrays."""
    dt = np.asarray(preds, dtype=np.float64).transpose(0, 2, 1)
    gt = np.asarray(gts, dtype=np.float64).transpose(0, 2, 1)
    kpts_num = gt.shape[2]
    return [
        float(compute_pck_pckh(dt, gt, thr, align=align, dataset=dataset)[kpts_num])
        for thr in thresholds
    ]


def compute_similarity_transform(X, Y, compute_optimal_scale=False):
    """Procrustes similarity transform aligning Y to X."""
    muX = X.mean(0)
    muY = Y.mean(0)

    X0 = X - muX
    Y0 = Y - muY

    ssX = (X0 ** 2.0).sum()
    ssY = (Y0 ** 2.0).sum()

    normX = np.sqrt(ssX)
    normY = np.sqrt(ssY)

    X0 = X0 / normX
    Y0 = Y0 / normY

    A = np.dot(X0.T, Y0)
    U, s, Vt = np.linalg.svd(A, full_matrices=False)
    V = Vt.T
    T = np.dot(V, U.T)

    # Ensure proper rotation (det(T) = +1)
    detT = np.linalg.det(T)
    V[:, -1] *= np.sign(detT)
    s[-1] *= np.sign(detT)
    T = np.dot(V, U.T)

    traceTA = s.sum()
    if compute_optimal_scale:
        b = traceTA * normX / normY
        d = 1 - traceTA ** 2
        Z = normX * traceTA * np.dot(Y0, T) + muX
    else:
        b = 1
        d = 1 + ssY / ssX - 2 * traceTA * normY / normX
        Z = normY * np.dot(Y0, T) + muX

    c = muX - b * np.dot(muY, T)
    return d, Z, T, b, c


def calculate_error(preds, gts, align=False):
    """Compute per-sample MPJPE and PA-MPJPE (in input units, meters for MM-Fi)."""
    N = preds.shape[0]
    num_joints = preds.shape[1]

    if align:
        offset = gts[:, 0, :] - preds[:, 0, :]
        preds = preds + offset[:, None, :]

    mpjpe_joints = np.sqrt(np.sum(np.square(preds - gts), axis=2))
    mpjpe = mpjpe_joints.mean(1)

    pampjpe_joints = np.zeros([N, num_joints])
    for n in range(N):
        frame_pred = preds[n]
        frame_gt = gts[n]
        _, _, T, b, c = compute_similarity_transform(
            frame_gt, frame_pred, compute_optimal_scale=True
        )
        frame_pred_aligned = (b * frame_pred.dot(T)) + c
        pampjpe_joints[n] = np.sqrt(
            np.sum(np.square(frame_pred_aligned - frame_gt), axis=1)
        )

    pampjpe = pampjpe_joints.mean(1)
    return mpjpe, pampjpe, mpjpe_joints, pampjpe_joints

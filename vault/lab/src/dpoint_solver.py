"""Solver excerpt, lines 98 and 150–194, with local imports.
https://github.com/Jcparkyn/dpoint/blob/a108c19b9b240c1531b2d30ed47ba18bc604862e/python/app/marker_tracker.py#L150-L194
Git blob 3de23104ca5d430c85392f6af091d0588b77979f

MIT License

Copyright (c) 2023 Jcparkyn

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
import math
from typing import Tuple
import numpy as np
import cv2

reprojection_error_threshold = 3  # px

def vector_rms(arr: np.ndarray, axis: int):
    """Computes the RMS magnitude of an array of vectors."""
    return math.sqrt(np.mean(np.sum(np.square(arr), axis=axis)))


def solve_pnp(
    initialized,
    prev_rvec,
    prev_tvec,
    object_points,
    image_points,
    camera_matrix,
    dist_coeffs,
) -> Tuple[bool, np.ndarray, np.ndarray]:
    """Attempt to refine the previous pose. If this fails, fall back to SQPnP."""
    if initialized:
        rvec, tvec = cv2.solvePnPRefineVVS(
            object_points,
            image_points,
            cameraMatrix=camera_matrix,
            distCoeffs=dist_coeffs,
            # OpenCV mutates these arguments, which we don't want.
            rvec=prev_rvec.copy(),
            tvec=prev_tvec.copy(),
        )
        projected_image_points, _ = cv2.projectPoints(
            object_points, rvec, tvec, camera_matrix, dist_coeffs, None
        )
        projected_image_points = projected_image_points[:, 0, :]
        reprojection_error = vector_rms(projected_image_points - image_points, axis=1)

        if reprojection_error < reprojection_error_threshold:
            # print(f"Reprojection error: {reprojectionError}")
            return (True, rvec, tvec)
        else:
            print(f"Reprojection error too high: {reprojection_error}")

    success, rvec, tvec = cv2.solvePnP(
        object_points,
        image_points,
        cameraMatrix=camera_matrix,
        distCoeffs=dist_coeffs,
        flags=cv2.SOLVEPNP_SQPNP,
    )
    return (success, rvec, tvec)

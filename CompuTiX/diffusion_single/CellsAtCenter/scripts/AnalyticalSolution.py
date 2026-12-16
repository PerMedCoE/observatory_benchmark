# CompuTiX - computational library for tissue simulations.
# Source: https://gitlab.inria.fr/computix/computix
# Copyright (C) 2025 INRIA
#
# This file is part of CompuTiX.
#
# CompuTiX is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as published
# by the Free Software Foundation, version 3 of the License only.
#
# CompuTiX is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program. If not, see <https://www.gnu.org/licenses/>.
#
# SPDX-FileCopyrightText: 2025 Inria
# SPDX-License-Identifier: AGPL-3.0-only

from dataclasses import dataclass
import numpy as np


@dataclass
class AnalyticalSolution:
    """
    Class representing analytical solution of diffusion equation with sinks.

    The initial condition is a constant concentration value c_0 which is also
    the boundary condition.
    Case with multiple point sinks at center.

    The solution is a sum over modes $(i, j, k)$:
    $c(x, t) = c_0 - \\sum_{ijk} S_{ijk} v_{ijk}(x) (1 - e^{-\\lambda_{ijk} t}) / \\lambda_{ijk}$
    where the eigenfunctions $v_{ijk}$ factorize per dimension and $S_{ijk} = -\\text{rate} \\sum_\\text{cells} v_{ijk}(x_\\text{cell})$
    (the uptake rate is negative for sinks). All modes, positions and times are evaluated at once with numpy broadcasting.

    Attributes:
        c_0 -  initial concentration (also boundary condition)
        D -  diffusion coefficient
        L -  length of the box
        rate -  uptake rate, negative for sinks
        x_cells -  positions of the cells
        count_modes -  number of modes to consider for solution
    """
    c_0: float
    D: float
    L: float
    rate: float
    x_cells: np.ndarray
    count_modes: int

    def wavenumbers(self) -> np.ndarray:
        """
        Helper method returning $(2n + 1) \\pi / L$ for all modes $n$, shape `(count_modes,)`.
        """
        return (2. * np.arange(self.count_modes) + 1.) * np.pi / self.L

    def eigenvalue(self) -> np.ndarray:
        """
        Helper method to compute eigenvalues involved in analytical solution, shape `(count_modes,) * 3`.
        """
        kappa2 = self.wavenumbers()**2
        return self.D * (kappa2[:, None, None] + kappa2[None, :, None] + kappa2[None, None, :])

    def eigenfunction(self, x: np.ndarray) -> np.ndarray:
        """
        Helper method to compute the one-dimensional factors of the eigenfunctions involved in analytical solution.
        The eigenfunction of mode $(i, j, k)$ at position `x` is `v[..., 0, i] * v[..., 1, j] * v[..., 2, k]`.

        Parameters:
            x - positions where to compute the eigenfunctions, shape `(..., 3)`

        Returns:
            array of shape `(..., 3, count_modes)`
        """
        x = np.asarray(x, dtype=float)
        return (2. / self.L)**0.5 * np.cos(x[..., None] * self.wavenumbers())

    def iiint_eigenfunction(self, first: np.ndarray, second: np.ndarray) -> np.ndarray:
        """
        Helper method to compute the one-dimensional factors of the integral of the eigenfunctions on the box
        $(x_\\text{first}, x_\\text{second}) \\times (y_\\text{first}, y_\\text{second}) \\times (z_\\text{first}, z_\\text{second})$.

        Parameters:
            first - minimum bounds in each coordinate, shape `(3,)`
            second - maximum bounds in each coordinate, shape `(3,)`

        Returns:
            array of shape `(3, count_modes)`
        """
        kappa = self.wavenumbers()
        first = np.asarray(first, dtype=float)[:, None]
        second = np.asarray(second, dtype=float)[:, None]
        return (2. / self.L)**0.5 / kappa * (np.sin(kappa * second) - np.sin(kappa * first))

    def source(self) -> np.ndarray:
        """
        Helper method to compute the projection of the sinks on the modes, shape `(count_modes,) * 3`.
        For point sinks it is `-rate` times the sum over the cells of the eigenfunctions at the cells' positions.
        """
        v = self.eigenfunction(np.reshape(self.x_cells, (-1, 3)))
        return -self.rate * np.einsum('ci,cj,ck->ijk', v[:, 0, :], v[:, 1, :], v[:, 2, :])

    def time_factor(self, t: np.ndarray) -> np.ndarray:
        """
        Helper method to compute $S_{ijk} (1 - e^{-\\lambda_{ijk} t}) / \\lambda_{ijk}$ for all modes and times.

        Parameters:
            t - times, scalar or array

        Returns:
            array of shape `(count_modes,) * 3 + (t.size,)`
        """
        t = np.asarray(t, dtype=float)
        lam = self.eigenvalue()[..., None]
        return self.source()[..., None] * -np.expm1(-lam * t.ravel()) / lam

    def sum_modes(self, v: np.ndarray, t: np.ndarray) -> np.ndarray:
        """
        Helper method to sum over all modes the product of the spatial factors `v` (shape `(..., 3, count_modes)`)
        with the time factors. Returns an array of shape `v.shape[:-2] + t.shape`.
        """
        t = np.asarray(t, dtype=float)
        times = t.ravel()
        # Times are processed in chunks, as the time factors hold count_modes^3 values per time (about 128 MB per chunk)
        size = max(1, 2**24 // self.count_modes**3)
        s = np.concatenate([np.einsum('...i,...j,...k,ijkt->...t', v[..., 0, :], v[..., 1, :], v[..., 2, :],
                                      self.time_factor(times[first:first + size]), optimize=True)
                            for first in range(0, max(times.size, 1), size)], axis=-1)
        return s.reshape(v.shape[:-2] + t.shape)

    def concentration(self, x: np.ndarray, t: np.ndarray) -> np.ndarray:
        """
        Helper method to compute the analytical solution of the concentration

        Parameters:
            x - positions where to compute the concentration, shape `(3,)` or `(..., 3)`
            t - times when to compute the concentration, scalar or array

        Returns:
            array of shape `x.shape[:-1] + t.shape`
        """
        return self.c_0 - self.sum_modes(self.eigenfunction(x), t)

    def amount(self, t: np.ndarray, x_first: float, x_second: float, y_first: float, y_second: float, z_first: float, z_second: float) -> np.ndarray:
        """
        Helper method to compute the analytical solution of the amount (integral of concentration on a given volume).
        The volume over which to integrate is a box.

        Parameters:
            t - times when to compute the amount, scalar or array
            x_first - the minimum bound in the $x$ coordinate
            x_second - the maximum bound in the $x$ coordinate
            y_first - the minimum bound in the $y$ coordinate
            y_second - the maximum bound in the $y$ coordinate
            z_first - the minimum bound in the $z$ coordinate
            z_second - the maximum bound in the $z$ coordinate

        Returns:
            array of shape `t.shape`
        """
        V = (x_second - x_first)\
            * (y_second - y_first)\
            * (z_second - z_first)
        v_int = self.iiint_eigenfunction(first=(x_first, y_first, z_first),
                                         second=(x_second, y_second, z_second))
        return self.c_0 * V - self.sum_modes(v_int, t)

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

"""
Parse the series of `Universes_*.xml` files in a list of directories and save the relevant data as YAML files,
one per directory: the data of directory `path/to/dir` is saved in `path/to/dir.yaml`.
"""

import argparse
from pathlib import Path
import numpy as np
import xml.etree.ElementTree as etree
import yaml

from computix.utils.parse import parse_tree

# Parameters of the simulation saved as they are: name in YAML -> (name in the universe, description, keep all values)
PARAMETERS = {
    "D": ("D", "Diffusion coefficient", False),
    "c_0": ("c_0", "Initial concentration", False),
    "lambda": ("lambda", "Reaction rate", False),
    "dt": ("dt", "Time step", False),
    "L": ("L", "Box's length", False),
    "dx": ("dx", "Voxel's length", False),
    "x_central": ("x", "Central Voxel's position", False),
    "x_cells": ("Cells/x", "Cells' positions", True),
}


def entry(description: str, unit: str, values) -> dict:
    """
    Entry of the YAML file
    """
    return {"description": description, "unit": unit, "values": np.asarray(values).tolist()}


def read_universe(fname: Path) -> dict:
    """
    Parse the XML file `fname` and return its universe, skipping the "CompuTiX" root
    """
    return parse_tree(etree.parse(fname).getroot())[0]


def parameters(universe: dict) -> dict:
    """
    Entries of all the parameters of the `PARAMETERS` registry
    """
    entries = {}
    for name, (key, description, keep_all) in PARAMETERS.items():
        values = universe[key].values
        entries[name] = entry(description, universe[key].unit, values if keep_all else values[0])
    return entries


def central_voxel_index(x: np.ndarray, x_central: np.ndarray, dx: float) -> int:
    """
    Index of the voxel at position `x_central` among the voxels' positions `x`
    """
    return np.flatnonzero(np.all(np.isclose(x, x_central, atol=dx * 1e-6), axis=1))[0]


def parse_data(input_dir: Path) -> dict:
    """
    Parse the XML files in the given `input_dir`

    Parameters:
        input_dir - the path to the directory to process

    Returns:
        A dictionary with the data extracted from the list of XML files in the given directory
    """
    print(f'Current_dir: {input_dir}')

    # The files with the time series
    files = sorted(input_dir.glob('Universes_*.xml'))

    # The topology, positions and parameters do not change over the files: get them from the first one
    universe = read_universe(files[0])
    voxels = universe["Voxels"]

    # Get all voxel volumes in m^3 (in principle all voxels have the same one)
    V_voxel = voxels["V"].values[0]

    # Internal voxels: the ones whose center lies inside the box (ghost voxels' centers lie half a voxel outside of it).
    # Selected from positions rather than from `is_ghost`, as older CompuTiX versions fail to parse Logical DoFs.
    dx = universe["dx"].values[0]
    half_L = 0.5 * universe["L"].values[0]
    is_internal = np.all(np.abs(voxels["x"].values - universe["x"].values[0]) < half_L, axis=1)

    # Central voxel
    idx_central = central_voxel_index(voxels["x"].values, universe["x"].values[0], dx)
    x = voxels["x"].values[is_internal]  # [m]
    count_voxels = len(x)
    N = universe["N"].values[0]
    if count_voxels != N**3:
        raise ValueError(f'Expected N^3 = {N**3} internal voxels, found {count_voxels}.')
    V = V_voxel * count_voxels

    # Time series
    count_outputs = len(files)
    t = np.zeros(count_outputs)  # [s]
    c = np.zeros([count_outputs, count_voxels])  # [mol/m^3]
    c_central = np.zeros(count_outputs)  # [mol/m^3]
    U = np.zeros([count_outputs, count_voxels])  # [mol]
    U_central = np.zeros(count_outputs)  # [mol]
    for n, f in enumerate(files):
        print(f'File: {f}')
        universe_n = read_universe(f)
        voxels_n = universe_n["Voxels"]
        t[n] = universe_n["t"].values[0]
        c[n] = voxels_n["c"].values[is_internal]
        c_central[n] = voxels_n["c"].values[idx_central]
        U[n] = voxels_n["n"].values[is_internal]
        U_central[n] = voxels_n["n"].values[idx_central]

        if (U[n] < 0).any():
            print(f'Warning: negative value at time {t[n]} [s]: U = {U[n]} [mol] in file {f}')

    U_domain = U.sum(axis=1)
    c_domain = U_domain / V

    c_unit, n_unit, t_unit = voxels["c"].unit, voxels["n"].unit, universe["dt"].unit
    return {**parameters(universe),
            "V": entry("Box's volume", voxels["V"].unit, V),
            "V_voxel": entry("Voxel's volume", voxels["V"].unit, V_voxel),
            "N": entry("Number of voxel on one axis", "1", int(N)),
            "time_series": {"description": "Time series of the system",
                            "values": {"t": entry("Time", t_unit, t),
                                       "c_domain": entry("Concentration over full domain", c_unit, c_domain),
                                       "n_domain": entry("Amount over full domain", n_unit, U_domain),
                                       "c_central": entry("Concentration in central voxel", c_unit, c_central),
                                       "n_central": entry("Amount in central voxel", n_unit, U_central)}},
            "last_snapshot": {"description": "Last snapshot of the system",
                              "values": {"x": entry("Voxels' positions", voxels["x"].unit, x),
                                         "c": entry("Voxels' concentrations", c_unit, c[-1]),
                                         "n": entry("Voxels' amounts", n_unit, U[-1])}}}


def main() -> None:
    """
    Parse the list of directories given as argument and save the extracted data of each one as a YAML file.
    """
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("-d", "--dirs", nargs="+", type=Path, required=True,
                        help="List of directories that contain series of XML files to process.")
    args = parser.parse_args()

    for d in args.dirs:
        if not d.is_dir():
            raise argparse.ArgumentTypeError(f"{d} is not a valid directory.")

        # Not `with_suffix`, which would replace anything after a dot in the directory name
        with open(d.parent / f"{d.name}.yaml", "w") as f:
            yaml.dump(parse_data(d), f)


if __name__ == '__main__':
    main()

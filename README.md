# Community benchmark of off-lattice centre-based models (CBMs)

This repository holds the definitions, implementations, outputs and analysis of a community benchmark of five agent-based modelling tools that use off-lattice centre-based models (CBMs) of multicellular systems: [BioDynaMo](https://biodynamo.org/), [Chaste](https://www.cs.ox.ac.uk/chaste/), [CompuTiX](https://gitlab.inria.fr/computix/computix), [PhysiCell](http://physicell.org/) and [TiSim](https://multicellular_modelling.gitlabpages.inria.fr/group_webpage/tisim/). The benchmark was developed within the [PerMedCoE project](https://permedcoe.eu/).

The benchmark does not rank the tools. It records where the tools differ, by how much and why. The differences come from modelling and numerical choices, not from the quality of the tools.

## Tests

The benchmark has six unit tests and one use case. Each test has a machine-readable definition in `meta_test/definitions/`.

| Family | Test | Reference | Definition |
|---|---|---|---|
| Reaction-diffusion | Decay without cells | Analytical solution | `diffusion_decay.yaml` |
| Reaction-diffusion | Twelve point sinks | Analytical solution | `diffusion_point_sinks.yaml` |
| Mechanics | External impulse on one cell | Analytical solution | `mechanics_external_impulse.yaml` |
| Mechanics | Relaxation of two cells with a common contact law (extended Hertz) | Numerical solution of the reference equation | `mechanics_common_extended_hertz.yaml` |
| Mechanics | Two cells with the built-in contact model of each tool | None (comparison across tools) | `mechanics_builtin_contact.yaml` |
| Cell cycle | Fixed four-phase cycle with volume growth | Model volume trajectory | `cell_cycle_fixed.yaml` |
| Use case | Monolayer growth | Experimental data (Brú et al., 1998) | `monolayer_growth.yaml` |

## Where each test is

| Test | `Biodynamo/` | `Chaste/` | `CompuTiX/` | `PhysiCell/results/` | `Tisim/` |
|---|---|---|---|---|---|
| Decay | `diffusion_decay_test` | `DiffusionNoCells` | `diffusion_single/Decay` | `diffusion_decay` | `diffusion_decay_test` |
| Point sinks | `diffusion_uptake_test` | `DiffusionWithCells` | `diffusion_single/CellsAtCenter` | `diffusion_uptake` | `diffusion_uptake_test` |
| External impulse | `mechanics_externalImpulse` | `MechanicsWithFriction` | `external_impulse` | `mechanics_external_impulse` | `mechanics_external_impulse` |
| Common contact law | `mechanics_hertz_relaxation` | `HertzCellRelaxation` | `overlap_relaxation` | `mechanics_pushing_extended_hertz` | `mechanics_relaxation` |
| Built-in contact models | `mechanics_pushing` | `MechanicsPushing` | `mechanics_pushing` | `mechanics_pushing` | `mechanics_pushing` |
| Cell cycle | `fixed_cell_cycle` | `FixedCellCycle` | `fixed_cell_cycle` | `cell_cycle_fixed` | `fixed_cell_cycle` |
| Monolayer growth | `monolayer` | `MonolayerUseCase` | `monolayer` | `monolayer_pres` | `monolayer` |

The PhysiCell source of each test is in `PhysiCell/code/user_projects/`. The folder `Tisim/` holds outputs only, because the TiSim source code is available from its developers on request. `Chaste/CellRelaxation` is an additional linear-spring relaxation test of Chaste and is not one of the seven tests.

## Repository structure

```
Biodynamo/        BioDynaMo implementations and outputs
Chaste/           Chaste implementations and outputs
CompuTiX/         CompuTiX implementations and outputs
PhysiCell/        PhysiCell implementations (code/), outputs (results/) and export notebooks (analysis/)
Tisim/            TiSim outputs
ResultAnalysis/   Shared analysis notebooks, figures (figures/) and references (analytical_solutions/)
meta_test/        Test definitions (definitions/) and the self-test of the benchmark
portal/           Static results site and the mapping of the results to OpenEBench
SuppMat/          Plots used in the Supplementary Information of the manuscript
LegacyFiles/      Superseded tests, scripts and plots; not part of the benchmark
```

The experimental reference data (monolayer diameters of Brú et al., 1998) and the reference volume trajectory of the cell-cycle test are in `ResultAnalysis/analytical_solutions/experimental_data/`.

## Reproducing the reported values

The values of Table 1 of the manuscript are computed from the stored outputs by one script, and a second script compares them with a stored baseline:

```bash
pip install -r meta_test/requirements.txt
python meta_test/table1_summary.py --repo . --out /tmp/run
python meta_test/compare_table1.py meta_test/baseline_6ce795942 /tmp/run --out /tmp/run/comparison.md
```

The same two steps run on every push and pull request (`.github/workflows/metatest.yml`). The figures are produced by the notebooks in `ResultAnalysis/`; see `ResultAnalysis/README.md`. `Biodynamo/`, `CompuTiX/` and `Tisim/` have their own README files.

## Adding a tool or a test

New tools are welcome. Implement the tests from the definitions in `meta_test/definitions/`, run the scripts above on your outputs and open a pull request with the implementation, the inputs, the outputs and the settings of every run. The rules are in [GOVERNANCE.md](GOVERNANCE.md) and in Supplementary Note 7 of the manuscript.

## How to cite

- Archive of this repository (all versions): https://doi.org/10.5281/zenodo.15911390
- Manuscript: Ntiniakou, T. et al. Open Benchmarking for Cell-Based Multiscale Models: Lessons from a Community Initiative. bioRxiv (2025), https://doi.org/10.1101/2025.07.16.664358. A revised version, "An open community benchmark for off-lattice centre-based cell simulation tools", is in preparation.

## Licence

Code is licensed under the BSD 3-clause licence ([LICENSE](LICENSE)) unless stated otherwise in the file headers. Data, results, figures, test definitions and reference solutions are licensed under CC BY 4.0 ([DATA_LICENSE.md](DATA_LICENSE.md)). Each tool has its own licence.

## Contact

Please open an issue in this repository or write to [Arnau Montagud](mailto:arnau.montagud@csic.es).

## Acknowledgements

This benchmark was created within the PerMedCoE project, funded by the European Union's Horizon 2020 programme (grant agreement 951773).

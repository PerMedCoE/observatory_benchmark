# Single-cell diffusion examples

This folder contains two diffusion simulations that share the same voxel-based model and analysis workflow:

* [CellsAtCenter](CellsAtCenter) – a cell at the centre of a cubic voxel domain consumes the diffusing substance.
* [Decay](Decay) – the substance diffuses while undergoing decay, without a cell.

The README is shared by both examples. Each example has its own `src`, `scripts`, `figures`, and `results` directories.

## Build and run

The commands below apply to either example. First enter the selected example directory, then start the CompuTiX Docker image from there:

```
cd CellsAtCenter  # or: cd Decay
docker run -it -v "$(pwd):/diffusion" registry.gitlab.inria.fr/computix/computix/release:latest
```

Inside the container, build and run the simulation:

```
mkdir build
cd build
cmake ../src
make
./simulation --help
./simulation --output-dir .
```

The diffusion examples write `Voxels_%04d.vtp` and `Universes_%04d.xml` to the selected output directory. CellsAtCenter also writes `Cells_%04d.vtp`.

## Extracting and plotting results

From the selected example directory, parse one or more directories containing `Universes_*.xml` files. The parser writes a YAML file next to each input directory, using the directory name as the YAML filename:

```
python3 scripts/parse.py --dirs build
```

### Plotting

`scripts/plot.py` compares one or more YAML files with the analytical solution and writes:

* `center_of_box.png` and `center_of_box_error_stationary_state.png`: concentration in the central voxel over time, and its error with respect to the analytical stationary state;
* `whole_box.png` and `whole_box_error_stationary_state.png`: the same for the average concentration over the box;
* `stationnary_state_dt-min-<dt>_N-<N>.png` (one per YAML file, with `<dt>` in minutes) and `stationnary_state_analytical.png`: 2D maps of the stationary state on the plane z = 0.

The analytical solution is in `scripts/AnalyticalSolution.py`, next to the script. Use `--prefix` to choose where the figures go; without it, they are written to the current directory.

Run the script in the Docker image, because a local matplotlib may not match the local numpy. The image's default entrypoint only opens a shell, so give `python3` as entrypoint. From the repository root, to regenerate the Decay figures from the checked-in results:

```
docker run --rm -u "$(id -u):$(id -g)" -e MPLCONFIGDIR=/tmp \
  -v "$(pwd):/repo" -w /repo/CompuTiX/diffusion_single/Decay \
  --entrypoint python3 registry.gitlab.inria.fr/computix/computix/devel:latest \
  scripts/plot.py --prefix figures/ --files \
  results/dt-s-0-006_N-{7,15,31,63}.yaml results/dt-s-0-0006_N-{7,15,31,63}.yaml
```

The legend lists the files in the order they are given: the order above is the one of the checked-in figures.

For CellsAtCenter, use `-w /repo/CompuTiX/diffusion_single/CellsAtCenter`.

Plotting all eight result files takes a few minutes, mostly spent loading the YAML files of the N = 63 runs. Use `--count-modes` to reduce the number of modes per dimension (default 25), and `--without-center`, `--without-average` or `--without-stationary-2D` to skip figures. Use `--help` for all options.

The checked-in results in the [CellsAtCenter results](CellsAtCenter/results) and [Decay results](Decay/results) folders, and the corresponding figures in [CellsAtCenter figures](CellsAtCenter/figures) and [Decay figures](Decay/figures), show comparisons with the analytical solution.

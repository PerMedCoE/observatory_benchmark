# Governance

## Maintainers

The maintainers are the two corresponding authors of the benchmark paper and
one principal investigator for each participating tool:

- Alfonso Valencia (corresponding author)
- Arnau Montagud (corresponding author)
- Roman Bauer (BioDynaMo)
- James M. Osborne (Chaste)
- Dirk Drasdo (CompuTiX and TiSim)
- Paul Macklin (PhysiCell)

## Adding or updating a tool's results

- Changes go through a pull request.
- Each pull request is reviewed by at least one maintainer who is not a
  developer of that tool.
- No team reviews its own tool alone.
- The automatic check (`meta_test`) must pass.
- Any change to Table 1 values must be explained in the pull request.

## Adding a new test

A new test is proposed as an issue with a definition file in
`meta_test/definitions/`, a reference, and implementations in at least two
tools. It is accepted when the participating teams agree on its definition
and reference. A proposal that receives no objection within 14 days counts
as agreed.

## Licences

See [LICENSE](LICENSE) and [DATA_LICENSE.md](DATA_LICENSE.md).

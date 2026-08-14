# Surface Cysteine Mutator

A lightweight command-line tool for identifying solvent-exposed cysteine residues in protein PDB structures and generating candidate **Cys→Ser** mutant models.

The program calculates residue solvent-accessible surface area (SASA) using Biopython's implementation of the **Shrake–Rupley** algorithm. Cysteine SASA is converted to relative solvent accessibility (RSA), and residues above a user-defined threshold can be automatically converted to serine.

> **Important:** the generated mutant PDB is a starting structural model. The program renames CYS to SER and converts the existing SG atom to OG **without rebuilding or optimizing the side-chain geometry**. Refine/minimize the mutated residues before energetic calculations, molecular dynamics, docking, or production structural analysis.

## Features

- Reads standard `.pdb` protein structures.
- Calculates residue-level SASA with Shrake–Rupley.
- Uses cysteine maximum ASA = **167 Å²**.
- Default mutation criterion: **RSA ≥ 0.20**.
- Detects apparent disulfides from SG–SG distances and protects them by default.
- Produces:
  - mutated PDB
  - mutated FASTA
  - tab-separated cysteine analysis report
- Supports multi-chain structures.
- No GPU required.

## Requirements

- Python 3
- Biopython

Install the dependency with:

```bash
python -m pip install -r requirements.txt
```

On Windows, if `python` is not recognized but the Python launcher is installed, use:

```powershell
py -m pip install -r requirements.txt
```

## Quick start

```bash
python mutate_surface_cysteines.py protein.pdb
```

Windows alternative:

```powershell
py mutate_surface_cysteines.py protein.pdb
```

If no PDB filename is supplied, the script prompts for one interactively.

## Default output

For an input file:

```text
protein.pdb
```

the program creates:

```text
protein_surface_Cys_to_Ser.pdb
protein_surface_Cys_to_Ser.fasta
protein_surface_Cys_to_Ser_report.tsv
```

The TSV report contains:

| Column | Meaning |
|---|---|
| `chain` | PDB chain identifier |
| `residue_number` | PDB residue number |
| `insertion_code` | PDB insertion code, if present |
| `SASA_A2` | Absolute residue SASA in Å² |
| `relative_SASA` | SASA / 167 Å² |
| `disulfide` | Whether the cysteine appears to participate in a disulfide |
| `mutated` | Whether the residue was selected for Cys→Ser conversion |

## Command-line options

Show the complete help message:

```bash
python mutate_surface_cysteines.py --help
```

### Change the RSA threshold

Default:

```text
0.20
```

Example using a more conservative threshold:

```bash
python mutate_surface_cysteines.py protein.pdb --threshold 0.30
```

### Change the solvent probe radius

Default:

```text
1.4 Å
```

Example:

```bash
python mutate_surface_cysteines.py protein.pdb --probe-radius 1.5
```

### Change surface sampling density

Default:

```text
960 points per atom
```

Example:

```bash
python mutate_surface_cysteines.py protein.pdb --points 2000
```

Higher values are slower but provide denser surface sampling.

### Include apparent disulfides

By default, cysteines whose SG atoms indicate an apparent disulfide are protected.

To allow those residues to be mutated as well:

```bash
python mutate_surface_cysteines.py protein.pdb --include-disulfides
```

Use this option deliberately: a structurally important disulfide should not normally be removed simply because it is solvent exposed.

### Choose an output prefix

```bash
python mutate_surface_cysteines.py protein.pdb --output-prefix MyProtein_CysClean
```

This produces:

```text
MyProtein_CysClean.pdb
MyProtein_CysClean.fasta
MyProtein_CysClean_report.tsv
```

## Example

A small **synthetic test structure** is included under [`examples/`](examples/). It exists only to demonstrate that the software runs; it is not intended to represent a biologically meaningful protein model.

Run:

```bash
python mutate_surface_cysteines.py examples/example_input.pdb \
  --output-prefix examples/example_surface_Cys_to_Ser
```

The expected demonstration outputs are committed alongside the input file.

## How the selection works

For each standard CYS residue in the first model of the PDB:

1. Biopython calculates residue SASA using Shrake–Rupley.
2. The script calculates:

   ```text
   RSA = cysteine SASA / 167 Å²
   ```

3. The cysteine is selected if:

   ```text
   RSA ≥ threshold
   ```

4. Apparent disulfide cysteines are excluded unless `--include-disulfides` is supplied.

The default threshold is a practical screening criterion rather than a universal biological boundary. Candidate mutations should be inspected structurally and interpreted in the context of protein function.

## Scientific interpretation

This tool answers a narrow structural screening question:

> Which cysteine residues appear sufficiently solvent exposed that a Cys→Ser substitution may be worth considering?

It does **not** determine whether a mutation is experimentally desirable. Before selecting a mutation, consider:

- active-site or ligand-binding roles
- metal coordination
- covalent chemistry
- post-translational modification
- structural packing
- hydrogen bonding
- sequence conservation
- known biochemical or functional data

## Structural-model limitation

The mutation procedure intentionally performs a minimal coordinate edit:

```text
CYS → SER
SG  → OG
```

The experimental SG coordinate is retained for the new OG atom. No rotamer search, bond-length correction, clash optimization, minimization, or local refinement is performed.

For downstream energetic or structural work, refine the resulting model with an appropriate molecular-modelling package.

## Multi-model structures

SASA selection is performed on the **first model** in the PDB. The selected residue identities are then applied to matching residues when the copied structure is written.

For ordinary single-model crystallographic structures this is straightforward. NMR ensembles and other multi-model structures require additional care.

## Repository layout

```text
surface-cysteine-mutator/
├── mutate_surface_cysteines.py
├── README.md
├── requirements.txt
├── LICENSE
├── CHANGELOG.md
├── .gitignore
├── .github/
│   └── workflows/
│       └── smoke-test.yml
├── docs/
│   ├── USAGE.md
│   └── GITHUB_PUBLISHING.md
└── examples/
    ├── README.md
    ├── example_input.pdb
    ├── example_surface_Cys_to_Ser.pdb
    ├── example_surface_Cys_to_Ser.fasta
    └── example_surface_Cys_to_Ser_report.tsv
```

## Reference

The cysteine maximum accessible surface area used by the script is based on the theoretical maximum-ASA scale reported by:

Tien MZ, Meyer AG, Sydykova DK, Spielman SJ, Wilke CO. *Maximum Allowed Solvent Accessibilities of Residues in Proteins.* PLoS ONE. 2013;8(11):e80635. DOI: 10.1371/journal.pone.0080635.

## License

Released under the MIT License. See [`LICENSE`](LICENSE).

# Detailed Usage Guide

## 1. Purpose

`mutate_surface_cysteines.py` screens cysteine residues in a PDB structure for solvent exposure and creates a candidate Cys→Ser mutant structure.

For each cysteine, it reports:

- chain and residue number
- absolute SASA
- relative SASA (RSA)
- apparent disulfide status
- mutation decision

## 2. Installation

### Windows

Confirm Python is available:

```powershell
py --version
```

Install Biopython:

```powershell
py -m pip install -r requirements.txt
```

### macOS / Linux

```bash
python3 --version
python3 -m pip install -r requirements.txt
```

## 3. Standard analysis

Windows:

```powershell
py mutate_surface_cysteines.py protein.pdb
```

macOS / Linux:

```bash
python3 mutate_surface_cysteines.py protein.pdb
```

## 4. Interpreting terminal output

A result may look like:

```text
Found 4 cysteine(s); mutated 2 unique residue(s).
  chain A residue 101: SASA=5.2 A^2, RSA=0.031 -> buried
  chain A residue 145: SASA=64.4 A^2, RSA=0.386 -> MUTATED
  chain A residue 198: SASA=57.9 A^2, RSA=0.347 -> MUTATED
  chain A residue 220: SASA=10.6 A^2, RSA=0.063 -> buried
```

`MUTATED` means the cysteine satisfied the RSA threshold and was not protected as an apparent disulfide.

## 5. Output files

For `protein.pdb`:

```text
protein_surface_Cys_to_Ser.pdb
protein_surface_Cys_to_Ser.fasta
protein_surface_Cys_to_Ser_report.tsv
```

The report can be opened directly in Excel or imported into Python/R.

## 6. Selecting a threshold

The default is:

```text
RSA ≥ 0.20
```

Useful exploratory settings include:

| Threshold | Practical interpretation |
|---:|---|
| 0.10 | permissive |
| 0.20 | default screening threshold |
| 0.25 | moderately conservative |
| 0.30 | conservative |
| 0.40 | strongly exposed |

These descriptions are practical labels, not universal biological categories.

Example:

```bash
python mutate_surface_cysteines.py protein.pdb --threshold 0.30
```

## 7. Apparent disulfides

The script considers two cysteines to form an apparent disulfide when their SG atoms are within **2.3 Å**.

Such cysteines are protected by default.

To override this behaviour:

```bash
python mutate_surface_cysteines.py protein.pdb --include-disulfides
```

## 8. SASA settings

Default probe radius:

```text
1.4 Å
```

Default surface points per atom:

```text
960
```

Examples:

```bash
python mutate_surface_cysteines.py protein.pdb --probe-radius 1.5
python mutate_surface_cysteines.py protein.pdb --points 2000
```

## 9. Recommended protein-engineering workflow

1. Run the default screen.
2. Open the TSV report.
3. Inspect candidate Cys residues in PyMOL, ChimeraX, Coot, or another molecular viewer.
4. Check active-site, ligand, metal, interface, and structural roles.
5. Check sequence conservation and known functional information.
6. Decide which Cys→Ser substitutions are biologically acceptable.
7. Refine/minimize the generated structural model before energetic calculations.
8. Design and experimentally test the selected construct.

## 10. Important limitation

The generated structure is **not a side-chain prediction**. The program changes residue/atom labels but retains the original sulfur coordinate for the new serine oxygen.

Treat the output PDB as a convenient starting model.

## 11. Troubleshooting

### `Biopython is required`

Install it:

```bash
python -m pip install biopython
```

or on Windows:

```powershell
py -m pip install biopython
```

### `PDB file not found`

Use the full path, quoting it if it contains spaces:

```powershell
py mutate_surface_cysteines.py "C:\My Structures\protein.pdb"
```

### `py` is not recognized

Try:

```powershell
python --version
```

and use `python` instead of `py` if that command works.

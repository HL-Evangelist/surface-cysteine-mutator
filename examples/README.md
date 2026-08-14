# Example

`example_input.pdb` is a deliberately small **synthetic coordinate file** included only to test the software workflow. It is not intended to represent a realistic folded protein or to support biological interpretation.

From the repository root, run:

```bash
python mutate_surface_cysteines.py examples/example_input.pdb --output-prefix examples/example_surface_Cys_to_Ser
```

The committed output files show what the program should produce:

```text
example_surface_Cys_to_Ser.pdb
example_surface_Cys_to_Ser.fasta
example_surface_Cys_to_Ser_report.tsv
```

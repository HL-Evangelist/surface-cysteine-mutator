# Changelog

All notable changes to this project will be documented in this file.

## 0.1.0 — 2026-08-14

Initial public release.

- Calculates residue solvent-accessible surface area (SASA) with Biopython's Shrake-Rupley implementation.
- Converts cysteine SASA to relative SASA using a maximum cysteine ASA of 167 Å².
- Selects solvent-exposed cysteines using a configurable relative-SASA threshold (default 0.20).
- Detects apparent disulfides using an SG–SG distance cutoff of 2.3 Å and protects them by default.
- Generates a Cys-to-Ser PDB model, matching FASTA sequence, and TSV analysis report.
- Supports configurable probe radius, surface sampling density, output prefix, and optional disulfide mutation.

#!/usr/bin/env python3
"""Find solvent-exposed cysteines in a PDB and mutate them to serine.

Surface exposure is estimated with Biopython's Shrake-Rupley SASA algorithm.
By default, a cysteine is considered exposed when its relative residue SASA
(absolute SASA / 167 A^2) is at least 0.20. Cysteines participating in an
apparent disulfide bond are protected unless --include-disulfides is used.

The structural mutation is intentionally simple: CYS is renamed SER and its
SG atom is renamed OG while retaining its experimental coordinate. This is a
useful starting model, but local geometry should be minimised/refined before
energetic or production use.
"""

from __future__ import annotations

import argparse
import copy
import sys
from pathlib import Path

try:
    from Bio.PDB import PDBIO, PDBParser, ShrakeRupley
    from Bio.PDB.Polypeptide import is_aa
except ImportError:
    sys.exit("Biopython is required. Install it with: py -m pip install biopython")


CYS_MAX_ASA = 167.0  # A^2; Tien et al. maximum ASA scale
AA3_TO_1 = {
    "ALA": "A", "ARG": "R", "ASN": "N", "ASP": "D", "CYS": "C",
    "GLN": "Q", "GLU": "E", "GLY": "G", "HIS": "H", "ILE": "I",
    "LEU": "L", "LYS": "K", "MET": "M", "PHE": "F", "PRO": "P",
    "SER": "S", "THR": "T", "TRP": "W", "TYR": "Y", "VAL": "V",
    "MSE": "M", "SEC": "U", "PYL": "O",
}


def residue_key(residue):
    chain = residue.get_parent()
    hetflag, number, insertion = residue.id
    return chain.id, hetflag, number, insertion


def label_from_key(key) -> str:
    chain, _hetflag, number, insertion = key
    return f"chain {chain or '_'} residue {number}{insertion.strip()}"


def find_disulfide_cysteines(model, cutoff: float = 2.3):
    cysteines = [
        residue for residue in model.get_residues()
        if residue.id[0] == " " and residue.resname == "CYS" and "SG" in residue
    ]
    bonded = set()
    for i, first in enumerate(cysteines):
        for second in cysteines[i + 1:]:
            if first["SG"] - second["SG"] <= cutoff:
                bonded.update((residue_key(first), residue_key(second)))
    return bonded


def analyse_surface_cysteines(structure, threshold: float, probe_radius: float,
                              n_points: int, include_disulfides: bool):
    model = next(structure.get_models())
    ShrakeRupley(probe_radius=probe_radius, n_points=n_points).compute(
        model, level="R"
    )
    disulfides = find_disulfide_cysteines(model)
    rows = []
    selected = set()

    for residue in model.get_residues():
        if residue.id[0] != " " or residue.resname != "CYS":
            continue
        key = residue_key(residue)
        sasa = float(getattr(residue, "sasa", 0.0))
        rsa = sasa / CYS_MAX_ASA
        in_disulfide = key in disulfides
        mutate = rsa >= threshold and (include_disulfides or not in_disulfide)
        if mutate:
            selected.add(key)
        rows.append((key, sasa, rsa, in_disulfide, mutate))
    return selected, rows


def mutate_structure(structure, selected):
    changed = []
    for model in structure:
        for chain in model:
            for residue in chain:
                key = residue_key(residue)
                if key not in selected or residue.resname != "CYS":
                    continue
                residue.resname = "SER"
                if "SG" in residue:
                    atom = residue["SG"]
                    residue.detach_child("SG")
                    atom.id = "OG"
                    atom.name = "OG"
                    atom.fullname = " OG "
                    atom.element = "O"
                    residue.add(atom)
                changed.append((model.id, key))
    return changed


def write_fasta(structure, output_path: Path, source_name: str):
    model = next(structure.get_models())
    records = []
    for chain in model:
        sequence = "".join(
            AA3_TO_1.get(residue.resname, "X")
            for residue in chain
            if residue.id[0] == " " and is_aa(residue, standard=False)
        )
        if sequence:
            chain_name = chain.id.strip() or "_"
            records.append((f"{source_name}|chain_{chain_name}|surface_Cys_to_Ser", sequence))

    with output_path.open("w", encoding="utf-8") as handle:
        for header, sequence in records:
            handle.write(f">{header}\n")
            for start in range(0, len(sequence), 80):
                handle.write(sequence[start:start + 80] + "\n")


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdb", nargs="?", help="Input PDB file (prompted if omitted)")
    parser.add_argument("--threshold", type=float, default=0.20,
                        help="Minimum relative SASA (default: 0.20)")
    parser.add_argument("--probe-radius", type=float, default=1.4,
                        help="Solvent probe radius in angstroms (default: 1.4)")
    parser.add_argument("--points", type=int, default=960,
                        help="Sphere points per atom; higher is slower/more precise (default: 960)")
    parser.add_argument("--include-disulfides", action="store_true",
                        help="Also mutate exposed cysteines in apparent disulfide bonds")
    parser.add_argument("--output-prefix", help="Output path prefix")
    return parser.parse_args()


def main():
    args = parse_args()
    raw_path = args.pdb or input("Path to the PDB file: ").strip().strip('"')
    input_path = Path(raw_path).expanduser().resolve()
    if not input_path.is_file():
        sys.exit(f"PDB file not found: {input_path}")
    if not 0.0 <= args.threshold <= 1.0:
        sys.exit("--threshold must be between 0 and 1")

    prefix = Path(args.output_prefix).expanduser() if args.output_prefix else (
        input_path.with_name(input_path.stem + "_surface_Cys_to_Ser")
    )
    pdb_output = prefix.with_suffix(".pdb")
    fasta_output = prefix.with_suffix(".fasta")
    report_output = prefix.with_name(prefix.name + "_report.tsv")
    for path in (pdb_output, fasta_output, report_output):
        path.parent.mkdir(parents=True, exist_ok=True)

    parser = PDBParser(QUIET=True)
    original = parser.get_structure(input_path.stem, str(input_path))
    selected, rows = analyse_surface_cysteines(
        original, args.threshold, args.probe_radius, args.points,
        args.include_disulfides,
    )
    mutated = copy.deepcopy(original)
    mutate_structure(mutated, selected)

    io = PDBIO()
    io.set_structure(mutated)
    io.save(str(pdb_output))
    write_fasta(mutated, fasta_output, input_path.stem)

    with report_output.open("w", encoding="utf-8") as handle:
        handle.write("chain\tresidue_number\tinsertion_code\tSASA_A2\trelative_SASA\tdisulfide\tmutated\n")
        for key, sasa, rsa, disulfide, changed in rows:
            chain, _hetflag, number, insertion = key
            handle.write(
                f"{chain or '_'}\t{number}\t{insertion.strip()}\t{sasa:.2f}\t{rsa:.3f}\t"
                f"{'yes' if disulfide else 'no'}\t{'yes' if changed else 'no'}\n"
            )

    print(f"Found {len(rows)} cysteine(s); mutated {len(selected)} unique residue(s).")
    for key, sasa, rsa, disulfide, changed in rows:
        status = "MUTATED" if changed else ("protected disulfide" if disulfide else "buried")
        print(f"  {label_from_key(key)}: SASA={sasa:.1f} A^2, RSA={rsa:.3f} -> {status}")
    print(f"Mutated PDB: {pdb_output}")
    print(f"FASTA:       {fasta_output}")
    print(f"Report:      {report_output}")


if __name__ == "__main__":
    main()

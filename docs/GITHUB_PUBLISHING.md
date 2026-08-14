# Publishing This Repository on GitHub

The repository is already arranged for GitHub. You can either upload the files in the browser or push them with Git.

## Option A — GitHub website

1. Sign in to GitHub.
2. Create a new repository.
3. Suggested repository name:

   ```text
   surface-cysteine-mutator
   ```

4. Suggested description:

   ```text
   Identify solvent-exposed cysteines in protein PDB structures and generate candidate Cys-to-Ser mutant models using SASA analysis.
   ```

5. Choose `Public` if you want the software openly accessible.
6. Because this folder already contains a README, `.gitignore`, and LICENSE, you can create the GitHub repository **empty**.
7. Open the new repository and choose **Add file → Upload files**.
8. Upload the contents of this repository folder.
9. Commit the upload.

## Option B — Git command line

Open PowerShell or a terminal inside the repository folder.

Initialize Git:

```bash
git init
```

Add all files:

```bash
git add .
```

Create the first commit:

```bash
git commit -m "Initial release of Surface Cysteine Mutator"
```

Rename the branch to `main`:

```bash
git branch -M main
```

Create an empty GitHub repository called `surface-cysteine-mutator`, then connect it:

```bash
git remote add origin https://github.com/YOUR-USERNAME/surface-cysteine-mutator.git
```

Push:

```bash
git push -u origin main
```

## Future updates

After editing the program:

```bash
git add .
git commit -m "Describe what changed"
git push
```

## Creating the first release

Once the repository is online and you are happy with it, create a GitHub release/tag named:

```text
v0.1.0
```

A suitable release title is:

```text
Surface Cysteine Mutator v0.1.0
```

Suggested release notes:

```text
Initial public release.

- Residue SASA analysis using Biopython Shrake-Rupley
- Relative SASA screening of cysteine residues
- Apparent disulfide protection
- Automatic Cys-to-Ser PDB generation
- FASTA and TSV report output
```

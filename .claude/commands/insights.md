---
description: Update the Insights cell of one notebook (or all notebooks in notebooks/) from its saved outputs, then the Insights section of lab-notebook.md
argument-hint: "[notebook name, e.g. m01_similarity]"
---

Bring the insights up to date for: **$ARGUMENTS** (empty = every notebook in `notebooks/`).

Context:

- Notebooks: !`ls notebooks/*.ipynb`
- Uncommitted notebook changes: !`git status -s notebooks/ lab-notebook.md`

## 1. Pick the notebooks

- If an argument is given, resolve it to one file in `notebooks/`: accept `m01_similarity`, `m01_similarity.ipynb` or `notebooks/m01_similarity.ipynb`. If it matches nothing, or more than one file, stop and list the notebooks.
- If no argument is given, take every `notebooks/*.ipynb` (never `.ipynb_checkpoints/`), in module order (`m01`, `m02`, ...).

## 2. Read each notebook

Read the code cells **and their saved outputs** (text outputs only; skip images and HTML blobs). Don't re-run the notebook: it streams TESSERA data. Base insights only on the outputs that are saved. If a cell has no output, or the outputs are clearly from an older version of the code (e.g. printed years or parameters differ from the code), say so in the report and don't invent numbers for it.

Use `places.py` and the sample-points table in `lab-notebook.md` to map point names to their `id` labels (`SOY_SRR`, `FOR_FS`, ...).

## 3. Update the notebook's Insights cell

Each notebook ends with a markdown cell that starts with `## Insights`. Edit that cell (create it as the last cell if missing) with the NotebookEdit tool; don't touch any other cell.

Format, as in `notebooks/m01_similarity.ipynb`:

- A first line saying how cells are numbered: counted from the top of the notebook starting at 1, all cells included, plus what the referenced cells contain.
- One block per finding: a bold one-sentence takeaway, a cell reference in italics (`*(cell 4)*`), then a short paragraph with the supporting numbers (value ranges, years, `id` labels, distances) and what it means for later modules.
- A closing `**Caveat:**` line for limits of the evidence (e.g. a single pixel per point).
- Label hypotheses as hypotheses ("possible conversion, unconfirmed").

Keep findings that the outputs still support, fix numbers and cell references that changed, drop findings the outputs no longer support, and add new ones. Check every cell reference against the current cell order.

## 4. Update `lab-notebook.md`

Edit only the `## Insights` section. Leave the sample-points table and everything else alone.

- Each notebook has its own subsection: `### Module N: <short title> (\`notebooks/<file>.ipynb\`)`, ordered by module number, followed by a one-line pointer such as "One pixel per point, 10 points, 2017–2025. Numbers and details are in the notebook."
- Its bullets are **short summaries**: one line per takeaway, bold lead phrase, then the consequence. No similarity values, cell references or per-point breakdowns: those stay in the notebook.
- The bullets must match the notebook's Insights cell: one bullet per finding (the caveat can be left out), same conclusions, same hedging.
- Bullets directly under `## Insights` that aren't tied to a notebook are general insights: leave them as they are, unless a notebook's outputs contradict one; then point that out instead of editing it.
- When all notebooks are processed and a subsection names a notebook that no longer exists, ask before removing it.

## 5. Report

For each notebook, list in one short line each: findings added, changed (and what changed) and removed, plus any stale or missing outputs. Then one line on what changed in `lab-notebook.md`. Don't commit.

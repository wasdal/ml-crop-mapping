## Freezing the version of geotessera
pip freeze | grep -i geotessera >> requirements.txt

## Installing python packages from file
pip install -r requirements.txt

## Geotessera

- geotessera info

## Jupyter (run from the repo root so notebooks can import places and lib)
PYTHONPATH=. jupyter lab

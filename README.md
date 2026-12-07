<img align="center" src="https://i.imgur.com/biG64TD.png">

[![GitHub Actions](https://github.com/jdavidrcamacho/justTESSit/actions/workflows/ci.yml/badge.svg?branch=master)](https://github.com/jdavidrcamacho/justTESSit/actions/workflows/ci.yml)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

`justTESSit` is a small Python package that predicts which TESS sectors,
cameras, and CCDs contain a named target or sky position. It combines the
official [`tess-point`](https://github.com/tessgi/tess-point) pointing model
with provisional sector dates from the
[MIT TESS observing schedule](https://tess.mit.edu/observations/).

Pointing predictions are useful for planning, but they are not a guarantee
that a target received short-cadence postage-stamp observations. Full-frame
images cover the active detector area; use the official TESS tools and MAST
products for proposal-critical or archival work.

---
## Installation

justTESSit supports Python 3.11–3.14. It is not currently published on PyPI,
so install it from the GitHub repository:

```bash
python -m pip install \
  "git+https://github.com/jdavidrcamacho/justTESSit.git"
```

For development with Poetry:

```bash
git clone git@github.com:jdavidrcamacho/justTESSit.git
cd justTESSit
poetry install
make check-all
```

---
## Usage

Checking decimal-degree coordinates is deterministic and requires no target
name lookup:

```python
from justtessit import check_coordinates

schedule = check_coordinates(84.291188, -80.469119, name="Pi Mensae")
for line in schedule:
    print(line)
```

You can resolve a common target name through the CDS Sesame service used by
Astropy:

```python
from justtessit import check_star

schedule = check_star("Pi Mensae")
```

Name resolution and the optional date lookup require internet access. If the
MIT date table is unavailable, `justTESSit` still returns the sector, camera,
and CCD predictions. Pass `savefile="schedule.txt"` to either function to save
the readable result; modern APIs do not create files by default.

For structured results without date lookup:

```python
from justtessit import find_observations

for observation in find_observations(84.291188, -80.469119):
    print(observation.sector, observation.camera, observation.ccd)
```

`checkStar` and `checkList` remain available for compatibility with version
0.2. New code should use `check_star`, `check_list`, and `check_coordinates`.

---
## Development

```bash
make fix-static       # safe lint fixes and formatting
make check-static     # formatting, lint, typing, and module docstrings
make run-tests        # unit tests with coverage
make run-examples     # offline-capable coordinate example
make run-online-example  # target-list and name-resolution example
make check-package    # validate wheel and source distribution
make check-all        # run all checks
```

GitHub Actions runs these checks on Python 3.11–3.14. Tests mock remote services,
so CI does not depend on Sesame or the MIT schedule endpoint. The explicit
online example checks five names from `examples/list_of_stars.txt`, checks
Gliese 581 individually, and saves its list result under `examples/output/`.

---
## Data provenance and limitations

- Detector placement comes from `tess-point`, the tool recommended by the
  TESS Guest Investigator program.
- Sector dates come from the official MIT table and future dates are
  provisional.
- `tess-point` itself notes that its planning pointings can change and that
  calibrated FFI WCS information should be preferred for precision archival
  work.

---
## License

Copyright 2019–2026 João Camacho. Licensed under the [MIT License](LICENSE).

---
## AI disclaimer

This project uses AI-assisted development tools. AI agents have operated
autonomously on multi-step tasks, while a human reviewed their output and
diffs, resolved conflicts, and approved merges. Final decisions and
responsibility remain with the human maintainers.

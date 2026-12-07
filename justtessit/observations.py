"""Predict which TESS sectors observe a target."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import datetime
from functools import lru_cache
from io import TextIOWrapper
from pathlib import Path
from urllib.request import urlopen

import numpy as np
from astropy.coordinates import SkyCoord
from tess_stars2px import tess_stars2px_function_entry

SECTOR_DATES_URL = "https://tess.mit.edu/wp-content/uploads/Years1-8_pointings_long.csv"


@dataclass(frozen=True)
class Observation:
    """A predicted target position on a TESS detector."""

    sector: int
    camera: int
    ccd: int
    column: float
    row: float


def find_observations(ra: float, dec: float) -> tuple[Observation, ...]:
    """Return predicted TESS detector visits for decimal-degree coordinates.

    The prediction comes from ``tess-point``. Duplicate detector rows are
    removed while preserving sector order.
    """
    if not np.isfinite(ra) or not 0.0 <= ra < 360.0:
        raise ValueError("ra must be finite and in the interval [0, 360)")
    if not np.isfinite(dec) or not -90.0 <= dec <= 90.0:
        raise ValueError("dec must be finite and in the interval [-90, 90]")

    output = tess_stars2px_function_entry([1], [ra], [dec])
    sectors, cameras, ccds, columns, rows = output[3:8]
    found: list[Observation] = []
    seen: set[tuple[int, int, int]] = set()
    for sector, camera, ccd, column, row in zip(
        sectors, cameras, ccds, columns, rows, strict=True
    ):
        key = (int(sector), int(camera), int(ccd))
        if key in seen:
            continue
        seen.add(key)
        found.append(Observation(*key, float(column), float(row)))
    return tuple(found)


@lru_cache(maxsize=1)
def _load_sector_dates() -> dict[int, tuple[str, str]]:
    """Load the latest provisional sector dates from the official MIT table."""
    try:
        response = urlopen(SECTOR_DATES_URL, timeout=10)  # noqa: S310
        with response, TextIOWrapper(response, encoding="utf-8-sig") as stream:
            rows = csv.DictReader(stream)
            return {
                int(row["Sector"]): _parse_date_range(row["Dates"])
                for row in rows
                if row.get("Sector") and row.get("Dates")
            }
    except (OSError, UnicodeError, ValueError, KeyError, csv.Error):
        return {}


def _parse_date_range(value: str) -> tuple[str, str]:
    start, end = value.strip().split("-", maxsplit=1)
    parsed = [
        datetime.strptime(item, "%m/%d/%y").date().isoformat() for item in (start, end)
    ]
    return parsed[0], parsed[1]


def _write_lines(path: str | Path, lines: np.ndarray) -> None:
    Path(path).write_text("\n".join(map(str, lines)) + "\n", encoding="utf-8")


def check_coordinates(
    ra: float,
    dec: float,
    *,
    name: str | None = None,
    savefile: str | Path | None = None,
) -> np.ndarray:
    """Return a readable TESS schedule for decimal-degree coordinates.

    Sector dates are fetched from the official MIT TESS observing table. If
    that table is temporarily unavailable, sector and detector predictions are
    still returned without dates.
    """
    label = name or f"{ra:.6f}, {dec:.6f}"
    observations = find_observations(ra, dec)
    lines = [label]
    if not observations:
        lines.append("Star not observed")
    else:
        dates = _load_sector_dates()
        for item in observations:
            line = (
                f"Observed in sector {item.sector} "
                f"(camera {item.camera}, CCD {item.ccd})"
            )
            if item.sector in dates:
                start, end = dates[item.sector]
                line += f": {start} to {end}"
            lines.append(line)
    result = np.asarray(lines, dtype=str)
    if savefile is not None:
        _write_lines(savefile, result)
    return result


def check_star(star: str, *, savefile: str | Path | None = None) -> np.ndarray:
    """Resolve a target name with Sesame and return its TESS schedule."""
    if not star.strip():
        raise ValueError("star must not be empty")
    coordinate = SkyCoord.from_name(star)
    return check_coordinates(
        float(coordinate.ra.deg),
        float(coordinate.dec.deg),
        name=star,
        savefile=savefile,
    )


def check_list(
    star_file: str | Path,
    *,
    header: int = 0,
    savefile: str | Path | None = None,
) -> np.ndarray:
    """Return schedules for target names listed one per line in a text file."""
    if header < 0:
        raise ValueError("header must be non-negative")
    lines = Path(star_file).read_text(encoding="utf-8").splitlines()[header:]
    stars = [line.strip() for line in lines if line.strip()]
    results = np.asarray(["\n".join(check_star(star)) for star in stars], dtype=str)
    if savefile is not None:
        _write_lines(savefile, results)
    return results


def checkStar(star: str, savefile: bool | str | Path = True) -> np.ndarray:
    """Compatibility wrapper for :func:`check_star`.

    New code should use the snake-case API, which does not write a file unless
    a path is explicitly supplied.
    """
    path = "star_observations.txt" if savefile is True else savefile or None
    return check_star(star, savefile=path)


def checkList(
    star_file: str | Path,
    header: int = 0,
    savefile: bool | str | Path = True,
) -> np.ndarray:
    """Compatibility wrapper for :func:`check_list`."""
    path = "star_observations.txt" if savefile is True else savefile or None
    return check_list(star_file, header=header, savefile=path)

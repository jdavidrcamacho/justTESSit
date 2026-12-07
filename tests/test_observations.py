"""Tests for TESS observability queries."""

from io import BytesIO

import numpy as np
import pytest

from justtessit import observations


POINTING_RESULT = (
    np.array([1, 1, 1]),
    np.zeros(3),
    np.zeros(3),
    np.array([1, 42, 42]),
    np.array([4, 2, 2]),
    np.array([1, 3, 3]),
    np.array([100.0, 200.0, 200.0]),
    np.array([300.0, 400.0, 400.0]),
    object(),
)


@pytest.fixture(autouse=True)
def clear_schedule_cache():
    observations._load_sector_dates.cache_clear()
    yield
    observations._load_sector_dates.cache_clear()


def test_find_observations_returns_unique_detector_visits(monkeypatch):
    monkeypatch.setattr(
        observations, "tess_stars2px_function_entry", lambda *args: POINTING_RESULT
    )

    found = observations.find_observations(84.29, -80.47)

    assert [(item.sector, item.camera, item.ccd) for item in found] == [
        (1, 4, 1),
        (42, 2, 3),
    ]
    assert found[1].column == 200.0


@pytest.mark.parametrize(
    ("ra", "dec", "message"),
    [(-1.0, 0.0, "ra"), (360.0, 0.0, "ra"), (0.0, -91.0, "dec")],
)
def test_find_observations_validates_coordinates(ra, dec, message):
    with pytest.raises(ValueError, match=message):
        observations.find_observations(ra, dec)


def test_check_coordinates_adds_official_dates(monkeypatch):
    monkeypatch.setattr(
        observations, "tess_stars2px_function_entry", lambda *args: POINTING_RESULT
    )
    monkeypatch.setattr(
        observations,
        "urlopen",
        lambda *args, **kwargs: BytesIO(
            b"Sector,Dates,Spacecraft,Camera 1,Camera 2,Camera 3,Camera 4\n"
            b"1,07/25/18-08/22/18,x,x,x,x,x\n"
            b"42,08/20/21-09/16/21,x,x,x,x,x\n"
        ),
    )

    result = observations.check_coordinates(84.29, -80.47, name="Pi Mensae")

    assert result.tolist() == [
        "Pi Mensae",
        "Observed in sector 1 (camera 4, CCD 1): 2018-07-25 to 2018-08-22",
        "Observed in sector 42 (camera 2, CCD 3): 2021-08-20 to 2021-09-16",
    ]


def test_schedule_failure_keeps_useful_sector_result(monkeypatch):
    monkeypatch.setattr(
        observations, "tess_stars2px_function_entry", lambda *args: POINTING_RESULT
    )

    def fail(*args, **kwargs):
        raise OSError

    monkeypatch.setattr(observations, "urlopen", fail)

    result = observations.check_coordinates(84.29, -80.47)

    assert result[0] == "84.290000, -80.470000"
    assert result[1] == "Observed in sector 1 (camera 4, CCD 1)"


def test_not_observed(monkeypatch):
    empty = tuple(np.array([]) for _ in range(8)) + (object(),)
    monkeypatch.setattr(
        observations, "tess_stars2px_function_entry", lambda *args: empty
    )

    assert observations.check_coordinates(0.0, 0.0, name="Target").tolist() == [
        "Target",
        "Star not observed",
    ]


def test_check_star_resolves_name(monkeypatch):
    class Coordinate:
        class RA:
            deg = 84.29

        class DEC:
            deg = -80.47

        ra = RA()
        dec = DEC()

    monkeypatch.setattr(observations.SkyCoord, "from_name", lambda name: Coordinate())
    monkeypatch.setattr(
        observations,
        "check_coordinates",
        lambda ra, dec, **kwargs: np.array([kwargs["name"]]),
    )

    assert observations.check_star("Pi Mensae").tolist() == ["Pi Mensae"]


def test_check_star_rejects_empty_name():
    with pytest.raises(ValueError, match="empty"):
        observations.check_star("  ")


def test_check_list_handles_one_name_and_writes_requested_file(monkeypatch, tmp_path):
    targets = tmp_path / "targets.txt"
    targets.write_text("header\nPi Mensae\n", encoding="utf-8")
    output = tmp_path / "schedule.txt"
    monkeypatch.setattr(
        observations,
        "check_star",
        lambda name: np.array([name, "Observed in sector 1"]),
    )

    result = observations.check_list(targets, header=1, savefile=output)

    assert result.tolist() == ["Pi Mensae\nObserved in sector 1"]
    assert output.read_text(encoding="utf-8") == "Pi Mensae\nObserved in sector 1\n"


def test_check_list_rejects_bad_header(tmp_path):
    targets = tmp_path / "targets.txt"
    targets.write_text("Pi Mensae\n", encoding="utf-8")

    with pytest.raises(ValueError, match="header"):
        observations.check_list(targets, header=-1)


def test_legacy_aliases_keep_default_output_file(monkeypatch):
    monkeypatch.setattr(
        observations,
        "check_star",
        lambda star, savefile=None: np.array([star, str(savefile)]),
    )
    monkeypatch.setattr(
        observations,
        "check_list",
        lambda star_file, header=0, savefile=None: np.array(
            [str(star_file), str(header), str(savefile)]
        ),
    )

    assert observations.checkStar("Pi Mensae").tolist() == [
        "Pi Mensae",
        "star_observations.txt",
    ]
    assert observations.checkList("targets.txt", 2, False).tolist() == [
        "targets.txt",
        "2",
        "None",
    ]

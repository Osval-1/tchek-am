import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src" / "tchekam"
IMAGING = SRC / "imaging"
SETTINGS = SRC / "settings"
ADAPTERS = {IMAGING / "serpapi.py", IMAGING / "google_vision.py"}
ALLOWED = {*ADAPTERS, IMAGING / "web.py"}
# Settings may hold provider values; only web.py and the adapters may name an adapter or host.
FORBIDDEN = re.compile(
    r"SerpApiLensProvider|imaging\.serpapi|from \.serpapi|serpapi\.com|"
    r"GoogleVisionWebDetectionProvider|imaging\.google_vision|from \.google_vision|"
    r"vision\.googleapis\.com"
)


def test_only_imaging_web_modules_know_the_providers():
    scanned = [*SRC.rglob("*.py"), *(ROOT / "evals").rglob("*.py")]
    offenders = [
        str(path.relative_to(ROOT))
        for path in scanned
        if path not in ALLOWED
        and path.parent != SETTINGS
        and FORBIDDEN.search(path.read_text(encoding="utf-8"))
    ]
    assert offenders == []


def test_inside_imaging_only_the_factory_imports_the_adapters():
    importers = [
        p.name
        for p in IMAGING.glob("*.py")
        if p not in ADAPTERS
        and re.search(r"(from \.|imaging\.)(serpapi|google_vision)", p.read_text("utf-8"))
    ]
    assert importers == ["web.py"]


def test_boundary_check_scans_real_files():
    # Guard against a path bug making the tests above pass vacuously.
    assert len(list(SRC.rglob("*.py"))) > 20
    assert all(re.search(r"class \w+Provider", p.read_text("utf-8")) for p in ADAPTERS)
    assert FORBIDDEN.search((IMAGING / "web.py").read_text(encoding="utf-8"))

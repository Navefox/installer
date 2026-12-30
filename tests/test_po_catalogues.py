import pathlib
import shutil
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent


# po-sync.py reads the JavaScript dictionaries with node, which the package
# build chroot does not have (like the other node checks here, it is skipped)
@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_catalogues_follow_the_javascript():
    before = {p: p.read_bytes() for p in (ROOT / "po").glob("*/*.po")}
    subprocess.run([sys.executable, str(ROOT / "tools" / "po-sync.py"), "export"], check=True, capture_output=True)
    after = {p: p.read_bytes() for p in (ROOT / "po").glob("*/*.po")}
    assert before == after, "run tools/po-sync.py export and commit the catalogues"


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_import_replaces_a_text_written_over_several_lines(tmp_path):
    for part in ("tools", "po", "app/firstrun/qml", "etc/calamares/branding/raye"):
        shutil.copytree(ROOT / part, tmp_path / part)
    words = tmp_path / "app/firstrun/qml/words.js"
    code = words.read_text(encoding="utf-8")
    at = code.index("\n    ru: {")
    line = code.index("\n        why: ", at)
    end = code.index("\n        copy: ", line)
    words.write_text(code[:line] + '\n        why: "one "\n             + "two "\n             + "three",' + code[end:],
                     encoding="utf-8")
    tool = [sys.executable, str(tmp_path / "tools" / "po-sync.py")]
    before = (tmp_path / "po/ru/raye-first-run.po").read_bytes()
    subprocess.run([*tool, "import"], check=True, capture_output=True)
    subprocess.run([*tool, "export"], check=True, capture_output=True)
    assert (tmp_path / "po/ru/raye-first-run.po").read_bytes() == before

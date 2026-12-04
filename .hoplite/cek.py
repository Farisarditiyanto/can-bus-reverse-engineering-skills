"""Cek repo untuk sandbox Hoplite (`scripts.check`): tiap skrip skill bisa dimuat, DBC dan JSON bawaan terbaca."""
import compileall
import json
import subprocess
import sys
from pathlib import Path

import cantools

AKAR = Path(__file__).resolve().parent.parent
SKILL = AKAR / ".claude" / "skills"


def main() -> int:
    galat = []
    if not compileall.compile_dir(str(SKILL), quiet=1):
        galat.append("galat sintaks di .claude/skills")
    # common.py = modul bersama tanpa CLI; skrip lain mengimpornya, jadi --help ikut mengujinya.
    skrip = sorted(p for p in SKILL.glob("*/scripts/*.py") if p.name != "common.py")
    for berkas in skrip:
        hasil = subprocess.run([sys.executable, str(berkas), "--help"], capture_output=True, text=True)
        if hasil.returncode:
            galat.append("%s --help keluar %d: %s" % (
                berkas.relative_to(AKAR), hasil.returncode, hasil.stderr.strip().splitlines()[-1:]))
    dbc = sorted(SKILL.rglob("*.dbc"))
    for berkas in dbc:
        try:
            cantools.database.load_file(str(berkas))
        except Exception as sebab:  # cantools melempar banyak jenis galat; semuanya = DBC rusak
            galat.append("%s: %s" % (berkas.relative_to(AKAR), sebab))
    data = sorted((AKAR / ".claude").rglob("*.json"))
    for berkas in data:
        try:
            json.loads(berkas.read_text(encoding="utf-8"))
        except ValueError as sebab:
            galat.append("%s: %s" % (berkas.relative_to(AKAR), sebab))
    for baris in galat:
        print("GAGAL:", baris)
    if not galat:
        print("OK: %d skrip CLI, %d DBC, %d JSON" % (len(skrip), len(dbc), len(data)))
    return 1 if galat else 0


if __name__ == "__main__":
    sys.exit(main())

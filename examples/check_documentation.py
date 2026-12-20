"""Exécute les exemples autonomes de la documentation locale de confiance.

Chaque exemple possède son propre espace de noms. Les fichiers générés
sont écrits dans un répertoire temporaire, supprimé à la fin.
Les sorties affichées ne sont pas comparées automatiquement.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import contextlib
import io
import os
import re
import sys
import traceback


def main():
    root = Path(__file__).resolve().parents[1]
    source = root / "docs" / "documentation.tex"
    snippets = re.findall(
        r"\\textbf\{Exemple autonome\.\}\s*"
        r"\\begin\{lstlisting\}\n(.*?)\\end\{lstlisting\}",
        source.read_text(encoding="utf-8"),
        flags=re.S,
    )
    if not snippets:
        raise RuntimeError("Aucun exemple trouvé.")

    failures = []
    previous = Path.cwd()
    sys.path.insert(0, str(root))
    try:
        for index, code in enumerate(snippets, start=1):
            with TemporaryDirectory() as directory:
                os.chdir(directory)
                try:
                    output = io.StringIO()
                    with contextlib.redirect_stdout(output):
                        exec(
                            compile(code, f"exemple_{index}", "exec"),
                            {"__name__": "__main__"},
                        )
                    print(f"{index:03d} : OK")
                except Exception:
                    failures.append(index)
                    print(f"{index:03d} : ÉCHEC")
                    traceback.print_exc()
                finally:
                    os.chdir(previous)
    finally:
        os.chdir(previous)
        sys.path.remove(str(root))

    print(f"{len(snippets) - len(failures)}/{len(snippets)} exemples exécutés sans erreur.")
    if failures:
        print("Exemples en échec :", failures)
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())

"""Hook beforeShellExecution: antes de un git commit, corren los tests del proyecto.

Si el comando (o un tramo de un comando combinado) es un `git commit`, ejecuta
`python -m pytest -q`. Si los tests fallan, el timeout interno se agota o el hook
se rompe, responde deny. Si no es un commit, allow sin correr nada.

COMANDO_TESTS de .github/workflows/gates.yml no está en el entorno local del hook.
El comando de acá está hardcodeado: hay que mantenerlo alineado a mano con CI.

Fuera de alcance: commits desde GUI/IDE sin shell, aliases de git que no digan
`commit`, scripts que adentro hagan commit (`bash release.sh`), plumbing
(`git commit-tree`), y herramientas MCP que no pasen por beforeShellExecution.

Va con failClosed: true en hooks.json. Ante error propio o timeout, niega el commit.
"""
import json
import re
import subprocess
import sys

# Alineado a COMANDO_TESTS en .github/workflows/gates.yml. Cambiar los dos juntos.
COMANDO_TESTS = ["python", "-m", "pytest", "-q"]
# Un poco bajo el timeout del hook en hooks.json (120s) para poder responder deny con JSON.
TIMEOUT_TESTS_S = 110

# Tramos de shell: ; && || | & y saltos de línea (bash y PowerShell reciente).
SEPARADORES = re.compile(r"&&|\|\||[\n;|&]")
# git [opciones globales tipo -C, -c, --git-dir] commit ...
GIT_COMMIT = re.compile(
    r"^\s*(?:sudo\s+)?git(?:\s+(?:-[Cc]\s+\S+|--(?:git-dir|work-tree|namespace)=\S+"
    r"|-[a-zA-Z]|--[a-zA-Z0-9][\w-]*=\S+|--[a-zA-Z0-9][\w-]*))*\s+commit(?![\w-])",
    re.I,
)


def responder(permiso, usuario="", agente=""):
    salida = {"permission": permiso}
    if usuario:
        salida["user_message"] = usuario
    if agente:
        salida["agent_message"] = agente
    print(json.dumps(salida, ensure_ascii=False))
    sys.exit(0)


def es_git_commit(comando):
    """True si algún tramo del comando es un git commit (variantes y combinados)."""
    for tramo in SEPARADORES.split(comando or ""):
        if GIT_COMMIT.search(tramo):
            return True
    return False


def correr_tests(cwd=None, timeout=TIMEOUT_TESTS_S):
    """Corre los tests. Devuelve (ok: bool, detalle: str)."""
    try:
        resultado = subprocess.run(
            COMANDO_TESTS,
            capture_output=True,
            text=True,
            cwd=cwd or None,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return False, f"timeout tras {timeout}s corriendo {' '.join(COMANDO_TESTS)}"
    except OSError as error:
        return False, f"no se pudo lanzar los tests ({error})"

    if resultado.returncode == 0:
        return True, ""
    cola = (resultado.stdout or "") + (resultado.stderr or "")
    resumen = cola.strip().splitlines()
    detalle = resumen[-1] if resumen else f"exit {resultado.returncode}"
    return False, detalle


def decidir(comando, cwd=None, correr=correr_tests):
    """Devuelve (permiso, motivo). `correr` es inyectable para tests."""
    if not es_git_commit(comando):
        return "allow", ""
    ok, detalle = correr(cwd)
    if ok:
        return "allow", ""
    return "deny", detalle or "los tests fallaron"


def main():
    evento = json.loads(sys.stdin.read() or "{}")
    comando = evento.get("command", "")
    permiso, motivo = decidir(comando, evento.get("cwd"))
    if permiso == "deny":
        responder(
            "deny",
            f"Hook tests_antes_commit: commit frenado ({motivo}).",
            "No hagas el commit hasta que `python -m pytest -q` pase en verde. "
            "Ese comando tiene que coincidir con COMANDO_TESTS en gates.yml.",
        )
    responder("allow")


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception as error:  # falla cerrado: ante la duda, no se commitea
        responder(
            "deny",
            f"Hook tests_antes_commit: error al evaluar ({error}).",
            "El hook de tests antes de commit falló; no hagas el commit y avisá al equipo.",
        )

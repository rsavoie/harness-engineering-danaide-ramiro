# Checklist de harness seguro

Los controles que el harness del grupo hace cumplir, y dónde está cada uno. Es la plantilla del
enunciado del TFI (§3.2): la completa el grupo, y puede sumar filas.

La columna **Dónde está** apunta a algo concreto del repo: un archivo, un hook, un paso del pipeline,
una configuración del fork. Si un control solo está escrito en el `AGENTS.md`, es una instrucción:
decirlo así en «Cómo lo resolvemos».

**Comprobado** = hay evidencia en este fork (archivo, hook, workflow o API de GitHub).
**No verificado** = instrucción de proceso, configuración fuera del repo, o ausencia de evidencia.

Los hooks solo cubren los eventos que interceptan. **No sustituyen** los niveles de permiso del
agente en Grok Build ni el aislamiento del entorno (sandbox, red, máquina).

| Control | Cómo lo resolvemos | Dónde está | Límites / pendientes |
|---|---|---|---|
| Contexto que ve el agente | **Comprobado.** Sacamos secretos del índice de Cursor y negamos lecturas sensibles en `beforeReadFile`. | `.cursorignore`; `.cursor/hooks/contexto.py` (`failClosed`) en `.cursor/hooks.json` | Solo aplica a lecturas que pasan por ese evento. No cubre todo path sensible ni lo que entre por otros canales. |
| Secretos fuera del repo | **Comprobado.** `.env` fuera de git; deny si el comando de terminal menciona `.env`; gitleaks en CI; ignore + hook de lectura como complemento. | `.gitignore`; `.cursor/hooks/comandos.py`; job `secretos` en `.github/workflows/gates.yml`; `.cursorignore` / `contexto.py` | `secrets/` está en `.cursorignore` pero no en `.gitignore` (se podría versionar si alguien lo agrega). Gitleaks no garantiza encontrar todos los secretos. No verificado: check obligatorio para mergear. |
| Datos personales y redacción | **No verificado como control automático.** Solo hay instrucción de usar datos sintéticos. | `README.md` (instrucción) | Sin hook, gate, regla ni `AGENTS.md` que lo haga cumplir. Pendiente. |
| Aislamiento de repositorio y entorno | **Parcial.** El grupo trabaja en su fork (proceso). El repo del fork es público. | Fork en GitHub (`rsavoie/harness-engineering-danaide-ramiro`); `README.md` | **No verificado** en el repo: sandbox, red, aislamiento de máquina ni políticas de entorno del agente. Los hooks no sustituyen ese aislamiento. `docs/gitlab-ci.md` existe; no hay `.gitlab-ci.yml` en el árbol. |
| Niveles de permiso del agente | **Comprobado (hooks).** Carriles deny/ask/allow en terminal, deny en lecturas sensibles, Write acotado a ramas MDA-n con spec, tests antes de `git commit` (forma corta `git`/`git.exe`, wrappers `cmd`/`bash`/`powershell`, matcher case-insensitive; pytest desde la raíz del repo). Los casos probados no garantizan detectar todas las formas de ejecutar un commit. | `.cursor/hooks.json` + `comandos.py`, `contexto.py`, `spec_primero.py`, `tests_antes_commit.py` | Los permisos nativos de Grok Build (aprobar tools, sandbox, red) **no están versionados** aquí: no verificados. Los hooks no los sustituyen. `spec_primero` falla abierto y solo mira `Write`: en la rama `gates` bloqueó crear `test_hook_temporal.py` por Write, pero el mismo archivo se creó por shell (`Set-Content`). `tests_antes_commit` no cubre: Git por ruta absoluta/entrecomillada; prefijos de variables (`VAR=valor git …`); opciones de `sudo` distintas de `sudo git`; aliases; GUI/IDE sin shell; scripts que commitean por dentro; plumbing (`commit-tree`); ofuscación por otro intérprete; MCP fuera de `beforeShellExecution`. |
| Revisión humana antes del merge | **Parcial.** Proceso: PR al `main` del fork y revisión de otro integrante. Hook: deny push a main/force; ask en otros push. | `README.md`; `.cursor/hooks/comandos.py` | **No verificado / ausente:** `main` sin branch protection (API GitHub: Branch not protected); rulesets vacíos. El merge sin review no está forzado. |
| Hooks y gates en CI | **Comprobado.** Hooks locales + workflow `gates` (trazabilidad, eval, gitleaks, tests y lint). Hook propio: `python -m pytest -q` antes de `git commit` (failClosed). Actions del fork habilitadas. | `.cursor/hooks/*`; `.github/workflows/gates.yml`; ensayo en vivo (dry-run verde → allow; dry-run con test temporal → deny) | `COMANDO_TESTS` del CI y el comando del hook van alineados a mano. Límites residuales de `tests_antes_commit` (rutas absolutas, prefijos `VAR=`, opciones de `sudo`, aliases, GUI, scripts opacos, plumbing, MCP, etc.): ver fila de permisos; los casos probados no cubren todas las invocaciones. Bypass de `spec_primero` por shell (arriba). No verificado: required checks para mergear. El workflow vive en la rama `gates` hasta mergear a `main`. |
| Eval de la calidad del trabajo del agente | **Comprobado (pieza).** Rúbrica determinista de forma de specs (ids, EARS, secciones, stack) con umbral en CI. | `evals/eval_spec.py` (`UMBRAL = 70`); job `eval-spec` en `gates.yml`; `evals/tests/` | Mide forma, no calidad de fondo. No reemplaza review humana. En este HEAD no hay `specs/*/spec.md` que evaluar. |

La lente de la ISO/IEC 42001 ayuda a ordenar los controles. El checklist es de buenas prácticas:
queda fuera la política de IA o la auditoría.

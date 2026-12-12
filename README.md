# Mesa de Ayuda

Una API para gestionar tickets de soporte con SLA y escalamiento. Este repo arranca vacío: lo
construimos entre todos, de a una fase por vez, trabajando con un agente de código.

## Input de los stakeholders

- Lucía, de ingeniería, quiere un servicio confiable sobre un stack popular y fácil de mantener:
  Python con FastAPI, PostgreSQL como base de datos, pruebas con pytest y todo corriendo con Docker
  Compose.
- Martín, de producto, tiene un conjunto de funcionalidades sobre tickets: crearlos (cliente,
  categoría, prioridad, descripción), asignarlos, responderlos, escalarlos de nivel (1, 2 y 3) y
  cerrarlos. Cada prioridad tiene un SLA de primera respuesta y de resolución; cuando un SLA se
  vence, el ticket se marca y se escala.
- Sofía, de operaciones, quiere ver cómo viene el trabajo: tickets abiertos por nivel y
  cumplimiento de SLA.

## Historias cargadas en Jira

Martín ya cargó estas historias. Las claves son las de Jira; el número no es el orden de trabajo.

- **MDA-1** Crear y consultar tickets.
- **MDA-2** Asignar y responder tickets.
- **MDA-3** Cerrar tickets.
- **MDA-4** SLA por prioridad: vencimientos de primera respuesta y de resolución.
- **MDA-5** Escalar de nivel (1, 2 y 3).
- **MDA-6** SLA vencido: marcar el ticket y escalarlo.
- **MDA-7** Reportes para operaciones: abiertos por nivel y cumplimiento de SLA.

## Cómo arranca cada grupo

Cada grupo trabaja en su propio fork de este repo. Este repo queda con el punto de partida y para
las demos de clase.

1. Un integrante hace el fork con el nombre `harness-engineering-danaide-grupo-NN` (por ejemplo,
   `harness-engineering-danaide-grupo-03`, con el número del Sheet de grupos) y suma al resto del
   grupo como colaboradores (Settings, Collaborators).
2. Cada integrante clona el fork: `git clone https://github.com/<usuario>/harness-engineering-danaide-grupo-NN.git`.
3. Una rama por fase, con la clave de la historia en el nombre: `git switch -c MDA-1-tickets`.
4. El PR va al `main` **del fork**. Al abrirlo, GitHub propone como destino este repo: cambiar
   "base repository" por el fork del grupo.
5. Otro integrante revisa el PR y el grupo lo mergea. Ese merge cierra la fase.
6. El link del fork va en la columna **Fork (GitHub)** del Sheet de grupos.

Para los gates en CI, habilitar las Actions en la pestaña **Actions** del fork: GitHub las deja
apagadas en los forks. Si este README cambia después de hacer el fork, el botón **Sync fork** trae
los cambios.

**¿El grupo no llegó con su spec 001?** La rama `referencia/clase-01` trae constitución, setlist y
spec 001, sin código. Un fork hecho solo con `main` (la opción que GitHub deja tildada) no la tiene,
y **Sync fork** tampoco la trae. Para arrancar MDA-1 desde ahí:

```bash
git remote add upstream https://github.com/deployr-ai/harness-engineering-danaide.git
git fetch upstream referencia/clase-01
git switch -c MDA-1-tickets upstream/referencia/clase-01
```

Antes de la clase 3, el grupo reescribe la constitución con su propia entrevista.

## Kit de harness (clase 3)

La rama `referencia/clase-03` trae piezas de harness para Cursor, para adaptar al repo de cada grupo.
No trae `AGENTS.md`: ese lo escribe cada grupo.

| Pieza | Archivo | Qué hace |
|---|---|---|
| Skill `siguiente-fase` | `.cursor/skills/siguiente-fase/SKILL.md` | Toma la primera fase sin marcar del backlog, crea la rama, entrevista y escribe el spec |
| Skill `cerrar-fase` | `.cursor/skills/cerrar-fase/SKILL.md` | Chequea un test por criterio, marca el backlog, arma el PR y propone el replanning |
| Subagente `revisor` | `.cursor/agents/revisor.md` | Segunda escucha: compara la rama con el spec y la constitución, sin editar |
| Hook `spec_primero` | `.cursor/hooks.json` y `.cursor/hooks/spec_primero.py` | Frena la edición de código fuera de la rama de una fase o sin su spec |
| MCP de GitHub | `docs/mcp-github.md` | El agente lee las historias `MDA-n` desde los issues, en solo lectura |

Para traerlo al fork, en una rama nueva `harness`:

```bash
git switch -c harness
git remote add upstream https://github.com/deployr-ai/harness-engineering-danaide.git  # si no está
git fetch upstream referencia/clase-03
git checkout upstream/referencia/clase-03 -- .cursor docs/mcp-github.md
```

En el chat de Cursor, las skills se llaman con `/siguiente-fase` y `/cerrar-fase`, y el revisor con
«usá el subagente revisor sobre esta rama». El hook necesita `python` en el PATH (en macOS puede ser
`python3`: cambiarlo en `.cursor/hooks.json`). Si algo no carga, revisar en Cursor el panel Customize
(Skills, Subagents, Hooks y su Execution Log).

## Kit de verificación y harness seguro (clase 4)

La rama `referencia/clase-04` trae los gates en CI (trazabilidad, eval de los specs, secretos, tests
y lint), hooks de harness seguro (`comandos`, `contexto` y el propio del grupo `tests_antes_commit`)
y el checklist de harness seguro (el grupo lo completa). Trae solo lo de la clase 4: no pisa el
`AGENTS.md` ni la constitución del grupo. El detalle, en `docs/kit-clase-04.md` de esa rama.

Para traerlo al fork, en una rama nueva `gates` que sale de `main`:

```bash
git switch main
git pull
git remote add upstream https://github.com/deployr-ai/harness-engineering-danaide.git  # si no está
git fetch upstream referencia/clase-04
git switch -c gates
git checkout upstream/referencia/clase-04 -- .github gates evals .cursor .cursorignore docs
```

Después, habilitar las Actions en la pestaña **Actions** del fork y abrir el PR de `gates` al `main`
del fork. Un gate en rojo es un hallazgo, no un error del kit.

## Cómo trabajamos

- `constitution.md`: los acuerdos del proyecto. Cambian poco y con acuerdo del equipo.
- `specs/backlog.md`: el orden de los temas. Fases chicas, en orden de implementación, cada una con
  su historia `MDA-n`. El orden y el tamaño de las fases los decide el equipo. Se revisa entre fase
  y fase.
- `specs/NNN-<tema>/spec.md`: el spec de cada fase, antes de escribir código.

Todos los datos del proyecto son sintéticos: no uses datos reales de personas ni de sistemas.

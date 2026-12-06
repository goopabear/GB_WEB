# Note: setuptools package discovery

**The key idea:** setuptools only gets confused about *top-level* directories. Once
it knows the top-level package, it recurses into **all** subfolders automatically.
So the number of subfolders doesn't matter — only how many things sit at the repo root.

## Example

```
GB_WEB/
├── backend/
│   ├── __init__.py
│   ├── auth/
│   │   ├── __init__.py
│   │   └── jwt.py
│   ├── db/
│   │   ├── __init__.py
│   │   └── models.py
│   ├── payments/
│   │   ├── __init__.py
│   │   └── stripe.py
│   └── routers/
│       ├── __init__.py
│       └── frontend.py
├── frontend/index.html
├── tests/
└── pyproject.toml
```

If `backend/` is a **single package** (has its own `__init__.py` at the top),
auto-discovery works cleanly. setuptools sees one top-level package, `backend`, and
pulls in every subpackage recursively — `backend.auth`, `backend.db`,
`backend.payments`, `backend.routers` — no matter how deep or how many. Nothing extra
to write; `pip install -e .` just works. Imports become `from backend.auth import jwt`,
and uvicorn runs `backend.main:app`.

So "many subfolders of different functionality" is the **easy** case — as long as
they're all under one top-level package. The earlier breakage happened only because
`backend`, `routers`, and `frontend` were three siblings at the root.

## Configuring it (depends on layout)

**1. One top-level package** — zero config. Cleanest for an app:

```toml
# nothing required; auto-discovery finds `backend` and all its subpackages
```

**2. Several root-level dirs on purpose** — declare them with the `find` directive:

```toml
[tool.setuptools.packages.find]
include = ["backend*", "routers*"]   # the * also grabs subpackages
exclude = ["tests*", "frontend*"]
```

The trailing `*` is what makes it recurse: `backend*` matches `backend`,
`backend.auth`, `backend.db`, etc. `include`/`exclude` work on dotted package names.

**3. src-layout** — move everything under `src/`:

```
src/backend/auth/... etc.
```

```toml
[tool.setuptools.packages.find]
where = ["src"]
```

Sidesteps the root-ambiguity problem permanently — the only thing at the discovery
root is your package. It's the library convention, and it also stops accidental
imports of un-installed code during tests. Slight overkill for a personal web app,
but the most robust.

## Rule of thumb

- Nest all Python code under **one** top-level package → no config, scales to any
  number of subfolders.
- Multiple top-level code dirs → spell it out with `packages.find` (`include`/`exclude` + `*`).
- Static/data dirs like `frontend/` → keep them **outside** your package, or declare
  them as package-data; don't let them sit at the root looking like packages.

**Takeaway for this project:** consolidating into a single `backend/` (or `app/`)
package is the move if it's going to grow — it turns the whole discovery question
into a non-issue.

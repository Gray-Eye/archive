# M2 Decision Tree: Config & CLI

## Q1: Config framework?

```
Q: Which config framework to use?
├─ A: pydantic-settings (chosen)
│   └─ → Type-safe, env file support, auto-validation, frozen models
└─ B: YAML + manual loading
    └─ → Less type safety, manual parsing, RCE risk with yaml.load
```

## Q2: CLI framework?

```
Q: Which CLI framework to use?
├─ A: Typer + Rich (chosen)
│   └─ → Modern, well-typed, built-in help/version, Rich tables
├─ B: argparse
│   └─ → Built-in, verbose, no type checking
└─ C: click
    └─ → Good but Typer wraps it with type annotations
```

## Q3: Board credentials storage?

```
Q: How to store board credentials?
├─ A: BOARD_{NAME}_{FIELD} env vars (chosen)
│   └─ → Simple, extends to new boards, no file config needed
├─ B: YAML config file
│   └─ → More structure, but extra file to manage
└─ C: Encrypted credential store
    └─ → Overkill for single-user local app
```

## Q4: DB path resolution?

```
Q: How to resolve the database path?
├─ A: Computed property from data_dir (chosen)
│   └─ → Always consistent, no sync issues
├─ B: Stored in DB as field
│   └─ → Circular dependency, extra complexity
└─ C: Hardcoded constant
    └─ → Not customizable, breaks with JOB_FINDER_DATA_DIR
```

## Q5: Immutability?

```
Q: Should Settings be immutable?
├─ A: frozen=True (chosen)
│   └─ → Project rule, enables hashability, prevents accidental mutation
└─ B: Mutable (default pydantic)
    └─ → More flexible but violates immutability convention
```

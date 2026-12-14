# ieee7007

A Python library for building and querying knowledge bases on the **IEEE 7007-2021** ontologies
(*Ontological Standard for Ethically Driven Robotics and Automation Systems*, ERAS). It bundles
the standard's machine-readable ontologies and wraps [Owlready2](https://owlready2.readthedocs.io/)
with a small API to create individuals, relate them, save and reload them, query them and run a
reasoner.

Bundled ontologies, each importing the previous one:

| Ontology | IRI | Contents |
|---|---|---|
| TLO — Top-Level Ontology | `https://w3id.org/ieee7007/tlo` | agents, actions, plans, situations |
| NEP — Norms and Ethical Principles | `https://w3id.org/ieee7007/nep` | norms, obligations, robots, plans, norm states |
| EVM — Ethical Violation Management | `https://w3id.org/ieee7007/evm` | violations, monitors, causation, responsibility |

The library only exposes the classes and properties that exist in these files, through the
`IEEE7007Classes` and `IEEE7007Properties` enums.

## Installation

Requires Python ≥ 3.12. The library is not on PyPI; install it from GitHub, preferably at a tag:

```bash
pip install "ieee7007 @ git+https://github.com/hugocpolos/ieee7007.git@v0.3.1"
```

The only dependency is `owlready2`. Optional extras:

| Extra | Adds | Needs |
|---|---|---|
| `plot` | `OntologyNavigator.plot*` (networkx, matplotlib, pygraphviz) | system graphviz headers (`sudo apt install libgraphviz-dev`) |
| `test` | pytest | |
| `lint` | ruff, pycodestyle (pinned) | |

```bash
pip install "ieee7007[plot] @ git+https://github.com/hugocpolos/ieee7007.git@v0.3.1"
```

Reasoning (`Evm.reasoning()`) runs HermiT, which Owlready2 ships, but it needs a **Java runtime**
on the `PATH` (e.g. `sudo apt install default-jre`).

### From a clone (development)

```bash
git clone https://github.com/hugocpolos/ieee7007.git
cd ieee7007
pip install -e ".[test,lint]"
pytest                    # tests
ruff check . && pycodestyle .   # static checks, as in CI
```

## Usage guide

### Core ideas

- **`Evm`** is the entry point. It loads EVM together with NEP and TLO into its own Owlready2
  world. Nothing is downloaded, and nothing depends on where the package is installed.
- Your individuals go into a separate **individuals ontology** that imports the standard by IRI.
  Give it an IRI with `Evm(individuals_iri="https://example.org/my-scenario")`; otherwise it gets
  a fresh `urn:uuid:` IRI.
- **Terms** are named `https://w3id.org/ieee7007/{tlo,nep,evm}#<name>`, for example `nep#Robot`
  or `evm#observes`. In Python, use the enums: member names keep their ontology prefix
  (`IEEE7007Classes.nepRobot`, `IEEE7007Properties.evmObserves`), and their values are the local
  names (`"Robot"`, `"observes"`).
- **Saving** writes only your individuals ontology, as N-Triples, with no filesystem paths. The
  file loads on any machine with this library.

### API at a glance

| Call | What it does |
|---|---|
| `Evm(individuals_file=None, individuals_iri=None)` | new knowledge base, or continue from a saved file |
| `evm.new_individual(cls, name)` | create an individual of an `IEEE7007Classes` member |
| `evm.new_property(prop, source, target)` | relate two individuals (objects or names); a functional property such as `state` is replaced, any other is appended |
| `evm.load_individuals_from_file(path)` / `load_individuals_from_files(paths)` | load individuals and relations from CSV |
| `evm.save_to_file(path)` | save the individuals ontology (N-Triples) |
| `evm.import_individuals_file(path)` | import another saved file, read-only, to link to its individuals |
| `evm.reasoning(verbose=False)` | run HermiT over the world, inferring property values |
| `evm.nav` | an `OntologyNavigator` for queries (see below) |
| `evm.ontology()` / `evm.schema()` / `evm.world()` | the underlying Owlready2 individuals ontology, bundled EVM ontology and world |

## Examples

### 1. Build a scenario and save it

A robot under an obligation to keep silent, a monitor that observes it, and a violation of that
obligation:

```python
from ieee7007 import Evm
from ieee7007.types import IEEE7007Classes as C, IEEE7007Properties as P

evm = Evm(individuals_iri="https://example.org/quiet-robot")

robot = evm.new_individual(C.nepRobot, "robot")
monitor = evm.new_individual(C.evmEthicalBehaviorMonitor, "monitor")
silence = evm.new_individual(C.nepObligation, "keep_silent")
noise = evm.new_individual(C.evmNormViolation, "made_noise")

evm.new_property(P.evmObserves, monitor, robot)
evm.new_property(P.evmIsViolationOf, noise, silence)

# Individuals can also be given by name, including the standard's own
# enumeration individuals such as the norm states.
evm.new_property(P.nepState, "keep_silent", "activated")
evm.new_property(P.nepState, "keep_silent", "violated")  # functional: replaces 'activated'

print(silence.state)  # nep.violated
print(robot.iri)      # https://example.org/quiet-robot#robot

evm.save_to_file("quiet-robot.nt")
```

### 2. Load a saved file and query it

```python
from ieee7007 import Evm

evm = Evm("quiet-robot.nt")  # same as Evm(individuals_file="quiet-robot.nt")

# Your own individuals (the navigator also sees the standard's 15 enumeration individuals)
print(sorted(i.name for i in evm.ontology().individuals()))
# ['keep_silent', 'made_noise', 'monitor', 'robot']

monitor = evm.nav.get_individual_by_name("monitor")
for rel in evm.nav.get_all_properties_relations_of_an_individual(monitor):
    print(rel.prop.name, rel.source.name, rel.target.name)
# observes monitor robot
```

New individuals added after loading go into the same ontology, so saving again extends the file.

### 3. Load individuals from CSV

One row per individual (`Class,name`) or relation (`property,source,target`), using local names:

```csv
Robot,robot
Norm,make_silence
EthicalBehaviorMonitor,monitor
NormViolation,make_sound
observes,monitor,robot
is_violation_of,make_sound,make_silence
```

```python
from ieee7007 import Evm

evm = Evm()
evm.load_individuals_from_file("example_data/individuals.csv")
evm.save_to_file("individuals.nt")
```

Pre-0.3.0 prefixed names (`nepRobot`, `nepis_implemented_by`) are still accepted. An invalid file
raises `ieee7007.instances_loader.InvalidOntologyCSVFile`. The same as a command-line tool:

```bash
python examples/7007_loader.py example_data/individuals.csv -o individuals.nt
```

### 4. Run the reasoner

```python
evm.reasoning()  # HermiT; needs Java
```

An inconsistent knowledge base raises `owlready2.OwlReadyInconsistentOntologyError`.

### 5. Use Owlready2 directly

Everything is a plain Owlready2 object, so its full API is available:

```python
nep = evm.world().get_namespace("https://w3id.org/ieee7007/nep#")
print(list(nep.Robot.instances()))

print(evm.schema().base_iri)  # https://w3id.org/ieee7007/evm#
```

## Versions

Releases are git tags (`v0.3.1` is current); the version is in `pyproject.toml`. Changing the
bundled `.owl` files is a breaking change and bumps the version. Since `v0.3.0`, terms use the
`https://w3id.org/ieee7007/` IRIs and their local names carry no ontology prefix, except the 7 that
would clash (`tloAgent`/`nepAgent`, `tloSituation`/`nepSituation`, and the three
`*EnumDataTypes`).

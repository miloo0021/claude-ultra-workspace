# TaskFlow CLI

A small Python command-line task manager that stores tasks locally in SQLite.

## Install

```bash
python -m pip install -e .
```

## Usage

```bash
taskflow add "Build a new project"
taskflow list
taskflow done 1
taskflow delete 1
```

## Test

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```
Public workspace for Claude Ultra projects

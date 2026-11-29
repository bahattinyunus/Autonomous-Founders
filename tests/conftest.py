import importlib.util
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def _load(name: str, relative: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="session")
def sentinel():
    return _load("edge_sentinel", "projects/edge-sentinel/main.py")


@pytest.fixture(scope="session")
def akinci():
    return _load("siber_akinci", "projects/siber-akinci/agent.py")


@pytest.fixture(scope="session")
def qopt():
    return _load("q_optimize", "projects/q-optimize/optimizer.py")


@pytest.fixture(scope="session")
def scanner():
    return _load("opportunity_scanner", "scripts/opportunity_scanner.py")

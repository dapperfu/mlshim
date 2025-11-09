"""Parametrized tests for mlshim."""
import pytest

from mlshim import Matlab
from mlshim.utils import get_versions

versions = get_versions()


@pytest.mark.parametrize("version", get_versions())
def xtest_all_versions_launch(version: str) -> None:
    """Test launching MATLAB with all versions (disabled)."""
    matlab = Matlab(version=version)
    matlab.run(scripts=[f"disp('Hello World: {version}');"])


@pytest.mark.parametrize("version", get_versions())
def test_all_versions_bench(version: str) -> None:
    """Test running MATLAB bench command with all versions."""
    matlab = Matlab(version=version)
    matlab.run(scripts=["bench;"])

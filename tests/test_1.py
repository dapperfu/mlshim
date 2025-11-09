"""Test cases for mlshim."""
from mlshim import Matlab
from mlshim.utils import get_versions


def test_3() -> None:
    """Test basic MATLAB instance creation."""
    Matlab()


def test_4_versions() -> None:
    """Test MATLAB instance creation with different versions."""
    versions = get_versions()
    for version in versions:
        matlab = Matlab(version=version)
        assert matlab.version == version


def test_4_run() -> None:
    """Test running MATLAB scripts with different versions."""
    versions = get_versions()
    for version in versions:
        matlab = Matlab(version=version)
        matlab.run(scripts=[f"disp('Hello World: {version}');"])

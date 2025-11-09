"""Top-level package for mlshim."""
from ._version import get_versions

__version__: str = get_versions()["version"]
del get_versions

from .matlab import Matlab

__all__ = ["Matlab", "__version__"]

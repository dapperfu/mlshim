"""Utility functions for mlshim."""
import ctypes
import glob
import os
from ctypes import wintypes
from functools import wraps
from typing import Callable, TypeVar

from mlshim.consts import _APPDATA, _HERE

_GetShortPathNameW = ctypes.windll.kernel32.GetShortPathNameW
_GetShortPathNameW.argtypes = [
    wintypes.LPCWSTR,
    wintypes.LPWSTR,
    wintypes.DWORD,
]
_GetShortPathNameW.restype = wintypes.DWORD

T = TypeVar("T")


def clean_log(log_path: str) -> None:
    """Clean log file (placeholder function).

    Parameters
    ----------
    log_path : str
        Path to log file to clean.
    """
    pass


def abs_short_path(f: Callable[..., str]) -> Callable[..., str]:
    """Wrapper to return absolute short path for Windows.

    Returns a short Windows path if the path exists.
    Returns absolute path otherwise.

    Parameters
    ----------
    f : callable
        Function that returns a path string.

    Returns
    -------
    callable
        Wrapped function that returns short path on Windows.
    """

    @wraps(f)
    def wrapper(*args: object, **kwargs: object) -> str:
        # Get a path from the function
        path = f(*args, **kwargs)
        # Get the absolute path.
        path = os.path.abspath(path)
        # If the path exists (short path doesn't exist otherwise)
        if os.path.exists(path):
            path = short_path(path)
        # Return Windows-ified path.
        return path

    return wrapper


def short_path(long_name: str) -> str:
    """Get the short path name of a given long path.

    Parameters
    ----------
    long_name : str
        Long Windows path name.

    Returns
    -------
    str
        Short Windows path name.

    References
    ----------
    http://stackoverflow.com/a/23598461/200291
    """
    output_buf_size = 0
    while True:
        output_buf = ctypes.create_unicode_buffer(output_buf_size)
        needed = _GetShortPathNameW(long_name, output_buf, output_buf_size)
        if output_buf_size >= needed:
            return output_buf.value
        else:
            output_buf_size = needed


def get_licenses(
    matlab_version: str | None = None, root: str | None = None
) -> list[str] | None:
    """Return all licenses for the current user.

    Parameters
    ----------
    matlab_version : str, optional
        MATLAB version string (e.g., "R2019a"). If None, uses latest version.
        Default is None.
    root : str, optional
        Root directory for license files. If None, uses default location.
        Default is None.

    Returns
    -------
    list of str or None
        List of license file paths, or None if APPDATA is not available.
    """
    if root is None:
        if _APPDATA is None:
            return None
        if matlab_version is None:
            matlab_version = get_versions()[-1]
        root = os.path.join(
            _APPDATA, "MathWorks", "MATLAB", f"{matlab_version}_licenses"
        )
    license_files = glob.glob(os.path.join(root, "*.lic"))
    return license_files


def get_templates() -> list[str]:
    """Return all templates in the templates directory.

    Returns
    -------
    list of str
        List of template filenames.
    """
    templates = glob.glob(os.path.join(_HERE, "templates", "*.m"))
    templates = [os.path.basename(path) for path in templates]
    return templates


def get_versions(root: str | None = None) -> list[str]:
    """Return all versions of MATLAB installed in a given folder.

    Parameters
    ----------
    root : str, optional
        Root directory containing MATLAB installations. If None, uses
        default from constants. Default is None.

    Returns
    -------
    list of str
        Sorted list of MATLAB version strings found.
    """
    if root is None:
        from .consts import _MATLAB_BASE as root

    vers: list[str] = []
    for ver in os.listdir(root):
        if os.path.exists(os.path.join(root, ver, "bin", "matlab.exe")):
            vers.append(ver)
    vers.sort()
    return vers

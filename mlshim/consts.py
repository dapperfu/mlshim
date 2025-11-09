"""Constants for mlshim module.

Created on Thu Nov  9 13:00:33 2017
"""
import os
_SLEEP_TIME: int = 10  # seconds
_START_TIMEOUT: int = 180  # seconds
_MATLAB_TIMEOUT: int = int(os.environ.get("MATLAB_TIMEOUT", "600"))

_MATLAB_DEFAULT: str = os.path.join(os.getenv("ProgramW6432", ""), "MATLAB")
_MATLAB_BASE: str = os.environ.get("MATLAB_BASE", _MATLAB_DEFAULT)
_HERE: str = os.path.dirname(os.path.abspath(__file__))
_APPDATA: str | None = os.environ.get("APPDATA", None)

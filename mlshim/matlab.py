"""MATLAB execution interface using Jinja2 templates."""
import logging
import os
import time
import uuid
from datetime import datetime
from subprocess import Popen
from typing import TYPE_CHECKING, Any

from jinja2 import Environment, FileSystemLoader, Template

if TYPE_CHECKING:
    pass  # Popen imported above for runtime

from .consts import (
    _HERE,
    _MATLAB_BASE,
    _MATLAB_TIMEOUT,
    _SLEEP_TIME,
    _START_TIMEOUT,
)
from .utils import abs_short_path, get_versions

if not os.path.exists(_MATLAB_BASE):
    raise FileNotFoundError(_MATLAB_BASE)

logger = logging.getLogger(__name__)


class Matlab:
    """Interface for executing MATLAB scripts through Python.

    This class provides a way to run MATLAB scripts in a controlled
    environment with isolated preferences and logging.

    Parameters
    ----------
    working_directory : str, optional
        Directory to put run script and log file in.
        Default is current working directory.
    start_directory : str, optional
        MATLAB start directory. If None, uses working_directory.
        Default is None.
    template : str, optional
        Jinja2 template name to render. Default is None.
    version : str, optional
        MATLAB version to use (e.g., "R2014b", "R2016a", "R2017b").
        If None, uses latest version found. Default is None.
    timeout : int or bool, optional
        Timeout in seconds for MATLAB execution. If False or None,
        no timeout is enforced. Default is 600.
    threaded : bool, optional
        Whether to use single computational thread. Default is True.

    Attributes
    ----------
    uuid : uuid.UUID
        Unique identifier for this MATLAB instance.
    template : str, optional
        Template name for script generation.
    timeout : int, bool, or None
        Execution timeout in seconds.
    version : str
        MATLAB version string.
    working_directory : str
        Working directory for scripts and logs.
    start_directory : str
        MATLAB start directory.
    pref_dir : str
        MATLAB preferences directory.
    threaded : bool
        Whether single computational thread is used.
    """

    def __init__(
        self,
        *args: Any,
        working_directory: str = os.path.abspath(os.curdir),
        start_directory: str | None = None,
        template: str | None = None,
        version: str | None = None,
        timeout: int | bool | None = _MATLAB_TIMEOUT,
        threaded: bool = True,
    ) -> None:
        """Initialize MATLAB interface instance."""
        # No ambiguous calls.
        assert len(args) == 0
        # Instance UUID.
        self.uuid: uuid.UUID = uuid.uuid4()

        # Matlab script template
        self.template: str | None = template
        # Timeout
        self.timeout: int | bool | None = timeout
        self.threaded: bool = threaded

        # Assign version
        if version is None:
            # Get all MATLAB® versions in the given root.
            vers = get_versions()
            if not vers:
                raise RuntimeError("No MATLAB versions found")
            self.version: str = vers[-1]
        else:
            self.version = version

        # Verify that the executable exists given the root & version. Otherwise
        # raise error.
        if not os.path.exists(self.exe):
            raise FileNotFoundError(self.exe)

        self.working_directory: str = os.path.abspath(working_directory)

        # Matlab start directory.
        if start_directory is None:
            self.start_directory: str = self.working_directory
        else:
            self.start_directory = start_directory

        self.pref_dir: str = os.path.join(
            self.working_directory, f"prefdir_{self._uuid}"
        )

        loader_directories: list[str] = [
            os.path.join(_HERE, "templates"),
            os.curdir,
        ]
        self._env: Environment = Environment(
            loader=FileSystemLoader(loader_directories), trim_blocks=True
        )

    def __repr__(self) -> str:
        """Return string representation of MATLAB instance."""
        return (
            f"Matlab<{self.version}, '{self.working_directory}', {self.uuid}>"
        )

    @property
    def cmd(self) -> list[str]:
        """Get MATLAB command array for subprocess execution.

        Returns
        -------
        list of str
            Command array with MATLAB executable and arguments.
        """
        cmd_array: list[str] = [
            self.exe,
            "-logfile",
            self.log_file,
            "-r",
            f"run('{self.run_script}');",
        ]
        if self.threaded:
            cmd_array.append("-singleCompThread")

        return cmd_array

    @property
    def _uuid(self) -> str:
        """Get UUID as string without hyphens.

        Returns
        -------
        str
            UUID string without hyphens.
        """
        return str(self.uuid).replace("-", "")

    @property
    @abs_short_path
    def log_file(self) -> str:
        """Get path to MATLAB log file.

        Returns
        -------
        str
            Full path to log file.
        """
        log_name: str = f"mlshim_{self._uuid}.log"
        return os.path.join(self.working_directory, log_name)

    @property
    @abs_short_path
    def run_script(self) -> str:
        """Get path to MATLAB run script.

        Returns
        -------
        str
            Full path to run script.
        """
        run_name: str = f"mlshim_{self._uuid}.m"
        return os.path.join(self.working_directory, run_name)

    @property
    def matlabroot(self) -> str:
        """Get MATLAB root directory.

        Returns
        -------
        str
            Full path to MATLAB installation directory.

        Notes
        -----
        Should match the output of calling ``matlabroot`` inside of MATLAB®.
        """
        return os.path.join(_MATLAB_BASE, self.version)

    @property
    @abs_short_path
    def exe(self) -> str:
        """Get full path to MATLAB executable.

        Returns
        -------
        str
            Full path to MATLAB executable.
        """
        return os.path.join(self.matlabroot, "bin", "matlab.exe")

    @property
    def headers(self) -> dict[str, Any]:
        """Get headers dictionary for template rendering.

        Returns
        -------
        dict
            Dictionary containing script metadata:
            - Script Creation: ISO timestamp
            - mlshim uuid: Instance UUID
            - script uuid: Unique script UUID
        """
        headers: dict[str, Any] = {}
        # Add script creation time,
        # Matlab object instance uuid,
        # unique script uuid.
        headers["Script Creation"] = datetime.now().astimezone().isoformat()
        headers["mlshim uuid"] = self.uuid
        headers["script uuid"] = uuid.uuid4()
        return headers

    def render_template(self, *args: Any, **kwargs: Any) -> str:
        """Render Jinja2 MATLAB® script template.

        Parameters
        ----------
        **kwargs : Any
            Keyword arguments passed to the Jinja2 template.

        Returns
        -------
        str
            Rendered template string.

        Raises
        ------
        AssertionError
            If positional arguments are provided.
        """
        assert len(args) == 0
        return self._template.render(obj=self, **kwargs)

    def gen_script(self, *args: Any, **kwargs: Any) -> None:
        """Write rendered Jinja2 script template to run_script path.

        Parameters
        ----------
        **kwargs : Any
            Keyword arguments passed to the Jinja2 template.

        Raises
        ------
        AssertionError
            If positional arguments are provided.
        """
        assert len(args) == 0
        while not os.path.exists(self.working_directory):
            os.makedirs(self.working_directory)
            time.sleep(1)
        run_script_body: str = self.render_template(**kwargs)
        with open(self.run_script, "w") as fid:
            print(run_script_body, file=fid)

    def run(self, *args: Any, **kwargs: Any) -> None:
        """Execute MATLAB® instance.

        Parameters
        ----------
        **kwargs : Any
            Keyword arguments passed to template rendering.

        Raises
        ------
        AssertionError
            If positional arguments are provided.
        TimeoutError
            If MATLAB startup or execution times out.
        RuntimeError
            If MATLAB processing fails.
        """
        assert len(args) == 0
        self.gen_script(**kwargs)
        self._matlab_runner()

    @property
    def _template(self) -> Template:
        """Get Jinja2 template instance.

        Returns
        -------
        jinja2.Template
            Template instance for current template name.

        Raises
        ------
        ValueError
            If template is None or template file not found.
        """
        if self.template is None:
            raise ValueError("Template must be set before rendering")
        return self._env.get_template(self.template)

    def _matlab_runner(self) -> None:
        """Run and monitor MATLAB® execution.

        This method handles the complete lifecycle of MATLAB execution:
        1. Wait for log file creation
        2. Wait for MATLAB to start
        3. Monitor execution until completion or timeout

        Raises
        ------
        TimeoutError
            If logfile creation, MATLAB start, or execution times out.
        RuntimeError
            If MATLAB processing fails or license error occurs.
        """
        os.environ["MATLAB_PREFDIR"] = self.pref_dir
        os.chdir(self.working_directory)

        # Remove log file if it exists.
        if os.path.exists(self.log_file):
            os.unlink(self.log_file)

        # Run the MATLAB® command
        proc: Popen[Any] = Popen(self.cmd)
        # Start timer
        t_start: float = time.time()

        # Step 1. Wait for the log file to exist
        while not os.path.exists(self.log_file):
            # Check to see if timeout has been exceeded
            if time.time() - t_start > _START_TIMEOUT:
                # Print the ERROR and raise a timeout ERROR
                logger.error(f"{_START_TIMEOUT:.2f}s Timelimit Exceeded")
                raise TimeoutError("Logfile creation timed out")
            logger.debug(
                f"logfile existence wait: {time.time() - t_start:.2f}, "
                f"{t_start:.2f}, {time.time():.2f}"
            )
            # Sleep to allow the process to run
            time.sleep(_SLEEP_TIME)
        logger.info("MATLAB® logfile created")
        # Step 2
        # Wait for Matlab to start and execute the script
        while True:
            # Read the log file
            with open(self.log_file, "r") as fid:
                lines: list[str] = fid.readlines()
            # Read each of the lines in it and remove the new line endings.
            lines = [line.strip() for line in lines]
            # If we've found the "Started" string, MATLAB® has made it that far into
            # the script.
            if "########## Started ##########" in lines:
                logger.info("MATLAB® Started")
                break
            # Check to see if timeout has been exceeded
            if time.time() - t_start > _START_TIMEOUT:
                proc.kill()
                # Print the error and raise a timeout error
                logger.error(f"{_START_TIMEOUT:.2f}s Timelimit Exceeded")
                raise TimeoutError("Matlab start timed out")
            logger.debug(
                f"MATLAB® start wait: {time.time() - t_start:.2f}, "
                f"{t_start:.2f}, {time.time():.2f}"
            )
            time.sleep(_SLEEP_TIME)
        # While the processing isn't complete
        while True:
            # Open the log file read only
            with open(self.log_file, "r") as fid:
                lines = fid.readlines()
            # Strip ending new line from all lines
            lines = [line.strip() for line in lines]
            if self.timeout is None:
                logger.info("Not Waiting for Matlab")
                break
            # Check for the failed line
            if "########## Failed ##########" in lines:
                logger.error("Not Waiting for Matlab")
                # Throw error
                raise RuntimeError("Matlab processing failed")
            # Check for the finished line
            if "########## Finished ##########" in lines:
                logger.info("Matlab finished")
                break
            # Check to see if timeout has been exceeded
            timeout_val: int | bool | None = self.timeout
            if isinstance(timeout_val, int) and time.time() - t_start > timeout_val:
                # Kill the process
                proc.kill()
                # Print the error and raise a timeout error
                logger.error(f"{timeout_val:.2f}s Timelimit Exceeded")
                raise TimeoutError("Matlab execution timed out")

            logger.debug(
                f"MATLAB® execution wait: {time.time() - t_start:.2f}, "
                f"{t_start:.2f}, {time.time():.2f}"
            )
            time.sleep(_SLEEP_TIME)

        # Debugging
        with open(self.log_file, "r") as fid:
            lines = fid.readlines()
        # Strip ending new line from all lines
        lines = [line.strip() for line in lines]
        if "Error checking out license" in lines:
            raise RuntimeError("License Error.")

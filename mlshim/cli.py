"""Console script for mlshim."""
import os
import sys
from typing import Any

import click

from mlshim import Matlab
from mlshim.consts import _MATLAB_BASE
from mlshim.log import configure_logger
from mlshim.log import logging


class Config:
    """An information object to pass data between CLI functions.

    Attributes
    ----------
    logging : logging.Logger
        Configured logger instance.
    verbose : int
        Verbosity level (count of -v flags).
    working_directory : str, optional
        MATLAB working directory path.
    debug_file : str, optional
        Path to debug log file.
    version : str, optional
        MATLAB version string.
    matlab : Matlab
        MATLAB instance.
    """

    def __init__(self) -> None:  # Note: This object must have an empty constructor.
        self.logging: logging.Logger
        self.verbose: int
        self.working_directory: str | None
        self.debug_file: str | None
        self.version: str | None
        self.matlab: Matlab


# pass_config is a decorator for functions that pass 'Config' objects.
#: pylint: disable=invalid-name
pass_config = click.make_pass_decorator(Config, ensure=True)


@click.group()
@click.option("--verbose", "-v", count=True, help="Enable verbose output.")
@click.option(
    "--working_directory",
    "-wd",
    help="MATLAB Working Directory",
    default=os.path.abspath(os.path.curdir),
)
@click.option(
    "--matlab_base", "--base", help="MATLAB base", default=_MATLAB_BASE
)
@click.option("--debug_file", "-d", help="Python Debug File", default=None)
@click.option("--version", "--ver", help="MATLAB version", default=None)
@pass_config
def main(config: Config, **kwargs: Any) -> None:
    """Main CLI entry point.

    Use the verbosity count to determine the logging level.
    """
    for key, value in kwargs.items():
        setattr(config, key, value)
    config.logging = configure_logger(
        stream_level=config.verbose, debug_file=config.debug_file
    )
    config.matlab = Matlab(template=None, version=config.version)
    config.logging.debug(f"MATLAB Prefs Dir: {config.matlab.pref_dir}")
    config.logging.debug(
        f"MATLAB Working Directory: {config.matlab.working_directory}"
    )
    config.logging.debug(f"MATLAB Log File: {config.matlab.log_file}")
    config.logging.debug(f"MATLAB Run Script: {config.matlab.run_script}")


@main.command()
@pass_config
def debug(config: Config) -> None:
    """Print debug information about configuration."""
    for key, value in config.__dict__.items():
        config.logging.info(f"{key}: {value}")


@main.command()
@pass_config
def launch(config: Config) -> None:
    """Launch MATLAB."""
    config.matlab.template = "launch_template.m"
    config.matlab.timeout = 0
    config.matlab.run()


@main.command()
@click.argument("m_script")
@pass_config
def run(config: Config, m_script: str) -> None:
    """Run a MATLAB script.

    Parameters
    ----------
    m_script : str
        Path to MATLAB script file to execute.
    """
    config.matlab.template = "run_template.m"
    config.matlab.run(scripts=[m_script])


@main.command()
@click.argument("model")
@pass_config
def build(config: Config, model: str) -> None:
    """Build Simulink Model.

    Parameters
    ----------
    model : str
        Name of Simulink model to build.
    """
    config.matlab.template = "build_model_template.m"
    config.matlab.run(model=model)


if __name__ == "__main__":
    sys.exit(main())  # pragma: no cover

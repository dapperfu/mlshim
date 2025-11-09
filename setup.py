"""Setup configuration for mlshim package."""
from typing import List

from setuptools import find_packages, setup

import versioneer


def readme() -> str:
    """Read README.md file.

    Returns
    -------
    str
        Contents of README.md file.
    """
    with open("README.md", encoding="utf-8") as f:
        return f.read()


requirements: List[str] = ["Click>=7.*", "jinja2"]
setup_requirements: List[str] = []
test_requirements: List[str] = []

setup(
    name="mlshim",
    version=versioneer.get_version(),
    cmdclass=versioneer.get_cmdclass(),
    python_requires=">=3.10",
    description="Matlab Shim for Python",
    long_description=readme(),
    keywords="matlab",
    url="http://github.com/jed-frey/mlshim",
    author="Frey, Jed",
    author_email="jed-frey@users.noreply.github.com",
    license="MIT license",
    packages=find_packages(include=["mlshim", "mlshim.*"]),
    include_package_data=True,
    zip_safe=False,
    classifiers=[
        "Development Status :: 3 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Natural Language :: English",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    entry_points={"console_scripts": ["mlshim=mlshim.cli:main"]},
    install_requires=requirements,
    setup_requires=setup_requirements,
    test_suite="tests",
    tests_require=test_requirements,
)

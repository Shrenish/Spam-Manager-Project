import sys
import setuptools
import distutils.core

import smp

long_description = """
SMP is spam-blocking networked system that uses spam signatures
to identify them.
"""

classifiers = [
    "Operating System :: POSIX",
    "Operating System :: Microsoft :: Windows",
    "Environment :: Console",
    "Environment :: No Input/Output (Daemon)",
    "Programming Language :: Python",
    "Programming Language :: Python :: 2.6",
    "Programming Language :: Python :: 3",
    "Intended Audience :: System Administrators",
    "Topic :: Communications :: Email",
    "Topic :: Communications :: Email :: Filters",
    "Development Status :: 5 - Production/Stable",
    "License :: OSI Approved :: GNU General Public License v2 (" "GPLv2)",
]

distutils.core.setup(
    name="smp",
    version=smp.__version__,
    description="networked spam-signature detection",
    long_description=long_description,
    author="Frank J. Tobin",
    author_email="author@smp-project.local",
    license="GPL",
    platforms="POSIX",
    keywords="spam",
    url="https://github.com/NSANJAY-007/Spam-Detection",
    scripts=["scripts/smp", "scripts/smpd", "scripts/smp-migrate"],
    packages=["smp", "smp.engines", "smp.hacks"],
    classifiers=classifiers,
    test_suite="tests.suite",
)

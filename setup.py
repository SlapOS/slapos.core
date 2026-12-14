from setuptools import setup
from shutil import copyfile
import glob
import os
import sys

if sys.version_info[0] < 3:
    from setuptools import PEP420PackageFinder
    find_namespace_packages = PEP420PackageFinder.find
else:
    from setuptools import find_namespace_packages

packages = find_namespace_packages(include=['slapos', 'slapos.*'])
if sys.version_info[0] < 3:
    here = os.path.dirname(os.path.abspath(__file__))
    for pkg in packages:
        if pkg == 'slapos.tests.test_slapproxy':
            continue
        pkg_dir = os.path.join(here, *pkg.split('.'))
        init = os.path.join(pkg_dir, '__init__.py')
        if not os.path.exists(init):
            open(init, 'w').write("__import__('pkg_resources').declare_namespace(__name__)\n")

from slapos.version import version
name = 'slapos.core'
long_description = open("README.rst").read() + "\n" + \
    open("CHANGES.rst").read() + "\n"

for f in sorted(glob.glob(os.path.join('slapos', 'README.*.rst'))):
  long_description += '\n' + open(f).read() + '\n'


additional_install_requires = []
# Even if argparse is available in python2.7, some python2.7 installations
# do not have it, so checking python version is dangerous
try:
  import argparse
except ImportError:
  additional_install_requires.append('argparse')

extras_require = {
    'docs': (
        'Sphinx',
        'repoze.sphinx.autointerface',
        'sphinxcontrib.programoutput',
    ),
    'ipython_console': ('ipython',),
    'bpython_console': ('bpython',),
    'test': (  # to run slapos.core's own test suite
        'pyflakes',
        'mock',
        'httmock',
    ),
    'testing': (  # to use slapos.core testing helpers (typically, in software release tests)
        'caucase',
        'cryptography',
        'nxdbom',  # used by generate_sbom to produce the software bill of material
    )
}

setup(name=name,
      version=version,
      description="SlapOS core.",
      long_description=long_description,
      classifiers=[
          "Programming Language :: Python",
        ],
      keywords='slapos core',
      license='GPLv3',
      url='https://slapos.nexedi.com/',
      author='VIFIB',
      packages=packages,
      include_package_data=True,
      install_requires=[
          'Flask>=1.1.2', # used by proxy
          'lxml', # needed to play with XML trees
          'netaddr>=0.7.5', # to play safely with IPv6 prefixes
          'netifaces', # to fetch information about network devices
          'setuptools', # namespaces
          'supervisor', # slapgrid uses supervisor to manage processes
          'psutil>=2.0.0',
          'xml_marshaller>=0.9.3', # to unmarshall/marshall python objects to/from
                                   # XML
          'zope.interface', # slap library implementes interfaces
          'zc.buildout',
          'cliff',
          'requests>=2.4.3',
          'six',
          'jsonschema',
          'PyYAML',
          'uritemplate', # used by hateoas navigator
          'distro',
          'slapos.libnetworkcache',
          'subprocess32; python_version<"3"',
          'enum34; python_version<"3"',
          'selectors34; python_version<"3"', # used by SlapPopen (grid/utils)
          'ipaddress; python_version<"3"',  # used by whitelistfirewall
        ] + additional_install_requires,
      extras_require=extras_require,
      tests_require=extras_require['test'],
      zip_safe=False, # proxy depends on Flask, which has issues with
                      # accessing templates
      entry_points={
        'console_scripts': [
          'slapos-watchdog = slapos.grid.watchdog:main',
          'slapos = slapos.cli.entry:main',
        ],
        'cliff.formatter.completion': [
          'fish = slapos.cli.complete:CompleteFish',
        ],
        'slapos.cli': [
          # Utilities
          'cachelookup binary-sr = slapos.cli.cache_binarysr:CacheLookupCommand',
          'cachelookup url = slapos.cli.cache_url:CacheLookupCommand',
          'cachelookup pypi = slapos.cli.cache_pypi:CacheLookupCommand',
          'complete = slapos.cli.complete:CompleteCommand',
          # SlapOS Node commands
          'node bang = slapos.cli.bang:BangCommand',
          'node format = slapos.cli.format:FormatCommand',
          'node register = slapos.cli.register:RegisterCommand',
          'node supervisord = slapos.cli.supervisord:SupervisordCommand',
          'node supervisorctl = slapos.cli.supervisorctl:SupervisorctlCommand',
          'node status = slapos.cli.supervisorctl:SupervisorctlStatusCommand',
          'node start = slapos.cli.supervisorctl:SupervisorctlStartCommand',
          'node stop = slapos.cli.supervisorctl:SupervisorctlStopCommand',
          'node restart = slapos.cli.supervisorctl:SupervisorctlRestartCommand',
          'node tail = slapos.cli.supervisorctl:SupervisorctlTailCommand',
          'node report = slapos.cli.slapgrid:ReportCommand',
          'node software = slapos.cli.slapgrid:SoftwareCommand',
          'node instance = slapos.cli.slapgrid:InstanceCommand',
          'node promise = slapos.cli.slapgrid:PromiseCommand',
          'node boot = slapos.cli.boot:BootCommand',
          'node collect = slapos.cli.collect:CollectCommand',
          'node prune = slapos.cli.prune:PruneCommand',
          # SlapOS client commands
          'console = slapos.cli.console:ConsoleCommand',
          'configure local = slapos.cli.configure_local:ConfigureLocalCommand',
          'configure client = slapos.cli.configure_client:ConfigureClientCommand',
          'service info = slapos.cli.info:InfoCommand',
          'service list = slapos.cli.list:ListCommand',
          'computer list = slapos.cli.computer_list:ListCommand',
          'computer info = slapos.cli.computer_info:InfoCommand',
          'computer token = slapos.cli.computer_token:TokenCommand',
          'supply = slapos.cli.supply:SupplyCommand',
          'remove = slapos.cli.remove:RemoveCommand',
          'request = slapos.cli.request:RequestCommand',
          # SlapOS Proxy commands
          'proxy start = slapos.cli.proxy_start:ProxyStartCommand',
          'proxy show = slapos.cli.proxy_show:ProxyShowCommand',
        ]
      },
      test_suite="slapos.tests",
    )

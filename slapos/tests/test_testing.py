##############################################################################
#
# Copyright (c) 2026 Nexedi SA and Contributors. All Rights Reserved.
#
# WARNING: This program as such is intended to be used by professional
# programmers who take the whole responsibility of assessing all potential
# consequences resulting from its eventual inadequacies and bugs
# End users who are looking for a ready-to-use solution with commercial
# guarantees and support are strongly adviced to contract a Free Software
# Service Company
#
# This program is Free Software; you can redistribute it and/or
# modify it under the terms of the GNU General Public License
# as published by the Free Software Foundation; either version 3
# of the License, or (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program; if not, write to the Free Software
# Foundation, Inc., 59 Temple Place - Suite 330, Boston, MA  02111-1307, USA.
#
##############################################################################
import os
import six
import unittest

# importing slapos.testing.testcase reads these at import time
os.environ.setdefault('SLAPOS_TEST_IPV4', '127.0.0.1')
os.environ.setdefault('SLAPOS_TEST_IPV6', '::1')


if not six.PY2:

  import importlib
  from slapos.testing import testcase

  class TestSoftwareAsURL(unittest.TestCase):
    """_rewriteSoftwareAsURL and softwareAsURL rewrite a local Software Release
    path to the URL served by the slapos-sr-testing software-web-server, when it
    is available, and leave it unchanged otherwise."""

    _env_keys = ('SLAPOS_TEST_SOFTWARE_ROOT_URL', 'SLAPOS_TEST_SOFTWARE_ROOT_DIR')

    def setUp(self):
      self._saved_env = {k: os.environ.pop(k, None) for k in self._env_keys}
      self._saved_config = (
        testcase.SERVE_SR_ROOT_URL,
        testcase.SERVE_SR_ROOT_DIR,
        testcase.SERVE_SR_FROM_URL,
      )
      # Start from the default: no server, so no conversion.
      testcase.SERVE_SR_ROOT_URL = None
      testcase.SERVE_SR_ROOT_DIR = None
      testcase.SERVE_SR_FROM_URL = False

    def tearDown(self):
      (
        testcase.SERVE_SR_ROOT_URL,
        testcase.SERVE_SR_ROOT_DIR,
        testcase.SERVE_SR_FROM_URL,
      ) = self._saved_config
      for k, v in self._saved_env.items():
        if v is None:
          os.environ.pop(k, None)
        else:
          os.environ[k] = v

    def _serveFromCheckout(self, root_url='http://10.0.0.1:9080'):
      testcase.SERVE_SR_ROOT_URL = root_url.rstrip('/')
      testcase.SERVE_SR_ROOT_DIR = '/checkout'
      testcase.SERVE_SR_FROM_URL = True

    def test_remote_url_is_left_unchanged(self):
      url = 'https://lab/nexedi/slapos/software/a/software.cfg'
      self.assertEqual(testcase._rewriteSoftwareAsURL(url), url)
      self.assertEqual(testcase.softwareAsURL(url), url)

    def test_local_path_is_rewritten_to_the_served_url(self):
      self._serveFromCheckout()
      path = '/checkout/software/rapid-cdn/software.cfg'
      url = 'http://10.0.0.1:9080/software/rapid-cdn/software.cfg'
      self.assertEqual(testcase._rewriteSoftwareAsURL(path), url)
      self.assertEqual(testcase.softwareAsURL(path), url)

    def test_local_path_is_left_unchanged_without_a_server(self):
      path = '/checkout/software/a/software.cfg'
      self.assertIsNone(testcase._rewriteSoftwareAsURL(path))
      self.assertEqual(testcase.softwareAsURL(path), path)

    def test_path_outside_the_served_checkout_is_left_unchanged(self):
      self._serveFromCheckout()
      path = '/elsewhere/software/a/software.cfg'
      self.assertIsNone(testcase._rewriteSoftwareAsURL(path))
      self.assertEqual(testcase.softwareAsURL(path), path)

    def test_forcing_url_conversion_without_a_server_raises(self):
      self.assertRaises(
        RuntimeError,
        testcase.makeModuleSetUpAndTestCaseClass,
        '/checkout/software/a/software.cfg',
        serve_software_release_from_url=True)

    def test_forcing_url_conversion_outside_the_checkout_raises(self):
      self._serveFromCheckout()
      self.assertRaises(
        RuntimeError,
        testcase.makeModuleSetUpAndTestCaseClass,
        '/elsewhere/software/a/software.cfg',
        serve_software_release_from_url=True)

    def test_root_url_trailing_slash_is_stripped_from_the_environment(self):
      os.environ['SLAPOS_TEST_SOFTWARE_ROOT_URL'] = 'http://10.0.0.1:9080/'
      os.environ['SLAPOS_TEST_SOFTWARE_ROOT_DIR'] = '/checkout'
      importlib.reload(testcase)
      self.assertEqual(testcase.SERVE_SR_ROOT_URL, 'http://10.0.0.1:9080')
      self.assertTrue(testcase.SERVE_SR_FROM_URL)
      self.assertEqual(
        testcase.softwareAsURL('/checkout/software/a/software.cfg'),
        'http://10.0.0.1:9080/software/a/software.cfg')

    def test_conversion_is_disabled_when_only_one_env_variable_is_set(self):
      os.environ['SLAPOS_TEST_SOFTWARE_ROOT_URL'] = 'http://10.0.0.1:9080'
      os.environ.pop('SLAPOS_TEST_SOFTWARE_ROOT_DIR', None)
      importlib.reload(testcase)
      self.assertFalse(testcase.SERVE_SR_FROM_URL)
      path = '/checkout/software/a/software.cfg'
      self.assertIsNone(testcase._rewriteSoftwareAsURL(path))
      self.assertEqual(testcase.softwareAsURL(path), path)

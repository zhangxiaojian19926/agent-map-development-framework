import os
from pathlib import Path
import shutil
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import capability


class CapabilityHelperTest(unittest.TestCase):
    """能力探测助手本身要可测：缺能力就跳过，有能力就照常跑。"""

    def test_require_skips_and_names_the_missing_capability(self):
        """缺能力时跳过这条用例，并写明缺的是哪一项。"""
        with mock.patch.object(capability, 'available', lambda name: False):
            with self.assertRaises(unittest.SkipTest) as caught:
                capability.require(self, 'git_hook')
        self.assertIn('git_hook', str(caught.exception))

    def test_require_runs_when_the_capability_is_available(self):
        """能力齐全时不跳过，用例照常执行。"""
        with mock.patch.object(capability, 'available', lambda name: True):
            capability.require(self, 'git_hook')

    def test_unknown_capability_is_a_programming_error(self):
        """能力名写错要报错，不许悄悄跳过。"""
        with self.assertRaises(KeyError):
            capability.require(self, 'no_such_capability')

    def test_every_known_capability_can_be_probed(self):
        """每个登记的能力都能探出本机能不能写。"""
        for name in capability.PROBES:
            with self.subTest(capability=name):
                self.assertIsInstance(capability.available(name), bool)

    def test_short_temp_dir_fits_a_unix_socket_path(self):
        """短路径临时目录能放下 unix socket（macOS 上限 104 字节）。"""
        directory = capability.short_temp_dir()
        if directory is None:
            self.skipTest('本机没有可写的短路径临时目录')
        try:
            self.assertLess(len(os.path.join(directory, 'agent.sock')), 100)
        finally:
            shutil.rmtree(directory, ignore_errors=True)

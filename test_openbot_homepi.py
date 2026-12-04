import json, os, tempfile, unittest

import openbot_homepi as ob

GB = 1024 * 1024 * 1024


def probe(**kwargs):
    base = dict(system='Linux', arch='aarch64', systemd=False, apt=False,
                cgroup=True, mounts=[('/', 200 * 1024 * 1024)], mem_kb=4 * 1024 * 1024)
    base.update(kwargs)
    return ob.Probe(**base)


class PlanTests(unittest.TestCase):
    def test_dietpi_uses_official_installer(self):
        chosen = ob.plan(probe(systemd=True, apt=True, mounts=[('/', 20 * GB)]))
        self.assertEqual(chosen.mode, 'official')
        self.assertTrue(chosen.ok)

    def test_buildroot_uses_the_large_disk(self):
        chosen = ob.plan(probe(mounts=[('/', 200 * 1024 * 1024), ('/mnt/usb', 32 * GB)]))
        self.assertEqual(chosen.mode, 'docker')
        self.assertEqual(chosen.data, '/mnt/usb/openbot')
        self.assertEqual(chosen.shm, '1g')

    def test_small_pi_gets_a_smaller_shm(self):
        chosen = ob.plan(probe(mounts=[('/', 20 * GB)], mem_kb=2 * 1024 * 1024))
        self.assertEqual(chosen.mode, 'docker')
        self.assertEqual(chosen.shm, '512m')

    def test_full_disk_refuses_with_usb_hint(self):
        chosen = ob.plan(probe())
        self.assertEqual(chosen.mode, 'refuse')
        self.assertIn('USB', chosen.reason)
        self.assertFalse(chosen.ok)

    def test_explicit_data_dir(self):
        chosen = ob.plan(probe(mounts=[('/', 100 * 1024 * 1024), ('/mnt/usb', 16 * GB)]),
                         data='/mnt/usb')
        self.assertEqual(chosen.data, '/mnt/usb/openbot')

    def test_explicit_data_already_named(self):
        chosen = ob.plan(probe(mounts=[('/', 100 * 1024 * 1024), ('/mnt/usb', 16 * GB)]),
                         data='/mnt/usb/openbot')
        self.assertEqual(chosen.data, '/mnt/usb/openbot')

    def test_small_named_disk_refuses(self):
        chosen = ob.plan(probe(mounts=[('/', 20 * GB), ('/mnt/usb', 1 * GB)]),
                         data='/mnt/usb')
        self.assertEqual(chosen.mode, 'refuse')
        self.assertIn('/mnt/usb/openbot', chosen.reason)

    def test_official_root_too_small_falls_through_to_usb(self):
        chosen = ob.plan(probe(systemd=True, apt=True,
                               mounts=[('/', 200 * 1024 * 1024), ('/mnt/usb', 16 * GB)]))
        self.assertEqual(chosen.mode, 'docker')
        self.assertEqual(chosen.data, '/mnt/usb/openbot')

    def test_x86_without_systemd_refuses(self):
        chosen = ob.plan(probe(arch='x86_64', mounts=[('/', 40 * GB)]))
        self.assertEqual(chosen.mode, 'refuse')
        self.assertIn('aarch64', chosen.reason)

    def test_x86_with_systemd_and_room_is_official(self):
        chosen = ob.plan(probe(arch='x86_64', systemd=True, apt=True, mounts=[('/', 40 * GB)]))
        self.assertEqual(chosen.mode, 'official')

    def test_not_linux(self):
        chosen = ob.plan(probe(system='Darwin'))
        self.assertEqual(chosen.mode, 'refuse')

    def test_missing_cgroup(self):
        chosen = ob.plan(probe(cgroup=False, mounts=[('/', 20 * GB)]))
        self.assertEqual(chosen.mode, 'refuse')
        self.assertIn('cgroup', chosen.reason)

    def test_passed_data_on_dietpi_still_uses_that_disk(self):
        chosen = ob.plan(probe(systemd=True, apt=True,
                               mounts=[('/', 20 * GB), ('/mnt/usb', 32 * GB)]),
                         data='/mnt/usb')
        self.assertEqual(chosen.mode, 'docker')
        self.assertEqual(chosen.data, '/mnt/usb/openbot')


class RenderTests(unittest.TestCase):
    def test_run_args_keep_the_image_off_the_network_bridge(self):
        args = ob.docker_run_args('/mnt/usb/openbot', '1g', '/mnt/usb/openbot/seccomp.json')
        self.assertIn('--network', args)
        self.assertIn('host', args)
        self.assertIn('ghcr.io/nightly-labs/openbot:latest', args)
        self.assertIn('/mnt/usb/openbot/openbot-data:/data', args)

    def test_daemon_config_does_not_need_iptables(self):
        cfg = ob.daemon_config('/mnt/usb/openbot')
        self.assertFalse(cfg['iptables'])
        self.assertEqual(cfg['bridge'], 'none')
        self.assertEqual(cfg['data-root'], '/mnt/usb/openbot/engine')
        json.dumps(cfg)

    def test_supervise_script_exports_the_engine_path(self):
        script = ob.render_supervise('/mnt/usb/openbot')
        self.assertIn("export PATH=\"$DATA/bin:$PATH\"", script)
        self.assertIn('/mnt/usb/openbot', script)
        self.assertIn('--shm-size "$shm"', script)
        self.assertNotIn('SHM', script)
        self.assertIn('dockerd did not start', script)

    def test_wrapper_uses_a_tty_when_present(self):
        script = ob.render_wrapper('/mnt/usb/openbot')
        self.assertIn('exec -it', script)
        self.assertIn('/mnt/usb/openbot/bin/docker', script)

    def test_sha256_matches_the_pinned_digest(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, 'blob')
            with open(path, 'wb') as handle:
                handle.write(b'home-pi')
            self.assertEqual(ob.sha256_file(path),
                             '54afc7b39d94ad20f086367f2aaee3a2e4d7d6cd9680ede6aef81cb0288aeaa2')

    def test_init_calls_supervise(self):
        text = ob.render_init('/usr/bin/openbot-homepi-supervise')
        self.assertIn("'/usr/bin/openbot-homepi-supervise' start", text)
        self.assertTrue(text.startswith('#!/bin/sh\n'))


class StatusTests(unittest.TestCase):
    def test_menu_link_points_at_the_app_folder(self):
        with tempfile.TemporaryDirectory() as directory:
            apps = os.path.join(directory, 'apps', 'Grok-Workspace')
            os.makedirs(apps)
            path = os.path.join(apps, 'openbot_homepi.py')
            with open(path, 'w') as handle:
                handle.write('print("x")\n')
            original = ob.__file__
            ob.__file__ = path
            try:
                link = ob.publish_menu_link()
            finally:
                ob.__file__ = original
            self.assertEqual(os.path.basename(link), 'OpenBot')
            self.assertEqual(os.path.realpath(link), os.path.realpath(apps))

    def test_menu_link_leaves_a_real_directory_alone(self):
        with tempfile.TemporaryDirectory() as directory:
            apps = os.path.join(directory, 'apps', 'Grok-Workspace')
            os.makedirs(apps)
            os.makedirs(os.path.join(directory, 'apps', 'OpenBot'))
            path = os.path.join(apps, 'openbot_homepi.py')
            with open(path, 'w') as handle:
                handle.write('print("x")\n')
            original = ob.__file__
            ob.__file__ = path
            try:
                self.assertIsNone(ob.publish_menu_link())
            finally:
                ob.__file__ = original

    def test_status_names_the_login_step(self):
        chosen = ob.plan(probe(systemd=True, apt=True, mounts=[('/', 20 * GB)]))
        text = ob.status_text(chosen)
        self.assertIn('openbot login', text)
        self.assertIn('Slack Orchestrator', text)


if __name__ == '__main__':
    unittest.main()

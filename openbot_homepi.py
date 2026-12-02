#!/usr/bin/env python3
"""Install OpenBot on a Raspberry Pi 5 running Home Pi.

DietPi and any Home Pi with systemd and apt use OpenBot's official server
installer. The Buildroot image has no systemd, no apt, and a 256MB root, so
this runs the published arm64 container with Docker's static engine. The
container data has to sit on a filesystem with at least 6GB free.
"""
import argparse, hashlib, json, os, shutil, stat, subprocess, sys, tempfile, urllib.request

DOCKER_VERSION = '27.5.1'
DOCKER_URL = ('https://download.docker.com/linux/static/stable/aarch64/docker-%s.tgz'
              % DOCKER_VERSION)
DOCKER_SHA256 = 'e6b53725a73763ab3f988c73f8772eaed429754c1a579db5ff11f21990fd1817'
MIN_FREE = 6 * 1024 * 1024 * 1024
IMAGE = 'ghcr.io/nightly-labs/openbot:latest'
SECCOMP_URL = 'https://raw.githubusercontent.com/nightly-labs/openbot/main/docker/seccomp.json'
OFFICIAL_URL = 'https://raw.githubusercontent.com/nightly-labs/openbot/main/scripts/install-server.sh'
CONTAINER = 'openbot'


class Probe(object):
    def __init__(self, system, arch, systemd, apt, cgroup, mounts, mem_kb):
        self.system = system
        self.arch = arch
        self.systemd = systemd
        self.apt = apt
        self.cgroup = cgroup
        self.mounts = list(mounts)
        self.mem_kb = mem_kb


class Plan(object):
    def __init__(self, mode, reason, data='', shm='', mount_free=0):
        self.mode = mode
        self.reason = reason
        self.data = data
        self.shm = shm
        self.mount_free = mount_free

    @property
    def ok(self):
        return self.mode in ('official', 'docker')


def fmt_bytes(n):
    if n >= 1024 * 1024 * 1024:
        return '%.1fGB' % (n / (1024 * 1024 * 1024))
    if n >= 1024 * 1024:
        return '%dMB' % (n // (1024 * 1024))
    return '%dB' % n


def free_of(probe, path):
    path = os.path.abspath(path)
    best, best_len = 0, -1
    for mount, free in probe.mounts:
        mount = os.path.abspath(mount)
        if path == mount or path.startswith(mount.rstrip('/') + '/'):
            if len(mount) >= best_len:
                best, best_len = free, len(mount)
    return best


def shm_of(mem_kb):
    if mem_kb >= 3 * 1024 * 1024:
        return '1g'
    return '512m'


def place_data(path):
    path = os.path.abspath(path)
    if os.path.basename(path) == 'openbot':
        return path
    return os.path.join(path, 'openbot')


def _best_mount(probe):
    choices = [(free, mount) for mount, free in probe.mounts if free >= MIN_FREE]
    if not choices:
        return None, 0
    free, mount = max(choices)
    return mount, free


def plan(probe, data=None):
    '''Decide how OpenBot can run on this machine. Does not touch the disk.'''
    if probe.system != 'Linux':
        return Plan('refuse', 'OpenBot on Home Pi runs on Linux. This machine is %s.' % probe.system)
    official = probe.systemd and probe.apt and probe.arch in ('aarch64', 'x86_64')
    root_free = free_of(probe, '/')
    if official and root_free >= MIN_FREE and not data:
        return Plan('official',
                    'Home Pi has systemd and apt, with %s free on /. Using OpenBot\'s server installer.'
                    % fmt_bytes(root_free),
                    mount_free=root_free)
    if probe.arch != 'aarch64':
        if official and root_free < MIN_FREE:
            return Plan('refuse',
                        'The official installer needs 6GB free on /. This root has %s.'
                        % fmt_bytes(root_free))
        return Plan('refuse',
                    'The Home Pi container install is for a Pi 5 (aarch64). This machine is %s.'
                    % probe.arch)
    if not probe.cgroup:
        return Plan('refuse',
                    'The container engine needs /sys/fs/cgroup. This kernel does not have it mounted.')
    if data:
        placed = place_data(data)
        free = free_of(probe, placed)
        if free < MIN_FREE:
            return Plan('refuse',
                        '%s has %s free. OpenBot needs 6GB on that disk.'
                        % (placed, fmt_bytes(free)),
                        data=placed, mount_free=free)
        mount, mount_free = placed, free
    else:
        mount, mount_free = _best_mount(probe)
        if mount is None:
            return Plan('refuse',
                        'OpenBot needs a filesystem with 6GB free. Home Pi\'s own root is about '
                        '256MB, so plug in a USB drive and run: bash app-store.sh install --data /path')
        mount = place_data(mount)
    why = ('Home Pi has no systemd apt install with enough root space. '
           'Running the arm64 OpenBot container from %s (%s free).' % (mount, fmt_bytes(mount_free)))
    return Plan('docker', why, data=mount, shm=shm_of(probe.mem_kb), mount_free=mount_free)


def docker_run_args(data, shm, seccomp):
    return ['run', '-d', '--name', CONTAINER, '--restart', 'unless-stopped',
            '--network', 'host',
            '--security-opt', 'seccomp=%s' % seccomp,
            '--security-opt', 'no-new-privileges:true',
            '--shm-size', shm, '--stop-timeout', '60',
            '-v', '%s/openbot-data:/data' % data.rstrip('/'),
            IMAGE]


def daemon_config(data):
    return {
        'data-root': os.path.join(data, 'engine'),
        'iptables': False,
        'ip6tables': False,
        'bridge': 'none',
        'hosts': ['unix:///var/run/docker.sock'],
    }


def render_supervise(data):
    docker = os.path.join(data, 'bin', 'docker')
    dockerd = os.path.join(data, 'bin', 'dockerd')
    seccomp = os.path.join(data, 'seccomp.json')
    run = ' '.join(docker_run_args(data, 'SHM', seccomp))
    # shm is chosen at start from /proc/meminfo so a later memory change is picked up.
    return '''#!/bin/sh
# Home Pi: start the OpenBot container. The engine keeps its files on a large disk.
DATA=%s
DOCKER=%s
DOCKERD=%s
export PATH="$DATA/bin:$PATH"
case "$1" in
  start)
    mkdir -p "$DATA/engine" "$DATA/openbot-data"
    if ! "$DOCKER" info >/dev/null 2>&1; then
      "$DOCKERD" --config-file "$DATA/daemon.json" >>"$DATA/dockerd.log" 2>&1 &
      echo $! >"$DATA/dockerd.pid"
      i=0
      while [ "$i" -lt 90 ]; do
        "$DOCKER" info >/dev/null 2>&1 && break
        i=$((i + 1))
        sleep 1
      done
      "$DOCKER" info >/dev/null 2>&1 || { echo "dockerd did not start. See $DATA/dockerd.log"; exit 1; }
    fi
    mem=$(awk '/MemTotal:/ {print $2}' /proc/meminfo 2>/dev/null)
    shm=512m
    if [ "${mem:-0}" -ge 3145728 ]; then shm=1g; fi
    if "$DOCKER" inspect %s >/dev/null 2>&1; then
      "$DOCKER" start %s
    else
      "$DOCKER" %s
    fi
    ;;
  stop)
    "$DOCKER" stop -t 60 %s 2>/dev/null || true
    if [ -f "$DATA/dockerd.pid" ]; then
      kill "$(cat "$DATA/dockerd.pid")" 2>/dev/null || true
      rm -f "$DATA/dockerd.pid"
    fi
    ;;
  *) echo "usage: $0 start|stop"; exit 1 ;;
esac
''' % (shell_quote(data), shell_quote(docker), shell_quote(dockerd),
       CONTAINER, CONTAINER, run.replace('SHM', '"$shm"'), CONTAINER)


def render_wrapper(data):
    docker = os.path.join(data, 'bin', 'docker')
    return '''#!/bin/sh
# Talk to the OpenBot container started by Home Pi.
if [ -t 0 ]; then
  exec %s exec -it %s openbot "$@"
fi
exec %s exec %s openbot "$@"
''' % (shell_quote(docker), CONTAINER, shell_quote(docker), CONTAINER)


def render_init(supervise):
    return '''#!/bin/sh
# Home Pi boot: bring OpenBot up after the network scripts.
case "$1" in
  start) %s start ;;
  stop)  %s stop ;;
  *) echo "usage: $0 start|stop"; exit 1 ;;
esac
''' % (shell_quote(supervise), shell_quote(supervise))


def shell_quote(text):
    return "'" + text.replace("'", "'\\''") + "'"


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def download(url, dest):
    req = urllib.request.Request(url, headers={'User-Agent': 'homepi-openbot'})
    with urllib.request.urlopen(req, timeout=120) as response, open(dest, 'wb') as out:
        shutil.copyfileobj(response, out)


def probe_system():
    systemd = os.path.isdir('/run/systemd/system')
    apt = shutil.which('apt-get') is not None
    cgroup = os.path.isdir('/sys/fs/cgroup')
    mounts = []
    try:
        out = subprocess.check_output(['df', '-B1', '--output=target,avail'], text=True)
    except (OSError, subprocess.CalledProcessError):
        out = ''
    for line in out.splitlines()[1:]:
        parts = line.split()
        if len(parts) >= 2 and parts[-1].isdigit():
            mounts.append((parts[0], int(parts[-1])))
    mem_kb = 0
    try:
        with open('/proc/meminfo') as handle:
            for line in handle:
                if line.startswith('MemTotal:'):
                    mem_kb = int(line.split()[1])
    except (OSError, ValueError, IndexError):
        pass
    arch = os.uname().machine
    system = os.uname().sysname
    return Probe(system, arch, systemd, apt, cgroup, mounts, mem_kb)


def publish_menu_link():
    '''Old launchers label an app by its folder. Point apps/OpenBot at this app.'''
    here = os.path.dirname(os.path.abspath(__file__))
    parent = os.path.dirname(here)
    if os.path.basename(parent) != 'apps' or os.path.basename(here) == 'OpenBot':
        return None
    link = os.path.join(parent, 'OpenBot')
    if os.path.islink(link) or not os.path.exists(link):
        if os.path.lexists(link):
            os.remove(link)
        os.symlink(here, link)
        return link
    return None


def _require_root():
    if os.geteuid() != 0:
        sys.stderr.write('Run this as root. From the Home launcher that is already the case;\n'
                         'from a shell: sudo bash app-store.sh install\n')
        return False
    return True


def apply_official(dry_run):
    print('Downloading OpenBot\'s server installer.')
    if dry_run:
        print('dry-run: bash install-server.sh')
        return 0
    work = tempfile.mkdtemp(prefix='openbot-homepi-')
    try:
        script = os.path.join(work, 'install-server.sh')
        download(OFFICIAL_URL, script)
        os.chmod(script, 0o755)
        return subprocess.call(['bash', script])
    finally:
        shutil.rmtree(work, ignore_errors=True)


def apply_docker(chosen, dry_run):
    data = chosen.data
    print(chosen.reason)
    print('Shared memory for the container: %s.' % chosen.shm)
    print('arm64 OpenBot has no remote desktop. Slack still works after you add the Slack Orchestrator.')
    if dry_run:
        print('dry-run: engine in %s' % data)
        print('dry-run: docker ' + ' '.join(docker_run_args(data, chosen.shm, os.path.join(data, 'seccomp.json'))))
        return 0
    if not _require_root():
        return 1
    os.makedirs(os.path.join(data, 'bin'), exist_ok=True)
    os.makedirs(os.path.join(data, 'openbot-data'), exist_ok=True)
    tarball = os.path.join(data, 'docker-%s.tgz' % DOCKER_VERSION)
    if not os.path.exists(tarball) or sha256_file(tarball) != DOCKER_SHA256:
        print('Downloading Docker %s for aarch64.' % DOCKER_VERSION)
        partial = tarball + '.partial'
        download(DOCKER_URL, partial)
        if sha256_file(partial) != DOCKER_SHA256:
            os.remove(partial)
            sys.stderr.write('Docker download did not match the pinned SHA-256.\n')
            return 1
        os.replace(partial, tarball)
    subprocess.check_call(['tar', '-xzf', tarball, '-C', data, '--strip-components=1',
                           'docker/docker', 'docker/dockerd', 'docker/containerd',
                           'docker/containerd-shim-runc-v2', 'docker/runc',
                           'docker/docker-init', 'docker/docker-proxy'])
    for name in ('docker', 'dockerd', 'containerd', 'containerd-shim-runc-v2',
                 'runc', 'docker-init', 'docker-proxy'):
        src = os.path.join(data, name)
        dst = os.path.join(data, 'bin', name)
        if os.path.exists(src):
            os.replace(src, dst)
            os.chmod(dst, os.stat(dst).st_mode | stat.S_IEXEC)
    with open(os.path.join(data, 'daemon.json'), 'w') as handle:
        json.dump(daemon_config(data), handle)
        handle.write('\n')
    seccomp = os.path.join(data, 'seccomp.json')
    print('Downloading the OpenBot seccomp profile.')
    download(SECCOMP_URL, seccomp)
    supervise = '/usr/bin/openbot-homepi-supervise'
    with open(supervise, 'w') as handle:
        handle.write(render_supervise(data))
    os.chmod(supervise, 0o755)
    wrapper = '/usr/bin/openbot'
    with open(wrapper, 'w') as handle:
        handle.write(render_wrapper(data))
    os.chmod(wrapper, 0o755)
    init_dir = '/etc/init.d'
    if os.path.isdir(init_dir):
        init_path = os.path.join(init_dir, 'S92openbot')
        with open(init_path, 'w') as handle:
            handle.write(render_init(supervise))
        os.chmod(init_path, 0o755)
        print('Boot script: %s' % init_path)
    print('Starting OpenBot. The first start downloads the container image.')
    return subprocess.call([supervise, 'start'])


def status_text(chosen):
    lines = [chosen.reason]
    if chosen.mode == 'official':
        lines.append('Next, as root: openbot login')
        lines.append('Then add the Slack Orchestrator in OpenBot. Until it exists, Slack says no agent can answer.')
    elif chosen.mode == 'docker':
        lines.append('Data directory: %s' % chosen.data)
        lines.append('After it is running, as root: openbot login')
        lines.append('arm64 has no remote desktop. Add the Slack Orchestrator in the OpenBot app after login.')
    return '\n'.join(lines)


def main(argv):
    parser = argparse.ArgumentParser(prog='openbot-homepi')
    parser.add_argument('action', nargs='?', default='run',
                        choices=('install', 'status', 'run', 'service', 'service-off'))
    parser.add_argument('--data', help='Directory on a filesystem with 6GB free. The default is the largest mount.')
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args(argv[1:])
    host = probe_system()
    chosen = plan(host, data=args.data)
    if args.action in ('status', 'run'):
        print(status_text(chosen))
        if args.action == 'run' and chosen.ok:
            print('Install from the App Store if this is not installed yet, then: sudo openbot login')
        return 0 if chosen.ok else 1
    if args.action == 'service-off':
        supervise = '/usr/bin/openbot-homepi-supervise'
        if os.path.exists(supervise):
            return subprocess.call([supervise, 'stop'])
        if shutil.which('openbot'):
            return subprocess.call(['openbot', 'stop'])
        sys.stderr.write('OpenBot is not installed.\n')
        return 1
    if not chosen.ok:
        sys.stderr.write(chosen.reason + '\n')
        return 1
    if not args.dry_run:
        publish_menu_link()
    if chosen.mode == 'official':
        print(chosen.reason)
        code = apply_official(args.dry_run)
    else:
        code = apply_docker(chosen, args.dry_run)
    if code == 0 and not args.dry_run:
        print('OpenBot is installed. Sign in with: sudo openbot login')
        print('In the OpenBot app, add the Slack Orchestrator so @OpenBot can answer.')
    return code


if __name__ == '__main__':
    sys.exit(main(sys.argv))

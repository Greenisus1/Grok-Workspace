# OpenBot on Home Pi

This is the Home Pi App Store app that runs [OpenBot](https://github.com/nightly-labs/openbot) on a Raspberry Pi 5.

On Home Pi with systemd and apt (DietPi) and at least 6GB free on `/`, install uses OpenBot's own server installer. On the Buildroot image, which has no systemd and a 256MB root, install puts Docker's static engine and the arm64 OpenBot container on a filesystem with 6GB free.

From the Home launcher, open the App Store and install OpenBot. From a shell on the Pi:

```sh
sudo bash app-store.sh install
sudo openbot login
```

A USB drive is the disk to use when `/` is the small Buildroot root:

```sh
sudo bash app-store.sh install --data /mnt/usb
```

`bash app-store.sh status` prints which path this machine will take, and refuses when there is nowhere to put the files. `install --dry-run` prints the same choice and does not download anything.

After `openbot login`, add the Slack Orchestrator in the OpenBot app. Until that agent exists, @OpenBot answers that no agent can answer. The arm64 build has no remote desktop.

The container image is `ghcr.io/nightly-labs/openbot:latest`. The engine tarball is Docker 27.5.1 for aarch64, checked against a pinned SHA-256 before it is unpacked.

## WinnieGaming pc building
We sell pcs so I designed a website with grok and chatgpt.
We offer the best prices and wanted to leave the code public

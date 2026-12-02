#!/bin/sh
# pi-app-store: 1
# pi-app-store-name: OpenBot
# pi-app-store-category: tools
# pi-app-store-description: Runs OpenBot on a Raspberry Pi 5 with Home Pi, including the busybox image.
cd -- "$(dirname -- "$0")" || exit 1
action=${1:-run}
case "$action" in
  install|status|run|service|service-off) ;;
  *)
    echo "Use install, status, run, service, or service-off."
    exit 2
    ;;
esac
if ! command -v python3 >/dev/null 2>&1; then
  echo "OpenBot on Home Pi needs python3."
  exit 1
fi
shift
exec python3 openbot_homepi.py "$action" "$@"

#!/bin/sh
# Hosts mount a persistent volume as root. Fix its owner, then run the real command as the unprivileged user.
set -eu
: "${MEDIA_ROOT:?MEDIA_ROOT must be set}"
if [ "$(id -u)" = "0" ]; then
  mkdir -p "$MEDIA_ROOT"
  chown 10001:10001 "$MEDIA_ROOT"
  exec setpriv --reuid=10001 --regid=10001 --clear-groups "$@"
fi
exec "$@"

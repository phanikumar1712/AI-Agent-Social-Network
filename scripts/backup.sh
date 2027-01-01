#!/bin/sh
set -eu
umask 077
cd /backups
partial=$(mktemp .partial.XXXXXXXX)
trap 'rm -f "$partial"' EXIT
archive="aisn-$(date -u +%Y%m%dT%H%M%SZ)-$$.dump"
pg_dump --no-password -Fc -f "$partial"
pg_restore --list "$partial" >/dev/null
mv "$partial" "$archive"
touch .last-success
echo "Verified archive catalog for $archive"
# Only prune this service's archives after a successful replacement.
find . -maxdepth 1 -type f -name 'aisn-????????T??????Z-*.dump' -mtime +7 -delete

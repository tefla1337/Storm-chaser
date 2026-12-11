#!/usr/bin/env bash
# Fetch a weather.utah.edu URL from a Claude cloud session.
# Usage: pipeline/utah_get.sh <https://weather.utah.edu/...> [output file]   (stdout if no file)
#
# The site's certificate chains to the emSign Root CA - G1, which the cloud workspace no longer
# trusts. This adds that one root (pipeline/certs/emsign-root-ca-g1.pem) to the normal CA bundle
# for this host only; verification and hostname checks stay on. Agreed with Aybars Dec 11 2026.
set -euo pipefail
url="${1:?usage: utah_get.sh <https://weather.utah.edu/...> [out]}"
case "$url" in
  https://weather.utah.edu/*) ;;
  *) echo "utah_get.sh: only https://weather.utah.edu/ URLs" >&2; exit 2 ;;
esac
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
base="${SSL_CERT_FILE:-/etc/ssl/certs/ca-certificates.crt}"
bundle="$(mktemp)"
trap 'rm -f "$bundle"' EXIT
cat "$base" "$here/certs/emsign-root-ca-g1.pem" > "$bundle"
curl -fsS --max-time 60 --cacert "$bundle" -A "storm-chaser (github.com/tefla1337/Storm-chaser)" \
  -o "${2:-/dev/stdout}" "$url"

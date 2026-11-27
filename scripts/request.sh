#!/usr/bin/env bash
# The TLS name is web.lab; connect it to this exercise's current public IP.
set -euo pipefail
ip=$(terraform output -raw web_ipv4)
case "${1:-}" in
  live|health) args=() ;;
  reports|control)
    [[ "${2:-}" =~ ^[1-9][0-9]{0,3}$ ]] || { echo 'Supply a revision (1..9999).' >&2; exit 2; }
    args=(-H 'Content-Type: application/json' --data "{\"revision\":$2}") ;;
  *) echo 'Usage: scripts/request.sh live|health|reports N|control N' >&2; exit 2 ;;
esac
curl --silent --show-error --noproxy '*' --cacert trust/web.pem --tlsv1.2 --max-time 18 \
  --resolve "web.lab:443:$ip" --write-out '\n%{http_code}\n' "${args[@]}" "https://web.lab/$1"

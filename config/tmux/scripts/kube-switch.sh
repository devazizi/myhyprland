#!/usr/bin/env bash
# Fuzzy switch kube context or namespace. Arg 1: context | namespace
. "$(dirname "$0")/_fzf-theme.sh"
case "${1:-context}" in
  context)
    cur=$(kubectl config current-context 2>/dev/null)
    sel=$(kubectl config get-contexts -o name | fzf --header="current: ${cur:-none}") || exit 0
    kubectl config use-context "$sel" >/dev/null ;;
  namespace)
    sel=$(kubectl get namespaces -o name --request-timeout=5s | cut -d/ -f2 \
      | fzf --header="context: $(kubectl config current-context 2>/dev/null)") || exit 0
    kubectl config set-context --current --namespace="$sel" >/dev/null ;;
  *) echo "usage: $0 context|namespace" >&2; exit 2 ;;
esac
tmux refresh-client -S

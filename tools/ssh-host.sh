#!/bin/bash
# Run a local test SSH server on 127.0.0.1:2222 as the current user.
# Use a dedicated host key and accept only artifacts/ssh/client_ed25519.
# Leave system settings and ~/.ssh unchanged.
# Usage: tools/ssh-host.sh            start the server (Ctrl+C to stop)
#         tools/ssh-host.sh test      test the connection
set -euo pipefail
unset CDPATH
source "$(dirname "$0")/env.sh"
if [[ $# -gt 1 || ( $# -eq 1 && $1 != test ) ]]; then
    echo "Usage: $0 [test]" >&2
    exit 2
fi
dir="$ARTIFACTS/ssh"
mkdir -p "$dir"
chmod 700 "$dir"
[[ -f $dir/host_ed25519 ]] || ssh-keygen -q -t ed25519 -N '' -C 'zed-ios test host' -f "$dir/host_ed25519"
[[ -f $dir/client_ed25519 ]] || ssh-keygen -q -t ed25519 -N '' -C 'zed-ios test client' -f "$dir/client_ed25519"
cp "$dir/client_ed25519.pub" "$dir/authorized_keys"
chmod 600 "$dir/authorized_keys"
cat > "$dir/sshd_config" <<CONFIG
Port 2222
ListenAddress 127.0.0.1
HostKey $dir/host_ed25519
PidFile $dir/sshd.pid
AuthorizedKeysFile $dir/authorized_keys
PasswordAuthentication no
KbdInteractiveAuthentication no
UsePAM no
StrictModes no
AllowTcpForwarding yes
Subsystem sftp /usr/libexec/sftp-server
CONFIG
if [[ ${1:-} == test ]]; then
    exec ssh -p 2222 -i "$dir/client_ed25519" -o IdentitiesOnly=yes -o BatchMode=yes \
        -o UserKnownHostsFile="$dir/known_hosts" -o StrictHostKeyChecking=accept-new \
        "$USER@127.0.0.1" 'uname -sm && echo ok'
fi
exec /usr/sbin/sshd -D -e -f "$dir/sshd_config"

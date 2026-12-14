#!/bin/bash
# Lance au premier plan un serveur SSH de test sur 127.0.0.1:2222, avec le compte courant.
# Il utilise sa propre clé d'hôte et n'accepte que la clé artefacts/ssh/client_ed25519.
# Aucun réglage système ni fichier de ~/.ssh n'est modifié.
# Usage : outillage/hote-ssh.sh            lance le serveur (Ctrl+C pour l'arrêter)
#         outillage/hote-ssh.sh essai      vérifie une connexion
set -euo pipefail
unset CDPATH
source "$(dirname "$0")/env.sh"
dir="$ARTEFACTS/ssh"
mkdir -p "$dir"
chmod 700 "$dir"
[[ -f $dir/hote_ed25519 ]] || ssh-keygen -q -t ed25519 -N '' -C 'zed-ios hote de test' -f "$dir/hote_ed25519"
[[ -f $dir/client_ed25519 ]] || ssh-keygen -q -t ed25519 -N '' -C 'zed-ios client de test' -f "$dir/client_ed25519"
cp "$dir/client_ed25519.pub" "$dir/authorized_keys"
chmod 600 "$dir/authorized_keys"
cat > "$dir/sshd_config" <<CONFIG
Port 2222
ListenAddress 127.0.0.1
HostKey $dir/hote_ed25519
PidFile $dir/sshd.pid
AuthorizedKeysFile $dir/authorized_keys
PasswordAuthentication no
KbdInteractiveAuthentication no
UsePAM no
StrictModes no
AllowTcpForwarding yes
Subsystem sftp /usr/libexec/sftp-server
CONFIG
if [[ ${1:-} == essai ]]; then
    exec ssh -p 2222 -i "$dir/client_ed25519" -o IdentitiesOnly=yes -o BatchMode=yes \
        -o UserKnownHostsFile="$dir/known_hosts" -o StrictHostKeyChecking=accept-new \
        "$USER@127.0.0.1" 'uname -sm && echo ok'
fi
exec /usr/sbin/sshd -D -e -f "$dir/sshd_config"

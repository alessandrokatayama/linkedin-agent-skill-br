#!/bin/sh
# Instala a skill linkedin-agent-skill-br no diretório de skills do agente.
#
# Uso:
#   ./instalar.sh [diretorio-destino]
#
# Destino padrão: ~/.claude/skills/linkedin-agent-skill-br
# (ou $LI_SKILL_DIR, se definida). Se já houver instalação, ela é movida
# para um backup com data/hora e o seu perfil.yaml (e a pasta dados/,
# se existir) é preservado na nova instalação — nunca apagado.
set -eu

ORIGEM="$(cd "$(dirname "$0")" && pwd)"
DESTINO="${1:-${LI_SKILL_DIR:-$HOME/.claude/skills/linkedin-agent-skill-br}}"

echo "Instalando linkedin-agent-skill-br"
echo "  origem:  $ORIGEM"
echo "  destino: $DESTINO"

if command -v python3 >/dev/null 2>&1; then
  if ! python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)'; then
    echo "Aviso: Python 3.10+ é recomendado (encontrado: $(python3 --version 2>&1))." >&2
  fi
else
  echo "Aviso: python3 não encontrado no PATH; os scripts precisam dele." >&2
fi

# Preserva configuração/dados do usuário antes de qualquer troca.
PRESERVAR="$(mktemp -d)"
trap 'rm -rf "$PRESERVAR"' EXIT
if [ -f "$DESTINO/perfil.yaml" ]; then
  cp "$DESTINO/perfil.yaml" "$PRESERVAR/perfil.yaml"
  echo "perfil.yaml existente será preservado."
fi
if [ -d "$DESTINO/dados" ]; then
  cp -R "$DESTINO/dados" "$PRESERVAR/dados"
  echo "pasta dados/ existente será preservada."
fi

if [ -e "$DESTINO" ]; then
  BACKUP="$DESTINO.bak-$(date +%Y%m%d%H%M%S)"
  mv "$DESTINO" "$BACKUP"
  echo "Instalação anterior movida para backup: $BACKUP"
fi

mkdir -p "$DESTINO"
# Copia tudo, menos .git, caches e o perfil.yaml da origem (o do destino,
# preservado acima, tem prioridade; sem ele, o da origem é aproveitado).
(cd "$ORIGEM" && tar cf - \
  --exclude='./.git' --exclude='__pycache__' --exclude='*.pyc' \
  --exclude='./perfil.yaml' .) | (cd "$DESTINO" && tar xf -)

if [ -f "$PRESERVAR/perfil.yaml" ]; then
  cp "$PRESERVAR/perfil.yaml" "$DESTINO/perfil.yaml"
elif [ -f "$ORIGEM/perfil.yaml" ]; then
  cp "$ORIGEM/perfil.yaml" "$DESTINO/perfil.yaml"
  echo "perfil.yaml da origem copiado."
fi
if [ -d "$PRESERVAR/dados" ]; then
  cp -R "$PRESERVAR/dados" "$DESTINO/dados"
fi

# O bit executável pode se perder em download/push; garante aqui.
chmod +x "$DESTINO/li" "$DESTINO/instalar.sh" "$DESTINO/li.py" 2>/dev/null || true

echo "Instalado em: $DESTINO"
if [ ! -f "$DESTINO/perfil.yaml" ]; then
  echo "Próximo passo: copie perfil.example.yaml para perfil.yaml e configure seu perfil."
fi
echo "Teste com: python3 \"$DESTINO/li.py\" ajuda"

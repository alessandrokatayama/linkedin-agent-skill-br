# Instala a skill linkedin-agent-skill-br no diretório de skills do agente.
#
# Uso:
#   .\instalar.ps1 [-Destino <diretorio>]
#
# Destino padrão: $HOME\.claude\skills\linkedin-agent-skill-br
# (ou $env:LI_SKILL_DIR, se definida). Se já houver instalação, ela é
# movida para um backup com data/hora e o seu perfil.yaml (e a pasta
# dados\, se existir) é preservado na nova instalação — nunca apagado.
param(
    [string]$Destino = $(if ($env:LI_SKILL_DIR) { $env:LI_SKILL_DIR }
                         else { Join-Path $HOME ".claude\skills\linkedin-agent-skill-br" })
)

$ErrorActionPreference = "Stop"
$Origem = $PSScriptRoot

Write-Host "Instalando linkedin-agent-skill-br"
Write-Host "  origem:  $Origem"
Write-Host "  destino: $Destino"

$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) { $python = Get-Command python3 -ErrorAction SilentlyContinue }
if ($python) {
    & $python.Source -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)"
    if ($LASTEXITCODE -ne 0) {
        Write-Warning "Python 3.10+ é recomendado."
    }
} else {
    Write-Warning "python não encontrado no PATH; os scripts precisam dele."
}

# Preserva configuração/dados do usuário antes de qualquer troca.
$Preservar = Join-Path ([System.IO.Path]::GetTempPath()) ("li-skill-" + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path $Preservar | Out-Null
try {
    $perfilDestino = Join-Path $Destino "perfil.yaml"
    $dadosDestino = Join-Path $Destino "dados"
    if (Test-Path $perfilDestino) {
        Copy-Item $perfilDestino (Join-Path $Preservar "perfil.yaml")
        Write-Host "perfil.yaml existente será preservado."
    }
    if (Test-Path $dadosDestino) {
        Copy-Item $dadosDestino (Join-Path $Preservar "dados") -Recurse
        Write-Host "pasta dados\ existente será preservada."
    }

    if (Test-Path $Destino) {
        $Backup = "$Destino.bak-" + (Get-Date -Format "yyyyMMddHHmmss")
        Move-Item $Destino $Backup
        Write-Host "Instalação anterior movida para backup: $Backup"
    }

    New-Item -ItemType Directory -Path $Destino -Force | Out-Null
    # Copia tudo, menos .git, caches e o perfil.yaml da origem (o do
    # destino, preservado acima, tem prioridade).
    Get-ChildItem $Origem -Force |
        Where-Object { $_.Name -notin @(".git", "__pycache__", "perfil.yaml") } |
        ForEach-Object { Copy-Item $_.FullName $Destino -Recurse -Force }
    Get-ChildItem $Destino -Recurse -Directory -Filter "__pycache__" |
        Remove-Item -Recurse -Force

    $perfilPreservado = Join-Path $Preservar "perfil.yaml"
    $perfilOrigem = Join-Path $Origem "perfil.yaml"
    if (Test-Path $perfilPreservado) {
        Copy-Item $perfilPreservado $perfilDestino -Force
    } elseif (Test-Path $perfilOrigem) {
        Copy-Item $perfilOrigem $perfilDestino
        Write-Host "perfil.yaml da origem copiado."
    }
    $dadosPreservados = Join-Path $Preservar "dados"
    if (Test-Path $dadosPreservados) {
        Copy-Item $dadosPreservados $dadosDestino -Recurse -Force
    }
}
finally {
    Remove-Item $Preservar -Recurse -Force -ErrorAction SilentlyContinue
}

Write-Host "Instalado em: $Destino"
if (-not (Test-Path (Join-Path $Destino "perfil.yaml"))) {
    Write-Host "Próximo passo: copie perfil.example.yaml para perfil.yaml e configure seu perfil."
}
Write-Host "Teste com: python `"$Destino\li.py`" ajuda"

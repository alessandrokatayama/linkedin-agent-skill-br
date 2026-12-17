# Changelog

## 0.2.0 — não lançado
- Pacote de paridade com as skills irmãs: instaladores `instalar.sh`/`instalar.ps1` (backup da instalação anterior, `perfil.yaml` do usuário preservado), comando único `li` (`li.py` + atalhos `li`/`li.bat`) delegando aos scripts, `pyproject.toml` (requires-python >=3.10, fonte única da versão) e `.claude-plugin/plugin.json`.
- `calendario.py`: feriados configuráveis (`--feriados`), validação de dias da semana e de hora.
- `verificar.py`: mais variações de engagement bait detectadas.
- `nicho.py`: subcomandos `buscar` e `remover`, validação de tipo.
- `metricas.py`: CSV aceita números como `1200.0`.
- `arte.py`: validação de posição/escala/margem antes de exigir o Pillow.
- Suíte de testes expandida (casos de borda dos scripts, CLI `li`, consistência de versão, instalador executado de verdade).
- `docs/ci-workflow-exemplo.yml`: workflow de CI sugerido, para o dono mover para `.github/workflows/`.

## 0.1.0 — não lançado
- Estrutura inicial da skill genérica e configurável via `perfil.yaml`.
- `SKILL.md` com fluxo do ciclo, autonomia por funcionalidade e travas de aprovação.
- Referências: pesquisa de nicho, cores/identidade, engajamento, comentários, agendamento e inventário completo de funcionalidades da plataforma.
- Scripts stdlib: `calendario.py`, `metricas.py`, `verificar.py`, `arte.py`, `nicho.py`, com testes.
- Exemplo rotulado de ciclo em `examples/` (sem virar padrão do código).

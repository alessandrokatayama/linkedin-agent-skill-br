# linkedin-agent-skill-br

Skill de agente para gerenciar o LinkedIn **do perfil de quem usar**: pesquisa de nicho, conteúdo, cores/identidade visual, engajamento, comentários, agendamento e métricas — com aprovação humana em tudo que sai em nome do dono do perfil.

Nada de autor, empresa, marca, cores ou posicionamento é fixo no código. Tudo que é do usuário vive em `perfil.yaml` (local, fora do Git). Copie `perfil.example.yaml`, preencha com os dados do seu perfil e a skill se adapta.

## Módulos
- **Pesquisa**: nicho, cores/identidade, engajamento, comentários (`references/`)
- **Conteúdo**: calendário, texto, arte, todos os formatos da plataforma
- **Operação**: agendamento nativo, engajamento assistido, rede, mensagens, página de empresa, grupos, eventos, vagas, analytics (`references/funcionalidades.md`)
- **Scripts** (Python stdlib): `calendario.py`, `metricas.py`, `verificar.py`, `arte.py`, `nicho.py`

## Instalação
Requer Python 3.10+. O instalador copia a skill para o diretório de skills do agente (`~/.claude/skills/linkedin-agent-skill-br` por padrão), faz backup da instalação anterior e **preserva seu `perfil.yaml`**:

```bash
./instalar.sh            # Mac/Linux; destino opcional como argumento
```
```powershell
.\instalar.ps1           # Windows; -Destino opcional
```

Se o bit executável se perder no download, restaure com `chmod +x li instalar.sh`.

## Comando único `li`
```bash
./li ajuda
./li versao
./li calendario --inicio 2026-12-21 --temas "Tema A,Tema B" --feriados 2026-12-25
./li verificar post.txt
./li metricas ranking metricas.json
./li nicho listar
./li arte arte.png logo.png saida.png
```
No Windows, `li.bat` faz o mesmo papel. Cada subcomando aceita `--help`. São ferramentas locais: nada aqui publica ou agenda.

## Travas
- Nada publica, agenda, responde, comenta, conecta ou manda DM sem aprovação explícita do dono do perfil.
- Confirmar a identidade do perfil logado antes de qualquer ação.
- Sem automação em massa e sem scraping em massa.
- Nunca inventar números, clientes ou resultados; métrica indisponível é declarada.
- Credenciais nunca no repositório; `perfil.yaml` real fora do Git (ver `.gitignore`). LGPD: dados pessoais mínimos.

## Como usar
1. Instale (acima) ou clone o repositório.
2. Copie `perfil.example.yaml` para `perfil.yaml` e configure autor, empresa, posicionamento, identidade visual e rotina.
3. Leia `SKILL.md` (manual do agente) e as referências do módulo que for usar.
4. Gere o calendário do ciclo com `./li calendario`, crie o pacote texto+arte, aprove, agende.
5. Ao fim do ciclo, registre métricas e use `./li metricas ranking` no próximo calendário.

## Testes
```bash
python3 -m unittest discover -s tests -v
```
O teste de composição de logo usa Pillow se estiver instalado (`pip install Pillow`); sem ele, esse teste é pulado e o `arte.py` falha com mensagem clara.

## CI
O workflow de testes sugerido está em `docs/ci-workflow-exemplo.yml`. Para ativar, o dono do repositório move o arquivo para `.github/workflows/testes.yml` (automações sem permissão de workflows não conseguem escrever lá).

Versão 0.2.0 (não lançada). A versão tem fonte única em `pyproject.toml`. Ver `CHANGELOG.md`.

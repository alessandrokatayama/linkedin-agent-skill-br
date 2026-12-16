# linkedin-agent-skill-br

Skill de agente para gerenciar o LinkedIn **do perfil de quem usar**: pesquisa de nicho, conteúdo, cores/identidade visual, engajamento, comentários, agendamento e métricas — com aprovação humana em tudo que sai em nome do dono do perfil.

Nada de autor, empresa, marca, cores ou posicionamento é fixo no código. Tudo que é do usuário vive em `perfil.yaml` (local, fora do Git). Copie `perfil.example.yaml`, preencha com os dados do seu perfil e a skill se adapta.

## Módulos
- **Pesquisa**: nicho, cores/identidade, engajamento, comentários (`references/`)
- **Conteúdo**: calendário, texto, arte, todos os formatos da plataforma
- **Operação**: agendamento nativo, engajamento assistido, rede, mensagens, página de empresa, grupos, eventos, vagas, analytics (`references/funcionalidades.md`)
- **Scripts** (Python stdlib): `calendario.py`, `metricas.py`, `verificar.py`, `arte.py`, `nicho.py`

## Travas
- Nada publica, agenda, responde, comenta, conecta ou manda DM sem aprovação explícita do dono do perfil.
- Confirmar a identidade do perfil logado antes de qualquer ação.
- Sem automação em massa e sem scraping em massa.
- Nunca inventar números, clientes ou resultados; métrica indisponível é declarada.
- Credenciais nunca no repositório; `perfil.yaml` real fora do Git (ver `.gitignore`). LGPD: dados pessoais mínimos.

## Como usar
1. Copie `perfil.example.yaml` para `perfil.yaml` e configure autor, empresa, posicionamento, identidade visual e rotina.
2. Leia `SKILL.md` (manual do agente) e as referências do módulo que for usar.
3. Gere o calendário do ciclo, crie o pacote texto+arte, aprove, agende.
4. Ao fim do ciclo, registre métricas com `scripts/metricas.py` e use o ranking no próximo calendário.

## Testes
```bash
python3 -m unittest discover -s tests -v
```

Versão 0.1.0 (não lançada). Ver `CHANGELOG.md`.

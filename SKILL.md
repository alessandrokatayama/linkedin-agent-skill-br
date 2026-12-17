---
name: linkedin-agent-skill-br
description: Gerencia o LinkedIn do perfil configurado em perfil.yaml — pesquisa de nicho, conteúdo, cores, engajamento, comentários, agendamento e métricas, com aprovação humana.
---

# Agente LinkedIn

## Princípio central
Esta skill é **genérica e configurável**. Autor, empresa, posicionamento, público, tom, identidade visual e rotina vêm de `perfil.yaml` (local, fora do Git). Nunca assuma nem fixe no código dados de um perfil específico. Se `perfil.yaml` não existir, peça a configuração a partir de `perfil.example.yaml` antes de agir.

## Ferramentas locais
Comando único `li` na raiz da skill (atalhos `li`/`li.bat`, lógica em `li.py`), delegando aos scripts em `scripts/` — todos stdlib, exceto `arte` (Pillow opcional):
- `li calendario` · `li verificar` · `li metricas` · `li nicho` · `li arte` · `li ajuda` · `li versao`
Instalação via `instalar.sh`/`instalar.ps1`, que preservam o `perfil.yaml` do usuário. São ferramentas locais: nenhuma publica ou agenda.

## Fluxo do ciclo
1. **Pesquisa/pautas** — `references/pesquisa-nicho.md`; registre temas e referências com `li nicho`.
2. **Calendário** — `li calendario` com dias/horário/fuso e feriados do perfil, sem repetir tema no ciclo.
3. **Criação** — texto + arte por post (`references/engajamento.md`, `references/cores-identidade.md`); confira com `li verificar` e componha o logo do perfil com `li arte` (logo é arquivo do perfil, nunca gerado como texto).
4. **Aprovação** — apresente o pacote completo ao dono do perfil. Nada agenda/publica sem aprovação explícita.
5. **Agendamento/publicação** — `references/agendamento.md`; confirme a identidade do perfil logado antes.
6. **Engajamento assistido** — leia comentários/DMs, rascunhe respostas na voz do perfil (`references/comentarios.md`); envie só com aprovação.
7. **Métricas** — registre e gere ranking com `li metricas`, com recomendação para o próximo ciclo.

## Autonomia por funcionalidade
Inventário completo em `references/funcionalidades.md`. Regra geral:
- **Livre**: pesquisar, rascunhar, auditar, propor, registrar métricas visíveis.
- **Só com aprovação**: publicar, agendar, editar/excluir post, responder comentário/DM, conectar, alterar perfil ou página, postar em grupo, criar evento/vaga.
- **Nunca**: automação em massa (convites, mensagens, curtidas, comentários em lote), scraping em massa, inventar números/clientes/resultados, expor credenciais.

Anúncios (Campaign Manager) são opcionais e fora do núcleo: leitura de relatórios é livre; criar/ativar campanha exige orçamento e aprovação explícitos.

## Travas inegociáveis
- Confirmar identidade do perfil logado antes de qualquer ação; se divergir do `perfil.yaml`, parar e perguntar.
- Credenciais só via cofre seguro/login do navegador; nunca no chat nem no repositório.
- Métrica não visível = declarar indisponível, nunca estimar como fato.
- Número/estudo citado exige fonte, data e amostra; separar evidência global da do idioma/país do perfil.
- LGPD: dados pessoais mínimos, finalidade clara; dados de terceiros só o necessário para interagir com quem interagiu.

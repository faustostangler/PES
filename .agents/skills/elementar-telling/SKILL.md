---
name: elementar-telling
description: >-
  Write long-form, high-retention investigative SEO blog articles (2,000-3,000 words) in Brazilian Portuguese using a conversational, data-dense, relatable journalist voice (Conversacional Escrito Polido). Trigger whenever the user asks for investigative blog articles, consumer/regulatory exposés ("a farsa/fraude de X"), structural comparative essays ("por que o Brasil não faz como X"), corporate rise-and-fall autopsies, urban/fiscal/geopolitical diagnostics, or market disruption analyses. Loads live SSOT instructions from Google Docs (elementar-telling + universal-antipattern-style-guide).
---

# Elementar Telling (SSOT — Google Docs)

Fonte única de verdade (SSOT): https://docs.google.com/document/d/1RVybDkeEr0Y_QOS5WctaA9xfjuikZS0S0aduPZlZBlo/edit

## Procedimento obrigatório

1. Antes de planejar, redigir ou revisar o artigo, carregue **ambas** as fontes SSOT atualizadas:
   - Este guia (`elementar-telling`):
     ```bash
     gdocs readonly read 1RVybDkeEr0Y_QOS5WctaA9xfjuikZS0S0aduPZlZBlo
     ```
   - Dependência obrigatória **`universal-antipattern-style-guide`** ([../universal-antipattern-style-guide/SKILL.md](../universal-antipattern-style-guide/SKILL.md)):
     ```bash
     gdocs readonly read 1jGIsvA8Vt4ddFNmyPxPxJNDDM33MjCD5mzIwnu3tN18 --tab t.0
     ```
2. Siga integralmente o workflow de 5 estágios, playbooks de sub-arquétipos, Hammer / Aphoristic Closers, voz e micro-ritmo, e todas as regras do SSOT Universal (zero data tables, zero em-dashes, vocabulário restrito, padrões construtivos).
3. **Regra SSOT**: nunca copie, resuma ou replique instruções, playbooks ou exemplos dentro desta pasta. Toda edição deve ser feita exclusivamente nos Google Docs acima.
4. Se `gdocs` retornar erro de autenticação, peça ao usuário para reconectar o plugin `gdocs` no Plugins Manager antes de prosseguir.

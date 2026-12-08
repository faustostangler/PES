---
name: universal-antipattern-style-guide
description: Carrega e impõe o Universal Style & Antipattern Guide (SSOT no Google Docs) contendo padrões construtivos universais (explicações de segunda ordem, metáforas estruturantes, criação orgânica de conceitos) e anti-padrões (vocabulário, estilo/escolha lexical, construção e zero data tables). Use sempre que escrever, reescrever, expandir, editar ou revisar textos em prosa, artigos, ensaios ou saídas de pipelines de escrita. 
---

# Universal Antipattern Style Guide (SSOT — Google Docs)

Fonte única de verdade (SSOT): https://docs.google.com/document/d/1jGIsvA8Vt4ddFNmyPxPxJNDDM33MjCD5mzIwnu3tN18/edit?tab=t.0

## Procedimento obrigatório

1. Antes de escrever, editar ou revisar qualquer texto, carregue a versão atualizada do documento executando:
   ```bash
   gdocs readonly read 1jGIsvA8Vt4ddFNmyPxPxJNDDM33MjCD5mzIwnu3tN18 --tab t.0
   ```
   *(Alternativa em Markdown puro: `gdocs readonly export 1jGIsvA8Vt4ddFNmyPxPxJNDDM33MjCD5mzIwnu3tN18 --format md`.)*
2. Aplique integralmente todos os padrões construtivos e anti-padrões retornados (segunda ordem, metáforas estruturantes, conceitos próprios orgânicos, vocabulário, estilo/escolha lexical, construção e zero data tables).
3. **Regra SSOT**: nunca copie, resuma ou replique a lista de anti-padrões dentro deste arquivo. Toda alteração deve ser feita exclusivamente no Google Doc acima.
4. Se `gdocs` retornar erro de autenticação, peça ao usuário para reconectar o plugin `gdocs` no Plugins Manager antes de prosseguir.

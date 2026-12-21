---
name: teleprompter-telling
description: >-
  Transform any structured text, expanded prose, article, or report into a continuous, 100% speakable white-label teleprompter script optimized for TTS, VoiceStudio, AI avatars, or video narration. Applies natural conversational orality (desnominalization, oral unpacking loops, rhetorical hinges, living human phatic texture, inline Extra Info weaving, accordion rhythm, TTS-safe chunking, and moderate TTS normalization) with strict factual fidelity and calibrated everyday analogies. Defaults to neutral white-label orality and supports hybrid channel/persona injection (prompt, profile, or 1-3 sample transcripts), mirroring source language automatically. Trigger whenever the user asks to oralize, "telepromptizar", or adapt text into spoken script/TTS/YouTube monologue. Loads live SSOT instructions from Google Docs (teleprompter-telling + universal-antipattern-style-guide).
---

# Teleprompter Telling (SSOT — Google Docs)

Fonte única de verdade (SSOT): https://docs.google.com/document/d/1y7D2RaQCeOYw0UqoVE71uongQ8CG4N841aF6JI3I_V4/edit

## Procedimento obrigatório

1. Antes de planejar, oralizar ou revisar o roteiro, carregue **ambas** as fontes SSOT atualizadas:
   - Este guia (`teleprompter-telling`):
     ```bash
     gdocs readonly read 1y7D2RaQCeOYw0UqoVE71uongQ8CG4N841aF6JI3I_V4
     ```
   - Dependência obrigatória **`universal-antipattern-style-guide`** ([../universal-antipattern-style-guide/SKILL.md](../universal-antipattern-style-guide/SKILL.md)):
     ```bash
     gdocs readonly read 1jGIsvA8Vt4ddFNmyPxPxJNDDM33MjCD5mzIwnu3tN18 --tab t.0
     ```
2. Siga integralmente o workflow silencioso em 5 estágios, os 4 modos híbridos de entrada white-label (os 8 slots opcionais com herança neutra e zero vazamento), os 7 pilares da oralidade conversacional (incluindo Textura Humana Viva sem lixo de ASR), a normalização moderada para TTS/VoiceStudio, o protocolo de harmonização com o SSOT Universal e a auditoria pré-entrega em 10 pontos.
3. **Regra SSOT**: nunca copie, resuma ou replique instruções, playbooks ou exemplos dentro desta pasta. Toda edição deve ser feita exclusivamente nos Google Docs acima.
4. Se `gdocs` retornar erro de autenticação, peça ao usuário para reconectar o plugin `gdocs` no Plugins Manager antes de prosseguir.

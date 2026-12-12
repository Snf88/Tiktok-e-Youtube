# Canal automático de Shorts e TikTok (custo zero)

Todos os dias, sozinho, este repositório:

1. escolhe um tema (da tua lista `data/ideas_queue.txt` ou inventado pela IA, sem repetir temas antigos);
2. escreve o guião com o **Gemini** (plano gratuito);
3. grava a narração com a voz **Edge TTS** (grátis);
4. cria uma imagem por cena (**Pollinations**, IA grátis; ou fotos **Pexels**, grátis);
5. monta um vídeo vertical 1080×1920 com movimento (zoom/pan), legendas palavra a palavra e música opcional;
6. publica no **YouTube** e envia o vídeo para o teu **Telegram** (para publicares no TikTok com 2 toques).

Tudo corre no **GitHub Actions** (grátis em repositórios públicos). Não precisas de computador ligado.

---

## O que custa? Nada. Mas há limites

| Peça | Grátis? | Limite a saber |
|---|---|---|
| GitHub Actions | Sim (repo público) | O agendamento pode atrasar alguns minutos |
| Gemini API | Sim, plano gratuito | Poucos pedidos por minuto; usamos 1 por dia |
| Edge TTS | Sim | Serviço não oficial da Microsoft; se falhar, repete-se |
| Pollinations / Pexels | Sim | Se falharem, usa-se um fundo abstrato |
| YouTube Data API | Sim | ~6 uploads por dia; **vídeos ficam privados até a Google aprovar a auditoria (grátis)** |
| TikTok API | Sim | Precisa de app aprovada; sem auditoria só publica em "só eu". Por isso usamos o Telegram |
| Telegram | Sim | Vídeos até 50 MB (os nossos têm ~10-20 MB) |

---

## Passo a passo (faz uma vez, ~30 minutos)

> **Regra de ouro:** nunca coles chaves ou palavras-passe no chat nem no código.
> Todas as chaves vão para **Segredos do GitHub**: no repositório, **Settings → Secrets and variables → Actions → New repository secret**.
> Escreves o **nome** exatamente como está aqui e colas o **valor**.

### Passo 1 — Chave do Gemini (guiões)
1. Abre <https://aistudio.google.com/apikey> e entra com a tua conta Google.
2. Clica **Create API key** (se pedir, escolhe "criar projeto novo").
3. Copia a chave e cria o segredo **`GEMINI_API_KEY`** no GitHub.

### Passo 2 — Bot do Telegram (recebes o vídeo no telemóvel)
1. No Telegram, procura **@BotFather**, envia `/newbot`, escolhe um nome. Ele dá-te um **token**.
2. Cria o segredo **`TELEGRAM_BOT_TOKEN`** com esse token.
3. Abre o teu bot novo e envia-lhe "olá" (senão ele não te pode escrever).
4. Procura **@userinfobot**, envia "olá"; ele responde com o teu **Id** (um número).
5. Cria o segredo **`TELEGRAM_CHAT_ID`** com esse número.

### Passo 3 — YouTube (publicação automática)
**3a. Projeto Google Cloud**
1. Abre <https://console.cloud.google.com/> → no topo, **Selecionar projeto → Novo projeto** → nome `shorts-bot` → Criar.
2. Menu → **APIs e serviços → Biblioteca** → procura **YouTube Data API v3** → **Ativar**.

**3b. Ecrã de consentimento**
1. **APIs e serviços → Ecrã de consentimento OAuth** (ou "Google Auth Platform") → tipo **Externo**.
2. Preenche nome da app e o teu email. Em **Público-alvo**, adiciona o teu email como utilizador de teste.
3. **Muito importante:** em **Público-alvo**, clica **Publicar app** para ficar **"Em produção"**.
   Se ficar em "Teste", a autorização expira ao fim de 7 dias e os uploads param.
   (A Google vai avisar que a app "não está verificada": para uso só teu, está bem.)

**3c. Credenciais**
1. **APIs e serviços → Credenciais → Criar credenciais → ID do cliente OAuth**.
2. Tipo: **Aplicação Web**. Em **URIs de redirecionamento autorizados** adiciona:
   `https://developers.google.com/oauthplayground`
3. Cria. Guarda o **ID do cliente** e o **Segredo do cliente**.
4. Cria os segredos **`YOUTUBE_CLIENT_ID`** e **`YOUTUBE_CLIENT_SECRET`**.

**3d. Token de atualização (sem instalar nada)**
1. Abre <https://developers.google.com/oauthplayground>.
2. Roda dentada ⚙️ (canto superior direito) → marca **Use your own OAuth credentials** → cola o ID e o Segredo.
3. À esquerda, na caixa de baixo, escreve `https://www.googleapis.com/auth/youtube.upload` → **Authorize APIs**.
4. Entra com a conta Google **do canal** e aceita (se aparecer "app não verificada": *Avançado → Continuar*).
5. Clica **Exchange authorization code for tokens**. Copia o **Refresh token**.
6. Cria o segredo **`YOUTUBE_REFRESH_TOKEN`**.

(Alternativa para quem tem Python: `python scripts/youtube_auth.py client_secret.json` com um cliente do tipo "App para computador".)

**3e. Pedir para os vídeos serem públicos (auditoria grátis)**
Enquanto a Google não aprovar, **os vídeos enviados pela API ficam privados e não podem passar a públicos**.
Pede a auditoria em <https://support.google.com/youtube/contact/yt_api_form> (formulário *YouTube API Services – Audit and Quota Extension*).
Explica: "ferramenta pessoal que publica 1 Short por dia no meu próprio canal". Demora dias ou semanas.
Até lá, o `config.yaml` tem `privacy: private` e **publicas a partir do Telegram** (passo seguinte). Depois da aprovação, muda para `public`.

### Passo 4 — (Opcional) Pexels para fotos de reserva
<https://www.pexels.com/api/> → cria conta → copia a chave → segredo **`PEXELS_API_KEY`**.

### Passo 5 — Primeiro teste
1. No GitHub: separador **Actions** → **Daily video** → **Run workflow**.
2. Desmarca **Publish** para o primeiro teste → **Run workflow**.
3. Em ~5 minutos, abre a execução → em baixo, **Artifacts → video-N** → descarrega e vê o vídeo.
4. Se estiver bom, corre outra vez com **Publish** marcado. A partir daí, corre sozinho todos os dias (~16:17 UTC).

### Como publicar no TikTok (sem API)
Todos os dias recebes no Telegram o vídeo com título e hashtags. No telemóvel: guardar vídeo → TikTok → **+** → escolher → colar o texto → Publicar. Também podes fazer o mesmo no YouTube enquanto a auditoria não chega.

### Música (opcional)
Descarrega faixas **livres de direitos** da [Biblioteca de áudio do YouTube](https://studio.youtube.com/) (Studio → Biblioteca de áudio) e põe os `.mp3` em `assets/music/`. Uma é escolhida ao acaso por vídeo.

---

## Mudar o canal
Tudo está em **`config.yaml`**: nicho, língua, voz, estilo das imagens, tamanho das legendas, duração.
Para pôr em português: `language: pt-PT` e `voice.name: pt-PT-DuarteNeural`.
Para escolher os próximos temas: escreve-os, um por linha, em `data/ideas_queue.txt`.

## Trabalhar com o Claude
- `CLAUDE.md` explica o projeto ao Claude em poucas linhas (gasta menos tokens).
- Skills em `.claude/skills/`: **make-video** (testar um vídeo), **debug-daily-run** (porque é que falhou),
  **change-niche** (mudar tema/língua/voz), **add-ideas** (encher a fila de ideias).
- Opcional: escreve `@claude ...` num *issue* e o Claude trabalha no GitHub. Usa a tua subscrição Claude:
  no teu computador corre `claude setup-token` e guarda o resultado no segredo **`CLAUDE_CODE_OAUTH_TOKEN`**.

## Para programadores
```bash
pip install -r requirements.txt          # precisa de ffmpeg
python -m pytest -q                       # testes
python -m shorts make --offline           # vídeo de exemplo sem rede nem chaves
python -m shorts make --no-publish        # vídeo real sem publicar (GEMINI_API_KEY)
python -m shorts check                    # que chaves estão configuradas
```

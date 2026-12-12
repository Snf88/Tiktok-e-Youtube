# Lost Ledger — canal automático de Shorts e TikTok (custo zero)

Todos os dias, sozinho, este repositório:

1. escolhe um tema (da tua lista `data/ideas_queue.txt` ou inventado pela IA, sem repetir temas antigos);
2. escreve o guião com o **Gemini** (plano gratuito);
3. grava a narração com a voz **Edge TTS** (grátis);
4. cria uma imagem por cena (**Pollinations**, IA grátis; ou fotos **Pexels**, grátis);
5. monta um vídeo vertical 1080×1920 com movimento (zoom/pan), frase-gancho no início, legendas palavra a palavra, marca do canal e música opcional;
6. cria a **thumbnail/capa**, o título, a descrição e as hashtags;
7. publica no **YouTube** (com a thumbnail) e envia vídeo + capa + texto para o teu **Telegram**;
8. vê as visualizações dos vídeos anteriores e diz à IA quais resultaram melhor, para o próximo ser melhor.

Tudo corre no **GitHub Actions** (grátis em repositórios públicos). Não precisas de computador ligado.

---

## O que custa? Nada. Mas há limites

| Peça | Grátis? | Limite a saber |
|---|---|---|
| GitHub Actions | Sim (repo público) | O agendamento pode atrasar alguns minutos |
| Groq API (guiões) | Sim, plano gratuito sem cartão | Limites diários largos; usamos 1 pedido por dia |
| Gemini API | Opcional | Na UE o plano grátis não está disponível; não é preciso |
| Edge TTS | Sim | Serviço não oficial da Microsoft; se falhar, repete-se |
| Pollinations (imagens IA) | Sim | Sem chave: 1 imagem a cada 45 s e tamanho pequeno (o vídeo demora ~6 min a fazer, não faz mal). Com chave grátis fica melhor |
| Pexels (fotos) | Sim | Reserva se a IA falhar; se tudo falhar, usa-se um fundo abstrato |
| YouTube Data API | Sim | ~6 uploads por dia; **vídeos ficam privados até a Google aprovar a auditoria (grátis)** |
| TikTok API | Sim | Precisa de app aprovada; sem auditoria só publica em "só eu". Por isso usamos o Telegram |
| Telegram | Sim | Vídeos até 50 MB (os nossos têm ~10-20 MB) |

---

## Passo a passo (faz uma vez, ~30 minutos)

> **Regra de ouro:** nunca coles chaves ou palavras-passe no chat nem no código.
> Todas as chaves vão para **Segredos do GitHub**: no repositório, **Settings → Secrets and variables → Actions → New repository secret**.
> Escreves o **nome** exatamente como está aqui e colas o **valor**.

### Passo 1 — Chave de IA para os guiões: Groq (grátis)
O plano grátis do Gemini **não está disponível para projetos na UE** (pede faturação), por isso usamos o **Groq**.
1. Abre <https://console.groq.com/keys> e entra (podes usar "Continue with Google" com o Gmail do canal).
2. **Create API Key** → nome `lost-ledger` → copia a chave (começa por `gsk_`). Só aparece uma vez.
3. Cria o segredo **`GROQ_API_KEY`**.
(Se um dia tiveres o Gemini grátis disponível, junta também **`GEMINI_API_KEY`**; o sistema usa um e o outro como reserva.)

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
3. À esquerda, na caixa de baixo, cola isto (as duas permissões, separadas por espaço) → **Authorize APIs**:
   `https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly`
   (a primeira publica vídeos, a segunda lê as visualizações para a IA aprender o que funciona).
4. Entra com a conta Google **do canal** e aceita (se aparecer "app não verificada": *Avançado → Continuar*).
5. Clica **Exchange authorization code for tokens**. Copia o **Refresh token**.
6. Cria o segredo **`YOUTUBE_REFRESH_TOKEN`**.

(Alternativa para quem tem Python: `python scripts/youtube_auth.py client_secret.json` com um cliente do tipo "App para computador".)

**3e. Pedir para os vídeos serem públicos (auditoria grátis)**
Enquanto a Google não aprovar, **os vídeos enviados pela API ficam privados e não podem passar a públicos**.
Pede a auditoria em <https://support.google.com/youtube/contact/yt_api_form> (formulário *YouTube API Services – Audit and Quota Extension*).
Explica: "ferramenta pessoal que publica 1 Short por dia no meu próprio canal". Demora dias ou semanas.
Até lá, o `config.yaml` tem `privacy: private` e **publicas a partir do Telegram** (passo seguinte). Depois da aprovação, muda para `public`.

### Passo 4 — (Opcionais, mas recomendados) chaves grátis de reserva
- **Pollinations** (imagens melhores, sem marca de água, sem esperar): <https://enter.pollinations.ai> → chave → segredo **`POLLINATIONS_API_KEY`**.
- **Pexels** (fotos de reserva): <https://www.pexels.com/api/> → chave → segredo **`PEXELS_API_KEY`**.
- **Groq** (IA de reserva se o Gemini falhar): <https://console.groq.com/keys> → chave → segredo **`GROQ_API_KEY`**.

### Passo 5 — Primeiro teste
1. No GitHub: separador **Actions** → **Daily video** → **Run workflow**.
2. Desmarca **Publish** para o primeiro teste → **Run workflow**.
3. Em ~5 minutos, abre a execução → em baixo, **Artifacts → video-N** → descarrega e vê o vídeo.
4. Se estiver bom, corre outra vez com **Publish** marcado. A partir daí, corre sozinho todos os dias (~16:17 UTC).

### TikTok — o que é possível (a verdade)
- **Hoje, sem nada:** recebes no Telegram a capa, o vídeo e o texto. No telemóvel: guardar → TikTok → **+** → colar texto → Publicar (~30 s).
- **Com app de programador TikTok (grátis):** o código já suporta dois modos em `config.yaml → publish.tiktok`:
  - `mode: inbox` — o vídeo aparece como rascunho na tua app TikTok; tocas na notificação e em Publicar.
  - `mode: direct` — publica sozinho, mas **só visível para ti** até o TikTok auditar a app.
- **Publicação pública 100% automática no TikTok** exige a auditoria do TikTok, e as regras deles dizem que ferramentas
  para publicar só na própria conta não são o uso pretendido, por isso é provável que recusem. Não usamos truques
  (robôs a clicar no site), porque violam as regras do TikTok e podem banir a conta.
- Se quiseres tentar: <https://developers.tiktok.com> → *Manage apps* → criar app → adicionar **Login Kit** e
  **Content Posting API** → pedir revisão. Depois disso, pede ao Claude para te guiar a gerar o `TIKTOK_REFRESH_TOKEN`.

### Música (opcional)
Descarrega faixas **livres de direitos** da [Biblioteca de áudio do YouTube](https://studio.youtube.com/) (Studio → Biblioteca de áudio) e põe os `.mp3` em `assets/music/`. Uma é escolhida ao acaso por vídeo.

---

## Marca do canal
Em `branding/` tens: `profile-800.png` (foto de perfil YouTube e TikTok), `youtube-banner-2560x1440.png` (banner),
`logo-transparent.png` (logótipo), `watermark-150.png` (marca de água do YouTube: Studio → Personalização → Marca).
Para mudar cores/texto: edita `scripts/make_branding.py` e corre `python scripts/make_branding.py`.

## Email do canal (o Claude trata, tu aprovas)
O Claude lê o email do canal todos os dias, separa ofertas reais de burlas, escreve as respostas como **rascunhos**
no Gmail e manda-te um resumo. **Só envia depois de dizeres "envia"** e nunca aceita preços ou contratos por ti.
As regras estão em `.claude/skills/inbox-triage/SKILL.md`.

## Mudar o canal
Tudo está em **`config.yaml`**: nicho, língua, voz, estilo das imagens, tamanho das legendas, duração.
Para pôr em português: `language: pt-PT` e `voice.name: pt-PT-DuarteNeural`.
Para escolher os próximos temas: escreve-os, um por linha, em `data/ideas_queue.txt`.

## Trabalhar com o Claude
- `CLAUDE.md` explica o projeto ao Claude em poucas linhas (gasta menos tokens).
- Skills em `.claude/skills/`: **make-video** (testar um vídeo), **debug-daily-run** (porque é que falhou),
  **change-niche** (mudar tema/língua/voz), **add-ideas** (encher a fila de ideias), **inbox-triage** (email e patrocínios).
- Opcional: escreve `@claude ...` num *issue* e o Claude trabalha no GitHub. Usa a tua subscrição Claude:
  no teu computador corre `claude setup-token` e guarda o resultado no segredo **`CLAUDE_CODE_OAUTH_TOKEN`**.

## Para programadores
```bash
pip install -r requirements.txt          # precisa de ffmpeg
python -m pytest -q                       # testes
python -m shorts make --offline           # vídeo de exemplo sem rede nem chaves
python -m shorts make --no-publish        # vídeo real sem publicar (GROQ_API_KEY)
python -m shorts check                    # que chaves estão configuradas
```

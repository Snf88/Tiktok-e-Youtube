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
| Cloudflare Workers AI (imagens IA) | Sim, sem cartão | 10 000 neurons/dia; cada vídeo usa ~1 500 |
| Pollinations (reserva) | Sim | Sem chave falha muitas vezes (503) e é lento; é só reserva |
| Pexels (fotos) | Sim | Reserva se a IA falhar; se tudo falhar, usa-se um fundo abstrato |
| YouTube Data API | Sim, sem faturação | ~6 uploads por dia; **vídeos ficam privados até a Google aprovar a auditoria (grátis)** |
| Edge TTS (voz) | Sim | Testado nos servidores do GitHub: funciona. Reserva: gTTS |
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

### Passo 3 — Imagens com IA: Cloudflare (grátis, sem cartão)
O Pollinations sem chave falha muitas vezes (testado: erro 503), por isso a fonte principal é o Cloudflare.
O plano grátis dá 10 000 "neurons" por dia; cada vídeo gasta cerca de 1 500.
1. Cria conta em <https://dash.cloudflare.com/sign-up> (com o Gmail do canal). Não pede cartão.
2. No painel, menu da esquerda **Compute & AI → Workers AI** (ou **AI → Workers AI**). Copia o **Account ID**
   (também aparece no URL: `dash.cloudflare.com/<ACCOUNT_ID>/...`). Segredo **`CLOUDFLARE_ACCOUNT_ID`**.
3. No mesmo ecrã, **Use REST API → Create a Workers AI API Token** (ou: ícone de perfil → **My Profile → API Tokens →
   Create Token → modelo "Workers AI"**) → **Create Token** → copia. Segredo **`CLOUDFLARE_API_TOKEN`**.

### Passo 4 — YouTube (publicação automática)
> Faz tudo isto **com a conta Google do canal Lost Ledger** (canto superior direito do Google Cloud). No modo "Pessoal"
> só a conta que cria a app a pode usar.

**4a. Projeto e API**
1. <https://console.cloud.google.com/projectcreate> → nome `lost-ledger` → **Criar**. Não é preciso faturação.
2. <https://console.cloud.google.com/apis/library/youtube.googleapis.com> → confirma que está no projeto `lost-ledger` → **Ativar**.

**4b. App OAuth em modo Pessoal** (sem verificação da Google e sem expirar ao fim de 7 dias)
1. <https://console.cloud.google.com/auth/overview> → **Get started / Começar**.
2. Nome da app: `Lost Ledger Bot`; email de suporte: o do canal.
3. Em **Público-alvo / Audience** escolhe **Pessoal / Personal**. (Esta escolha não se pode mudar depois.)
   Se a opção Pessoal não aparecer: escolhe **Externo**, adiciona o email do canal em *Utilizadores de teste* e depois,
   em **Público-alvo**, carrega em **Publicar app** para ficar "Em produção". Se ficar em "Teste", o token morre em 7 dias.
4. Aceita os termos → **Criar**.

**4c. Cliente OAuth**
1. <https://console.cloud.google.com/auth/clients> → **Criar cliente**.
2. Tipo: **Aplicação Web**. Em **URIs de redirecionamento autorizados** adiciona exatamente:
   `https://developers.google.com/oauthplayground`
3. **Criar** → copia o **ID do cliente** e o **Segredo do cliente** → segredos **`YOUTUBE_CLIENT_ID`** e **`YOUTUBE_CLIENT_SECRET`**.

**4d. Token de atualização (sem instalar nada)**
1. Abre <https://developers.google.com/oauthplayground>.
2. Roda dentada ⚙️ (canto superior direito) → marca **Use your own OAuth credentials** → cola o ID e o Segredo → fecha.
3. À esquerda, na caixa "Input your own scopes", cola (as duas, separadas por espaço) → **Authorize APIs**:
   `https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly`
4. Entra com a conta do canal e aceita (se aparecer "app não verificada": *Avançado → Continuar*).
   Se perguntar qual canal, escolhe **Lost Ledger**.
5. **Exchange authorization code for tokens** → copia o **Refresh token** (começa por `1//`) → segredo **`YOUTUBE_REFRESH_TOKEN`**.

(Alternativa para quem tem Python: `python scripts/youtube_auth.py client_secret.json` com um cliente "App para computador".)

**4e. Pedir para os vídeos serem públicos (auditoria grátis)**
Enquanto a Google não aprovar, **os vídeos enviados pela API ficam privados e não podem passar a públicos**.
Pede a auditoria em <https://support.google.com/youtube/contact/yt_api_form> (formulário *YouTube API Services – Audit and Quota Extension*).
Explica: "ferramenta pessoal que publica 1 Short por dia no meu próprio canal". Demora dias ou semanas.
Até lá, o `config.yaml` tem `privacy: private` e **publicas a partir do Telegram**. Depois da aprovação, muda para `public`.

### Passo 5 — (Opcionais) reservas grátis
- **Pexels** (fotos se a IA falhar): <https://www.pexels.com/api/> → chave → segredo **`PEXELS_API_KEY`**.
- **Pollinations** (outra IA de imagens): <https://enter.pollinations.ai> → chave → segredo **`POLLINATIONS_API_KEY`**.

### Passo 6 — Verificar tudo sem publicar
**Actions → Smoke test (nothing is published) → Run workflow**. No fim, o resumo mostra ✅ ou ❌ para cada serviço.
Não envia mensagens nem publica nada.

### Passo 7 — Primeiro vídeo
1. **Actions → Daily video → Run workflow**, com **Publish** desmarcado.
2. Em ~8 minutos, abre a execução → **Artifacts → video-N** → descarrega e vê o vídeo e a capa.
3. Se estiver bom, corre outra vez com **Publish** marcado. A partir daí corre sozinho todos os dias (~16:17 UTC).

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

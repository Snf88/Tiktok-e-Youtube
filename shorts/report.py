"""Weekly report for the owner (Telegram + reports/<date>.md), every Monday.

Owner rules (12 Dec 2026): every week report (a) what went wrong and what was improved, which skills were used and
added; (b) how YouTube and TikTok views evolved and what is holding them back; (c) new monetization ideas,
new apps/platforms and new channel ideas. TikTok has no free stats API for an
unaudited app, so the owner sends "tiktok <views> views <n> seguidores" in Telegram and it is stored."""
from __future__ import annotations

import json
import os
import subprocess
from datetime import date, datetime, timedelta, timezone

from . import history, notify, stats, youtube
from .config import ROOT

SNAP = ROOT / "data" / "weekly.json"


def _git(*args: str) -> str:
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, timeout=30).stdout.strip()
    except Exception:
        return ""


def _channel() -> dict:
    if not youtube.configured():
        return {}
    try:
        r = youtube._service().channels().list(part="statistics", mine=True).execute()
        st = r["items"][0]["statistics"]
        return {"subs": int(st.get("subscriberCount", 0)), "views": int(st.get("viewCount", 0)),
                "videos": int(st.get("videoCount", 0))}
    except Exception as e:
        print(f"  channel stats skipped: {str(e)[:120]}")
        return {}


def _failed_runs(since: datetime) -> list[str]:
    repo, tok = os.environ.get("GITHUB_REPOSITORY"), os.environ.get("GITHUB_TOKEN")
    if not (repo and tok):
        return []
    import requests
    try:
        r = requests.get(f"https://api.github.com/repos/{repo}/actions/runs",
                         params={"per_page": 100, "created": f">={since:%Y-%m-%d}", "status": "failure"},
                         headers={"Authorization": f"Bearer {tok}"}, timeout=30)
        return [f'{x["name"]} ({x["created_at"][:10]})' for x in r.json().get("workflow_runs", [])]
    except Exception:
        return []


def build(cfg: dict) -> str:
    today = date.today()
    since = datetime.now(timezone.utc) - timedelta(days=7)
    stats.refresh(cfg)
    items = history.load(cfg)
    week = [h for h in items if h.get("date", "") >= f"{since:%Y-%m-%d}"]
    snaps = json.loads(SNAP.read_text(encoding="utf-8")) if SNAP.exists() else []
    ch = _channel()
    prev = snaps[-1] if snaps else {}
    tk_file = ROOT / "data" / "tiktok_stats.json"
    tk = json.loads(tk_file.read_text(encoding="utf-8")) if tk_file.exists() else []

    def delta(now, before):
        return f"{now} ({'+' if now - before >= 0 else ''}{now - before})" if before is not None else f"{now}"

    yt_lines = []
    if ch:
        p = prev.get("youtube", {})
        yt_lines += [f"Subscritores: {delta(ch['subs'], p.get('subs'))}",
                     f"Visualizações totais: {delta(ch['views'], p.get('views'))}",
                     f"Vídeos no canal: {ch['videos']}"]
    best = sorted([h for h in week if h.get("views") is not None], key=lambda h: -h["views"])[:3]
    yt_lines += [f"Top: {h['title'][:60]} ({h['views']} views)" for h in best]
    pcts = [h for h in items[-30:] if h.get("pct_viewed") is not None]
    if pcts:
        avg = sum(h["pct_viewed"] for h in pcts) / len(pcts)
        yt_lines.append(f"% visto em média (últimos {len(pcts)} vídeos): {avg:.0f}% (meta: mais de 60%)")
    blockers = []
    if not any(h.get("youtube_id") for h in week):
        blockers.append("Nenhum vídeo foi enviado para o YouTube esta semana (ver erros abaixo).")
    if not tk or tk[-1]["date"] < f"{since:%Y-%m-%d}":
        blockers.append("Sem números do TikTok esta semana: manda no Telegram, por ex. "
                        "\"tiktok 1200 views 40 seguidores\" (o TikTok não dá estes números de graça por API).")
    tk_lines = []
    if tk:
        last = tk[-1]
        before = next((x for x in reversed(tk[:-1]) if x["date"] < f"{since:%Y-%m-%d}"), None)
        tk_lines.append(f"Views: {delta(last['views'], before and before.get('views'))} (enviado a {last['date']})")
        if "followers" in last:
            tk_lines.append(f"Seguidores: {delta(last['followers'], before and before.get('followers'))}")

    commits = [c for c in _git("log", f"--since={since:%Y-%m-%d}", "--pretty=%s").splitlines()
               if c and not c.startswith("chore: video")]
    fixes = [c for c in commits if any(k in c.lower() for k in ("fix", "owner", "feedback", "never", "bug"))]
    added = sorted({p.split("/")[2] for p in _git("log", f"--since={since:%Y-%m-%d}", "--diff-filter=A",
                                                    "--name-only", "--pretty=", "--", ".claude/skills").splitlines()
                    if p.count("/") >= 2})
    skills = sorted(p.name for p in (ROOT / ".claude" / "skills").iterdir() if p.is_dir())
    fb = json.loads((ROOT / "data" / "feedback.json").read_text(encoding="utf-8"))
    notes = [n["text"] for n in fb.get("notes", []) if n.get("date", "") >= f"{since:%Y-%m-%d}"]
    failed = _failed_runs(since)

    facts = _facts(cfg, items, week, ch, prev, tk, failed)
    sols = _solutions(cfg, facts)
    L = [f"📊 Relatório semanal Lost Ledger ({today:%d/%m/%Y})", ""]
    L += ["✅ O que proponho fazer esta semana (diz-me quais aprovas)"]
    for i, x in enumerate(sols, 1):
        L += [f"{i}. {x['solution']}", f"   Porquê: {x['why']}", f"   Como medimos: {x['measure']}"]
    L += ["", f"🎬 Vídeos feitos esta semana: {len(week)}"]
    L += [f"  • {h['date']}: {h['title'][:70]}" for h in week]
    L += ["", "▶️ YouTube"] + [f"  • {x}" for x in yt_lines or ["sem dados (falta ligação à API)"]]
    L += ["", "🎵 TikTok"] + [f"  • {x}" for x in tk_lines or ["sem números (envia-mos no Telegram)"]]
    L += ["", "🚧 Entraves"] + [f"  • {x}" for x in blockers or ["nenhum detetado"]]
    L += ["", "🛠️ O que correu mal e o que melhorei"] + [f"  • {x[:140]}" for x in _pt(cfg, (fixes or commits)[:15])]
    if failed:
        L += ["", "❌ Execuções que falharam"] + [f"  • {x}" for x in failed[:8]]
    if notes:
        L += ["", "💬 O teu feedback desta semana (já aplicado)"] + [f"  • {n[:110]}" for n in notes[:8]]
    L += ["", f"🧠 Skills no projeto: {', '.join(skills)}",
          f"➕ Skills adicionadas esta semana: {', '.join(added) or 'nenhuma'}",
          "", f"📅 Tema desta semana: {_theme(cfg)}"]
    anim = [c for c in commits if c.lower().startswith("animation")]
    L += ["", "🎞️ Animação esta semana"] + [f"  • {x[:120]}" for x in anim or ["sem mudanças (ver docs/animation-research.md)"]]
    views_now = ch.get("views", 0) - prev.get("youtube", {}).get("views", 0) if ch else 0
    ready = not failed and not notes and len(week) >= 7 and any(h.get("youtube_id") for h in week)
    L += ["", "🇧🇷 Canal brasileiro: " + ("o Lost Ledger parece afinado (7 vídeos, sem falhas nem correções). "
                                       "Se mais uma semana correr assim, avançamos." if ready else
                                       "ainda não. Falta: " + ", ".join(x for x, bad in [
                                           ("semana sem falhas", bool(failed)), ("semana sem correções tuas", bool(notes)),
                                           ("7 vídeos na semana", len(week) < 7),
                                           ("auditoria do YouTube aprovada", not any(h.get("youtube_id") for h in week))]
                                           if bad) + ".")]
    per_day = int(cfg.get("publish", {}).get("per_day", 1))
    if per_day >= 2:
        L += ["", "📈 1 ou 2 vídeos por dia? Já estamos em 2. Mantemos enquanto houver pelo menos 8 vídeos estilo B "
                  "prontos; se não houver, é melhor 1 por dia no estilo do canal do que 2 com um no estilo antigo."]
    else:
        L += ["", "📈 1 ou 2 vídeos por dia? " + ("Os números já justificam testar 2 por dia." if views_now >= 5000 else
                                                "Ainda 1 por dia (passamos a 2 quando houver ~5.000 views por semana).")]
    past_ideas = [i for sn in snaps for i in sn.get("ideas", [])]
    ideas = _ideas(cfg, week, past_ideas)
    for key, title in (("monetization", "💰 Ideias de monetização"), ("platforms", "📱 Novas apps / plataformas"),
                       ("content", "💡 Novas ideias para o canal")):
        if ideas.get(key):
            L += ["", title] + [f"  • {x}" for x in ideas[key]]
    snaps.append({"date": f"{today}", "youtube": ch, "tiktok": tk[-1] if tk else {},
                  "ideas": [x for v in ideas.values() for x in v]})
    SNAP.write_text(json.dumps(snaps[-60:], indent=2) + "\n", encoding="utf-8")
    return "\n".join(L)


def _facts(cfg: dict, items: list[dict], week: list[dict], ch: dict, prev: dict, tk: list, failed: list) -> dict:
    """The week's numbers in one place, for the solutions (LLM prompt and the offline rules)."""
    yt = [h for h in items[-20:] if h.get("youtube_id") and h.get("views") is not None]
    subs_gain = ch.get("subs", 0) - prev.get("youtube", {}).get("subs", 0) if ch else 0
    views_gain = ch.get("views", 0) - prev.get("youtube", {}).get("views", 0) if ch else 0
    music = [p for p in (ROOT / "assets" / "music").glob("*") if p.suffix.lower() in {".mp3", ".m4a", ".wav", ".ogg"}]
    flat = ROOT / "assets" / "flat"
    used = {h.get("topic", "").strip() for h in items}
    ready = 0
    if flat.is_dir():
        for sj in flat.glob("*/script.json"):
            try:
                ready += json.loads(sj.read_text(encoding="utf-8")).get("topic", "").strip() not in used
            except Exception:
                pass
    return {
        "videos": [{"title": h["title"], "views": h["views"], "likes": h.get("likes"), "comments": h.get("comments"),
                    "pct_viewed": h.get("pct_viewed")} for h in yt],
        "views_week": views_gain, "subs_week": subs_gain, "subs_total": ch.get("subs") if ch else None,
        "tiktok": tk[-8:], "failed_runs": len(failed), "music_tracks": len(music),
        "ready_style_b": ready, "per_day": int(cfg.get("publish", {}).get("per_day", 1)),
        "video_seconds": [h.get("seconds") for h in yt if h.get("seconds")],
    }


def _rules(f: dict) -> list[dict]:
    """Offline solutions from simple thresholds: used when no language model is available, and to seed the prompt."""
    out = []
    pct = [v["pct_viewed"] for v in f["videos"] if v.get("pct_viewed") is not None]
    if f["ready_style_b"] < 8:
        out.append({"solution": f"Fazer vídeos estilo B prontos até haver 8 em reserva (agora: {f['ready_style_b']}).",
                    "why": "Sem reserva, a execução diária faz sozinha um vídeo no estilo antigo.",
                    "measure": "Número de vídeos prontos em assets/flat no próximo relatório."})
    if f["music_tracks"] == 0:
        out.append({"solution": "Pôr música de fundo baixinha e sons nas mudanças de cena e nos números que aparecem.",
                    "why": "Os vídeos não têm música nenhuma (a pasta assets/music está vazia); o silêncio por baixo "
                           "da voz faz as pessoas passar à frente mais depressa.",
                    "measure": "% visto dos vídeos com som contra os de antes (meta: mais de 60%)."})
    if pct and sum(pct) / len(pct) < 60:
        best = max((v for v in f["videos"] if v.get("pct_viewed") is not None), key=lambda v: v["pct_viewed"])
        out.append({"solution": "Escrever os próximos guiões como o vídeo mais visto até ao fim: uma imagem absurda "
                                "no primeiro segundo, menos de 80 palavras.",
                    "why": f"Em média as pessoas veem {sum(pct) / len(pct):.0f}% de cada vídeo; o melhor "
                           f"(\"{best['title']}\") chega aos {best['pct_viewed']:.0f}%.",
                    "measure": "% visto de cada vídeo novo."})
    if f["views_week"] > 1000 and f["subs_week"] * 1000 < f["views_week"]:
        out.append({"solution": "Fazer um vídeo longo por semana (5 a 8 minutos) a partir das histórias que já "
                                "resultaram, e ligar cada Short a esse vídeo.",
                    "why": f"{f['views_week']:,} visualizações e só {f['subs_week']} subscritores novos esta semana: "
                           "quem vê Shorts quase nunca subscreve; vídeos longos é que fazem subscrever.",
                    "measure": "Subscritores novos por semana e horas vistas."})
    tk = [x.get("views", 0) for x in f["tiktok"] if isinstance(x, dict)]
    if tk and max(tk) < 500:
        out.append({"solution": "TikTok: série com número no ecrã e versões com mais de 1 minuto.",
                    "why": f"Nenhum vídeo do TikTok passou as {max(tk)} visualizações; séries trazem seguidores e só "
                           "vídeos com mais de 1 minuto entram no programa que paga.",
                    "measure": "Seguidores e visualizações por vídeo no TikTok."})
    return out[:5]


def _solutions(cfg: dict, f: dict) -> list[dict]:
    """Owner, 20 Dec 2026: the report must bring concrete solutions to approve, not only numbers.
    Each item: the action, the evidence from this week's numbers, and how we will know it worked."""
    base = _rules(f)
    if not (os.environ.get("GROQ_API_KEY") or os.environ.get("GEMINI_API_KEY")):
        return base
    from . import llm
    prompt = (
        "You are the growth lead of a small automated faceless YouTube Shorts/TikTok channel (strange history "
        "stories, flat 2D vector animation, English narration, zero budget, the owner is not technical). "
        "Here are this week's numbers as JSON:\n" + json.dumps(f, ensure_ascii=False) +
        "\nAnd the solutions our simple rules already suggest:\n" + json.dumps(base, ensure_ascii=False) +
        "\nGive the 3 to 5 most useful ACTIONS for next week, best first. Each must be something we can do (change "
        "the videos, the animation, the sound, the scripts, the format, the posting), never just a fact or a number. "
        "Base every 'why' on the numbers above (quote them). Only free options; nothing that breaks platform rules. "
        "Write in European Portuguese (pt-PT), simple words, one or two sentences per field. "
        'Return JSON {"solutions": [{"solution": "...", "why": "...", "measure": "..."}]}')
    try:
        r = llm.generate_json(prompt, cfg)
        out = [{k: str(x.get(k, "")).strip() for k in ("solution", "why", "measure")}
               for x in r.get("solutions", []) if isinstance(x, dict) and str(x.get("solution", "")).strip()]
        return out[:5] or base
    except Exception as e:
        print(f"  solutions skipped: {str(e)[:120]}")
        return base


def _pt(cfg: dict, changes: list[str]) -> list[str]:
    """Commit messages are English/technical: turn them into short, simple pt-PT bullets (falls back to raw)."""
    if not changes or not (os.environ.get("GROQ_API_KEY") or os.environ.get("GEMINI_API_KEY")):
        return changes
    from . import llm
    try:
        r = llm.generate_json(
            "Rewrite these code changes from the past week as 3-8 short bullets in European Portuguese (pt-PT), "
            "simple words for a non-programmer channel owner. Each bullet: what was wrong or missing, and what "
            'is better now. Return JSON {"bullets": ["..."]}.\n' + "\n".join(f"- {c}" for c in changes), cfg)
        out = [str(b).strip() for b in r.get("bullets", []) if str(b).strip()]
        return out or changes
    except Exception as e:
        print(f"  report summary skipped: {str(e)[:120]}")
        return changes


def _ideas(cfg: dict, week: list[dict], past: list[str]) -> dict:
    """Owner rule 6: every week new monetization ideas, new apps/platforms and new channel ideas (never repeated)."""
    if not (os.environ.get("GROQ_API_KEY") or os.environ.get("GEMINI_API_KEY")):
        return {}
    from . import llm
    ch = cfg["channel"]
    prompt = (
        f'You advise a small faceless Shorts/TikTok channel "{ch["name"]}" ({ch["niche"]}, English narration, '
        "owner in Portugal, fully automated, budget = zero). Videos this week: "
        + "; ".join(h["title"] for h in week) +
        ". Give NEW, concrete, realistic ideas in European Portuguese (pt-PT), simple words, one sentence each, "
        "with the requirement or threshold when there is one (e.g. YouTube Partner Program needs 1,000 subscribers "
        "plus 10M Shorts views in 90 days or 4,000 watch hours). Only free or zero-cost options; no scams, no "
        "buying followers, nothing that breaks platform rules. Say 'verificar' when you are not sure a programme "
        "is still available in Portugal. Facts to respect: TikTok's old Creator Fund was replaced by the Creator Rewards "
        "Program (10,000 followers, 100,000 views in 30 days, videos over 1 minute, only some countries: verificar); "
        "Byte/Clash and Vine are dead, do not suggest them; avoid apps that pay in points or need deposits. "
        "The channel already ends every video with a question. Do NOT repeat any of these earlier ideas:\n"
        + "\n".join(f"- {p}" for p in past[-60:]) +
        '\nReturn JSON {"monetization": [3 ideas], "platforms": [2-3 new apps or platforms to post or grow on], '
        '"content": [3 new video/series/format ideas]}')
    try:
        r = llm.generate_json(prompt, cfg)
        return {k: [str(x).strip() for x in r.get(k, []) if str(x).strip()][:4]
                for k in ("monetization", "platforms", "content")}
    except Exception as e:
        print(f"  ideas skipped: {str(e)[:120]}")
        return {}


def _theme(cfg: dict) -> str:
    from .script import weekly_theme
    return weekly_theme(cfg) or "livre"


def run(cfg: dict, send: bool = True) -> str:
    text = build(cfg)
    out = ROOT / "reports" / f"{date.today()}.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text(text + "\n", encoding="utf-8")
    print(text)
    if send and notify.configured():
        notify.send_text(text)
    return text

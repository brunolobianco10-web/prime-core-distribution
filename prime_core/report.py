"""Self-contained PT-BR audit view. No scripts, external assets or live data."""
from datetime import date
from html import escape

_NAMES = {
    "authorization": "Autorização", "notice": "Edital", "registration": "Inscrições",
    "payment": "Pagamento", "exam": "Prova", "result": "Resultado",
    "appeal": "Recursos", "homologation": "Homologação",
}
_STATES = {
    "initial": "Primeiro registro", "changed": "Alteração", "confirmed": "Repetição",
    "conflict": "Divergência", "resolved": "Esclarecimento",
}

_STYLE = """
*{box-sizing:border-box}
body{margin:0;background:#f4f6f4;color:#142f37;font:16px/1.5 system-ui,sans-serif}
main,header>div{max-width:1040px;margin:auto;padding:0 24px}
header{background:#10363b;color:white;padding:28px 0 34px;border-bottom:4px solid #64d8ac}
nav,.row,.stamp{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}
nav,.rev,small{font:600 12px/1.5 ui-monospace,monospace;letter-spacing:.06em}
nav{color:#93e9ca;text-transform:uppercase}
nav b{letter-spacing:.14em;color:white}
h1{font-size:clamp(25px,5vw,42px);letter-spacing:-.035em;margin:25px 0 5px;overflow-wrap:anywhere}
header p{color:#deeeeb;margin:0}
h2{margin:30px 0 12px;font-size:21px;letter-spacing:-.025em}
p{margin:6px 0 14px}
.muted,footer,small{color:#50656b}
.cards{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}
.card,details{background:white;border:1px solid #d5dedb;border-radius:10px}
.card{padding:15px 18px}
.card strong{display:block;font-size:20px;margin-top:4px;font-variant-numeric:tabular-nums}
.card small{color:#106249}
.card.issue,.issue summary{background:#fff3d9;color:#784308}
.card.issue small{color:inherit}
span.state{font-size:13px;font-weight:650;background:#e2f3eb;color:#11563f;padding:4px 10px;border-radius:16px}
.issue .state{background:#ffe2a8;color:inherit}
details{margin:8px 0;overflow:hidden}
summary{cursor:pointer;list-style:none;padding:14px 18px;display:grid;align-items:center;
grid-template-columns:54px 1.2fr 1.8fr auto 1em;gap:12px}
summary::-webkit-details-marker{display:none}
summary:focus-visible{outline:3px solid #126658;outline-offset:-4px}
summary:hover{box-shadow:inset 4px 0 #188e78}
summary:after{content:"+";font-size:19px;text-align:center}
details[open] summary:after{content:"−"}
.rev{color:#47646a}
.proof{border-top:1px solid #dde5e3;padding:14px 18px}
.proof div{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap;margin:5px 0}
code{font-size:12px;overflow-wrap:anywhere;color:#4b6166}
footer{padding:22px 0 36px;font-size:14px}
@media(max-width:790px){
.cards{grid-template-columns:repeat(2,1fr)}
summary{grid-template-columns:1fr auto 20px;gap:6px}
.rev{grid-area:1/1}.state{grid-area:1/2}summary:after{grid-area:1/3}
summary strong,summary .when{grid-column:1/-1}
}
@media(max-width:480px){
main,header>div{padding:0 14px}.card{padding:10px}.card strong{font-size:16px}
summary{padding:12px}.card{font-size:14px}
}
@media print{details,.card{break-inside:avoid}header{background:white}header,nav,nav b,header p{color:#143237}}
"""


def _display(value):
    return date.fromisoformat(value).strftime("%d/%m/%Y") if value else "Em revisão"


def _card(event):
    css = " issue" if event["value"] is None else ""
    return (f'<div class="card{css}">{_NAMES[event["kind"]]}'
            f'<strong>{_display(event["value"])}</strong>'
            f'<small>REV. {int(event["revision"])}</small></div>')


def _detail(event):
    issue = event["status"] == "conflict"
    style = ' class="issue" open' if issue else ""
    when = _display(event["value"])
    if issue:
        when = " ou ".join(_display(a["value"]) for a in event["alternatives"])
    elif event["status"] == "changed":
        when = _display(event["previous"]) + " → " + when
    parts = [
        f'<details{style}><summary><span class="rev">R{int(event["revision"]):02}</span>',
        f'<strong>{_NAMES[event["kind"]]}</strong><span class="when">{when}</span>',
        f'<span class="state">{_STATES[event["status"]]}</span></summary>',
        '<div class="proof"><small>DATA · FONTE · POSIÇÃO NO ARQUIVO · SHA-256</small>',
    ]
    for variant in event["alternatives"]:
        for proof in variant["evidence"]:
            parts.append(
                f'<div><b>{_display(variant["value"])}</b> {escape(proof["source"])}'
                f' · item {int(proof["position"])} <code>{escape(proof["digest"])}</code></div>'
            )
    parts.append("</div></details>")
    return "".join(parts)


def render(result, *, as_of=None):
    """Render the same records as the JSON report. Only neutral metadata is shown."""
    current = result["current"]
    cards = "".join(_card(current[k]) for k in _NAMES if k in current)
    pending = ", ".join(_NAMES[k] for k in result["review"])
    status = f"Conferir as fontes de {pending}." if pending else "Sem divergências em aberto."
    cutoff = f"Até a revisão {int(as_of)}" if as_of else "Todas as revisões importadas"
    entries = result.get("history", list(current.values()))
    title = "Histórico de revisões" if "history" in result else "Evidências das datas atuais"
    details = "".join(_detail(item) for item in entries)
    return f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>PRIME · Radar Fiscal · {escape(result['contest'])}</title>
<style>{_STYLE}</style></head><body>
<header><div><nav><b>PRIME / Radar Fiscal</b><span>Dados fictícios · Offline</span></nav>
<h1>{escape(result['contest'])}</h1><p>{cutoff}. {status}</p></div></header>
<main><h2>Última informação por etapa</h2><div class="cards">{cards}</div>
<h2>{title}</h2><p class="muted">Abra uma linha para conferir as fontes. Uma divergência
fica registrada mesmo depois de esclarecida por uma revisão posterior da mesma etapa.</p>
{details}
<footer>Exemplo para conferência local. As datas refletem apenas os arquivos importados.
O código SHA-256 identifica o arquivo para comparação e não comprova sua autenticidade.</footer>
</main></body></html>"""

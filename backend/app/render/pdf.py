from html import escape

from weasyprint import CSS, HTML

CSS_TEXT = """
@page { size: Letter; margin: 0.6in; }
body { font-family: 'DejaVu Sans', sans-serif; font-size: 10.5pt; color: #1f2937; }
h1 { font-size: 18pt; margin: 0 0 0.2em 0; }
.meta { font-size: 9pt; color: #6b7280; margin-bottom: 1em; }
.cols { display: flex; gap: 0.6in; }
.col { width: 48%; }
.col h2 { font-size: 12pt; border-bottom: 1px solid #e5e7eb; padding-bottom: 0.2em; }
.col p, .col li { line-height: 1.45; }
pre.transcript { white-space: pre-wrap; font-family: inherit; font-size: 9.5pt; }
"""


def render_pdf(payload: dict) -> bytes:
    transcript = escape(payload["transcript"])
    simplified = escape(payload["simplified"]).replace("\n", "<br/>")
    html = f"""<!doctype html>
<html><head><meta charset="utf-8"><title>ClearCast result</title></head>
<body>
  <h1>ClearCast result</h1>
  <div class="meta">
    Audio {payload['audio_seconds']:.1f}s &middot;
    Processed in {payload['processing_seconds']:.1f}s &middot;
    Reading grade {payload['fk_grade']:.1f} &middot;
    Consistency {payload['consistency_score']:.2f}
  </div>
  <div class="cols">
    <div class="col">
      <h2>Transcript</h2>
      <pre class="transcript">{transcript}</pre>
    </div>
    <div class="col">
      <h2>Simple Explanation</h2>
      <p>{simplified}</p>
    </div>
  </div>
</body></html>
"""
    return HTML(string=html).write_pdf(stylesheets=[CSS(string=CSS_TEXT)])

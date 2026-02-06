from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


def _fmt(v):
    if isinstance(v, float):
        return f"{v:.6g}"
    return str(v)


def _select_feature_lines(features: dict, max_lines: int = 18):
    """
    Keep PDF readable:
    - Include booleans that are True
    - Include numeric values that are non-zero
    - Always include some key fields if present
    """
    key_first = [
        "src_port",
        "dst_port",
        "packet_size",
        "inter_arrival_time",
        "packet_count_5s",
        "mean_packet_size",
        "spectral_entropy",
        "frequency_band_energy",
        "protocol_type_TCP",
        "protocol_type_UDP",
        "tcp_flags_SYN",
        "tcp_flags_ACK",
        "tcp_flags_FIN",
        "tcp_flags_SYN-ACK",
    ]

    lines = []

    # Always include important keys first (if present)
    for k in key_first:
        if k in features:
            lines.append(f"{k}: {_fmt(features[k])}")

    # Then include other "informative" fields
    for k, v in features.items():
        if k in key_first:
            continue
        if isinstance(v, bool) and v is True:
            lines.append(f"{k}: True")
        elif isinstance(v, (int, float)):
            if abs(float(v)) > 1e-12:
                lines.append(f"{k}: {_fmt(v)}")
        elif v not in (None, "", 0):
            lines.append(f"{k}: {_fmt(v)}")

    # Deduplicate while preserving order
    seen = set()
    deduped = []
    for line in lines:
        if line not in seen:
            seen.add(line)
            deduped.append(line)

    return deduped[:max_lines]


def generate_report_pdf(
    out_path: str, summary_title: str, data: dict, top_n_preview: int = 20, top_n_details: int = 10
):
    p = Path(out_path)
    p.parent.mkdir(parents=True, exist_ok=True)

    c = canvas.Canvas(str(p), pagesize=A4)
    width, height = A4

    def new_page():
        c.showPage()
        c.setFont("Helvetica", 11)

    y = height - 50
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, y, summary_title)
    y -= 35

    c.setFont("Helvetica", 11)
    for line in [
        f"Start date: {data.get('start_date')}",
        f"End date: {data.get('end_date')}",
        f"Rows analyzed: {data.get('row_count')}",
        f"Anomalies detected: {data.get('anomaly_count')}",
    ]:
        c.drawString(50, y, line)
        y -= 18

    y -= 10
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "Top anomalies (preview):")
    y -= 20
    c.setFont("Helvetica", 11)

    anomalies = data.get("anomalies") or []
    # Sort by anomaly_prob if present
    anomalies_sorted = sorted(anomalies, key=lambda r: r.get("anomaly_prob", 0.0), reverse=True)

    # Preview list (compact)
    for i, row in enumerate(anomalies_sorted[:top_n_preview], start=1):
        if y < 80:
            new_page()
            y = height - 50
        ts = row.get("ts", "")
        prob = row.get("anomaly_prob", None)
        c.drawString(
            50, y, f"{i}. ts={ts}   anomaly_prob={_fmt(prob) if prob is not None else 'N/A'}"
        )
        y -= 16

    # Detailed section
    y -= 10
    if y < 120:
        new_page()
        y = height - 50

    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, f"Detailed anomalies (top {min(top_n_details, len(anomalies_sorted))}):")
    y -= 22
    c.setFont("Helvetica", 10)

    for i, row in enumerate(anomalies_sorted[:top_n_details], start=1):
        if y < 140:
            new_page()
            y = height - 50

        ts = row.get("ts", "")
        prob = row.get("anomaly_prob", None)
        c.setFont("Helvetica-Bold", 10)
        c.drawString(
            50, y, f"#{i}  ts={ts}   anomaly_prob={_fmt(prob) if prob is not None else 'N/A'}"
        )
        y -= 14

        c.setFont("Helvetica", 9)
        features = row.get("features") or {}
        lines = _select_feature_lines(features, max_lines=22)

        for ln in lines:
            if y < 80:
                new_page()
                y = height - 50
                c.setFont("Helvetica", 9)
            c.drawString(65, y, f"- {ln}")
            y -= 12

        y -= 10

    c.showPage()
    c.save()
    return str(p)

#!/usr/bin/env python3
"""Generate full promotional media assets for NusaHR (Odoo 18.0, 19.0, 20.0 CE).

Renders high-resolution PNG graphics via Playwright Chromium using real live UI
screenshots from NusaHR into docs/promo/:
  - docs/promo/banner_18.png, banner_19.png, banner_20.png (1280x640)
  - docs/promo/promo_01_features_overview.png .. promo_06_ecosystem_nusasuite.png (1280x720)
  - docs/promo/social_linkedin_18_19_20.png (1200x628)
  - docs/promo/social_carousel_1_cover.png .. social_carousel_4_pricing_roi.png (1080x1080)
"""
import base64
import html
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT_18 = Path("/Users/joker/projects/odoo/HRODOO")
ROOT_19 = Path("/Users/joker/projects/odoo/nusahr-19")
ROOT_20 = Path("/Users/joker/projects/odoo/nusahr-20")

VERSIONS = {
    "18": {
        "root": ROOT_18,
        "ver_label": "18.0",
        "free_ver": "18.0.7.1.0",
        "pro_ver": "18.0.1.1.0",
        "pro_price": "$100 USD",
        "b2b_annual": "Rp 1,6 Jt/thn",
        "b2b_perp": "Rp 3,5 Jt",
        "badge_bg": "rgba(16, 185, 129, 0.18)",
        "badge_border": "rgba(52, 211, 153, 0.48)",
        "badge_text": "#a7f3d0",
        "tagline": "Flagship Production Release • UAT Proven • Odoo Apps Store Ready",
        "arch_points": [
            "Basis <code>hr.contract</code> &amp; <code>ir.model.access.csv</code> standar Odoo 18",
            "4-Level Role Security (<code>res.groups</code> + Record Rules isolasi data)",
            "Bukti uji UAT lengkap (<code>UAT_PROOF_NUSAHR.pdf</code>)",
            "56/56 Automated Unit Tests (76 sub-cases) PASS • Community &amp; Enterprise",
        ],
    },
    "19": {
        "root": ROOT_19 if ROOT_19.exists() else ROOT_18,
        "ver_label": "19.0",
        "free_ver": "19.0.2.0.0",
        "pro_ver": "19.0.1.1.0",
        "pro_price": "$110 USD",
        "b2b_annual": "Rp 1,8 Jt/thn",
        "b2b_perp": "Rp 3,9 Jt",
        "badge_bg": "rgba(56, 189, 248, 0.18)",
        "badge_border": "rgba(56, 189, 248, 0.48)",
        "badge_text": "#bae6fd",
        "tagline": "Modernized Odoo 19 ORM • hr.version • res.groups.privilege • Constraint",
        "arch_points": [
            "Migrasi penuh ke <code>hr.version</code> &amp; delegasi field di <code>hr.employee</code>",
            "Security modern <code>res.groups.privilege</code> &amp; <code>group_ids</code>",
            "ORM <code>models.Constraint</code>, view <code>list</code>, &amp; controller <code>jsonrpc</code>",
            "56/56 Automated Unit Tests (76 sub-cases) PASS • 0 DeprecationWarning",
        ],
    },
    "20": {
        "root": ROOT_20 if ROOT_20.exists() else ROOT_18,
        "ver_label": "20.0",
        "free_ver": "20.0.2.0.0",
        "pro_ver": "20.0.1.1.0",
        "pro_price": "$115 USD",
        "b2b_annual": "Rp 1,95 Jt/thn",
        "b2b_perp": "Rp 4,5 Jt",
        "badge_bg": "rgba(245, 158, 11, 0.18)",
        "badge_border": "rgba(251, 191, 36, 0.48)",
        "badge_text": "#fde68a",
        "tagline": "Next-Gen Odoo 20 Ready • ir.access.csv • hr.work.entry.type • t-out",
        "arch_points": [
            "Keamanan terpadu <code>ir.access.csv</code> (ACL + record rules modern)",
            "Cuti Indonesia berbasis <code>hr.work.entry.type</code> &amp; <code>hr.time.rule</code>",
            "Parameter API <code>get_str/set_str</code> &amp; laporan QWeb <code>t-out=</code>",
            "56/56 Automated Unit Tests (76 sub-cases) PASS • Siap Masa Pakai Panjang",
        ],
    },
}


def img_data_uri(path: Path) -> str:
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{b64}"


BASE_CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body {
  width: 100%; height: 100%;
  font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Inter", "Segoe UI", Roboto, sans-serif;
  -webkit-font-smoothing: antialiased;
  overflow: hidden;
  color: #f8fafc;
}
.canvas {
  position: relative; width: 100%; height: 100%;
  background: radial-gradient(circle at 12% 18%, rgba(16, 185, 129, 0.28) 0%, transparent 45%),
              radial-gradient(circle at 88% 82%, rgba(245, 158, 11, 0.20) 0%, transparent 45%),
              radial-gradient(circle at 82% 14%, rgba(37, 99, 235, 0.26) 0%, transparent 40%),
              linear-gradient(135deg, #060b18 0%, #0a1628 52%, #0f172a 100%);
  overflow: hidden;
}
.grid-overlay {
  position: absolute; inset: 0;
  background-image:
    linear-gradient(to right, rgba(148, 163, 184, 0.045) 1px, transparent 1px),
    linear-gradient(to bottom, rgba(148, 163, 184, 0.045) 1px, transparent 1px);
  background-size: 40px 40px;
  pointer-events: none;
}
.mac-win {
  background: #0f172a; border-radius: 12px;
  border: 1px solid rgba(255, 255, 255, 0.18);
  box-shadow: 0 22px 50px rgba(2, 6, 23, 0.65);
  overflow: hidden;
}
.mac-bar {
  height: 24px; background: linear-gradient(180deg, #1e293b 0%, #0f172a 100%);
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
  display: flex; align-items: center; padding: 0 10px; gap: 6px;
}
.dot { width: 8px; height: 8px; border-radius: 50%; }
.dot.r { background: #ef4444; } .dot.y { background: #f59e0b; } .dot.g { background: #10b981; }
.mac-title { margin-left: 8px; font-size: 10px; color: #94a3b8; font-weight: 600; }
.mac-win img { display: block; width: 100%; height: auto; }
.pill {
  display: inline-flex; align-items: center; gap: 7px;
  padding: 6px 13px; border-radius: 999px;
  font-size: 11.5px; font-weight: 800; letter-spacing: 0.6px; text-transform: uppercase;
}
.flag-id {
  display: inline-block; width: 15px; height: 11px; border-radius: 2px;
  background: linear-gradient(180deg, #dc2626 0%, #dc2626 50%, #ffffff 50%, #ffffff 100%);
  border: 1px solid rgba(255, 255, 255, 0.35);
}
code {
  background: rgba(15, 23, 42, 0.85); border: 1px solid rgba(148, 163, 184, 0.25);
  padding: 1px 5px; border-radius: 4px; font-size: 0.9em; color: #a7f3d0;
}
"""


def build_hero_banner_html(cfg: dict, imgs: dict) -> str:
    v = cfg["ver_label"]
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>{BASE_CSS}
.wrap {{ position:relative; z-index:2; display:flex; height:100%; padding:34px 40px; gap:26px; align-items:center; }}
.left {{ width:47%; display:flex; flex-direction:column; justify-content:center; }}
.top-badges {{ display:flex; align-items:center; gap:8px; margin-bottom:12px; flex-wrap:wrap; }}
h1 {{ font-size:42px; line-height:1.06; font-weight:900; letter-spacing:-0.8px; margin-bottom:10px; }}
.accent {{ color:#34d399; }} .gold {{ color:#fbbf24; }}
.sub {{ font-size:14px; line-height:1.48; color:#cbd5e1; margin-bottom:16px; font-weight:500; }}
.feat-grid {{ display:grid; grid-template-columns:1fr 1fr; gap:8px; margin-bottom:16px; }}
.feat-chip {{
  background:rgba(15,23,42,0.78); border:1px solid rgba(148,163,184,0.22);
  border-radius:10px; padding:8px 10px; font-size:11.5px; font-weight:700; color:#f1f5f9;
  display:flex; align-items:center; gap:7px;
}}
.feat-chip .chk {{ color:#34d399; font-weight:900; }}
.bottom-bar {{
  display:flex; align-items:center; gap:10px; padding-top:12px;
  border-top:1px solid rgba(148,163,184,0.22); font-size:11.5px; color:#94a3b8; font-weight:700; flex-wrap:wrap;
}}
.price-tag {{ background:linear-gradient(135deg,#fbbf24,#d97706); color:#0f172a; font-weight:900; padding:4px 10px; border-radius:7px; }}
.free-tag {{ background:rgba(16,185,129,0.2); border:1px solid rgba(52,211,153,0.45); color:#6ee7b7; font-weight:800; padding:3px 9px; border-radius:7px; }}
.right {{ width:53%; height:100%; position:relative; }}
.win-main {{ position:absolute; top:30px; right:0; width:92%; z-index:1; }}
.win-ter {{ position:absolute; bottom:4px; left:0; width:56%; z-index:3; }}
.win-mob {{ position:absolute; bottom:14px; right:-6px; width:50%; z-index:2; }}
.stat-float {{
  position:absolute; top:-4px; right:0; z-index:4;
  background:rgba(15,23,42,0.94); border:1px solid rgba(52,211,153,0.55);
  border-radius:999px; padding:6px 14px; font-size:11px; font-weight:800; color:#a7f3d0;
}}
</style></head>
<body><div class="canvas"><div class="grid-overlay"></div>
<div class="wrap">
  <div class="left">
    <div class="top-badges">
      <span class="pill" style="background:{cfg['badge_bg']};border:1px solid {cfg['badge_border']};color:{cfg['badge_text']};"><span class="flag-id"></span> ODOO {v} CE • FREE &amp; PRO</span>
      <span class="pill" style="background:rgba(245,158,11,0.16);border:1px solid rgba(251,191,36,0.45);color:#fde68a;">UNLIMITED KARYAWAN</span>
    </div>
    <h1>Nusa<span class="accent">HR</span> <span class="gold">Suite</span></h1>
    <p class="sub">HRIS &amp; Penggajian Indonesia terlengkap di Odoo {v}: PPh 21 TER PP 58/2023, BPJS 2026, Auto-Jurnal GL, Lembur, THR, Pinjaman, Shift, e-Bupot Coretax XML, ZKTeco &amp; Mobile Selfie GPS.</p>
    <div class="feat-grid">
      <div class="feat-chip"><span class="chk">✓</span> PPh 21 TER + Psl 17 Des</div>
      <div class="feat-chip"><span class="chk">✓</span> BPJS 2026 + CSV Portal</div>
      <div class="feat-chip"><span class="chk">✓</span> Auto-Jurnal GL + e-Bupot XML</div>
      <div class="feat-chip"><span class="chk">✓</span> ZKTeco, PWA Selfie &amp; Kiosk</div>
    </div>
    <div class="bottom-bar">
      <span class="free-tag">Free: $0 (5 Hari)</span>
      <span class="price-tag">PRO: {cfg['pro_price']} / {cfg['b2b_annual']}</span>
      <span>56/56 Tests PASS</span>
      <span>•</span>
      <span>Susilo R</span>
    </div>
  </div>
  <div class="right">
    <div class="stat-float">✓ {html.escape(cfg['tagline'])}</div>
    <div class="mac-win win-main">
      <div class="mac-bar"><span class="dot r"></span><span class="dot y"></span><span class="dot g"></span><span class="mac-title">NusaHR Control Center — Odoo {v}</span></div>
      <img src="{imgs['control_center']}">
    </div>
    <div class="mac-win win-ter">
      <div class="mac-bar"><span class="dot r"></span><span class="dot y"></span><span class="dot g"></span><span class="mac-title">PPh 21 TER &amp; Pasal 17</span></div>
      <img src="{imgs['payslip_ter']}">
    </div>
    <div class="mac-win win-mob">
      <div class="mac-bar"><span class="dot r"></span><span class="dot y"></span><span class="dot g"></span><span class="mac-title">Mobile PWA Selfie + Geofence</span></div>
      <img src="{imgs['mobile']}">
    </div>
  </div>
</div></div></body></html>"""


def build_promo_01_overview() -> str:
    cards = [
        ("PPh 21 TER & Pasal 17", "TER A/B/C PP 58/2023 Jan–Nov, Rekonsiliasi Des UU HPP (5%–35%), 12 PTKP, inklusi JKK/JKM/Kes.", "FREE + PRO"),
        ("BPJS 2026, Skala & JKP/JP/JKN", "JKK/JKM/JHT/JP Cap Rp 11,08 Jt, Kes Rp 12 Jt, Skala Usaha PP 7/2021, JP 59 th, JKP 60% PP 6/2025 & JKN 6 bln.", "FREE + CSV PRO"),
        ("Slip Gaji & Auto-Jurnal GL", "Nomor GJ.MM.YYYY/DDD/NNN, batch wizard, transfer bank PDF, & auto-posting account.move.", "FREE + PRO"),
        ("Lembur, THR & PHK/Pensiun/PKWT", "Lembur Permenaker 5/2023, THR PP 36/2021, PHK/Pensiun/PKWT PP 35/2021 + MK 168/2023 & PPh 21 Final.", "PRO + TRIAL"),
        ("Pinjaman & Shift Scheduling", "Pinjaman cicilan potong gaji & lunas via PHK (hr.loan) + Shift 3/4-pola rotasi Gantt/Calendar.", "PRO UNLOCK"),
        ("e-Bupot Coretax & SPT XML", "Formulir 1721-A1/A2 PDF & XML Coretax DJP, NITKU, SPT Tahunan XML, & Wizard e-Filing.", "PRO UNLOCK"),
        ("ZKTeco, ADMS Push & CSV", "PyZK TCP/UDP langsung, Flask ADMS Cloud Push (port 8068), import CSV Solution/Fingerspot.", "PRO UNLOCK"),
        ("Mobile PWA, Geofence & Kiosk", "Absensi selfie + koordinat GPS real-time, validasi radius Geofence, & NusaHR Attendance Kiosk.", "TRIAL / PRO"),
        ("Dashboard, Role & Panduan", "3 Dashboard (Control Center, HR, Personal), 4-Level Security Role, & Panduan Interaktif 15 Topik.", "FREE + PRO"),
    ]
    cards_html = ""
    for title, desc, tag in cards:
        is_pro = "PRO UNLOCK" in tag
        bdr = "border:1.5px solid rgba(251,191,36,0.55);background:rgba(245,158,11,0.09);" if is_pro else "border:1px solid rgba(52,211,153,0.35);background:rgba(15,23,42,0.78);"
        pill_s = "background:#fbbf24;color:#0f172a;" if is_pro else "background:rgba(16,185,129,0.22);color:#6ee7b7;"
        cards_html += f"""
        <div style="border-radius:12px;padding:13px 15px;{bdr}">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;gap:8px;">
            <span style="font-size:14px;font-weight:800;color:#ffffff;">{title}</span>
            <span style="font-size:10px;font-weight:900;padding:3px 8px;border-radius:99px;white-space:nowrap;{pill_s}">{tag}</span>
          </div>
          <div style="font-size:11.5px;line-height:1.45;color:#cbd5e1;">{desc}</div>
        </div>"""

    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>{BASE_CSS}
.wrap {{ position:relative;z-index:2;padding:30px 38px;height:100%;display:flex;flex-direction:column; }}
.top {{ display:flex;justify-content:space-between;align-items:flex-end;margin-bottom:18px; }}
.top h2 {{ font-size:29px;font-weight:900; }}
.top h2 span {{ color:#34d399; }}
.top p {{ font-size:13px;color:#cbd5e1;margin-top:4px; }}
.price-strip {{ display:flex;gap:10px; }}
.pbox {{ background:rgba(15,23,42,0.86);border:1px solid rgba(148,163,184,0.28);border-radius:10px;padding:8px 13px;text-align:center; }}
.pbox b {{ display:block;font-size:16px;font-weight:900;color:#fbbf24; }}
.pbox span {{ font-size:10.5px;color:#cbd5e1;font-weight:700; }}
.grid {{ display:grid;grid-template-columns:repeat(3,1fr);gap:12px;flex:1; }}
.foot {{ margin-top:14px;display:flex;justify-content:space-between;font-size:12px;color:#94a3b8;font-weight:700;border-top:1px solid rgba(148,163,184,0.18);padding-top:10px; }}
</style></head>
<body><div class="canvas"><div class="grid-overlay"></div>
<div class="wrap">
  <div class="top">
    <div>
      <span class="pill" style="background:rgba(16,185,129,0.18);border:1px solid rgba(52,211,153,0.45);color:#a7f3d0;margin-bottom:8px;">40+ FITUR TERINTEGRASI • ODOO 18, 19 &amp; 20 CE</span>
      <h2>Peta Fitur Lengkap <span>NusaHR Free &amp; PRO</span></h2>
      <p>Edisi Free ($0 / Evaluasi 5 Hari 3-Layer) &bull; Edisi PRO menghapus batas trial &amp; membuka penuh produksi Unlimited Karyawan.</p>
    </div>
    <div class="price-strip">
      <div class="pbox"><b>$100</b><span>Odoo 18 PRO</span></div>
      <div class="pbox" style="border-color:rgba(56,189,248,0.5);"><b style="color:#38bdf8;">$110</b><span>Odoo 19 PRO</span></div>
      <div class="pbox" style="border-color:rgba(251,191,36,0.6);"><b>$115</b><span>Odoo 20 PRO</span></div>
    </div>
  </div>
  <div class="grid">{cards_html}</div>
  <div class="foot">
    <span>✓ Tanpa Ketergantungan Odoo Enterprise Payroll &bull; ✓ Unlimited Karyawan &amp; Users</span>
    <span style="color:#fbbf24;">Direct B2B mulai Rp 1,6 Jt/thn • Managed Cloud mulai Rp 350 rb/bln</span>
  </div>
</div></div></body></html>"""


def build_promo_02_pph21_bpjs(imgs: dict) -> str:
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>{BASE_CSS}
.wrap {{ position:relative;z-index:2;padding:30px 36px;height:100%;display:flex;gap:26px; }}
.left {{ width:45%;display:flex;flex-direction:column;justify-content:center; }}
.h2 {{ font-size:29px;font-weight:900;line-height:1.14;margin:10px 0 8px; }}
.h2 span {{ color:#34d399; }}
.lead {{ font-size:13px;color:#cbd5e1;line-height:1.48;margin-bottom:14px; }}
.card {{ background:rgba(15,23,42,0.82);border:1px solid rgba(52,211,153,0.3);border-left:4px solid #10b981;border-radius:10px;padding:11px 14px;margin-bottom:10px; }}
.card h4 {{ font-size:13.5px;color:#6ee7b7;margin-bottom:3px; }}
.card p {{ font-size:11.5px;color:#cbd5e1;line-height:1.42; }}
.right {{ width:55%;position:relative; }}
.w1 {{ position:absolute;top:0;right:0;width:94%;z-index:1; }}
.w2 {{ position:absolute;bottom:0;left:0;width:84%;z-index:2; }}
</style></head>
<body><div class="canvas"><div class="grid-overlay"></div>
<div class="wrap">
  <div class="left">
    <span class="pill" style="background:rgba(16,185,129,0.18);border:1px solid rgba(52,211,153,0.45);color:#a7f3d0;">KEPATUHAN DJP &amp; BPJS 2026</span>
    <h2 class="h2"><span>PPh 21 TER PP 58/2023</span>, BPJS 2026 &amp; Auto-Jurnal GL</h2>
    <p class="lead">Mesin kalkulasi pajak &amp; iuran jaminan sosial otomatis tanpa rumus Excel manual yang rawan salah hitung.</p>
    <div class="card">
      <h4>1. PPh 21 TER Kategori A/B/C &amp; Rekonsiliasi Des</h4>
      <p>Jan–Nov memakai TER sesuai 12 status PTKP (TK/0–K/I/3) dengan inklusi JKK, JKM, &amp; BPJS Kes perusahaan. Desember otomatis rekonsiliasi Pasal 17 UU HPP (5%–35%).</p>
    </div>
    <div class="card" style="border-left-color:#38bdf8;">
      <h4 style="color:#93c5fd;">2. BPJS TK &amp; Kesehatan Update Maret 2026</h4>
      <p>JKK Kelas I–V, JKM 0,3%, JHT 2%+3,7%, JP 1%+2% (<b>Cap Rp 11.086.300</b>), BPJS Kes 1%+4% (<b>Cap Rp 12.000.000</b>), &amp; ekspor CSV Portal SIPP/Edabu.</p>
    </div>
    <div class="card" style="border-left-color:#fbbf24;">
      <h4 style="color:#fde68a;">3. Auto-Jurnal GL &amp; e-Bupot Coretax XML</h4>
      <p>Konfirmasi slip gaji otomatis membuat <code>account.move</code> di Odoo Accounting + cetak 1721-A1/A2 PDF &amp; ekspor <b>e-Bupot Coretax XML</b> &amp; SPT Tahunan XML.</p>
    </div>
  </div>
  <div class="right">
    <div class="mac-win w1"><div class="mac-bar"><span class="dot r"></span><span class="dot y"></span><span class="dot g"></span><span class="mac-title">Slip Gaji — PPh 21 TER &amp; Rekonsiliasi Pasal 17</span></div><img src="{imgs['payslip_ter']}"></div>
    <div class="mac-win w2"><div class="mac-bar"><span class="dot r"></span><span class="dot y"></span><span class="dot g"></span><span class="mac-title">e-Bupot 21 Coretax DJP XML &amp; 1721-A1/A2</span></div><img src="{imgs['ebupot']}"></div>
  </div>
</div></div></body></html>"""


def build_promo_03_hr_ops(imgs: dict) -> str:
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>{BASE_CSS}
.wrap {{ position:relative;z-index:2;padding:30px 36px;height:100%;display:flex;gap:26px; }}
.left {{ width:45%;display:flex;flex-direction:column;justify-content:center; }}
.h2 {{ font-size:29px;font-weight:900;line-height:1.14;margin:10px 0 8px; }}
.h2 span {{ color:#fbbf24; }}
.lead {{ font-size:13px;color:#cbd5e1;line-height:1.48;margin-bottom:14px; }}
.card {{ background:rgba(15,23,42,0.82);border:1px solid rgba(251,191,36,0.3);border-left:4px solid #f59e0b;border-radius:10px;padding:11px 14px;margin-bottom:10px; }}
.card h4 {{ font-size:13.5px;color:#fde68a;margin-bottom:3px; }}
.card p {{ font-size:11.5px;color:#cbd5e1;line-height:1.42; }}
.right {{ width:55%;position:relative; }}
.w1 {{ position:absolute;top:0;right:0;width:94%;z-index:1; }}
.w2 {{ position:absolute;bottom:0;left:0;width:84%;z-index:2; }}
</style></head>
<body><div class="canvas"><div class="grid-overlay"></div>
<div class="wrap">
  <div class="left">
    <span class="pill" style="background:rgba(245,158,11,0.18);border:1px solid rgba(251,191,36,0.45);color:#fde68a;">OPERASIONAL HR END-TO-END (PRO)</span>
    <h2 class="h2"><span>Lembur, THR, PHK</span>, Pinjaman &amp; Akuntansi GL</h2>
    <p class="lead">Semua tunjangan, lembur, pesangon/pensiun, cicilan pinjaman, dan iuran BPJS terhubung otomatis ke slip gaji dan GL perusahaan.</p>
    <div class="card">
      <h4>1. Lembur, THR &amp; PHK / Pensiun / PKWT (PP 35/2021)</h4>
      <p>Approval lembur Permenaker 5/2023, THR PP 36/2021 massal, serta kalkulasi PHK/Pensiun/PKWT (PP 35/2021, MK 168/2023, Offset DPLK Ps. 58 &amp; PPh 21 Final PP 68/2009).</p>
    </div>
    <div class="card" style="border-left-color:#38bdf8;">
      <h4 style="color:#93c5fd;">2. Pinjaman Karyawan (hr.loan) &amp; Potong Gaji</h4>
      <p>Approval pinjaman, jadwal angsuran bulanan otomatis, pelacakan sisa hutang real-time, dan pemotongan cicilan langsung saat hitung slip gaji.</p>
    </div>
    <div class="card" style="border-left-color:#10b981;">
      <h4 style="color:#6ee7b7;">3. Shift 3/4-Pola &amp; Auto-Jurnal GL Accounting</h4>
      <p>Jadwal harian Gantt/Calendar, bulk assign shift, daftar transfer bank PDF, &amp; posting jurnal otomatis ke Odoo Accounting / Invoicing.</p>
    </div>
  </div>
  <div class="right">
    <div class="mac-win w1"><div class="mac-bar"><span class="dot r"></span><span class="dot y"></span><span class="dot g"></span><span class="mac-title">Auto-Jurnal GL Odoo Accounting dari Slip Gaji</span></div><img src="{imgs['accounting']}"></div>
    <div class="mac-win w2"><div class="mac-bar"><span class="dot r"></span><span class="dot y"></span><span class="dot g"></span><span class="mac-title">Rekap &amp; Submission BPJS TK / Kesehatan</span></div><img src="{imgs['bpjs']}"></div>
  </div>
</div></div></body></html>"""


def build_promo_04_attendance(imgs: dict) -> str:
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>{BASE_CSS}
.wrap {{ position:relative;z-index:2;padding:30px 36px;height:100%;display:flex;gap:26px; }}
.left {{ width:44%;display:flex;flex-direction:column;justify-content:center; }}
.h2 {{ font-size:29px;font-weight:900;line-height:1.14;margin:10px 0 8px; }}
.h2 span {{ color:#38bdf8; }}
.lead {{ font-size:13px;color:#cbd5e1;line-height:1.48;margin-bottom:14px; }}
.card {{ background:rgba(15,23,42,0.82);border:1px solid rgba(56,189,248,0.32);border-left:4px solid #38bdf8;border-radius:10px;padding:11px 14px;margin-bottom:10px; }}
.card h4 {{ font-size:13.5px;color:#bae6fd;margin-bottom:3px; }}
.card p {{ font-size:11.5px;color:#cbd5e1;line-height:1.42; }}
.right {{ width:56%;position:relative; }}
.w1 {{ position:absolute;top:0;right:0;width:86%;z-index:1; }}
.w2 {{ position:absolute;bottom:0;left:0;width:82%;z-index:2; }}
</style></head>
<body><div class="canvas"><div class="grid-overlay"></div>
<div class="wrap">
  <div class="left">
    <span class="pill" style="background:rgba(56,189,248,0.18);border:1px solid rgba(56,189,248,0.45);color:#bae6fd;">ABSENSI OMNICHANNEL • MESIN + MOBILE + KIOSK</span>
    <h2 class="h2"><span>ZKTeco / ADMS</span>, Mobile PWA Selfie &amp; Kiosk</h2>
    <p class="lead">Fleksibel untuk kantor pusat, pabrik, cabang, hingga tim lapangan tanpa perlu aplikasi absensi pihak ketiga.</p>
    <div class="card">
      <h4>1. Mesin Finger/Face (ZKTeco, Solution, Fingerspot)</h4>
      <p>Koneksi langsung TCP/UDP (PyZK), Flask ADMS Cloud Push server (port 8068 + API Key), serta Import CSV/Excel universal &amp; log matcher otomatis.</p>
    </div>
    <div class="card" style="border-left-color:#10b981;">
      <h4 style="color:#6ee7b7;">2. Absensi Mobile PWA (Selfie + GPS Geofence)</h4>
      <p>Check-in/out langsung dari browser HP dengan verifikasi kamera selfie, timestamp, koordinat GPS real-time, &amp; pembatasan zona radius Geofence.</p>
    </div>
    <div class="card" style="border-left-color:#fbbf24;">
      <h4 style="color:#fde68a;">3. NusaHR Attendance Kiosk &amp; Panduan 15 Topik</h4>
      <p>Mode Kiosk modern (Badge/Barcode, PIN, Manual) + Panduan In-App 15 Topik (termasuk PHK/Pensiun) &amp; 3 Dashboard terpisah (Control Center, HR, Personal).</p>
    </div>
  </div>
  <div class="right">
    <div class="mac-win w1"><div class="mac-bar"><span class="dot r"></span><span class="dot y"></span><span class="dot g"></span><span class="mac-title">NusaHR Attendance Kiosk Mode</span></div><img src="{imgs['kiosk']}"></div>
    <div class="mac-win w2"><div class="mac-bar"><span class="dot r"></span><span class="dot y"></span><span class="dot g"></span><span class="mac-title">Absensi Mobile PWA — Selfie + GPS Geofence</span></div><img src="{imgs['mobile']}"></div>
  </div>
</div></div></body></html>"""


def build_promo_05_multiversion() -> str:
    cols_html = ""
    border_colors = {"18": "#10b981", "19": "#38bdf8", "20": "#fbbf24"}
    for k in ("18", "19", "20"):
        c = VERSIONS[k]
        bc = border_colors[k]
        lis = "".join(f"<li style='margin-bottom:7px;'>{it}</li>" for it in c["arch_points"])
        cols_html += f"""
        <div style="background:rgba(15,23,42,0.84);border:1px solid rgba(148,163,184,0.25);border-top:4px solid {bc};border-radius:14px;padding:18px;display:flex;flex-direction:column;justify-content:space-between;">
          <div>
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
              <span style="font-size:19px;font-weight:900;color:#ffffff;">ODOO {c['ver_label']} CE</span>
              <span style="background:{c['badge_bg']};color:{c['badge_text']};font-size:11px;font-weight:800;padding:4px 10px;border-radius:99px;">PRO {c['pro_price']}</span>
            </div>
            <div style="font-size:11.5px;font-weight:800;color:{c['badge_text']};margin-bottom:10px;">Free v{c['free_ver']} &bull; PRO v{c['pro_ver']}</div>
            <ul style="padding-left:16px;font-size:12px;line-height:1.48;color:#e2e8f0;">{lis}</ul>
          </div>
          <div style="margin-top:12px;padding-top:10px;border-top:1px solid rgba(148,163,184,0.18);display:flex;justify-content:space-between;font-size:11.5px;font-weight:800;">
            <span style="color:#34d399;">Direct B2B: {c['b2b_annual']}</span>
            <span style="color:#fbbf24;">Perpetual: {c['b2b_perp']}</span>
          </div>
        </div>"""

    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>{BASE_CSS}
.wrap {{ position:relative;z-index:2;padding:30px 36px;height:100%;display:flex;flex-direction:column; }}
.hdr {{ text-align:center;margin-bottom:18px; }}
.hdr h2 {{ font-size:31px;font-weight:900;margin-top:8px; }}
.hdr h2 span {{ color:#fbbf24; }}
.hdr p {{ font-size:13.5px;color:#cbd5e1;margin-top:5px; }}
.cols {{ display:grid;grid-template-columns:repeat(3,1fr);gap:16px;flex:1; }}
.foot {{ margin-top:14px;text-align:center;font-size:12px;color:#94a3b8;font-weight:700; }}
</style></head>
<body><div class="canvas"><div class="grid-overlay"></div>
<div class="wrap">
  <div class="hdr">
    <span class="pill" style="background:rgba(255,255,255,0.1);border:1px solid rgba(255,255,255,0.22);color:#f8fafc;"><span class="flag-id"></span> ARSITEKTUR &amp; PENYESUAIAN BIAYA ODOO 18 / 19 / 20</span>
    <h2>Satu Standar Payroll Indonesia untuk <span>Odoo 18, 19 &amp; 20 CE</span></h2>
    <p>Porting native mengikuti evolusi ORM, model kontrak/cuti, &amp; sistem keamanan resmi di tiap generasi Odoo.</p>
  </div>
  <div class="cols">{cols_html}</div>
  <div class="foot">Semua versi menyertakan NusaHR Free ($0 / Trial 5 Hari) + Opsi PRO Unlimited Karyawan &bull; Cross-Version Upgrade Pass Diskon 40%</div>
</div></div></body></html>"""


def build_promo_06_ecosystem(imgs: dict) -> str:
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>{BASE_CSS}
.wrap {{ position:relative;z-index:2;padding:30px 36px;height:100%;display:flex;gap:26px; }}
.left {{ width:47%;display:flex;flex-direction:column;justify-content:center; }}
.h2 {{ font-size:28px;font-weight:900;line-height:1.15;margin:10px 0 8px; }}
.h2 span {{ color:#38bdf8; }}
.lead {{ font-size:13px;color:#cbd5e1;line-height:1.48;margin-bottom:14px; }}
.trio {{ display:flex;flex-direction:column;gap:9px;margin-bottom:12px; }}
.trio-card {{ background:rgba(15,23,42,0.84);border:1px solid rgba(148,163,184,0.24);border-radius:10px;padding:10px 13px;display:flex;justify-content:space-between;align-items:center;gap:12px; }}
.trio-card .nm {{ font-size:13px;font-weight:800;color:#ffffff; }}
.trio-card .ds {{ font-size:11px;color:#cbd5e1;margin-top:2px; }}
.trio-tag {{ font-size:10px;font-weight:800;padding:4px 9px;border-radius:99px;white-space:nowrap; }}
.guide-box {{ background:rgba(16,185,129,0.12);border:1px solid rgba(52,211,153,0.35);border-radius:10px;padding:10px 13px;font-size:11.5px;color:#d1fae5;line-height:1.45; }}
.right {{ width:53%;display:flex;flex-direction:column;justify-content:center;gap:12px; }}
</style></head>
<body><div class="canvas"><div class="grid-overlay"></div>
<div class="wrap">
  <div class="left">
    <span class="pill" style="background:rgba(56,189,248,0.16);border:1px solid rgba(56,189,248,0.45);color:#bae6fd;">POWER TRIO EKOSISTEM NUSA SUITE</span>
    <h2 class="h2">Sinergi <span>NusaHR + NusaAccounting + NusaBoard</span></h2>
    <p class="lead">Berjalan mandiri (<i>standalone</i>) di Odoo CE, namun otomatis tersinkronisasi bila dipasang bersama modul Nusa Suite lainnya.</p>
    <div class="trio">
      <div class="trio-card" style="border-left:4px solid #10b981;">
        <div><div class="nm">NusaHR Free ($0) &amp; PRO ($100 / $110 / $115)</div><div class="ds">PPh 21 TER, BPJS 2026, Lembur, THR, Pinjaman, Shift, ZKTeco/ADMS, PWA Selfie, Kiosk</div></div>
        <span class="trio-tag" style="background:rgba(16,185,129,0.22);color:#6ee7b7;">Odoo 18/19/20</span>
      </div>
      <div class="trio-card" style="border-left:4px solid #fbbf24;">
        <div><div class="nm">NusaAccounting Complete Suite ($179)</div><div class="ds">Auto-Jurnal GL slip gaji &rarr; lookup dinamis rekap PPh 21 ke SPT Badan 2121 &amp; Coretax</div></div>
        <span class="trio-tag" style="background:rgba(251,191,36,0.22);color:#fde68a;">15 Modul OPL-1</span>
      </div>
      <div class="trio-card" style="border-left:4px solid #38bdf8;">
        <div><div class="nm">NusaBoard Executive Dashboard ($49)</div><div class="ds">Tab khusus <i>NusaHR &amp; Payroll</i> untuk memantau total biaya gaji, PPh, &amp; BPJS direksi</div></div>
        <span class="trio-tag" style="background:rgba(56,189,248,0.22);color:#bae6fd;">Add-on Terpisah</span>
      </div>
    </div>
    <div class="guide-box">
      <b>Bundle Power Trio B2B Indonesia:</b> Rp 8,5 Jt/thn (Odoo 18) &bull; Rp 9,5 Jt/thn (Odoo 19) &bull; Rp 10,5 Jt/thn (Odoo 20) — Unlimited Users &amp; Karyawan!
    </div>
  </div>
  <div class="right">
    <div class="mac-win"><div class="mac-bar"><span class="dot r"></span><span class="dot y"></span><span class="dot g"></span><span class="mac-title">Tab NusaHR &amp; Payroll di NusaBoard Executive Dashboard</span></div><img src="{imgs['nusaboard']}"></div>
  </div>
</div></div></body></html>"""


def build_social_linkedin(imgs: dict) -> str:
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>{BASE_CSS}
.wrap {{ position:relative;z-index:2;padding:30px 38px;height:100%;display:flex;gap:26px;align-items:center; }}
.left {{ width:47%; }}
.v-pills {{ display:flex;gap:7px;margin-bottom:12px; }}
.vp {{ padding:5px 11px;border-radius:99px;font-size:11px;font-weight:800; }}
h1 {{ font-size:35px;line-height:1.1;font-weight:900;margin-bottom:10px; }}
h1 span {{ color:#34d399; }}
p {{ font-size:13.5px;line-height:1.48;color:#cbd5e1;margin-bottom:14px; }}
.bullets {{ display:flex;flex-direction:column;gap:7px;margin-bottom:16px;font-size:12.5px;font-weight:700;color:#e2e8f0; }}
.bullets div span {{ color:#34d399;margin-right:6px; }}
.cta {{ display:inline-flex;align-items:center;gap:10px;background:linear-gradient(135deg,#fbbf24,#f59e0b);color:#0f172a;padding:9px 16px;border-radius:10px;font-size:13px;font-weight:900; }}
.right {{ width:53%;height:100%;position:relative; }}
.w1 {{ position:absolute;top:0;left:0;width:74%;z-index:1; }}
.w2 {{ position:absolute;top:95px;right:0;width:72%;z-index:2; }}
.w3 {{ position:absolute;bottom:0;left:40px;width:72%;z-index:3; }}
</style></head>
<body><div class="canvas"><div class="grid-overlay"></div>
<div class="wrap">
  <div class="left">
    <div class="v-pills">
      <span class="vp" style="background:rgba(16,185,129,0.2);border:1px solid #10b981;color:#a7f3d0;">Odoo 18 ($100)</span>
      <span class="vp" style="background:rgba(56,189,248,0.2);border:1px solid #38bdf8;color:#bae6fd;">Odoo 19 ($110)</span>
      <span class="vp" style="background:rgba(245,158,11,0.2);border:1px solid #f59e0b;color:#fde68a;">Odoo 20 ($115)</span>
    </div>
    <h1>Nusa<span>HR</span> Free &amp; PRO</h1>
    <p>Modul HRIS &amp; Payroll Indonesia terlengkap untuk Odoo 18, 19, dan 20 CE — bebas biaya per karyawan!</p>
    <div class="bullets">
      <div><span>✓</span> PPh 21 TER PP 58/2023 + Rekonsiliasi Des + e-Bupot Coretax XML</div>
      <div><span>✓</span> BPJS 2026 (JP Cap 11,08 Jt &amp; Kes 12 Jt) + CSV Portal SIPP/Edabu</div>
      <div><span>✓</span> Lembur, THR Massal, PHK/Pensiun/PKWT (PP 35/2021), Pinjaman &amp; GL</div>
      <div><span>✓</span> ZKTeco/ADMS Push, Mobile PWA Selfie + GPS Geofence, &amp; Kiosk Mode</div>
    </div>
    <div class="cta">Free 5-Day Trial ($0) &amp; PRO Unlimited &rarr; susilojkt@gmail.com</div>
  </div>
  <div class="right">
    <div class="mac-win w1"><div class="mac-bar"><span class="dot r"></span><span class="dot y"></span><span class="dot g"></span><span class="mac-title">NusaHR Control Center</span></div><img src="{imgs['control_center']}"></div>
    <div class="mac-win w2"><div class="mac-bar"><span class="dot r"></span><span class="dot y"></span><span class="dot g"></span><span class="mac-title">PPh 21 TER &amp; e-Bupot Coretax</span></div><img src="{imgs['payslip_ter']}"></div>
    <div class="mac-win w3"><div class="mac-bar"><span class="dot r"></span><span class="dot y"></span><span class="dot g"></span><span class="mac-title">Mobile PWA Selfie + GPS Geofence</span></div><img src="{imgs['mobile']}"></div>
  </div>
</div></div></body></html>"""


def build_social_cover(imgs: dict) -> str:
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>{BASE_CSS}
.wrap {{ position:relative;z-index:2;padding:42px;height:100%;display:flex;flex-direction:column;justify-content:space-between; }}
.top {{ text-align:center; }}
h1 {{ font-size:50px;line-height:1.08;font-weight:900;margin:14px 0 12px; }}
h1 span {{ color:#34d399; }}
.sub {{ font-size:19px;color:#cbd5e1;line-height:1.45;max-width:860px;margin:0 auto; }}
.chips {{ display:flex;justify-content:center;gap:10px;margin-top:16px;flex-wrap:wrap; }}
.chip {{ background:rgba(15,23,42,0.82);border:1px solid rgba(148,163,184,0.3);padding:8px 16px;border-radius:99px;font-size:13.5px;font-weight:800; }}
.stage {{ position:relative;height:495px;margin:14px 0; }}
.w1 {{ position:absolute;top:0;left:0;width:76%;z-index:1; }}
.w2 {{ position:absolute;bottom:0;right:0;width:68%;z-index:2; }}
.foot {{ display:flex;justify-content:space-between;align-items:center;border-top:1px solid rgba(148,163,184,0.22);padding-top:16px;font-size:16px;font-weight:800;color:#94a3b8; }}
</style></head>
<body><div class="canvas"><div class="grid-overlay"></div>
<div class="wrap">
  <div class="top">
    <span class="pill" style="background:rgba(16,185,129,0.18);border:1px solid rgba(52,211,153,0.5);color:#a7f3d0;font-size:13px;"><span class="flag-id"></span> ODOO 18 • 19 • 20 COMMUNITY EDITION</span>
    <h1>HRIS &amp; Payroll Indonesia<br><span>Unlimited Karyawan</span> di Odoo CE</h1>
    <p class="sub">45+ Fitur Lengkap: PPh 21 TER, BPJS 2026, PHK/Pensiun/PKWT (PP 35/2021 &amp; MK 168/2023), Auto-Jurnal GL, Lembur, THR, Pinjaman, Shift, e-Bupot Coretax, &amp; Selfie/ZKTeco.</p>
    <div class="chips">
      <div class="chip" style="color:#6ee7b7;">Odoo 18 ($100)</div>
      <div class="chip" style="color:#bae6fd;">Odoo 19 ($110)</div>
      <div class="chip" style="color:#fde68a;">Odoo 20 ($115)</div>
      <div class="chip" style="color:#34d399;">Free Trial 5 Hari ($0)</div>
    </div>
  </div>
  <div class="stage">
    <div class="mac-win w1"><div class="mac-bar"><span class="dot r"></span><span class="dot y"></span><span class="dot g"></span><span class="mac-title">NusaHR Control Center — Odoo 18 / 19 / 20</span></div><img src="{imgs['control_center']}"></div>
    <div class="mac-win w2"><div class="mac-bar"><span class="dot r"></span><span class="dot y"></span><span class="dot g"></span><span class="mac-title">Absensi Mobile PWA + GPS Geofence</span></div><img src="{imgs['mobile']}"></div>
  </div>
  <div class="foot"><span>Hemat 80–90% vs SaaS HRIS Per Karyawan</span><span style="color:#fbbf24;">Swipe untuk Detail Fitur &rarr;</span></div>
</div></div></body></html>"""


def build_social_payroll_tax(imgs: dict) -> str:
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>{BASE_CSS}
.wrap {{ position:relative;z-index:2;padding:42px;height:100%;display:flex;flex-direction:column;justify-content:space-between; }}
h2 {{ font-size:42px;line-height:1.1;font-weight:900;margin:10px 0; }}
h2 span {{ color:#34d399; }}
.grid {{ display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:14px 0; }}
.card {{ background:rgba(15,23,42,0.84);border:1px solid rgba(52,211,153,0.32);border-radius:14px;padding:17px; }}
.card h4 {{ font-size:17.5px;color:#6ee7b7;margin-bottom:5px; }}
.card p {{ font-size:13.5px;color:#cbd5e1;line-height:1.45; }}
.foot {{ display:flex;justify-content:space-between;font-size:15px;font-weight:800;color:#94a3b8;border-top:1px solid rgba(148,163,184,0.2);padding-top:14px; }}
</style></head>
<body><div class="canvas"><div class="grid-overlay"></div>
<div class="wrap">
  <div>
    <span class="pill" style="background:rgba(16,185,129,0.18);border:1px solid rgba(52,211,153,0.45);color:#a7f3d0;font-size:13px;">SLIDE 2/4 • PAYROLL, PAJAK &amp; BPJS 2026</span>
    <h2>Otomasi <span>PPh 21 TER</span>, BPJS &amp; Jurnal GL</h2>
    <div class="grid">
      <div class="card"><h4>PPh 21 TER PP 58/2023</h4><p>TER A/B/C Jan–Nov + Rekonsiliasi Des Ps. 17 + 12 PTKP + inklusi premi JKK/JKM/Kes.</p></div>
      <div class="card"><h4>BPJS TK &amp; Kesehatan 2026</h4><p>JP Cap Rp 11.086.300 &amp; Kes Cap Rp 12.000.000 + ekspor CSV Upload Portal SIPP/Edabu.</p></div>
      <div class="card"><h4>e-Bupot Coretax &amp; SPT XML</h4><p>1721-A1/A2 PDF &amp; XML Coretax DJP, NITKU, SPT Tahunan XML, &amp; Wizard e-Filing.</p></div>
      <div class="card"><h4>Auto-Jurnal GL Accounting</h4><p>Konfirmasi slip gaji langsung mem-posting <code>account.move</code> + sync ke NusaAccounting.</p></div>
    </div>
  </div>
  <div class="mac-win"><div class="mac-bar"><span class="dot r"></span><span class="dot y"></span><span class="dot g"></span><span class="mac-title">Slip Gaji PPh 21 TER &amp; Rekonsiliasi Pasal 17</span></div><img src="{imgs['payslip_ter']}"></div>
  <div class="foot"><span>Batch Slip Gaji &amp; Transfer Bank PDF</span><span style="color:#34d399;">Odoo 18 • 19 • 20</span></div>
</div></div></body></html>"""


def build_social_ops_attendance(imgs: dict) -> str:
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>{BASE_CSS}
.wrap {{ position:relative;z-index:2;padding:42px;height:100%;display:flex;flex-direction:column;justify-content:space-between; }}
h2 {{ font-size:42px;line-height:1.1;font-weight:900;margin:10px 0; }}
h2 span {{ color:#38bdf8; }}
.grid {{ display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:14px 0; }}
.card {{ background:rgba(15,23,42,0.84);border:1px solid rgba(56,189,248,0.32);border-radius:14px;padding:17px; }}
.card h4 {{ font-size:17.5px;color:#bae6fd;margin-bottom:5px; }}
.card p {{ font-size:13.5px;color:#cbd5e1;line-height:1.45; }}
.foot {{ display:flex;justify-content:space-between;font-size:15px;font-weight:800;color:#94a3b8;border-top:1px solid rgba(148,163,184,0.2);padding-top:14px; }}
</style></head>
<body><div class="canvas"><div class="grid-overlay"></div>
<div class="wrap">
  <div>
    <span class="pill" style="background:rgba(56,189,248,0.18);border:1px solid rgba(56,189,248,0.45);color:#bae6fd;font-size:13px;">SLIDE 3/4 • OPERASIONAL HR &amp; ABSENSI</span>
    <h2><span>Lembur, THR, PHK/Pensiun</span>, Shift &amp; Absensi</h2>
    <div class="grid">
      <div class="card"><h4>Lembur, THR &amp; PHK/Pensiun</h4><p>Lembur Permenaker 5/2023, THR PP 36/2021, serta PHK/Pensiun/PKWT PP 35/2021 &amp; PPh 21 Final.</p></div>
      <div class="card"><h4>Pinjaman &amp; Shift 4-Pola</h4><p>Pinjaman cicilan potong gaji otomatis + jadwal shift Gantt/Calendar &amp; bulk assign.</p></div>
      <div class="card"><h4>ZKTeco TCP &amp; ADMS Push</h4><p>Tarik log langsung PyZK, Flask ADMS Cloud Push, &amp; import CSV Solution/Fingerspot.</p></div>
      <div class="card"><h4>Mobile PWA &amp; Kiosk Mode</h4><p>Absensi Selfie + GPS Geofence multi-lokasi &amp; tampilan modern NusaHR Kiosk.</p></div>
    </div>
  </div>
  <div class="mac-win"><div class="mac-bar"><span class="dot r"></span><span class="dot y"></span><span class="dot g"></span><span class="mac-title">NusaHR Attendance Kiosk Mode</span></div><img src="{imgs['kiosk']}"></div>
  <div class="foot"><span>56/56 Unit Tests PASS di Odoo 18, 19 &amp; 20</span><span style="color:#38bdf8;">Panduan 15 Topik In-App</span></div>
</div></div></body></html>"""


def build_social_pricing() -> str:
    rows = [
        ("PPh 21 TER PP 58/2023 + BPJS 2026 + e-Bupot XML", "✓ Lengkap", "✗ Tidak Ada", "Parsial / Add-on"),
        ("Auto-Jurnal GL + Lembur + THR + Pinjaman + Shift", "✓ Native Terpadu", "✗ Perlu Modul Lain", "Terpisah Akuntansi"),
        ("ZKTeco / ADMS + Mobile PWA Selfie Geofence + Kiosk", "✓ Lengkap", "✗ Terbatas", "Berbayar Per Fitur"),
        ("Odoo 18 ($100) • Odoo 19 ($110) • Odoo 20 ($115)", "✓ Unlimited Karyawan", "Rp 203–255 rb/usr + Light", "Rp 12,8–32,5 rb/krywn/bln"),
        ("Total Biaya 50 Karyawan / Tahun", "Rp 1,6–1,95 Jt (B2B)", "Rp 39,2–48,3 Jt/thn*", "Rp 7,68 – 19,5 Jt/thn"),
    ]
    tr_html = "".join(
        f"""<tr style="background:{'rgba(245,158,11,0.14)' if i==len(rows)-1 else 'rgba(15,23,42,0.68)'};">
          <td style="padding:13px 15px;border-bottom:1px solid rgba(148,163,184,0.18);font-weight:700;color:#f8fafc;">{r[0]}</td>
          <td style="padding:13px 15px;border-bottom:1px solid rgba(148,163,184,0.18);font-weight:800;color:#34d399;">{r[1]}</td>
          <td style="padding:13px 15px;border-bottom:1px solid rgba(148,163,184,0.18);color:#94a3b8;">{r[2]}</td>
          <td style="padding:13px 15px;border-bottom:1px solid rgba(148,163,184,0.18);color:#94a3b8;">{r[3]}</td>
        </tr>""" for i, r in enumerate(rows)
    )
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>{BASE_CSS}
.wrap {{ position:relative;z-index:2;padding:42px;height:100%;display:flex;flex-direction:column;justify-content:space-between; }}
h2 {{ font-size:41px;line-height:1.1;font-weight:900;margin:10px 0 6px; }}
h2 span {{ color:#fbbf24; }}
.sub {{ font-size:16.5px;color:#cbd5e1;margin-bottom:16px; }}
table {{ width:100%;border-collapse:collapse;border-radius:14px;overflow:hidden;border:1px solid rgba(148,163,184,0.28);font-size:14px; }}
th {{ background:#064e3b;color:#ffffff;padding:13px 14px;text-align:left;font-size:12.5px;text-transform:uppercase;letter-spacing:0.5px; }}
.tiers {{ display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:16px; }}
.tier {{ background:rgba(15,23,42,0.84);border:1px solid rgba(148,163,184,0.26);border-radius:14px;padding:16px; }}
.tier.hl {{ border:1.5px solid rgba(251,191,36,0.68);background:rgba(245,158,11,0.12); }}
.tier .tag {{ font-size:11px;font-weight:800;color:#93c5fd;text-transform:uppercase; }}
.tier.hl .tag {{ color:#fde68a; }}
.tier .pr {{ font-size:21px;font-weight:900;color:#ffffff;margin:5px 0 4px; }}
.tier .ds {{ font-size:12.5px;color:#cbd5e1;line-height:1.4; }}
.cta-box {{
  background:linear-gradient(135deg,rgba(16,185,129,0.2),rgba(245,158,11,0.16));
  border:1.5px solid rgba(52,211,153,0.5);border-radius:16px;padding:20px 24px;
  display:flex;justify-content:space-between;align-items:center;
}}
.cta-box h3 {{ font-size:22px;font-weight:900;color:#ffffff; }}
.cta-box p {{ font-size:13.5px;color:#a7f3d0;margin-top:4px;font-weight:600; }}
.btn {{ background:#fbbf24;color:#0f172a;font-size:16px;font-weight:900;padding:12px 22px;border-radius:12px; }}
</style></head>
<body><div class="canvas"><div class="grid-overlay"></div>
<div class="wrap">
  <div>
    <span class="pill" style="background:rgba(245,158,11,0.18);border:1px solid rgba(251,191,36,0.45);color:#fde68a;font-size:13px;">SLIDE 4/4 • BIAYA &amp; ROI ODOO 18 / 19 / 20</span>
    <h2>Hemat <span>80–90% Biaya HRIS</span> Setiap Tahun</h2>
    <p class="sub">Unlimited karyawan &amp; users di Odoo Community Edition — tidak membengkak saat tim bertumbuh.</p>
    <table>
      <thead><tr><th>Kriteria Fitur &amp; Biaya</th><th style="color:#6ee7b7;">NusaHR PRO</th><th>Odoo Enterprise</th><th>SaaS HRIS Lokal</th></tr></thead>
      <tbody>{tr_html}</tbody>
    </table>
    <div class="tiers">
      <div class="tier">
        <div class="tag">Odoo 18.0 CE (Flagship)</div>
        <div class="pr">$100 USD <span style="font-size:12px;color:#94a3b8;font-weight:700;">/ Rp 1,6 Jt B2B</span></div>
        <div class="ds">Free ($0) Trial 5 Hari • PRO Unlimited Karyawan &amp; Users.</div>
      </div>
      <div class="tier">
        <div class="tag">Odoo 19.0 CE (hr.version)</div>
        <div class="pr">$110 USD <span style="font-size:12px;color:#94a3b8;font-weight:700;">/ Rp 1,8 Jt B2B</span></div>
        <div class="ds">Modernized ORM, <code>res.groups.privilege</code>, 0 Deprecation.</div>
      </div>
      <div class="tier hl">
        <div class="tag">Odoo 20.0 CE (Next-Gen)</div>
        <div class="pr">$115 USD <span style="font-size:12px;color:#fde68a;font-weight:700;">/ Rp 1,95 Jt B2B</span></div>
        <div class="ds"><code>ir.access.csv</code>, <code>hr.work.entry.type</code>, &amp; QWeb <code>t-out</code>.</div>
      </div>
    </div>
  </div>
  <div class="cta-box">
    <div>
      <h3>Coba Free 5 Hari ($0) atau Upgrade PRO Sekarang</h3>
      <p>Live Demo: https://demo.nusahr.id &bull; Tersedia Bundle Power Trio Nusa Suite</p>
    </div>
    <div class="btn">susilojkt@gmail.com</div>
  </div>
</div></div></body></html>"""


def render_html(page, html_str: str, out_path: Path, width: int, height: int):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    page.set_viewport_size({"width": width, "height": height})
    page.set_content(html_str, wait_until="load")
    page.screenshot(path=str(out_path), type="png")
    print(f"Rendered {out_path} ({width}x{height})")


def main():
    img_dir = ROOT_18 / "hr_payroll_indonesia/static/description/img"
    imgs = {
        "control_center": img_data_uri(img_dir / "01_control_center.png"),
        "payslip_ter": img_data_uri(img_dir / "02_payslip_ter.png"),
        "accounting": img_data_uri(img_dir / "03_payslip_accounting.png"),
        "ebupot": img_data_uri(img_dir / "04_ebupot_coretax.png"),
        "panduan": img_data_uri(img_dir / "05_panduan_nusahr.png"),
        "nusaboard": img_data_uri(img_dir / "06_nusaboard_hr.png"),
        "bpjs": img_data_uri(img_dir / "07_bpjs_rekap.png"),
        "mobile": img_data_uri(img_dir / "08_absensi_mobile.png"),
        "kiosk": img_data_uri(img_dir / "09_kiosk_mode.png"),
    }

    promo_dir = ROOT_18 / "docs/promo"
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(device_scale_factor=1)

        # 1. Version-specific hero banners (1280x640)
        for k, cfg in VERSIONS.items():
            render_html(page, build_hero_banner_html(cfg, imgs), promo_dir / f"banner_{k}.png", 1280, 640)

        # 2. Feature & architecture promo slides (1280x720)
        render_html(page, build_promo_01_overview(), promo_dir / "promo_01_features_overview.png", 1280, 720)
        render_html(page, build_promo_02_pph21_bpjs(imgs), promo_dir / "promo_02_pph21_bpjs.png", 1280, 720)
        render_html(page, build_promo_03_hr_ops(imgs), promo_dir / "promo_03_hr_ops_loan_shift.png", 1280, 720)
        render_html(page, build_promo_04_attendance(imgs), promo_dir / "promo_04_attendance_mobile_kiosk.png", 1280, 720)
        render_html(page, build_promo_05_multiversion(), promo_dir / "promo_05_multiversion_18_19_20.png", 1280, 720)
        render_html(page, build_promo_06_ecosystem(imgs), promo_dir / "promo_06_ecosystem_nusasuite.png", 1280, 720)

        # 3. Social Media & Carousel assets
        render_html(page, build_social_linkedin(imgs), promo_dir / "social_linkedin_18_19_20.png", 1200, 628)
        render_html(page, build_social_cover(imgs), promo_dir / "social_carousel_1_cover.png", 1080, 1080)
        render_html(page, build_social_payroll_tax(imgs), promo_dir / "social_carousel_2_payroll_tax.png", 1080, 1080)
        render_html(page, build_social_ops_attendance(imgs), promo_dir / "social_carousel_3_attendance_ops.png", 1080, 1080)
        render_html(page, build_social_pricing(), promo_dir / "social_carousel_4_pricing_roi.png", 1080, 1080)

        browser.close()


if __name__ == "__main__":
    main()

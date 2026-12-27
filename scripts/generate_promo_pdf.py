#!/usr/bin/env python3
"""Generate an 11-page widescreen (1280x720) Marketing & Product Promo Brochure PDF
for NusaHR Free & PRO across Odoo 18.0, 19.0, and 20.0 CE, including competitor HRIS benchmark.
"""
import base64
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path("/Users/joker/projects/odoo/HRODOO")


def uri(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def build_pdf_html() -> str:
    promo = ROOT / "docs/promo"
    desc = ROOT / "hr_payroll_indonesia/static/description"
    img_dir = desc / "img"

    imgs = {
        "banner18": uri(promo / "banner_18.png"),
        "icon": uri(desc / "icon.png"),
        "cc": uri(img_dir / "01_control_center.png"),
        "ter": uri(img_dir / "02_payslip_ter.png"),
        "guide": uri(img_dir / "05_panduan_nusahr.png"),
        "promo01": uri(promo / "promo_01_features_overview.png"),
        "promo02": uri(promo / "promo_02_pph21_bpjs.png"),
        "promo03": uri(promo / "promo_03_hr_ops_loan_shift.png"),
        "promo04": uri(promo / "promo_04_attendance_mobile_kiosk.png"),
        "promo05": uri(promo / "promo_05_multiversion_18_19_20.png"),
        "promo06": uri(promo / "promo_06_ecosystem_nusasuite.png"),
    }

    return f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8">
<title>NusaHR Free &amp; PRO — Promo Brochure (Odoo 18, 19 &amp; 20 CE)</title>
<style>
@page {{ size: 1280px 720px; margin: 0; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{
  font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Inter", "Segoe UI", Roboto, sans-serif;
  -webkit-font-smoothing: antialiased;
  background: #060b18; color: #f8fafc;
}}
.slide {{
  width: 1280px; height: 720px; position: relative; overflow: hidden; page-break-after: always;
  background: radial-gradient(circle at 12% 18%, rgba(16, 185, 129, 0.28) 0%, transparent 45%),
              radial-gradient(circle at 88% 82%, rgba(245, 158, 11, 0.20) 0%, transparent 45%),
              linear-gradient(135deg, #060b18 0%, #0a1628 55%, #0f172a 100%);
}}
.slide:last-child {{ page-break-after: auto; }}
.grid-bg {{
  position: absolute; inset: 0;
  background-image:
    linear-gradient(to right, rgba(148,163,184,0.045) 1px, transparent 1px),
    linear-gradient(to bottom, rgba(148,163,184,0.045) 1px, transparent 1px);
  background-size: 40px 40px; pointer-events: none;
}}
.full-img-wrap {{
  width: 1280px; height: 684px; display: flex; align-items: center; justify-content: center; padding: 10px 20px 0;
}}
.full-img {{
  max-width: 100%; max-height: 100%; border-radius: 12px;
  border: 1px solid rgba(148,163,184,0.22); box-shadow: 0 18px 40px rgba(2,6,23,0.55); display: block;
}}
.slide-foot {{
  position: absolute; bottom: 0; left: 0; right: 0; height: 34px;
  padding: 0 26px; display: flex; align-items: center; justify-content: space-between;
  font-size: 11px; font-weight: 700; color: rgba(203,213,225,0.75);
}}
.page-num {{
  font-size: 11px; font-weight: 800; color: rgba(226,232,240,0.85);
  background: rgba(15,23,42,0.82); padding: 2px 10px; border-radius: 99px;
  border: 1px solid rgba(148,163,184,0.25);
}}
.page-num-abs {{ position: absolute; bottom: 10px; right: 24px; z-index: 10; }}
.wrap {{
  position: relative; z-index: 2; width: 100%; height: 100%;
  padding: 28px 46px 40px; display: flex; flex-direction: column; justify-content: space-between;
}}
.pill {{
  display: inline-flex; align-items: center; gap: 8px;
  padding: 6px 14px; border-radius: 999px; font-size: 12px; font-weight: 800; letter-spacing: 0.6px; text-transform: uppercase;
}}
.gold {{ color: #fbbf24; }} .emerald {{ color: #34d399; }} .blue {{ color: #60a5fa; }}
.mac-win {{
  background: #0f172a; border-radius: 12px; border: 1px solid rgba(255,255,255,0.18);
  box-shadow: 0 22px 48px rgba(2,6,23,0.65); overflow: hidden;
}}
.mac-bar {{
  height: 24px; background: linear-gradient(180deg, #1e293b, #0f172a);
  border-bottom: 1px solid rgba(255,255,255,0.08); display: flex; align-items: center; padding: 0 10px; gap: 6px;
}}
.dot {{ width: 8px; height: 8px; border-radius: 50%; }}
.dot.r {{ background: #ef4444; }} .dot.y {{ background: #f59e0b; }} .dot.g {{ background: #10b981; }}
.mac-title {{ margin-left: 8px; font-size: 10.5px; color: #94a3b8; font-weight: 600; }}
.mac-win img {{ display: block; width: 100%; height: auto; }}
a {{ color: inherit; text-decoration: none; }}
code {{ background: rgba(15,23,42,0.85); border: 1px solid rgba(148,163,184,0.25); padding: 1px 5px; border-radius: 4px; color: #a7f3d0; font-size: 0.92em; }}

/* Cover */
.cover-top {{ display: flex; justify-content: space-between; align-items: center; }}
.brand-lockup {{ display: flex; align-items: center; gap: 14px; }}
.brand-lockup img {{ width: 54px; height: 54px; border-radius: 12px; }}
.cover-mid {{ display: flex; align-items: center; gap: 32px; margin: 10px 0; }}
.cover-left {{ width: 45%; }}
.cover-left h1 {{ font-size: 44px; font-weight: 900; line-height: 1.07; letter-spacing: -0.9px; margin: 14px 0 12px; }}
.cover-left p {{ font-size: 15px; color: #cbd5e1; line-height: 1.5; margin-bottom: 16px; }}
.cover-stats {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; }}
.cstat {{ background: rgba(15,23,42,0.82); border: 1px solid rgba(148,163,184,0.25); border-radius: 10px; padding: 11px 13px; }}
.cstat b {{ display: block; font-size: 17px; font-weight: 900; color: #fbbf24; }}
.cstat span {{ font-size: 11.5px; color: #cbd5e1; font-weight: 600; }}
.cover-right {{ width: 55%; }}
.cover-right .mac-win {{ border: 1.5px solid rgba(52,211,153,0.5); }}
.cover-foot {{ display: flex; justify-content: space-between; align-items: center; border-top: 1px solid rgba(148,163,184,0.2); padding-top: 12px; font-size: 13px; color: #94a3b8; font-weight: 700; }}

/* Page 3 */
.tri-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px; margin-top: 14px; flex: 1; align-items: start; }}
.tri-card {{ background: rgba(15,23,42,0.82); border: 1px solid rgba(148,163,184,0.24); border-radius: 14px; padding: 14px; display: flex; flex-direction: column; gap: 10px; height: 100%; }}
.tri-card h3 {{ font-size: 16.5px; font-weight: 900; display: flex; justify-content: space-between; align-items: center; }}
.tri-card p {{ font-size: 12px; color: #cbd5e1; line-height: 1.45; }}

/* Page 9: Pricing & ROI */
.roi-table {{ width: 100%; border-collapse: collapse; border-radius: 12px; overflow: hidden; border: 1px solid rgba(148,163,184,0.25); font-size: 12.8px; margin-bottom: 14px; }}
.roi-table th {{ background: #064e3b; color: #ffffff; padding: 9px 12px; text-align: left; font-size: 11.8px; text-transform: uppercase; }}
.roi-table td {{ padding: 8px 12px; border-bottom: 1px solid rgba(148,163,184,0.16); background: rgba(15,23,42,0.75); }}
.tier-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; }}
.tier-card {{ background: rgba(15,23,42,0.86); border: 1px solid rgba(148,163,184,0.25); border-radius: 13px; padding: 13px 14px; }}
.tier-card.hl {{ border: 1.5px solid rgba(251,191,36,0.72); background: rgba(245,158,11,0.12); }}
.tier-card .k {{ font-size: 10.5px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.5px; color: #93c5fd; }}
.tier-card.hl .k {{ color: #fde68a; }}
.tier-card .p {{ font-size: 20px; font-weight: 900; margin: 4px 0 6px; }}
.tier-card ul {{ padding-left: 15px; font-size: 11.2px; color: #cbd5e1; line-height: 1.44; }}

/* Page 10 */
.steps-4 {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin: 16px 0; }}
.step-box {{ background: rgba(15,23,42,0.82); border: 1px solid rgba(148,163,184,0.24); border-top: 4px solid #10b981; border-radius: 12px; padding: 15px; }}
.step-box .num {{ font-size: 11px; font-weight: 900; color: #6ee7b7; text-transform: uppercase; margin-bottom: 6px; }}
.step-box h4 {{ font-size: 15px; font-weight: 800; margin-bottom: 6px; }}
.step-box p {{ font-size: 12px; color: #cbd5e1; line-height: 1.45; }}
.cta-panel {{
  background: linear-gradient(135deg, rgba(16,185,129,0.20), rgba(245,158,11,0.16));
  border: 1.5px solid rgba(52,211,153,0.5); border-radius: 16px; padding: 20px 26px;
  display: flex; justify-content: space-between; align-items: center; gap: 20px;
}}
.cta-links {{ display: flex; gap: 10px; flex-wrap: wrap; }}
.btn-gold {{ background: #fbbf24; color: #0f172a; font-weight: 900; font-size: 14px; padding: 11px 18px; border-radius: 10px; }}
.btn-outline {{ background: rgba(15,23,42,0.85); border: 1px solid rgba(255,255,255,0.28); color: #f8fafc; font-weight: 800; font-size: 13px; padding: 11px 16px; border-radius: 10px; }}
</style>
</head>
<body>

<!-- PAGE 1: COVER -->
<section class="slide">
  <div class="grid-bg"></div>
  <div class="wrap">
    <div class="cover-top">
      <div class="brand-lockup">
        <img src="{imgs['icon']}" alt="NusaHR">
        <div>
          <div style="font-size:17px;font-weight:900;">Nusa<span class="emerald">HR</span> <span class="gold">Free &amp; PRO</span></div>
          <div style="font-size:11.5px;color:#94a3b8;font-weight:700;">Product Promo Brochure &bull; Odoo 18.0 / 19.0 / 20.0 CE</div>
        </div>
      </div>
      <div style="display:flex;gap:8px;">
        <span class="pill" style="background:rgba(16,185,129,0.18);border:1px solid rgba(52,211,153,0.45);color:#a7f3d0;">Odoo 18 ($100)</span>
        <span class="pill" style="background:rgba(56,189,248,0.18);border:1px solid rgba(56,189,248,0.45);color:#bae6fd;">Odoo 19 ($110)</span>
        <span class="pill" style="background:rgba(245,158,11,0.18);border:1px solid rgba(251,191,36,0.45);color:#fde68a;">Odoo 20 ($115)</span>
      </div>
    </div>

    <div class="cover-mid">
      <div class="cover-left">
        <span class="pill" style="background:rgba(16,185,129,0.18);border:1px solid rgba(52,211,153,0.45);color:#a7f3d0;">HRIS &amp; PAYROLL INDONESIA ALL-IN-ONE</span>
        <h1>Payroll &amp; HRIS <span class="emerald">Unlimited Karyawan</span></h1>
        <p>Solusi HRIS &amp; Penggajian Indonesia terlengkap untuk Odoo 18, 19, dan 20 Community Edition: PPh 21 TER PP 58/2023, BPJS 2026, PHK/Pensiun/PKWT (PP 35/2021, MK 168/2023 &amp; PP 68/2009), Auto-Jurnal GL, Lembur, THR, Pinjaman, Shift, e-Bupot Coretax XML, ZKTeco/ADMS &amp; Mobile Selfie GPS.</p>
        <div class="cover-stats">
          <div class="cstat"><b class="emerald">45+ Fitur</b><span>Free ($0 / 5 Hari) &amp; PRO Unlimited</span></div>
          <div class="cstat"><b>56/56 PASS</b><span>Unit Tests (76 sub-cases) Odoo 18, 19 &amp; 20</span></div>
          <div class="cstat"><b class="blue">$100 / $110 / $115</b><span>Sekali Beli Apps Store per Versi</span></div>
          <div class="cstat"><b>Hemat 80–90%</b><span>vs SaaS HRIS Per Karyawan/Bulan</span></div>
        </div>
      </div>
      <div class="cover-right">
        <div class="mac-win">
          <div class="mac-bar"><span class="dot r"></span><span class="dot y"></span><span class="dot g"></span><span class="mac-title">NusaHR Suite — Odoo 18 / 19 / 20 Overview</span></div>
          <img src="{imgs['banner18']}" alt="NusaHR Banner">
        </div>
      </div>
    </div>

    <div class="cover-foot">
      <span>Author &amp; Maintainer: Susilo Raden &bull; <a href="mailto:susilojkt@gmail.com">susilojkt@gmail.com</a></span>
      <span>Power Trio Ekosistem Nusa Suite: NusaHR + NusaAccounting + NusaBoard</span>
    </div>
  </div>
  <div class="page-num page-num-abs">01 / 11</div>
</section>

<!-- PAGE 2: 40+ FITUR FREE VS PRO -->
<section class="slide">
  <div class="grid-bg"></div>
  <div class="full-img-wrap"><img class="full-img" src="{imgs['promo01']}" alt="Peta Fitur Lengkap NusaHR"></div>
  <div class="slide-foot"><span>NusaHR Free &amp; PRO &bull; Peta 40+ Fitur Lengkap &amp; Perbandingan Edisi</span><span class="page-num">02 / 11</span></div>
</section>

<!-- PAGE 3: LIVE UI SHOWCASE -->
<section class="slide">
  <div class="grid-bg"></div>
  <div class="wrap">
    <div>
      <span class="pill" style="background:rgba(16,185,129,0.18);border:1px solid rgba(52,211,153,0.45);color:#a7f3d0;margin-bottom:8px;">TAMPILAN ANTARMUKA LIVE ODOO CE</span>
      <h2 style="font-size:30px;font-weight:900;">Control Center, Slip Gaji <span class="emerald">PPh 21 TER</span> &amp; Panduan 15 Topik</h2>
      <p style="font-size:13.5px;color:#cbd5e1;margin-top:4px;">3 Dashboard terpisah (Control Center Admin, HR User, Personal), slip gaji nomor <code>GJ.MM.YYYY/DDD/NNN</code>, dan dokumentasi interaktif langsung di dalam Odoo.</p>
    </div>
    <div class="tri-grid">
      <div class="tri-card" style="border-top:4px solid #10b981;">
        <h3><span>1. Control Center</span><span style="font-size:11px;background:rgba(16,185,129,0.2);color:#a7f3d0;padding:3px 9px;border-radius:99px;">Admin &amp; HR</span></h3>
        <div class="mac-win"><div class="mac-bar"><span class="dot r"></span><span class="dot y"></span><span class="dot g"></span><span class="mac-title">NusaHR Control Center</span></div><img src="{imgs['cc']}"></div>
        <p>Pantau kehadiran harian, cuti, jam lembur, total slip gaji, THR, dan total penghasilan seluruh departemen dalam satu layar real-time.</p>
      </div>
      <div class="tri-card" style="border-top:4px solid #38bdf8;">
        <h3><span>2. Slip Gaji &amp; TER</span><span style="font-size:11px;background:rgba(56,189,248,0.2);color:#bae6fd;padding:3px 9px;border-radius:99px;">PP 58/2023</span></h3>
        <div class="mac-win"><div class="mac-bar"><span class="dot r"></span><span class="dot y"></span><span class="dot g"></span><span class="mac-title">Slip Gaji TER &amp; Pasal 17</span></div><img src="{imgs['ter']}"></div>
        <p>Rincian transparan per tab: Penghasilan, PPh 21 (TER A/B/C &amp; Rekonsiliasi Des), BPJS 2026, Lembur, THR, &amp; Akuntansi (NusaAccounting).</p>
      </div>
      <div class="tri-card" style="border-top:4px solid #fbbf24;">
        <h3><span>3. Panduan 15 Topik</span><span style="font-size:11px;background:rgba(245,158,11,0.2);color:#fde68a;padding:3px 9px;border-radius:99px;">In-App SOP</span></h3>
        <div class="mac-win"><div class="mac-bar"><span class="dot r"></span><span class="dot y"></span><span class="dot g"></span><span class="mac-title">Panduan Interaktif NusaHR</span></div><img src="{imgs['guide']}"></div>
        <p>15 panduan langkah demi langkah mulai Setup Awal, Kontrak, PPh 21 TER, Lembur, THR, PHK/Pensiun/PKWT, Pinjaman, Shift, ZKTeco, PWA, hingga e-Bupot Coretax.</p>
      </div>
    </div>
  </div>
  <div class="page-num page-num-abs">03 / 11</div>
</section>

<!-- PAGE 4: PPH 21 TER, BPJS 2026 & CORETAX -->
<section class="slide">
  <div class="grid-bg"></div>
  <div class="full-img-wrap"><img class="full-img" src="{imgs['promo02']}" alt="PPh 21 TER & BPJS 2026"></div>
  <div class="slide-foot"><span>NusaHR Free &amp; PRO &bull; Kepatuhan PPh 21 TER PP 58/2023, BPJS 2026 &amp; e-Bupot Coretax XML</span><span class="page-num">04 / 11</span></div>
</section>

<!-- PAGE 5: LEMBUR, THR, PINJAMAN, SHIFT & AUTO-JURNAL -->
<section class="slide">
  <div class="grid-bg"></div>
  <div class="full-img-wrap"><img class="full-img" src="{imgs['promo03']}" alt="Operasional HR PRO"></div>
  <div class="slide-foot"><span>NusaHR PRO &bull; Lembur, THR Massal, PHK/Pensiun/PKWT PP 35/2021, Pinjaman Potong Gaji, Shift &amp; Auto-Jurnal GL</span><span class="page-num">05 / 11</span></div>
</section>

<!-- PAGE 6: ABSENSI ZKTECO, ADMS, MOBILE PWA & KIOSK -->
<section class="slide">
  <div class="grid-bg"></div>
  <div class="full-img-wrap"><img class="full-img" src="{imgs['promo04']}" alt="Absensi Omnichannel"></div>
  <div class="slide-foot"><span>NusaHR &bull; ZKTeco TCP/ADMS Push, Import CSV, Mobile PWA Selfie + GPS Geofence &amp; Kiosk</span><span class="page-num">06 / 11</span></div>
</section>

<!-- PAGE 7: ARSITEKTUR ODOO 18 / 19 / 20 & HARGA -->
<section class="slide">
  <div class="grid-bg"></div>
  <div class="full-img-wrap"><img class="full-img" src="{imgs['promo05']}" alt="Arsitektur Odoo 18, 19 & 20"></div>
  <div class="slide-foot"><span>NusaHR Multi-Versi &bull; Odoo 18.0 ($100) &bull; Odoo 19.0 ($110) &bull; Odoo 20.0 ($115)</span><span class="page-num">07 / 11</span></div>
</section>

<!-- PAGE 8: ECOSYSTEM POWER TRIO -->
<section class="slide">
  <div class="grid-bg"></div>
  <div class="full-img-wrap"><img class="full-img" src="{imgs['promo06']}" alt="Ekosistem Power Trio Nusa Suite"></div>
  <div class="slide-foot"><span>NusaHR &bull; Sinergi Ekosistem Nusa Suite (NusaHR + NusaAccounting + NusaBoard)</span><span class="page-num">08 / 11</span></div>
</section>

<!-- PAGE 9: PRICING & ROI COMPARISON -->
<section class="slide">
  <div class="grid-bg"></div>
  <div class="wrap">
    <div>
      <span class="pill" style="background:rgba(245,158,11,0.18);border:1px solid rgba(251,191,36,0.45);color:#fde68a;margin-bottom:6px;">STRUKTUR BIAYA &amp; PENYESUAIAN HARGA ODOO 18 / 19 / 20</span>
      <h2 style="font-size:28px;font-weight:900;">Hemat <span class="gold">80–90% Biaya HRIS</span> dengan Unlimited Karyawan</h2>
      <p style="font-size:12.5px;color:#cbd5e1;margin-top:3px;">Contoh 50 Karyawan: SaaS HRIS lokal (Rp 25 rb/krywn/bln) menghabiskan <b>Rp 15 jt/thn</b>; Odoo Enterprise 5 user menghabiskan <b>Rp 15,3 jt/thn</b> tanpa PPh 21 TER.</p>
    </div>

    <table class="roi-table">
      <thead>
        <tr><th>Versi / Paket</th><th style="color:#6ee7b7;">Odoo Apps Store (Sekali Beli)</th><th>Direct B2B Annual (Unlimited)</th><th>Direct B2B Perpetual (On-Prem)</th><th>Keterangan Teknis &amp; Nilai Tambah</th></tr>
      </thead>
      <tbody>
        <tr><td><b>NusaHR Free (Semua Versi)</b></td><td class="emerald"><b>$0 USD</b> (LGPL-3)</td><td class="emerald"><b>Rp 0</b> (Trial 5 Hari)</td><td>—</td><td>Evaluasi 3-layer PPh 21 TER, BPJS 2026, PHK/Pensiun (+ Manual), GL &amp; PWA</td></tr>
        <tr><td><b>Odoo 18.0 CE PRO</b></td><td style="color:#6ee7b7;"><b>$100 USD</b> (~Rp 1,60 jt)</td><td><b>Rp 1.600.000 / thn</b></td><td><b>Rp 3.500.000</b></td><td>Flagship release, <code>hr.contract</code>, UAT Proven</td></tr>
        <tr><td><b>Odoo 19.0 CE PRO</b></td><td style="color:#93c5fd;"><b>$110 USD</b> (~Rp 1,76 jt)</td><td><b>Rp 1.800.000 / thn</b></td><td><b>Rp 3.900.000</b></td><td>Porting <code>hr.version</code>, <code>res.groups.privilege</code>, <code>Constraint</code></td></tr>
        <tr><td><b>Odoo 20.0 CE PRO</b></td><td style="color:#fde68a;"><b>$115 USD</b> (~Rp 1,84 jt)</td><td><b>Rp 1.950.000 / thn</b></td><td><b>Rp 4.500.000</b></td><td><code>ir.access.csv</code>, <code>hr.work.entry.type</code>, <code>t-out</code>, <code>get_str</code></td></tr>
      </tbody>
    </table>

    <div class="tier-grid">
      <div class="tier-card">
        <div class="k">Managed Cloud SaaS</div>
        <div class="p">Rp 350 rb<span style="font-size:11px;color:#94a3b8;">/bln</span></div>
        <ul>
          <li><b>Starter (≤25 krywn):</b> Rp 350 rb (18) / Rp 399 rb (19/20).</li>
          <li><b>Business (≤100 krywn):</b> Rp 650 rb (18) / Rp 750 rb (19/20).</li>
          <li>Termasuk VPS, SSL, backup harian, &amp; server ADMS.</li>
        </ul>
      </div>
      <div class="tier-card hl">
        <div class="k">Bundle Power Trio Nusa Suite</div>
        <div class="p">Rp 8,5–10,5 Jt<span style="font-size:11px;color:#fde68a;">/thn</span></div>
        <ul>
          <li><b>NusaHR PRO + NusaAccounting (15 Modul) + NusaBoard BI</b>.</li>
          <li>Odoo 18 (Rp 8,5 jt) &bull; 19 (Rp 9,5 jt) &bull; 20 (Rp 10,5 jt).</li>
          <li>Multi-Company, Unlimited Users &amp; SLA Prioritas.</li>
        </ul>
      </div>
      <div class="tier-card">
        <div class="k">Upgrade Pass (18→19→20)</div>
        <div class="p">Diskon 40%</div>
        <ul>
          <li>Khusus klien B2B existing saat migrasi versi Odoo.</li>
          <li>40% diskon selisih / harga versi baru.</li>
          <li>Data master karyawan, PTKP, &amp; riwayat gaji aman.</li>
        </ul>
      </div>
      <div class="tier-card">
        <div class="k">Jasa Setup &amp; Mesin (One-Time)</div>
        <div class="p">Rp 2,5–5 Jt</div>
        <ul>
          <li>Onboarding, setup PTKP &amp; mapping akun GL Payroll.</li>
          <li>Setup ZKTeco / Flask ADMS Push &amp; Geofence: Rp 1,5–3,5 jt.</li>
          <li>Custom slip QWeb / aturan gaji mulai Rp 3,5 jt.</li>
        </ul>
      </div>
    </div>
  </div>
  <div class="page-num page-num-abs">09 / 11</div>
</section>

<!-- PAGE 10: COMPETITOR HRIS BENCHMARK & 25-250 EMPLOYEE ROI -->
<section class="slide">
  <div class="grid-bg"></div>
  <div class="wrap">
    <div>
      <span class="pill" style="background:rgba(56,189,248,0.18);border:1px solid rgba(56,189,248,0.45);color:#bae6fd;margin-bottom:6px;">BENCHMARK PASAR HRD / HRIS INDONESIA (2025–2026)</span>
      <h2 style="font-size:27px;font-weight:900;">Perbandingan Harga Kompetitor dengan <span class="emerald">Kemampuan Setara</span></h2>
      <p style="font-size:12.5px;color:#cbd5e1;margin-top:3px;">Semua software HRD SaaS &amp; Odoo Enterprise menagih biaya berulang per karyawan/user, sedangkan <b>NusaHR PRO Unlimited Karyawan</b> hanya bayar satu kali atau flat tahunan.</p>
    </div>

    <table class="roi-table" style="margin-bottom:10px;font-size:11.8px;">
      <thead>
        <tr>
          <th style="width:22%;">Produk / Platform HRD</th>
          <th style="width:24%;">Tarif Pasar (Per Karyawan / User)</th>
          <th style="width:17%;">Est. 50 Karyawan / Thn</th>
          <th style="width:17%;">Est. 100 Karyawan / Thn</th>
          <th style="width:20%;">Celah vs NusaHR PRO</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><b>Mekari Talenta / GreatDay HR</b></td>
          <td>Rp 20.000 – Rp 40.000+ / krywn / bln</td>
          <td style="color:#fca5a5;"><b>Rp 12 – 24 Jt+</b></td>
          <td style="color:#fca5a5;"><b>Rp 24 – 48 Jt+</b></td>
          <td>Terpisah dari ERP/GL Odoo + setup fee</td>
        </tr>
        <tr>
          <td><b>Gadjian + Hadirr</b> <i>(Paket Setara)</i></td>
          <td>Rp 20 rb (Gadjian) + Rp 12,5 rb (Hadirr) / bln</td>
          <td style="color:#fca5a5;"><b>±Rp 19,5 Jt</b></td>
          <td style="color:#fca5a5;"><b>±Rp 39,0 Jt</b></td>
          <td>Harus 2 aplikasi; belum native Odoo GL</td>
        </tr>
        <tr>
          <td><b>KaryaOne / CATAPA / Nusawork</b></td>
          <td>Rp 8.000 – Rp 15.000 / krywn / bln</td>
          <td style="color:#fde68a;">Rp 4,8 – 9,0 Jt</td>
          <td style="color:#fca5a5;">Rp 9,6 – 18,0 Jt</td>
          <td>Tanpa Auto-Jurnal GL &amp; e-Bupot ERP</td>
        </tr>
        <tr>
          <td><b>Odoo Enterprise</b> <i>(Custom + Light User)</i></td>
          <td>Rp 203–255 rb/user + Rp 45–55 rb/krywn/bln</td>
          <td style="color:#fca5a5;"><b>Rp 39,2 – 48,3 Jt*</b></td>
          <td style="color:#fca5a5;"><b>Rp 66,2 – 81,3 Jt*</b></td>
          <td>Belum ada PPh 21 TER, BPJS, &amp; ZKTeco</td>
        </tr>
        <tr>
          <td><b>Add-on Payroll Odoo Apps Store</b> <i>(3rd Party)</i></td>
          <td>$149+ USD (~Rp 2,38 jt+ / versi)</td>
          <td>Rp 2,38 Jt+</td>
          <td>Rp 2,38 Jt+</td>
          <td>Jarang satukan PWA, Pinjaman, &amp; ADMS</td>
        </tr>
        <tr style="background:rgba(16,185,129,0.16);">
          <td><b class="emerald">NusaHR PRO (18 / 19 / 20 CE)</b></td>
          <td class="emerald"><b>$100 / $110 / $115</b> (atau Rp 1,6–1,95 Jt B2B)</td>
          <td class="emerald"><b>Rp 1,6 – 1,95 Jt</b></td>
          <td class="emerald"><b>Rp 1,6 – 1,95 Jt</b></td>
          <td class="emerald"><b>Unlimited Karyawan • Hemat 80–97%</b></td>
        </tr>
      </tbody>
    </table>

    <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:12px;">
      <div class="tier-card" style="padding:11px 14px;">
        <div class="k">Skala 25 Karyawan</div>
        <div class="p" style="font-size:17px;color:#34d399;">Hemat s.d. Rp 7,8 Jt/thn</div>
        <div style="font-size:11px;color:#cbd5e1;">SaaS HRIS Rp 3,8–9,75 jt/thn vs NusaHR PRO flat Rp 1,6–1,95 jt/thn.</div>
      </div>
      <div class="tier-card hl" style="padding:11px 14px;">
        <div class="k">Skala 100 Karyawan</div>
        <div class="p" style="font-size:17px;color:#fbbf24;">Hemat Rp 8 – 37 Jt/thn</div>
        <div style="font-size:11px;color:#cbd5e1;">Tambah karyawan baru tetap <b>Rp 0</b> tanpa biaya kepala bulanan.</div>
      </div>
      <div class="tier-card" style="padding:11px 14px;">
        <div class="k">Skala 250 Karyawan</div>
        <div class="p" style="font-size:17px;color:#60a5fa;">Hemat Rp 36 – 95 Jt/thn</div>
        <div style="font-size:11px;color:#cbd5e1;">*Simulasi Odoo Enterprise memakai 5 Full User + Light User karyawan.</div>
      </div>
    </div>
  </div>
  <div class="page-num page-num-abs">10 / 11</div>
</section>

<!-- PAGE 11: CARA MULAI & KONTAK -->
<section class="slide">
  <div class="grid-bg"></div>
  <div class="wrap">
    <div>
      <span class="pill" style="background:rgba(16,185,129,0.18);border:1px solid rgba(52,211,153,0.45);color:#a7f3d0;margin-bottom:8px;">IMPLEMENTASI CEPAT &amp; AMAN</span>
      <h2 style="font-size:32px;font-weight:900;">4 Langkah Go-Live <span class="emerald">Payroll &amp; HRIS Indonesia</span></h2>
      <p style="font-size:14px;color:#cbd5e1;margin-top:4px;">Uji coba langsung lewat Live Demo publik atau install NusaHR Free (evaluasi penuh 5 hari) di Odoo 18, 19, atau 20 CE Anda.</p>
    </div>

    <div class="steps-4">
      <div class="step-box" style="border-top-color:#10b981;">
        <div class="num">Langkah 1</div>
        <h4>Install NusaHR Free</h4>
        <p>Pasang <code>hr_payroll_indonesia</code> ($0) di Odoo 18, 19, atau 20 CE untuk evaluasi penuh selama 5 hari.</p>
      </div>
      <div class="step-box" style="border-top-color:#38bdf8;">
        <div class="num">Langkah 2</div>
        <h4>Setup Karyawan &amp; GL</h4>
        <p>Lengkapi NIK, NPWP, PTKP, kelas BPJS JKK, tunjangan kontrak/version, &amp; sambungkan mesin ZKTeco/PWA.</p>
      </div>
      <div class="step-box" style="border-top-color:#fbbf24;">
        <div class="num">Langkah 3</div>
        <h4>Aktivasi NusaHR PRO</h4>
        <p>Pasang <code>hr_payroll_indonesia_pro</code> ($100 / $110 / $115 atau lisensi B2B) untuk membuka Unlimited produksi.</p>
      </div>
      <div class="step-box" style="border-top-color:#a855f7;">
        <div class="num">Langkah 4</div>
        <h4>Payroll &amp; Coretax XML</h4>
        <p>Proses gaji massal, auto-jurnal GL ke Odoo Accounting, &amp; ekspor e-Bupot Coretax XML + CSV Portal BPJS.</p>
      </div>
    </div>

    <div style="background:rgba(15,23,42,0.78);border:1px solid rgba(148,163,184,0.22);border-radius:12px;padding:15px 20px;display:grid;grid-template-columns:repeat(3,1fr);gap:14px;font-size:12.5px;">
      <div><b class="emerald">NusaHR Free (Odoo 18/19/20)</b><br><a href="https://apps.odoo.com/apps/modules/18.0/hr_payroll_indonesia" style="color:#6ee7b7;">apps.odoo.com/.../hr_payroll_indonesia &rarr;</a></div>
      <div><b class="gold">NusaHR PRO ($100 / $110 / $115)</b><br><a href="https://apps.odoo.com/apps/modules/18.0/hr_payroll_indonesia_pro" style="color:#fde68a;">apps.odoo.com/.../hr_payroll_indonesia_pro &rarr;</a></div>
      <div><b class="blue">Ekosistem NusaBoard &amp; NusaAccounting</b><br><a href="https://apps.odoo.com/apps/modules/18.0/nusaboard_executive_dashboard" style="color:#93c5fd;">apps.odoo.com/.../nusaboard_executive_dashboard &rarr;</a></div>
    </div>

    <div class="cta-panel">
      <div>
        <h3 style="font-size:23px;font-weight:900;">Jadwalkan Live Demo atau Konsultasi Odoo 18 / 19 / 20</h3>
        <p style="font-size:13.5px;color:#a7f3d0;margin-top:4px;font-weight:600;">Author &amp; Maintainer: <b>Susilo Raden</b> &bull; Tersedia PDF Bukti Uji UAT (<code>UAT_PROOF_NUSAHR.pdf</code>) &amp; Panduan 15 Topik</p>
      </div>
      <div class="cta-links">
        <a class="btn-gold" href="https://nusasolutionsdigital.com">nusasolutionsdigital.com</a>
        <a class="btn-outline" href="mailto:susilojkt@gmail.com">susilojkt@gmail.com</a>
        <a class="btn-outline" href="https://demo.nusahr.id">demo.nusahr.id</a>
      </div>
    </div>
  </div>
  <div class="page-num page-num-abs">11 / 11</div>
</section>

</body>
</html>
"""


def main():
    out_pdf = ROOT / "docs/NUSAHR_PROMO_BROCHURE_18_19_20.pdf"
    html_str = build_pdf_html()

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 720})
        page.set_content(html_str, wait_until="load")
        page.pdf(
            path=str(out_pdf),
            width="1280px",
            height="720px",
            print_background=True,
            margin={"top": "0px", "right": "0px", "bottom": "0px", "left": "0px"},
        )
        browser.close()

    print(f"Generated PDF ({out_pdf.stat().st_size:,} bytes): {out_pdf}")


if __name__ == "__main__":
    main()

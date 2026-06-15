# -*- coding: utf-8 -*-
"""AWS EC2 vs Azure VM 비교 PPTX 생성.

data/azure-vm-specs.json, data/aws-ec2-specs.json 을 읽어 9슬라이드 덱을 생성한다.
사용: python build_pptx.py [출력파일.pptx]
"""
import json
import sys
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn

BASE = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else BASE / "AWS EC2 vs Azure VM 비교.pptx"
HOURS_PER_MONTH = 730

# ---- palette ----
AZURE = RGBColor(0x00, 0x78, 0xD4)
AZURE_DARK = RGBColor(0x00, 0x3A, 0x70)
AZURE_LT = RGBColor(0xE8, 0xF1, 0xFB)
AWS_ORANGE = RGBColor(0xFF, 0x99, 0x00)
GREEN_LT = RGBColor(0xE7, 0xF4, 0xE7)
GRAY = RGBColor(0x33, 0x33, 0x33)
GRAY_LT = RGBColor(0x6E, 0x6E, 0x6E)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
HEAD = RGBColor(0x1F, 0x37, 0x55)
FONT = "Malgun Gothic"

# ---- load data ----
azure = json.loads((BASE / "data" / "azure-vm-specs.json").read_text(encoding="utf-8"))
aws = json.loads((BASE / "data" / "aws-ec2-specs.json").read_text(encoding="utf-8"))
azure_by_name = {v["name"]: v for v in azure["vms"]}
aws_by_name = {i["name"]: i for i in aws["instances"]}
catmap = json.loads((BASE / "data" / "vm-category-map.json").read_text(encoding="utf-8"))

# Azure VM <-> AWS EC2 동급 매핑 (vCPU/메모리 동일)
GROUPS = [
    ("범용 (General Purpose)", [
        ("Standard_D2s_v5", "m6i.large"),
        ("Standard_D4s_v5", "m6i.xlarge"),
        ("Standard_D8s_v5", "m6i.2xlarge"),
        ("Standard_D16s_v5", "m6i.4xlarge"),
    ]),
    ("컴퓨팅 최적화 (Compute Optimized)", [
        ("Standard_F2s_v2", "c6i.large"),
        ("Standard_F4s_v2", "c6i.xlarge"),
        ("Standard_F8s_v2", "c6i.2xlarge"),
        ("Standard_F16s_v2", "c6i.4xlarge"),
    ]),
    ("메모리 최적화 (Memory Optimized)", [
        ("Standard_E2s_v5", "r6i.large"),
        ("Standard_E4s_v5", "r6i.xlarge"),
        ("Standard_E8s_v5", "r6i.2xlarge"),
        ("Standard_E16s_v5", "r6i.4xlarge"),
    ]),
]

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
SW, SH = prs.slide_width, prs.slide_height


def _ea(run, name=FONT):
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:latin", "a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = rPr.makeelement(qn(tag), {"typeface": name})
            rPr.append(el)
        else:
            el.set("typeface", name)


def add_box(slide, l, t, w, h, text, size=18, bold=False, color=GRAY,
            align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, fill=None):
    box = slide.shapes.add_textbox(l, t, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    lines = text.split("\n") if isinstance(text, str) else text
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        r = p.add_run()
        r.text = line
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
        r.font.name = FONT
        _ea(r)
    if fill is not None:
        box.fill.solid()
        box.fill.fore_color.rgb = fill
        box.line.fill.background()
    return box


def header(slide, title, subtitle=None):
    bar = slide.shapes.add_shape(1, 0, 0, SW, Inches(1.0))
    bar.fill.solid()
    bar.fill.fore_color.rgb = AZURE_DARK
    bar.line.fill.background()
    tf = bar.text_frame
    tf.margin_left = Inches(0.4)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = title
    r.font.size = Pt(26)
    r.font.bold = True
    r.font.color.rgb = WHITE
    r.font.name = FONT
    _ea(r)
    if subtitle:
        add_box(slide, Inches(0.45), Inches(1.05), Inches(12.4), Inches(0.4),
                subtitle, size=13, color=GRAY_LT)


def style_table(table, n_rows, n_cols, head_fill=HEAD):
    for c in range(n_cols):
        cell = table.cell(0, c)
        cell.fill.solid()
        cell.fill.fore_color.rgb = head_fill
        for p in cell.text_frame.paragraphs:
            for r in p.runs:
                r.font.color.rgb = WHITE
                r.font.bold = True
    for rr in range(n_rows):
        for cc in range(n_cols):
            cell = table.cell(rr, cc)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_top = Pt(2)
            cell.margin_bottom = Pt(2)
            for p in cell.text_frame.paragraphs:
                p.alignment = PP_ALIGN.CENTER
                for r in p.runs:
                    r.font.name = FONT
                    _ea(r)
                    if not r.font.size:
                        r.font.size = Pt(12)


def set_cell(cell, text, size=12, bold=False, color=GRAY):
    cell.text = ""
    p = cell.text_frame.paragraphs[0]
    r = p.add_run()
    r.text = str(text)
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    r.font.name = FONT
    _ea(r)


def money(x):
    return f"${x:,.2f}"


def hourly(x):
    return f"${x:.4f}" if x is not None else "—"


# ---------- Slide 1: Title ----------
s = prs.slides.add_slide(BLANK)
bg = s.shapes.add_shape(1, 0, 0, SW, SH)
bg.fill.solid()
bg.fill.fore_color.rgb = AZURE_DARK
bg.line.fill.background()
add_box(s, Inches(0.8), Inches(2.4), Inches(11.7), Inches(1.4),
        "AWS EC2 vs Azure VM 비교", size=44, bold=True, color=WHITE)
add_box(s, Inches(0.85), Inches(3.8), Inches(11.7), Inches(0.8),
        "Linux (Ubuntu / RHEL) 워크로드 · 성능 및 가격 비교", size=22, color=AZURE_LT)
add_box(s, Inches(0.85), Inches(5.6), Inches(11.7), Inches(1.0),
        "고객사: 삼양식품   |   작성일: 2026-06-15   |   리전: Korea Central vs Seoul(ap-northeast-2)",
        size=15, color=AZURE_LT)

# ---------- Slide 2: Executive Summary ----------
s = prs.slides.add_slide(BLANK)
header(s, "Executive Summary")
msgs = [
    "비교 범위: 버스터블·범용·컴퓨팅·메모리·대용량메모리·스토리지·GPU·HPC 8대 카테고리 + Intel/AMD/ARM 프로세서 옵션 포괄.",
    "동급 사양 기준 Azure(Korea Central)와 AWS(Seoul)의 Linux On-Demand 정가는 매우 근접하나 동일하지 않음(AWS가 약 0.07~0.73% 높음).",
    "프로세서 옵션: Intel은 양사 근접(AWS 약 0.7% 높음), AMD는 약 10% 저렴, ARM 가성비는 현재 AWS Graviton이 성숙(Azure Cobalt 확대 중).",
    "실질 비용 차이는 할인 프로그램·라이선스 혜택·운영 효율에서 발생.",
    "Azure 고유 레버: Azure Hybrid Benefit(RHEL/SUSE/Windows), Arc 하이브리드, Microsoft 생태계 통합.",
]
top = 1.35
for m in msgs:
    add_box(s, Inches(0.7), Inches(top), Inches(0.4), Inches(0.6), "●", size=16, color=AZURE, bold=True)
    add_box(s, Inches(1.15), Inches(top), Inches(11.4), Inches(0.95), m, size=16, color=GRAY)
    top += 1.1

# ---------- Slide 3: 비교 기준 ----------
s = prs.slides.add_slide(BLANK)
header(s, "비교 범위 및 기준")
scope = [
    "리전: Azure Korea Central  vs  AWS Asia Pacific (Seoul) ap-northeast-2",
    "과금: Azure 종량제(Consumption)  vs  AWS On-Demand · Linux OS · USD",
    "가격 수집 시점: 2026-06-15 (참고용, 변동 가능)",
    "제품군: 범용 / 컴퓨팅 최적화 / 메모리 최적화 (고객 Linux 워크로드 중심)",
    "출처: Azure Retail Prices API · AWS Price List(EC2Instances.info)",
]
top = 1.6
for sc in scope:
    add_box(s, Inches(0.7), Inches(top), Inches(0.4), Inches(0.6), "▸", size=16, color=AWS_ORANGE, bold=True)
    add_box(s, Inches(1.1), Inches(top), Inches(11.5), Inches(0.7), sc, size=17, color=GRAY)
    top += 0.95


def comparison_slide(title, pairs):
    s = prs.slides.add_slide(BLANK)
    header(s, title, "Linux On-Demand · 월 환산 = 시간당 × 730h · 가격 단위 USD")
    cols = ["사양(vCPU/GiB)", "Azure VM", "AWS EC2", "Azure $/h", "AWS $/h", "Azure $/월", "AWS $/월"]
    rows = len(pairs) + 1
    tbl_shape = s.shapes.add_table(rows, len(cols), Inches(0.5), Inches(1.7),
                                   Inches(12.3), Inches(0.5 + 0.7 * len(pairs)))
    table = tbl_shape.table
    table.columns[0].width = Inches(1.9)
    table.columns[1].width = Inches(2.2)
    table.columns[2].width = Inches(1.9)
    for idx in (3, 4, 5, 6):
        table.columns[idx].width = Inches(1.575)
    for c, name in enumerate(cols):
        set_cell(table.cell(0, c), name, size=12, bold=True, color=WHITE)
    for ridx, (az_name, aw_name) in enumerate(pairs, start=1):
        az = azure_by_name[az_name]
        aw = aws_by_name[aw_name]
        azh = az["linux_payg_usd_per_hour"]
        awh = aw["linux_ondemand_usd_per_hour"]
        spec = f"{az['vcpus']} / {az['memory_gib']}"
        set_cell(table.cell(ridx, 0), spec, size=12, bold=True)
        set_cell(table.cell(ridx, 1), az_name, size=11, color=AZURE_DARK)
        set_cell(table.cell(ridx, 2), aw_name, size=11, color=GRAY)
        set_cell(table.cell(ridx, 3), hourly(azh), size=12)
        set_cell(table.cell(ridx, 4), hourly(awh), size=12)
        set_cell(table.cell(ridx, 5), money(azh * HOURS_PER_MONTH), size=12)
        set_cell(table.cell(ridx, 6), money(awh * HOURS_PER_MONTH), size=12)
    style_table(table, rows, len(cols))
    az0 = azure_by_name[pairs[0][0]]["linux_payg_usd_per_hour"]
    aw0 = aws_by_name[pairs[0][1]]["linux_ondemand_usd_per_hour"]
    diff = (aw0 - az0) / az0 * 100
    add_box(s, Inches(0.5), Inches(1.7 + 0.5 + 0.7 * len(pairs) + 0.15), Inches(12.3), Inches(0.6),
            f"동급 사양에서 AWS가 약 {diff:+.2f}% (정가는 매우 근접하나 동일하지 않음). 프로세서·네트워크 등급은 동급.",
            size=13, color=GRAY_LT)
    return s


def simple_table(slide, top_in, col_widths, headers, rows_data, head_size=12,
                 cell_size=12, left_align_cols=()):
    n_rows = len(rows_data) + 1
    n_cols = len(headers)
    total_w = sum(col_widths)
    tbl = slide.shapes.add_table(n_rows, n_cols, Inches(0.5), Inches(top_in),
                                 Inches(total_w), Inches(0.5 + 0.62 * len(rows_data))).table
    for i, w in enumerate(col_widths):
        tbl.columns[i].width = Inches(w)
    for c, name in enumerate(headers):
        set_cell(tbl.cell(0, c), name, size=head_size, bold=True, color=WHITE)
    for ridx, row in enumerate(rows_data, start=1):
        for cidx, val in enumerate(row):
            col = AZURE_DARK if cidx == 1 else GRAY
            set_cell(tbl.cell(ridx, cidx), val, size=cell_size, bold=(cidx == 0), color=col)
    style_table(tbl, n_rows, n_cols)
    for ridx in range(1, n_rows):
        for cidx in left_align_cols:
            for p in tbl.cell(ridx, cidx).text_frame.paragraphs:
                p.alignment = PP_ALIGN.LEFT
    return tbl


# ---------- Slide: VM 카테고리 전체 맵 ----------
s = prs.slides.add_slide(BLANK)
header(s, "VM 카테고리 전체 맵", "AWS EC2 ↔ Azure VM · 8대 카테고리 · ¹ Azure Ampere ARM(Dpsv5/Epsv5)은 Korea Central 미제공")
cat_rows = [
    ["버스터블", "B-series (Bs/Bsv2)", "T (t3/t3a/t4g)", "Intel/AMD/ARM"],
    ["범용", "Dsv5 / Dasv5 / Dpsv5¹", "M6i/M7i, M6a, M6g/M7g", "Intel/AMD/ARM"],
    ["컴퓨팅 최적화", "Fsv2 / FX", "C6i/C7i, C6a, C6g/C7g", "Intel/AMD/ARM"],
    ["메모리 최적화", "Esv5 / Easv5 / Epsv5¹", "R6i/R7i, R6a, R6g/R7g", "Intel/AMD/ARM"],
    ["대용량 메모리", "M / Mv2 / Msv3", "X2idn, u-series", "Intel"],
    ["스토리지 최적화", "Lsv3 / Lasv3", "I3/I4i, Im4gn, D3", "Intel/AMD/ARM"],
    ["GPU/가속", "NC / ND / NV / NG", "P4/P5, G5/G6, Inf, Trn", "NVIDIA(+AWS)"],
    ["HPC", "HB/HBv3/HBv4, HC, HX", "Hpc6a, Hpc7g, Hpc7a", "AMD/Intel/ARM"],
]
simple_table(s, 1.45, [2.5, 3.6, 3.9, 2.3],
             ["카테고리", "Azure 시리즈", "AWS 패밀리", "프로세서"],
             cat_rows, head_size=12, cell_size=11, left_align_cols=(1, 2, 3))

# ---------- Slide: 프로세서 옵션 (Intel/AMD/ARM) ----------
s = prs.slides.add_slide(BLANK)
header(s, "프로세서 옵션 비교 (Intel / AMD / ARM)", "범용 2 vCPU / 8 GiB · Linux On-Demand · USD")
proc_rows = [
    ["Intel", "Dsv5/Esv5/Fsv2 (Ice Lake)", "M6i/C6i/R6i (Ice Lake)", "양사 광범위·정가 근접(AWS 약 0.7%↑)"],
    ["AMD", "Dasv5/Easv5 (EPYC Milan)", "M6a/C6a/R6a (EPYC Milan)", "Intel 대비 약 10% 저렴"],
    ["ARM", "Cobalt/Dpsv5 (KR 미제공)", "Graviton2/3 (M6g/M7g)", "ARM 가성비는 AWS가 성숙"],
]
simple_table(s, 1.6, [1.6, 4.0, 4.0, 3.3],
             ["프로세서", "Azure", "AWS", "포지셔닝"],
             proc_rows, head_size=12, cell_size=12, left_align_cols=(1, 2, 3))
# 프로세서별 가격 표
price_rows = []
for r in catmap["processor_price_general_2vcpu_8gib"]["rows"]:
    az = hourly(r["azure_usd_h"])
    aw = hourly(r["aws_usd_h"])
    price_rows.append([r["processor"], r["azure_vm"], az, r["aws_instance"], aw])
simple_table(s, 4.3, [1.6, 3.5, 1.9, 3.5, 1.9],
             ["프로세서", "Azure VM", "Azure $/h", "AWS 인스턴스", "AWS $/h"],
             price_rows, head_size=12, cell_size=12, left_align_cols=(1, 3))
add_box(s, Inches(0.5), Inches(6.75), Inches(12.3), Inches(0.65),
        "AWS Graviton3(m7g.large $0.10)는 CoreMark 51,659로 Intel(m6i ~35,055) 대비 높고 정가도 저렴 → ARM 가성비는 AWS 강점. "
        "Azure는 Intel/AMD 옵션이 풍부하고 AHB로 라이선스 절감 가능.",
        size=12, color=GRAY_LT)


# ---------- Slide: CPU / 컴퓨트 성능 ----------
s = prs.slides.add_slide(BLANK)
header(s, "성능 비교 (1) CPU / 컴퓨트", "동급 사양 기준 · 출처: VM sizes 문서 · CoreMark(EC2Instances.info)")
cpu_rows = [
    ["마이크로아키텍처", "Intel Ice Lake", "Intel Ice Lake"],
    ["프로세서", "Xeon Platinum 8370C (Dsv5/Esv5)", "Xeon 8375C"],
    ["올코어 터보", "최대 약 3.5 GHz", "3.5 GHz"],
    ["vCPU : 물리코어", "2 : 1 (하이퍼스레딩)", "2 : 1 (하이퍼스레딩)"],
    ["가속 네트워킹", "Accelerated Networking", "Enhanced Networking (ENA)"],
    ["CoreMark (2 vCPU, 참고)", "동일 Ice Lake 실리콘 → 동급 기대", "m6i 35,055 / c6i 35,321 / r6i 36,253"],
]
simple_table(s, 1.7, [3.3, 4.5, 4.5], ["항목", "Azure (Dsv5/Esv5/Fsv2)", "AWS (m6i/c6i/r6i)"],
             cpu_rows, left_align_cols=(1, 2))
add_box(s, Inches(0.5), Inches(6.3), Inches(12.3), Inches(0.9),
        "양사 모두 동일 Intel Ice Lake 세대·동일 vCPU:코어 비율(2:1)로 vCPU당 연산 성능은 사실상 동급. "
        "네트워크는 해당 크기 구간에서 양사 모두 최대 12.5 Gbps 등급.",
        size=13, color=GRAY_LT)

# ---------- Slide: 디스크 / 스토리지 성능 ----------
s = prs.slides.add_slide(BLANK)
header(s, "성능 비교 (2) 디스크 / 스토리지", "기준 크기(2 vCPU) 상세 · 지속(보장) 성능 기준")
disk_rows = [
    ["로컬 임시 디스크", "없음", "16 GiB (캐시 32 GiB)", "없음 (EBS 전용)"],
    ["비캐시 디스크 IOPS", "3,750", "3,200", "기준 3,600 / 최대 40,000"],
    ["비캐시 처리량", "85 MB/s", "48 MB/s", "기준 81 / 최대 1,250 MB/s"],
    ["캐시 디스크 IOPS", "9,000", "4,000", "— (EBS 단일 계층)"],
    ["캐시 처리량", "125 MB/s", "32 MB/s", "—"],
]
simple_table(s, 1.7, [2.7, 3.4, 2.9, 3.3],
             ["항목", "Azure D2s_v5/E2s_v5", "Azure F2s_v2", "AWS *.large"],
             disk_rows, cell_size=12, left_align_cols=(3,))
add_box(s, Inches(0.5), Inches(5.9), Inches(12.3), Inches(1.3),
        "기준 크기에서 지속 디스크 성능은 양사 동급(Azure 비캐시 3,750 IOPS·85 MB/s ↔ AWS 기준 3,600 IOPS·81 MB/s). "
        "AWS '최대 40,000 IOPS / 1,250 MB/s'는 프로비저닝 IOPS 볼륨 다수 연결 시 도달하는 EBS 상한(버스트). "
        "Azure는 호스트 캐싱(Premium SSD)으로 캐시 계층 추가 IOPS(9,000) 제공 → 읽기 위주 워크로드에 유리. "
        "실제 성능은 연결 디스크(Managed Disk / EBS) 종류·크기에 더 크게 좌우.",
        size=12, color=GRAY_LT)


# ---------- Slides: per-family 가격 ----------
for title, pairs in GROUPS:
    comparison_slide(title + " 가격 비교", pairs)


def cat_slide(title, subtitle, col_widths, headers, rows_data, footer, cell_size=12):
    sl = prs.slides.add_slide(BLANK)
    header(sl, title, subtitle)
    simple_table(sl, 1.7, col_widths, headers, rows_data, cell_size=cell_size,
                 left_align_cols=tuple(range(1, len(headers))))
    if footer:
        ftop = 1.7 + 0.5 + 0.62 * len(rows_data) + 0.25
        add_box(sl, Inches(0.5), Inches(ftop), Inches(12.3), Inches(1.1), footer, size=12, color=GRAY_LT)
    return sl


# ---------- Slide: 버스터블 ----------
cat_slide("버스터블 (Burstable) — B ↔ T", "가변·간헐 부하, 개발/테스트, 소규모 웹",
          [2.6, 4.85, 4.85], ["항목", "Azure B-series", "AWS T-series"],
          [["시리즈", "Bs, Bsv2", "t3, t3a, t4g"],
           ["과금 모델", "CPU 크레딧 누적/소진", "CPU 크레딧 누적/소진"],
           ["프로세서", "Intel / AMD", "Intel / AMD / ARM(t4g)"],
           ["주요 용도", "개발·테스트, 소규모 웹, 간헐 부하", "동일"]],
          "평시 저부하 + 순간 버스트 워크로드에 비용 효율적. 양사 모두 크레딧 기반으로 동작 방식이 유사합니다.")

# ---------- Slide: 대용량 메모리 ----------
cat_slide("대용량 메모리 (Large Memory / SAP)", "SAP HANA·대규모 인메모리 DB",
          [2.6, 4.85, 4.85], ["항목", "Azure", "AWS"],
          [["시리즈", "M, Mv2, Msv3/Mdsv3", "X2idn/X2iedn, u-series"],
           ["최대 메모리", "약 4 TiB (Mv2 ~16 TiB)", "u-series 24~32 TiB"],
           ["프로세서", "Intel", "Intel"],
           ["인증", "SAP HANA 인증", "SAP HANA 인증"],
           ["주요 용도", "대형 SAP HANA, 대규모 인메모리 DB, ERP", "동일"]],
          "양사 모두 TB급 단일 인스턴스 스케일업과 SAP 인증을 제공합니다.")

# ---------- Slide: 스토리지 최적화 ----------
cat_slide("스토리지 최적화 (Storage Optimized) — L ↔ I/D", "NoSQL·데이터웨어하우스·로컬 NVMe",
          [2.6, 4.85, 4.85], ["항목", "Azure", "AWS"],
          [["시리즈", "Lsv3 (Intel), Lasv3 (AMD)", "I3/I4i, Im4gn/Is4gen, D3(HDD)"],
           ["로컬 디스크", "로컬 NVMe SSD", "로컬 NVMe SSD (D3는 HDD)"],
           ["프로세서", "Intel / AMD", "Intel / ARM(Graviton)"],
           ["주요 용도", "NoSQL, DW, 로그/검색 인덱스", "동일"]],
          "고IOPS 로컬 NVMe 제공. 데이터 영속성은 관리 디스크/EBS 등 별도 계층으로 보완 권장.")

# ---------- Slide: GPU / 가속 ----------
cat_slide("GPU / 가속 (Accelerated)", "AI 학습·추론, 렌더링, HPC",
          [3.0, 5.0, 4.3], ["워크로드", "Azure", "AWS"],
          [["대규모 학습", "ND (A100/H100/H200, 8 GPU)", "P4/P5 (A100/H100)"],
           ["일반 학습·추론", "NC (A100/H100/T4)", "G5/G6 (A10G/L4)"],
           ["시각화/렌더링", "NV", "G5/G4dn"],
           ["자체 가속기", "—", "Inferentia(Inf), Trainium(Trn)"]],
          "Azure는 NVIDIA A100/H100/H200을 폭넓게 제공하며 InfiniBand 기반 대규모 분산 학습에 강함. "
          "AWS는 자체 실리콘(Inferentia/Trainium)으로 추론·학습 비용 옵션 추가 제공.")

# ---------- Slide: HPC ----------
cat_slide("HPC (High Performance Computing)", "CFD·기상·분자동역학·EDA",
          [2.6, 4.85, 4.85], ["항목", "Azure", "AWS"],
          [["시리즈", "HB/HBv3/HBv4(AMD), HC(Intel), HX", "Hpc6a(AMD), Hpc7g(Graviton), Hpc7a"],
           ["인터커넥트", "InfiniBand (NDR/HDR)", "EFA (Elastic Fabric Adapter)"],
           ["프로세서", "AMD EPYC / Intel", "AMD / ARM(Graviton)"],
           ["주요 용도", "CFD, 기상예측, 분자동역학, EDA", "동일"]],
          "양사 모두 고속 RDMA 인터커넥트로 MPI 기반 대규모 병렬 워크로드를 스케일아웃합니다.")

# ---------- Slide: 할인·약정 ----------
cat_slide("할인·약정 프로그램", "Reserved/Savings·Spot·라이선스 혜택",
          [3.0, 5.0, 4.3], ["레버", "AWS", "Azure"],
          [["약정 할인", "Reserved Instances(1·3년), Savings Plans", "Reserved VM Instances(1·3년), Savings Plans"],
           ["유휴 용량", "Spot Instances", "Spot VM"],
           ["라이선스 혜택", "RHEL 시간당 라이선스 가산", "Azure Hybrid Benefit (RHEL/SUSE/Windows/SQL)"],
           ["1년 약정(범용 2vCPU)", "m6i.large 약 $0.077/h", "Reserved VM 동급 제공(별도 견적)"],
           ["3년 약정(범용 2vCPU)", "m6i.large 약 $0.053/h", "Reserved VM 동급 제공(별도 견적)"]],
          "Azure Hybrid Benefit for Linux는 적격 RHEL/SUSE 구독 보유 고객이 컴퓨팅 비용을 절감할 수 있는 Azure 고유 레버입니다.")

# ---------- Slide: Linux / RHEL ----------
s = prs.slides.add_slide(BLANK)
header(s, "Linux (Ubuntu / RHEL) 지원 및 Hybrid Benefit")
cols = ["항목", "AWS EC2", "Azure VM"]
data = [
    ["Ubuntu", "Canonical Ubuntu Server AMI (LTS)", "Canonical Ubuntu Server 엔도스 이미지 (LTS)"],
    ["RHEL", "RHEL AMI, 시간당 라이선스 가산", "RHEL 엔도스 이미지(PAYG/BYOS), Red Hat Cloud Access"],
    ["RHEL 비용 최적화", "별도 약정/Savings", "Azure Hybrid Benefit for Linux로 적격 구독 재사용"],
    ["통합 관리", "Systems Manager", "Azure Arc · Update Manager · RHEL 통합 가이드"],
]
rows = len(data) + 1
tbl = s.shapes.add_table(rows, 3, Inches(0.5), Inches(1.7), Inches(12.3), Inches(0.5 + 0.95 * len(data))).table
tbl.columns[0].width = Inches(2.6)
tbl.columns[1].width = Inches(4.6)
tbl.columns[2].width = Inches(5.1)
for c, name in enumerate(cols):
    set_cell(tbl.cell(0, c), name, size=13, bold=True, color=WHITE)
for ridx, row in enumerate(data, start=1):
    set_cell(tbl.cell(ridx, 0), row[0], size=12, bold=True)
    set_cell(tbl.cell(ridx, 1), row[1], size=12)
    set_cell(tbl.cell(ridx, 2), row[2], size=12, color=AZURE_DARK)
style_table(tbl, rows, 3)
for ridx in range(1, rows):
    for p in tbl.cell(ridx, 1).text_frame.paragraphs:
        p.alignment = PP_ALIGN.LEFT
    for p in tbl.cell(ridx, 2).text_frame.paragraphs:
        p.alignment = PP_ALIGN.LEFT

# ---------- Slide 8: Azure 특장점 ----------
s = prs.slides.add_slide(BLANK)
header(s, "Azure 도입 특장점")
adv = [
    ("가격 근접 + 추가 절감", "동급 정가는 AWS와 매우 근접(AWS 약 0.1~0.7%↑), Azure Hybrid Benefit으로 추가 절감 여지"),
    ("Microsoft 생태계 통합", "Entra ID · Microsoft 365 · Defender for Cloud · Sentinel native 연계"),
    ("하이브리드/멀티클라우드", "Azure Arc로 온프레미스·타 클라우드까지 단일 거버넌스"),
    ("보안·컴플라이언스", "Defender for Cloud 기본 통합, 광범위한 규정 준수 인증"),
    ("글로벌 인프라 + 한국 리전", "Korea Central/South 이중 리전, 가용성 영역 제공"),
    ("마이그레이션 지원", "Azure Migrate · Cloud Adoption Framework · Well-Architected"),
]
top = 1.5
for i, (h, d) in enumerate(adv):
    col = i % 2
    row = i // 2
    l = Inches(0.6 + col * 6.3)
    t = Inches(1.5 + row * 1.75)
    add_box(s, l, t, Inches(5.9), Inches(0.55), h, size=17, bold=True, color=AZURE_DARK, fill=AZURE_LT)
    add_box(s, l, Inches(1.5 + row * 1.75 + 0.6), Inches(5.9), Inches(1.0), d, size=13, color=GRAY)

# ---------- Slide 9: 출처 / Next Steps ----------
s = prs.slides.add_slide(BLANK)
header(s, "출처 · 고지 · Next Steps")
add_box(s, Inches(0.7), Inches(1.4), Inches(12.0), Inches(0.5),
        "고지: 가격은 2026-06-15 수집 기준 참고용이며 구독·계약·환율에 따라 달라질 수 있습니다.",
        size=14, bold=True, color=GRAY)
notes = [
    "Azure 가격: Azure Retail Prices API (Korea Central, Linux, Consumption)",
    "AWS 가격: AWS Price List 기반 EC2Instances.info (ap-northeast-2, Linux, On-Demand)",
    "스펙: Azure VM sizes 문서 / AWS EC2 Instance Types 문서",
    "본 자료는 플랫폼·기술·정가 비교 중심이며 정식 TCO·상용 제안은 범위 외입니다.",
]
top = 2.1
for n in notes:
    add_box(s, Inches(0.8), Inches(top), Inches(0.4), Inches(0.5), "•", size=15, color=AWS_ORANGE, bold=True)
    add_box(s, Inches(1.15), Inches(top), Inches(11.3), Inches(0.6), n, size=14, color=GRAY)
    top += 0.7
add_box(s, Inches(0.7), Inches(top + 0.2), Inches(12.0), Inches(0.5),
        "Next Steps: 워크로드별 사이징·약정 모델·RHEL 구독 형태 확정 후 TCO/마이그레이션 상세 검토 가능.",
        size=14, bold=True, color=AZURE_DARK)

prs.save(str(OUT))
print(f"saved: {OUT}")
print(f"slides: {len(prs.slides._sldIdLst)}")

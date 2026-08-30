import os
import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import matplotlib.pyplot as plt
import matplotlib.patches as patches

def build_dashboard_artifacts():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    cases_file = os.path.join(base_dir, "data", "cases.csv")
    reviews_file = os.path.join(base_dir, "logs", "responsible_ai.csv")
    
    dash_dir = os.path.join(base_dir, "dashboard")
    os.makedirs(dash_dir, exist_ok=True)
    
    excel_path = os.path.join(dash_dir, "dashboard.xlsx")
    png_path = os.path.join(dash_dir, "dashboard.png")

    cases_df = pd.read_csv(cases_file)
    reviews_df = pd.read_csv(reviews_file)

    # -------------------------------------------------------------
    # 1. BUILD DASHBOARD.XLSX
    # -------------------------------------------------------------
    wb = openpyxl.Workbook()
    # Remove default sheet
    wb.remove(wb.active)

    # Styles
    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    title_font = Font(name="Calibri", size=14, bold=True, color="1F4E78")
    section_font = Font(name="Calibri", size=12, bold=True, color="000000")
    bold_font = Font(name="Calibri", size=11, bold=True)
    regular_font = Font(name="Calibri", size=11)
    
    kpi_fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
    kpi_font = Font(name="Calibri", size=12, bold=True, color="1F4E78")
    
    thin_border = Border(
        left=Side(style='thin', color='D9D9D9'),
        right=Side(style='thin', color='D9D9D9'),
        top=Side(style='thin', color='D9D9D9'),
        bottom=Side(style='thin', color='D9D9D9')
    )

    # --- Sheet 1: Executive Summary ---
    ws1 = wb.create_sheet(title="Executive Summary")
    ws1.views.sheetView[0].showGridLines = True
    ws1["A1"] = "NetSage AI – Network Troubleshooting & Responsible AI Executive Dashboard"
    ws1["A1"].font = title_font
    ws1["A2"] = "Cisco AICTE Virtual Internship Program (VIP 2026) – Individual Project Metrics"
    ws1["A2"].font = Font(name="Calibri", size=11, italic=True, color="595959")

    # KPI Block
    total_cases = len(cases_df)
    total_reviews = len(reviews_df)
    decision_counts = reviews_df["human_decision"].value_counts().to_dict()
    accepted = decision_counts.get("Accepted", 0)
    edited = decision_counts.get("Edited", 0)
    rejected = decision_counts.get("Rejected", 0)
    corrections = edited + rejected
    agreement_rate = (accepted / total_reviews * 100.0) if total_reviews > 0 else 0.0
    avg_conf = reviews_df["ai_confidence"].astype(float).mean() * 100.0 if "ai_confidence" in reviews_df else 0.0

    kpis = [
        ("Total Troubleshooting Cases", total_cases),
        ("Human Audit Reviews Logged", total_reviews),
        ("Accepted AI Diagnoses", accepted),
        ("Human Corrections (Edited / Rejected)", corrections),
        ("AI vs Human Agreement Rate", f"{agreement_rate:.1f}%"),
        ("Average AI Confidence", f"{avg_conf:.1f}%")
    ]

    ws1["A4"] = "CORE SYSTEM KEY PERFORMANCE INDICATORS (KPIs)"
    ws1["A4"].font = section_font

    for idx, (label, val) in enumerate(kpis, start=5):
        ws1[f"A{idx}"] = label
        ws1[f"A{idx}"].font = bold_font
        ws1[f"B{idx}"] = val
        ws1[f"B{idx}"].font = kpi_font
        ws1[f"B{idx}"].alignment = Alignment(horizontal="center")
        ws1[f"A{idx}"].fill = kpi_fill
        ws1[f"B{idx}"].fill = kpi_fill
        ws1[f"A{idx}"].border = thin_border
        ws1[f"B{idx}"].border = thin_border

    # Concept Distribution Table
    ws1["D4"] = "CASES BY NETWORK CONCEPT"
    ws1["D4"].font = section_font
    ws1["D5"] = "Concept"
    ws1["E5"] = "Case Count"
    ws1["D5"].font = header_font
    ws1["E5"].font = header_font
    ws1["D5"].fill = header_fill
    ws1["E5"].fill = header_fill

    concept_counts = cases_df["concept"].value_counts()
    for row_idx, (c_name, c_cnt) in enumerate(concept_counts.items(), start=6):
        ws1[f"D{row_idx}"] = c_name
        ws1[f"E{row_idx}"] = c_cnt
        ws1[f"D{row_idx}"].font = regular_font
        ws1[f"E{row_idx}"].font = regular_font
        ws1[f"E{row_idx}"].alignment = Alignment(horizontal="center")
        ws1[f"D{row_idx}"].border = thin_border
        ws1[f"E{row_idx}"].border = thin_border

    # Severity Table
    ws1["G4"] = "SEVERITY BREAKDOWN"
    ws1["G4"].font = section_font
    ws1["G5"] = "Severity Level"
    ws1["H5"] = "Count"
    ws1["G5"].font = header_font
    ws1["H5"].font = header_font
    ws1["G5"].fill = header_fill
    ws1["H5"].fill = header_fill

    sev_counts = cases_df["severity"].value_counts()
    for row_idx, (s_name, s_cnt) in enumerate(sev_counts.items(), start=6):
        ws1[f"G{row_idx}"] = s_name
        ws1[f"H{row_idx}"] = s_cnt
        ws1[f"G{row_idx}"].font = regular_font
        ws1[f"H{row_idx}"].font = regular_font
        ws1[f"H{row_idx}"].alignment = Alignment(horizontal="center")
        ws1[f"G{row_idx}"].border = thin_border
        ws1[f"H{row_idx}"].border = thin_border

    # --- Sheet 2: Responsible AI Logs ---
    ws2 = wb.create_sheet(title="Responsible AI Audit Trail")
    ws2.views.sheetView[0].showGridLines = True
    ws2["A1"] = "NetSage AI – Human-in-the-Loop Responsible AI Review Audit Trail"
    ws2["A1"].font = title_font

    cols2 = list(reviews_df.columns)
    for col_num, col_title in enumerate(cols2, start=1):
        cell = ws2.cell(row=3, column=col_num)
        cell.value = col_title.replace("_", " ").title()
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    for row_idx, row_data in enumerate(reviews_df.itertuples(index=False), start=4):
        for col_idx, value in enumerate(row_data, start=1):
            cell = ws2.cell(row=row_idx, column=col_idx)
            cell.value = value
            cell.font = regular_font
            cell.border = thin_border
            if col_idx in [1, 2, 3, 6, 8, 12]:
                cell.alignment = Alignment(horizontal="center", vertical="top")
            else:
                cell.alignment = Alignment(vertical="top", wrap_text=True)

    # --- Sheet 3: Cases Dataset ---
    ws3 = wb.create_sheet(title="Troubleshooting Cases (32)")
    ws3.views.sheetView[0].showGridLines = True
    ws3["A1"] = "NetSage AI – Full Repository of 32 Cisco Lab Troubleshooting Cases"
    ws3["A1"].font = title_font

    cols3 = list(cases_df.columns)
    for col_num, col_title in enumerate(cols3, start=1):
        cell = ws3.cell(row=3, column=col_num)
        cell.value = col_title.replace("_", " ").title()
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")

    for row_idx, row_data in enumerate(cases_df.itertuples(index=False), start=4):
        for col_idx, value in enumerate(row_data, start=1):
            cell = ws3.cell(row=row_idx, column=col_idx)
            cell.value = value
            cell.font = regular_font
            cell.border = thin_border
            if col_idx in [1, 6, 7, 8]:
                cell.alignment = Alignment(horizontal="center", vertical="top")
            else:
                cell.alignment = Alignment(vertical="top", wrap_text=True)

    # Auto-adjust column widths
    for sheet in [ws1, ws2, ws3]:
        for col in sheet.columns:
            max_len = 0
            col_letter = get_column_letter(col[0].column)
            for cell in col:
                if cell.value:
                    val_str = str(cell.value)
                    if "\n" in val_str:
                        val_str = val_str.split("\n")[0]
                    max_len = max(max_len, min(len(val_str), 40))
            sheet.column_dimensions[col_letter].width = max(max_len + 3, 12)

    wb.save(excel_path)
    print(f"Created {excel_path}")

    # -------------------------------------------------------------
    # 2. BUILD DASHBOARD.PNG
    # -------------------------------------------------------------
    fig = plt.figure(figsize=(16, 10), dpi=300, facecolor="#F8F9FA")
    gs = fig.add_gridspec(3, 2, height_ratios=[0.5, 1, 1], hspace=0.35, wspace=0.25)

    # Title & KPI Banner Axis
    ax_top = fig.add_subplot(gs[0, :])
    ax_top.axis('off')

    # Background Banner Box
    banner_box = patches.FancyBboxPatch((0.0, 0.55), 1.0, 0.42, boxstyle="round,pad=0.02",
                                         fc="#1F4E78", ec="none", transform=ax_top.transAxes)
    ax_top.add_patch(banner_box)

    ax_top.text(0.02, 0.78, "NetSage AI – Network Health & Responsible AI Analytics Dashboard",
                color="white", fontsize=16, fontweight="bold", transform=ax_top.transAxes)
    ax_top.text(0.02, 0.62, "Cisco AICTE VIP 2026 Individual Capstone Project | Real-Time Verification & Audit Metrics",
                color="#D9E1F2", fontsize=11, transform=ax_top.transAxes)

    # 4 KPI Stat Boxes
    kpi_cards = [
        ("32", "Total Lab Cases", "#20c997"),
        ("10", "Human Audits Logged", "#0d6efd"),
        (f"{agreement_rate:.0f}%", "AI-Human Agreement", "#fd7e14"),
        (f"{corrections}", "Human Corrections (HITL)", "#dc3545")
    ]

    for i, (val, lbl, col) in enumerate(kpi_cards):
        x_pos = 0.0 + (i * 0.255)
        card = patches.FancyBboxPatch((x_pos, 0.02), 0.235, 0.44, boxstyle="round,pad=0.02",
                                      fc="white", ec="#E9ECEF", transform=ax_top.transAxes)
        ax_top.add_patch(card)
        ax_top.text(x_pos + 0.1175, 0.26, val, color=col, fontsize=18, fontweight="bold",
                    ha="center", va="center", transform=ax_top.transAxes)
        ax_top.text(x_pos + 0.1175, 0.10, lbl, color="#495057", fontsize=9.5, fontweight="bold",
                    ha="center", va="center", transform=ax_top.transAxes)

    # Subplot 1: Cases by Concept (Bar chart)
    ax1 = fig.add_subplot(gs[1, 0])
    concepts = cases_df["concept"].value_counts()
    bars1 = ax1.bar(concepts.index, concepts.values, color="#0d6efd", width=0.55, edgecolor="#0a58ca")
    ax1.set_title("1. Troubleshooting Cases by Network Concept", fontsize=12, fontweight="bold", pad=10, color="#1F4E78")
    ax1.set_ylabel("Number of Cases", fontsize=10)
    ax1.tick_params(axis='x', rotation=30, labelsize=9)
    ax1.set_ylim(0, max(concepts.values) + 1.5)
    ax1.grid(axis='y', linestyle='--', alpha=0.5)
    for bar in bars1:
        yval = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2.0, yval + 0.15, f"{int(yval)}", ha='center', va='bottom', fontsize=9, fontweight="bold")

    # Subplot 2: Severity Distribution
    ax2 = fig.add_subplot(gs[1, 1])
    sev_order = ["Critical", "High", "Medium", "Low"]
    sev_colors = ["#dc3545", "#fd7e14", "#ffc107", "#20c997"]
    sev_data = cases_df["severity"].value_counts().reindex(sev_order).fillna(0)
    bars2 = ax2.bar(sev_data.index, sev_data.values, color=sev_colors, width=0.5, edgecolor="#495057")
    ax2.set_title("2. Network Fault Severity Breakdown", fontsize=12, fontweight="bold", pad=10, color="#1F4E78")
    ax2.set_ylabel("Number of Cases", fontsize=10)
    ax2.set_ylim(0, max(sev_data.values) + 2)
    ax2.grid(axis='y', linestyle='--', alpha=0.5)
    for bar in bars2:
        yval = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2.0, yval + 0.2, f"{int(yval)}", ha='center', va='bottom', fontsize=9, fontweight="bold")

    # Subplot 3: Human Review Decisions (Donut chart)
    ax3 = fig.add_subplot(gs[2, 0])
    dec_labels = ["Accepted (4)", "Edited (4)", "Rejected (2)"]
    dec_counts = [accepted, edited, rejected]
    dec_colors = ["#28a745", "#fd7e14", "#dc3545"]
    wedges, texts, autotexts = ax3.pie(
        dec_counts, labels=dec_labels, autopct='%1.0f%%', startangle=140,
        colors=dec_colors, textprops={'fontsize': 10, 'weight': 'bold'},
        wedgeprops=dict(width=0.45, edgecolor='white')
    )
    for at in autotexts:
        at.set_color('white')
    ax3.set_title("3. Human-in-the-Loop Review Decisions", fontsize=12, fontweight="bold", pad=10, color="#1F4E78")

    # Subplot 4: Faults by OSI Model Layer (Horizontal Bar chart)
    ax4 = fig.add_subplot(gs[2, 1])
    osi_counts = cases_df["osi_layer"].value_counts().sort_values()
    bars4 = ax4.barh(osi_counts.index, osi_counts.values, color="#6f42c1", height=0.55, edgecolor="#593196")
    ax4.set_title("4. Fault Distribution Across OSI Model Layers", fontsize=12, fontweight="bold", pad=10, color="#1F4E78")
    ax4.set_xlabel("Number of Faults", fontsize=10)
    ax4.set_xlim(0, max(osi_counts.values) + 3)
    ax4.grid(axis='x', linestyle='--', alpha=0.5)
    for bar in bars4:
        xval = bar.get_width()
        ax4.text(xval + 0.3, bar.get_y() + bar.get_height()/2.0, f"{int(xval)}", ha='left', va='center', fontsize=9, fontweight="bold")

    plt.tight_layout()
    plt.savefig(png_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Created {png_path}")

if __name__ == "__main__":
    build_dashboard_artifacts()

# src/output/pdf_generator.py
"""
PDF report generator for risk results.
"""
from datetime import datetime
from pathlib import Path
from typing import List

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak

from ..models.risk_result import RiskResult


class PDFGenerator:
    """Generate PDF reports for risk screening results."""

    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.title_style = ParagraphStyle(
            "CustomTitle",
            parent=self.styles["Heading1"],
            fontSize=18,
            spaceAfter=20,
            alignment=1,  # Center
        )
        self.header_style = ParagraphStyle(
            "CustomHeader",
            parent=self.styles["Heading2"],
            fontSize=14,
            spaceAfter=10,
        )

    def generate_report(self, results: List[RiskResult], output_path: str):
        """
        Generate a PDF report from risk results.

        Args:
            results: List of RiskResult objects
            output_path: Path to save the PDF file
        """
        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            rightMargin=2 * cm,
            leftMargin=2 * cm,
            topMargin=2 * cm,
            bottomMargin=2 * cm,
        )

        elements = []

        # Title
        elements.append(Paragraph("住院患者风险筛查报告", self.title_style))
        elements.append(Spacer(1, 0.5 * cm))

        # Generation info
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        elements.append(Paragraph(f"生成时间: {now}", self.styles["Normal"]))
        elements.append(Spacer(1, 1 * cm))

        # Summary statistics
        elements.append(Paragraph("风险统计摘要", self.header_style))
        summary_data = self._create_summary_table(results)
        if summary_data:
            summary_table = Table(summary_data, colWidths=[5 * cm, 4 * cm])
            summary_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.black),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 12),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
                ("GRID", (0, 0), (-1, -1), 1, colors.black),
            ]))
            elements.append(summary_table)

        elements.append(Spacer(1, 1 * cm))

        # High risk patients detail
        high_risk = [r for r in results if r.risk_level == "高风险"]
        if high_risk:
            elements.append(Paragraph("高风险患者详情", self.header_style))
            detail_data = self._create_detail_table(high_risk)
            if detail_data:
                detail_table = Table(detail_data, colWidths=[3 * cm, 2.5 * cm, 2 * cm, 3 * cm, 5 * cm])
                detail_table.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.Color(0.9, 0.3, 0.3)),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, 0), 10),
                    ("FONTSIZE", (0, 1), (-1, -1), 9),
                    ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.Color(1, 0.9, 0.9)]),
                ]))
                elements.append(detail_table)

        # Build PDF
        doc.build(elements)

    def _create_summary_table(self, results: List[RiskResult]) -> List[List[str]]:
        """Create summary statistics table data."""
        if not results:
            return []

        counts = {"高风险": 0, "中风险": 0, "低风险": 0}
        for result in results:
            if result.risk_level in counts:
                counts[result.risk_level] += 1

        return [
            ["风险等级", "数量"],
            ["高风险", str(counts["高风险"])],
            ["中风险", str(counts["中风险"])],
            ["低风险", str(counts["低风险"])],
            ["总计", str(len(results))],
        ]

    def _create_detail_table(self, results: List[RiskResult]) -> List[List[str]]:
        """Create high risk patient detail table data."""
        if not results:
            return []

        header = ["患者ID", "风险分数", "间隔天数", "诊断相似度", "归因说明"]
        rows = [[r.patient_id, f"{r.risk_score:.3f}", str(r.interval_days),
                 f"{r.diagnosis_similarity:.1%}", r.attribution_text[:30] + "..." if len(r.attribution_text) > 30 else r.attribution_text]
                for r in results]

        return [header] + rows
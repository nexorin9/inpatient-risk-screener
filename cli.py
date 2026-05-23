# cli.py
"""
Click CLI for inpatient risk screening.
"""
import json
import sys
from pathlib import Path

import click

from src.adapters.patient_adapter import CSVPatientAdapter
from src.adapters.rule_adapter import RuleAdapter
from src.engine.rule_loader import RuleLoader
from src.engine.risk_scorer import RiskScorer
from src.engine.attribution_generator import AttributionGenerator
from src.output.cli_renderer import CLIRenderer
from src.output.csv_logger import CSVLogger
from src.output.wechat_mock import WechatMockSender


@click.group()
def cli():
    """住院患者风险筛查工具 - 基于 DRG 分组规则的多维度风险评估"""
    pass


@cli.command("check")
@click.option("--csv", required=True, help="HIS 出院记录 CSV 文件路径")
@click.option("--rules", default=None, help="规则配置文件 JSON 路径")
@click.option("--output-csv", default=None, help="CSV 台账输出路径")
def check(csv, rules, output_csv):
    """批量检查患者风险"""
    # Load rule configuration
    rule_loader = RuleLoader(rules)
    rule_config = rule_loader.load()

    # Read patient records
    adapter = CSVPatientAdapter(csv)
    patients = adapter.read_all()

    # Filter valid patients
    valid_patients = [p for p in patients if p is not None]

    if not valid_patients:
        click.echo("错误: 未找到有效患者记录", err=True)
        sys.exit(1)

    click.echo(f"正在分析 {len(valid_patients)} 条患者记录...")

    # Score each patient
    scorer = RiskScorer()
    attr_gen = AttributionGenerator()
    results = []

    for patient in valid_patients:
        risk_result = scorer.score(patient, rule_config)
        risk_result.attribution_text = attr_gen.generate(risk_result)
        results.append(risk_result)

    # Render CLI output
    renderer = CLIRenderer()
    click.echo("\n" + renderer.render_summary(results))
    click.echo("\n" + renderer.render_risk_list(results))

    # Log to CSV if requested
    if output_csv:
        csv_logger = CSVLogger(output_csv)
        csv_logger.log_batch(results)
        click.echo(f"\n已保存风险台账到: {output_csv}")


@cli.command("check-single")
@click.option("--patient-id", required=True, help="患者ID")
@click.option("--admission-date", required=True, help="入院日期 (YYYY-MM-DD)")
@click.option("--discharge-date", required=True, help="出院日期 (YYYY-MM-DD)")
@click.option("--diagnosis-codes", required=True, help="诊断代码列表 (分号分隔)")
@click.option("--total-amount", required=True, type=float, help="总费用")
@click.option("--drg-code", required=True, help="DRG 分组代码")
@click.option("--rules", default=None, help="规则配置文件 JSON 路径")
def check_single(patient_id, admission_date, discharge_date, diagnosis_codes, total_amount, drg_code, rules):
    """检查单条患者记录"""
    from src.models.patient import PatientRecord

    # Parse diagnosis codes
    codes = [c.strip() for c in diagnosis_codes.split(";") if c.strip()]

    # Create patient record
    patient = PatientRecord(
        patient_id=patient_id,
        admission_date=admission_date,
        discharge_date=discharge_date,
        diagnosis_codes=codes,
        total_amount=total_amount,
        drg_code=drg_code,
    )

    # Load rule configuration
    rule_loader = RuleLoader(rules)
    rule_config = rule_loader.load()

    # Score patient
    scorer = RiskScorer()
    attr_gen = AttributionGenerator()
    risk_result = scorer.score(patient, rule_config)
    risk_result.attribution_text = attr_gen.generate(risk_result)

    # Render output
    renderer = CLIRenderer()
    click.echo("\n" + renderer.render_single_risk(risk_result))


@cli.command("wechat-preview")
@click.option("--csv", required=True, help="HIS 出院记录 CSV 文件路径")
@click.option("--rules", default=None, help="规则配置文件 JSON 路径")
@click.option("--output-dir", default="data/wechat_preview", help="预览文件输出目录")
def wechat_preview(csv, rules, output_dir):
    """生成企业微信告警卡片预览"""
    # Load rule configuration
    rule_loader = RuleLoader(rules)
    rule_config = rule_loader.load()

    # Read patient records
    adapter = CSVPatientAdapter(csv)
    patients = adapter.read_all()
    valid_patients = [p for p in patients if p is not None]

    # Score each patient
    scorer = RiskScorer()
    attr_gen = AttributionGenerator()
    results = []

    for patient in valid_patients:
        risk_result = scorer.score(patient, rule_config)
        risk_result.attribution_text = attr_gen.generate(risk_result)
        results.append(risk_result)

    # Generate WeChat mock cards
    sender = WechatMockSender(output_dir)
    sender.send_batch_alert(results)

    click.echo(f"已生成企业微信告警卡片预览到: {output_dir}")


if __name__ == "__main__":
    cli()
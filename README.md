# 住院风险筛查系统

## 产品说明

**inpatient-risk-screener** 是一款面向住院科室医生和医保办科员的实时风险筛查工具，基于规则 DSL 引擎实现多维度风险评分（住院间隔 × 诊断相似度 × 费用异常），在入院提交时实时计算风险分数并给出归因说明，帮助医生和医保办提前发现疑似分解住院等违规行为。

## 目标岗位与场景

- **住院科室医生**：每日入院提交时触发，系统计算风险分数，高风险时弹窗提示
- **医保办科员**：实时监控高风险患者列表，收到告警后核实处理

## 最小数据契约

| 字段 | 类型 | 说明 |
|------|------|------|
| patient_id | string | 患者唯一标识 |
| admission_date | string (YYYY-MM-DD) | 入院日期 |
| discharge_date | string (YYYY-MM-DD) | 出院日期 |
| diagnosis_codes | string[] | 诊断 ICD-10 编码列表 |
| total_amount | float | 住院总费用（元） |
| drg_code | string | DRG 分组代码 |

## 核心功能

1. **规则 DSL 引擎**：支持热更新的 JSON 规则配置，可自定义住院间隔阈值、诊断相似度权重、费用异常阈值
2. **多维度风险评分**：住院间隔天数 × 诊断相似度 × 费用异常，三元加权融合输出 0-1 风险分数
3. **归因说明生成**：自动生成「12天前刚出院，诊断相似度0.8，费用偏离+25%」类叙事说明
4. **多输出形态**：CLI 彩色终端输出、企业微信 mock 卡片、CSV 台账、PDF 报告

## 安装

```bash
pip install -r requirements.txt
```

## 使用示例

### 检查患者风险

```bash
python cli.py check data/sample_patients.csv config/default_rules.json
```

### 单条患者检查

```bash
python cli.py check-single '{"patient_id":"P001","admission_date":"2026-05-20","discharge_date":"2026-05-10","diagnosis_codes":["J18.9"],"total_amount":8500.0,"drg_code":"呼吸系统感染"}'
```

### 生成 PDF 报告

```bash
python cli.py report data/sample_patients.csv config/default_rules.json output.pdf
```

## 项目结构

```
inpatient-risk-screener/
├── src/
│   ├── models/          # Pydantic 数据模型
│   ├── engine/         # 规则 DSL 与风险评分引擎
│   ├── adapters/        # CSV/JSON 数据适配器
│   └── output/          # CLI、CSV、PDF 输出
├── tests/               # 单元测试与 E2E 测试
├── data/                # 样例数据
├── config/              # 默认规则配置
├── requirements.txt
└── README.md
```

## MVP 验收故事

医生小王为「某患者」提交入院申请，系统显示「风险分数 0.85（高）」，提示「该患者 12 天前刚出院，疑似分解住院」。小王核实后决定调整入院时间，避免了事后医保拒付。全流程 < 10 秒。

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
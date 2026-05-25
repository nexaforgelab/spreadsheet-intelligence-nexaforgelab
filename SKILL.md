---
name: spreadsheet-intelligence-nexaforgelab
description: NexaForgeLab 表格智能 skill。用于 XLSX、XLS、CSV、TSV、Google Sheets 目标文件的数据清洗、公式、透视、图表、条件格式、财务模型、批量处理和商业级审计验证。品牌官网 https://www.deeplab.im/。
category: nexaforgelab_productivity
metadata:
  brand: NexaForgeLab
  homepage: https://www.deeplab.im/
  maturity: commercial_blueprint
  version: "1.0.0"
  formats: ["xlsx", "xls", "csv", "tsv"]
---

# NexaForgeLab Spreadsheet Intelligence

## 定位

用于电子表格分析和生产：清洗数据、追加统计、公式建模、透视表、图表、条件格式、多 sheet 汇总、财务模型、台账生成。

## 工作原则

- 禁止原地覆盖源文件，默认另存为新文件。
- 先识别工作簿结构，再写入。
- 多子表布局必须自动探测边界，不能凭目测写固定行列。
- 公式、格式、合并单元格、冻结窗格和筛选状态要尽量保留。
- 图表必须跨平台中文字体可读，后端渲染不能依赖 GUI。

## 标准流程

1. 读取文件：识别 sheet、维度、表头、空行空列、公式、合并单元格。
2. 判断任务：清洗、计算、图表、汇总、合并、拆分、校验、导出。
3. 建立数据字典：字段含义、类型、缺失、异常、重复。
4. 执行处理：优先 pandas/openpyxl/xlsxwriter，保留样式时用 openpyxl。
5. 校验：行列数、公式结果、关键汇总值、图表文件、打开性。
6. 输出：处理后 workbook、必要的 CSV、图表 PNG、审计 JSON。

## 商用脚本

- `scripts/spreadsheet_audit.py`：审计 CSV/XLSX 行列、表头、sheet、公式、图表、外链和风险项。
- `scripts/csv_workbench.py`：对 CSV 执行 select/filter/sort/group-sum/profile，默认拒绝覆盖源文件。
- 自检：`python scripts/spreadsheet_audit.py --self-test`

## 商用增强点

- 数据质量审计：缺失率、重复率、类型冲突、异常值、跨表键一致性。
- 公式安全：标记外部链接、易错公式、循环引用、隐藏 sheet。
- 图表规范：中文字体、非 GUI 后端、300 DPI、标题和单位完整。
- 财务模型：输入区、假设区、计算区、输出区分层，关键假设留痕。

## 输出

```json
{
  "input_files": [],
  "output_files": [],
  "sheets": [],
  "data_quality": {},
  "formulas_changed": [],
  "charts": [],
  "validation": []
}
```

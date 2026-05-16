# Paperless-QC - 病历影像质检工具

病历影像质检工具，专为病案室质控员设计，用于在病历归档前检测影像质量问题（缺页、模糊、字段缺失等）。

## 核心功能

- **图像预处理**：灰度/二值化、降噪、倾斜校正
- **OCR 引擎**：PaddleOCR 中文识别，PDF 多页转文本，提取时间戳
- **时间戳断层检测**：基于相邻页时间戳差值判断缺页可能性
- **影像质量评分**：多维加权评分（分辨率、模糊度、倾斜角）
- **规则引擎**：字段校验（入院日期 ≤ 出院日期等）
- **报告生成**：CSV 疑点列表 + HTML 可视化报告

## 技术栈

- Python 3.10+
- Pillow / OpenCV（图像处理）
- PaddleOCR（中文 OCR）
- FastAPI + Vue3（Web 服务与前端）

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### CLI 使用

```bash
python -m src.cli --input data/samples/example.pdf --output result.csv --format csv
```

### Web 服务

```bash
cd src/api
uvicorn main:app --reload --port 8000
```

访问 http://127.0.0.1:8000 查看前端看板。

### 运行测试

```bash
pytest tests/ -v
```

## 项目结构

```
paperless-qc/
├── src/
│   ├── preprocessor.py       # 图像预处理
│   ├── ocr_engine.py         # OCR 引擎
│   ├── timestamp_detector.py # 时间戳断层检测
│   ├── quality_scorer.py     # 影像质量评分
│   ├── rule_engine.py        # 规则引擎
│   ├── reporter.py          # 报告生成
│   ├── models.py            # 数据模型
│   ├── qc_pipeline.py       # 质检主流程
│   ├── cli.py               # CLI 工具
│   └── api/                 # Web API
├── tests/                   # 测试
├── data/                    # 示例数据
└── static/                  # 前端静态文件
```

## 使用场景

- **病历归档前抽检/全检**：质控员在病历归档前使用本工具快速检测影像质量问题
- **卫健委飞检前自查**：在飞检前使用本工具进行自查，发现并补充缺失页面
- **日常病历质量监控**：持续监控病历影像质量，发现系统性问题

## 验收示例

输入：样例 PDF（含 45 页，第 12–15 页模糊，第 23 页缺页）
输出：5 分钟内输出疑点定位报告（质量评分 62/100，4 个疑点）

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
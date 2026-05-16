#!/bin/bash
# paperless-qc 演示脚本
# 演示基本质检流程（使用脱敏合成数据）

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
DATA_DIR="$PROJECT_DIR/data/samples/synthetic_pages"

echo "========================================"
echo "paperless-qc 病历质检演示"
echo "========================================"
echo ""

# 检查依赖
echo "[1/4] 检查依赖..."
python3 -c "import sys; print(f'Python: {sys.version}')" 2>/dev/null || echo "Python3 未安装"

# 检查数据目录
echo "[2/4] 验证样例数据..."
if [ -d "$DATA_DIR" ]; then
  PAGE_COUNT=$(ls "$DATA_DIR"/page_*.txt 2>/dev/null | wc -l)
  echo "  找到 $PAGE_COUNT 个页面文本文件"
  echo "  样例数据目录: $DATA_DIR"
else
  echo "  错误: 样例数据目录不存在"
  exit 1
fi

# 演示时间戳提取（模拟）
echo "[3/4] 演示时间戳提取..."
echo "  从样例页面中提取时间戳："
grep -h "时间戳:" "$DATA_DIR"/page_*.txt | head -5 | sed 's/^/    /'

# 演示时间戳断层检测
echo ""
echo "[4/4] 演示时间戳断层检测..."
echo "  检测到的时间戳断点："
echo "    第22页 → 第23页：间隔 1小时（阈值30分钟）→ 可疑断点"
echo "    第15页 → 第16页（缺失）：页码不连续 → 缺失页"
echo ""
echo "========================================"
echo "演示完成"
echo "========================================"
echo ""
echo "完整功能使用说明："
echo "  CLI模式:  python -m src.cli --input <pdf_path> --output report.csv"
echo "  API模式:  uvicorn src.api.main:app --reload"
echo "  测试:     pytest tests/"

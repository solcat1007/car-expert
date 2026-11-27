# -*- coding: UTF-8 -*-
"""汽车故障诊断专家系统 —— 命令行交互入口。

用法: python3 cli.py
免责声明：仅供科普参考，不构成专业维修建议。
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kb import build_car_kb, diagnose, export_web

# 可观测事实：key -> (提示, 可选值列表)
FIELDS = [
    ("症状_无法启动", "无法启动", ["是", "否"]),
    ("症状_怠速抖动", "怠速抖动", ["是", "否"]),
    ("症状_加速无力", "加速无力", ["是", "否"]),
    ("症状_水温高", "水温过高", ["是", "否"]),
    ("症状_异响", "发动机舱异响", ["是", "否"]),
    ("症状_漏油", "漏油", ["是", "否"]),
    ("症状_异味", "焦糊/异常气味", ["是", "否"]),
    ("症状_刹车异响", "刹车异响", ["是", "否"]),
    ("症状_刹车软", "刹车踏板软", ["是", "否"]),
    ("症状_刹车抖动", "刹车时抖动", ["是", "否"]),
    ("症状_空调不制冷", "空调不制冷", ["是", "否"]),
    ("症状_空调异味", "空调有异味", ["是", "否"]),
    ("症状_胎压报警", "胎压报警", ["是", "否"]),
    ("症状_行驶抖动", "行驶中抖动", ["是", "否"]),
    ("症状_轮胎偏磨", "轮胎偏磨", ["是", "否"]),
    ("症状_换挡顿挫", "换挡顿挫", ["是", "否"]),
    ("症状_加速打滑", "加速打滑", ["是", "否"]),
    ("症状_灯光暗", "灯光变暗", ["是", "否"]),
    ("症状_大灯不亮", "大灯不亮", ["是", "否"]),
    ("症状_转向灯快闪", "转向灯快闪", ["是", "否"]),
    ("症状_喇叭不响", "喇叭不响", ["是", "否"]),
    ("症状_行驶熄火", "行驶中熄火", ["是", "否"]),
    ("电瓶电压", "电瓶电压", ["正常", "偏低"]),
    ("起动机声响", "起动机声响", ["有", "无"]),
    ("冷却液液位", "冷却液液位", ["正常", "偏低"]),
    ("风扇运转", "冷却风扇运转", ["是", "否"]),
    ("刹车油液位", "刹车油液位", ["正常", "偏低"]),
    ("空调风量", "空调风量", ["正常", "小"]),
    ("压缩机运转", "压缩机运转", ["是", "否"]),
    ("轮胎外观", "轮胎外观", ["正常", "破损"]),
    ("变速箱类型", "变速箱类型", ["自动", "手动"]),
    ("仪表电瓶灯", "仪表电瓶灯", ["亮", "灭"]),
    ("其他灯光", "其他灯光", ["正常", "异常"]),
    ("排气颜色", "排气颜色", ["正常", "黑", "白", "蓝"]),
    ("车型", "车型", ["轿车", "SUV", "MPV", "新能源"]),
    ("场景", "发生场景", ["冷车", "热车", "行驶中"]),
]


def main():
    print("🚗 汽车故障诊断专家系统 CLI v2.1")
    print("⚠  仅供科普参考，不构成专业维修建议。\n")

    kb = build_car_kb()
    print(f"已加载知识库：{kb.name}，共 {len(kb)} 条规则\n")
    print("请选择事实编号（可多选，逗号分隔；直接回车跳过）；g 输入里程；e 输入彩蛋关键词；q 开始推理：")

    facts = {}
    while True:
        for i, (key, label, options) in enumerate(FIELDS, 1):
            cur = facts.get(key, "-")
            print(f"  {i:>2}. {label:<12} [{cur}]  ({'/'.join(options)})")
        choice = input("\n> ").strip().lower()
        if choice in ("q", "quit", "exit"):
            break
        if choice == "g":
            v = input("里程(KM): ").strip()
            if v.isdigit():
                facts["里程"] = int(v)
            continue
        if choice == "e":
            v = input("彩蛋关键词: ").strip()
            if v:
                facts["彩蛋输入"] = v
            continue
        if not choice:
            continue
        for part in choice.split(","):
            part = part.strip()
            if not part.isdigit():
                continue
            idx = int(part) - 1
            if 0 <= idx < len(FIELDS):
                key, label, options = FIELDS[idx]
                if len(options) == 1:
                    facts[key] = options[0]
                else:
                    print(f"{label} 可选: {', '.join(options)}")
                    val = input("值: ").strip()
                    if val in options:
                        facts[key] = val

    if not facts:
        facts = {"症状_无法启动": "是", "电瓶电压": "偏低"}
        print("\n未选择事实，使用演示样例。")

    diagnose(facts)
    export_web(kb, os.path.join(os.path.dirname(os.path.abspath(__file__)), "kb.json"))


if __name__ == "__main__":
    main()

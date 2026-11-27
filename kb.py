# -*- coding: UTF-8 -*-
"""
汽车故障诊断专家系统 —— 领域知识库
====================================
32 条产生式规则，覆盖发动机 / 电气 / 刹车 / 空调 / 轮胎 / 变速箱 / 灯光。
推理内核复用 ../expert-system/engine/core.py（正向链 + 反向链 + MYCIN CF）。

免责声明：本知识库仅用于科普与娱乐，不构成专业维修建议。
"""

import sys
import os
import json

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "expert-system", "engine"))
from core import KnowledgeBase, Rule, Condition, Action, Operator, Fact, InferenceEngine

EGG_KEYWORD = "solcat引擎"
EGG_TEXT = "🏁 SOLCAT 引擎协议已解锁：据说这台车装的是火箭发动机，故障码是 —— 一切都好，只是太快了。"


def build_car_kb() -> KnowledgeBase:
    kb = KnowledgeBase(
        "汽车故障诊断专家系统",
        "由症状、车型、里程与发生场景出发，用产生式规则推理故障部件、紧急程度与维修建议"
    )
    kb.version = "2.1"
    kb.author = "SOLCAT Expert Systems Lab"
    kb.meta = {
        "domain": "汽车维修科普",
        "disclaimer": "仅供科普参考，不构成专业维修建议；实际维修请咨询有资质的技师。",
        "egg": EGG_KEYWORD,
    }

    C = KnowledgeBase.condition
    A = KnowledgeBase.action
    YES = lambda k: C(k, Operator.EQ, "是")

    def r(rule_id, name, conds, part, urgency, advice, cf=0.9, priority=0, desc="", act_cf=1.0):
        """便捷添加诊断规则：结论统一为 故障部件 / 紧急程度 / 建议。"""
        kb.add(Rule(
            rule_id, name, conds,
            [
                A("故障部件", part, 1.0, "assert"),
                A("紧急程度", urgency, act_cf, "assert"),
                A("建议_%s" % rule_id, advice, 1.0, "recommend"),
            ],
            cf=cf, priority=priority, description=desc, tags={"诊断", urgency}
        ))

    # ========== 发动机系统 ==========
    r("ENG-01", "起动机不运转", [YES("症状_无法启动"), C("电瓶电压", Operator.EQ, "正常"), C("起动机声响", Operator.EQ, "无")],
      "起动机 / 电磁开关", "中", "检查起动机保险与搭铁线；敲击测试起动机；必要时更换起动机总成。",
      cf=0.93, priority=8, desc="有电但起动机无反应，典型起动机或电磁开关故障")

    r("ENG-02", "电瓶亏电", [YES("症状_无法启动"), C("电瓶电压", Operator.EQ, "偏低")],
      "蓄电池亏电", "中", "搭电启动；检测蓄电池健康度与发电机充电电压；长期短途行驶建议跑高速充电。",
      cf=0.96, priority=9, desc="电压偏低导致起动机无力")

    r("ENG-03", "冷车启动困难", [YES("症状_无法启动"), C("场景", Operator.EQ, "冷车"), C("电瓶电压", Operator.EQ, "正常")],
      "火花塞 / 点火线圈", "低", "检查火花塞电极间隙与积碳，测量点火线圈电阻，必要时更换。",
      cf=0.82, priority=5, desc="冷车点火能量不足")

    r("ENG-04", "怠速抖动积碳", [YES("症状_怠速抖动"), C("里程", Operator.GT, 60000)],
      "节气门 / 喷油嘴积碳", "低", "清洗节气门与喷油嘴；检查怠速马达；每 2 万公里做一次进气系统养护。",
      cf=0.86, desc="高里程 + 怠速抖动，多为积碳")

    r("ENG-05", "加速无力", [YES("症状_加速无力"), C("里程", Operator.GT, 40000)],
      "空气滤清器堵塞", "低", "检查并更换空气滤芯；检查进气管路是否漏气。",
      cf=0.78, desc="进气不足导致动力下降")

    r("ENG-06", "冷却液泄漏", [YES("症状_水温高"), C("冷却液液位", Operator.EQ, "偏低")],
      "冷却系统泄漏", "高", "⚠ 立即停车降温！检查水管、水箱与水泵泄漏点，补加同型号冷却液后低速驶往维修点。",
      cf=0.97, priority=12, desc="水温高伴随液位下降，存在泄漏")

    r("ENG-07", "冷却风扇故障", [YES("症状_水温高"), C("风扇运转", Operator.EQ, "否")],
      "冷却风扇 / 温控开关", "高", "⚠ 避免长时间怠速；检查风扇保险、温控开关与风扇电机。",
      cf=0.95, priority=11, desc="散热风扇不工作")

    r("ENG-08", "排气冒黑烟", [C("排气颜色", Operator.EQ, "黑")],
      "喷油嘴 / 混合气过浓", "中", "检查氧传感器与喷油嘴密封，读取故障码修正空燃比。",
      cf=0.88, desc="燃烧不充分")

    r("ENG-09", "正时异响", [YES("症状_异响"), C("场景", Operator.EQ, "冷车"), C("里程", Operator.GT, 80000)],
      "正时皮带 / 张紧轮", "高", "⚠ 尽快检修！正时皮带断裂会顶弯气门，建议按保养手册周期预防性更换。",
      cf=0.94, priority=11, desc="高里程冷车异响需警惕正时系统")

    r("ENG-10", "发动机漏油", [YES("症状_漏油"), C("里程", Operator.GT, 100000)],
      "气门室盖垫 / 油底壳密封", "中", "查明渗漏点，更换密封垫；注意机油液位，避免缺油运行。",
      cf=0.87, desc="高里程密封件老化")

    r("ENG-11", "烧机油", [C("排气颜色", Operator.EQ, "蓝"), YES("症状_异味")],
      "活塞环 / 气门油封", "中", "检查机油消耗量，做缸压与曲轴箱通风测试，必要时大修。",
      cf=0.90, desc="蓝烟 + 焦糊味提示机油参与燃烧")

    # ========== 电气系统 ==========
    r("ELE-01", "灯光变暗", [YES("症状_灯光暗"), C("电瓶电压", Operator.EQ, "偏低")],
      "发电机 / 蓄电池", "中", "测量发动机运转时充电电压（应 13.8~14.5V），检查发电机皮带与碳刷。",
      cf=0.91, desc="供电不足导致灯光暗")

    r("ELE-02", "行驶中熄火", [YES("症状_行驶熄火"), C("仪表电瓶灯", Operator.EQ, "亮")],
      "发电机故障", "高", "⚠ 电量耗尽后将无法点火，建议靠边停车呼叫救援；检测发电机输出。",
      cf=0.96, priority=12, desc="充电系统失效导致熄火")

    r("ELE-03", "喇叭不响", [YES("症状_喇叭不响"), C("其他灯光", Operator.EQ, "正常")],
      "喇叭继电器 / 保险丝", "低", "先查喇叭保险丝与继电器，再测量喇叭本体电阻。",
      cf=0.85, desc="局部电气故障")

    r("ELE-04", "大灯不亮", [YES("症状_大灯不亮"), C("其他灯光", Operator.EQ, "正常")],
      "大灯灯泡 / 近光继电器", "低", "更换灯泡；若两侧均不亮，重点检查继电器与组合开关。",
      cf=0.89, desc="单侧或双侧大灯失效")

    r("ELE-05", "转向灯快闪", [YES("症状_转向灯快闪")],
      "转向灯泡损坏", "低", "闪烁频率加倍通常是因为一侧灯泡烧毁，更换同规格灯泡。",
      cf=0.94, desc="闪光器负载变化")

    # ========== 制动系统 ==========
    r("BRK-01", "刹车尖锐异响", [YES("症状_刹车异响")],
      "刹车片磨损", "中", "检查刹车片厚度（低于 3mm 必须更换），同时检查刹车盘磨损沟槽。",
      cf=0.90, desc="磨损报警片摩擦声")

    r("BRK-02", "刹车发软", [YES("症状_刹车软"), C("刹车油液位", Operator.EQ, "偏低")],
      "制动管路泄漏", "高", "⚠ 制动失效风险！检查油管、分泵与总泵泄漏，补液后排空气，勿继续高速行驶。",
      cf=0.97, priority=13, desc="液位下降说明存在泄漏")

    r("BRK-03", "刹车抖动", [YES("症状_刹车抖动"), C("场景", Operator.EQ, "行驶中")],
      "刹车盘变形", "中", "测量刹车盘跳动量，轻微可光盘，超过极限需更换刹车盘。",
      cf=0.88, desc="高速制动方向盘抖动")

    r("BRK-04", "制动主缸故障", [YES("症状_刹车软"), C("刹车油液位", Operator.EQ, "正常")],
      "制动主缸 / 真空助力器", "高", "⚠ 立即检修！检查助力器真空管与总泵内漏，切勿继续长距离驾驶。",
      cf=0.96, priority=13, desc="液位正常但踏板软，提示主缸或助力器问题")

    # ========== 空调系统 ==========
    r("AC-01", "空调不制冷", [YES("症状_空调不制冷"), C("空调风量", Operator.EQ, "正常")],
      "制冷剂泄漏", "低", "检漏后抽真空并加注制冷剂；注意冷冻油型号与加注量。",
      cf=0.86, desc="风量正常但不凉，多为缺氟")

    r("AC-02", "空调异味", [YES("症状_空调异味")],
      "空调滤芯 / 蒸发箱", "低", "更换空调滤芯，清洗蒸发箱与风道；停车前提前关制冷吹干风道。",
      cf=0.92, desc="霉菌滋生导致酸臭味")

    r("AC-03", "压缩机不工作", [YES("症状_空调不制冷"), C("压缩机运转", Operator.EQ, "否")],
      "压缩机 / 电磁离合器", "中", "检查压缩机保险、离合器线圈与冷媒压力开关。",
      cf=0.91, desc="压缩机未吸合")

    r("AC-04", "风量小且不制冷", [YES("症状_空调不制冷"), C("空调风量", Operator.EQ, "小")],
      "蒸发器结冰 / 鼓风机故障", "中", "检查鼓风机电阻与蒸发器温度传感器，清理蒸发箱排水孔防止结冰。",
      cf=0.83, desc="风量不足且制冷差")

    # ========== 轮胎与底盘 ==========
    r("TIR-01", "胎压报警", [YES("症状_胎压报警"), C("轮胎外观", Operator.EQ, "正常")],
      "胎压传感器 / 慢漏气", "中", "逐一测量四轮胎压并补气；若外观正常仍报警，检查传感器电池。",
      cf=0.88, desc="外观无破损但报警")

    r("TIR-02", "高速行驶抖动", [YES("症状_行驶抖动"), C("场景", Operator.EQ, "行驶中")],
      "轮胎动平衡失衡", "中", "做四轮动平衡，检查轮毂变形与轮胎磨损不均。",
      cf=0.87, desc="特定速度区间抖动")

    r("TIR-03", "轮胎偏磨", [YES("症状_轮胎偏磨")],
      "四轮定位 / 悬挂", "中", "做四轮定位，检查减震器、摆臂胶套与球头间隙。",
      cf=0.89, desc="异常磨损指向定位或悬挂")

    # ========== 变速箱 ==========
    r("TRN-01", "换挡顿挫", [YES("症状_换挡顿挫"), C("变速箱类型", Operator.EQ, "自动")],
      "变速箱油 / 阀体", "中", "检查变速箱油液位与品质，按时换油；严重顿挫需检测阀体电磁阀。",
      cf=0.85, desc="自动变速箱换挡冲击")

    r("TRN-02", "加速打滑", [YES("症状_加速打滑")],
      "离合器 / 变速箱打滑", "高", "⚠ 避免大油门继续行驶；检查离合器片与变速箱油压。",
      cf=0.93, priority=10, desc="转速上升而车速不升")

    r("TRN-03", "手动挡离合打滑", [YES("症状_加速打滑"), C("变速箱类型", Operator.EQ, "手动")],
      "离合器片磨损", "中", "调整离合自由行程，必要时更换离合器三件套。",
      cf=0.90, priority=9, desc="手动挡特定故障")

    # ========== 综合推理 ==========
    r("META-01", "整车老化", [C("里程", Operator.GT, 150000), YES("症状_异响")],
      "整车多系统老化", "中", "建议做全面检测（底盘/动力/电气），按保养手册评估大修或更换成本。",
      cf=0.76, desc="高里程多系统异响")

    # ========== 隐藏彩蛋规则 ==========
    kb.add(Rule(
        "EGG-01", "SOLCAT 引擎协议",
        [C("彩蛋输入", Operator.CONTAINS, EGG_KEYWORD)],
        [
            A("彩蛋结论", EGG_TEXT, 1.0, "assert"),
            A("建议_EGG-01", "彩蛋已解锁：在控制台输入 SOLCAT-ES-2K26 查看完整署名。", 1.0, "recommend"),
        ],
        cf=0.99, priority=99, description="隐藏规则：输入「solcat引擎」解锁",
        tags={"彩蛋", "隐藏"}
    ))

    return kb


def export_web(kb: KnowledgeBase, path: str):
    """导出 Web 端可读 kb.json：把 action_type 映射为 JS 内核识别的 type。"""
    d = kb.to_dict()
    for rule in d["rules"]:
        for a in rule["actions"]:
            a["type"] = a.pop("action_type", "assert")
    d["egg"] = EGG_KEYWORD
    with open(path, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)


def diagnose(symptoms: dict, verbose: bool = True) -> dict:
    kb = build_car_kb()
    engine = InferenceEngine(kb)
    facts = [Fact(k, v) for k, v in symptoms.items()]
    wm = engine.forward(facts)

    part = wm.get("故障部件")
    urgency = wm.get("紧急程度")
    egg = wm.get("彩蛋结论")
    advices = [{"text": f.value, "cf": round(f.cf, 3)}
               for k, f in wm.items() if k.startswith("建议_")]
    advices.sort(key=lambda x: -x["cf"])

    fired = [s for s in engine.get_explanation().steps if s.kind == "fire"]
    trace = engine.get_explanation().to_dict()
    if verbose:
        print("=" * 64)
        print("🚗 汽车故障诊断专家系统 v2.1  （仅供科普参考）")
        print("=" * 64)
        print("输入事实:", symptoms)
        print("\n【诊断结论】")
        if part:
            print(f"  故障部件: {part.value}  (置信度 {part.cf:.1%})")
        if urgency:
            print(f"  紧急程度: {urgency.value}")
        if egg:
            print(f"  🥚 {egg.value}")
        print("\n【维修建议】")
        for a in advices:
            print(f"  → {a['text']}  (置信度 {a['cf']:.1%})")
        print(f"\n【推理轨迹】共触发 {len(fired)} 条规则")
        for line in engine.get_explanation().timeline():
            print("  " + line)
    return {
        "part": {"value": part.value, "cf": round(part.cf, 3)} if part else None,
        "urgency": urgency.value if urgency else None,
        "egg": egg.value if egg else None,
        "advice": advices,
        "fired_rules": [s.rule_id for s in fired],
        "trace": trace,
        "kb_size": len(kb),
    }


if __name__ == "__main__":
    diagnose({
        "症状_无法启动": "是",
        "电瓶电压": "偏低",
        "车型": "轿车",
        "里程": 85000,
        "场景": "冷车",
    })

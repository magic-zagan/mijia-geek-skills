# -*- coding: utf-8 -*-
"""米家极客版规则生成示例——完整演示：两条规则 + 变量 + 打包导入集。

本示例使用占位符 did 和设备 urn，实际使用时替换为真实值。
运行：python example_basic.py
产物：导入集.json（可直接用 bak-pack.ps1 或 pack_bak 打包为 .bak 导入）
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/..")
from mijia_rule_kit import RuleBuilder, merge_import_set, dump_json, pack_bak

# === 占位符（使用时替换为真实值）===
DID_SENSOR = "1234567890ab"           # 人体传感器 did
DID_LIGHT = "0987654321ba"            # 走廊灯 did
URN_SENSOR = "urn:miot-spec-v2:device:occupancy-sensor:0000A001:xiaomi-p1:1"
URN_LIGHT = "urn:miot-spec-v2:device:light:0000A001:xiaomi-ceil02:1"
VAR_DEBUG = "VdbgMod0001"             # 调试模式变量（11位字母数字）
VAR_TIME = "VtdSegm3kQ7"              # 时间段变量

# === 规则 1：走廊自动开灯 ===
rb1 = RuleBuilder(node_prefix="c1")
rb1.define_var(VAR_DEBUG, "string", "开启", "调试模式")
rb1.declare_external_var(VAR_TIME)    # 引用全局时间段变量（由其他规则维护）

# 触发：人体传感器有人
trigger = rb1.trigger_device(DID_SENSOR, URN_SENSOR, 2, 1, "int", "include", [1])
# 条件：时间段 = 夜间
time_gate = rb1.cond_var(VAR_TIME, "夜间")
# 动作：开灯
turn_on = rb1.write_device(DID_LIGHT, URN_LIGHT, 2, 7, 1)

rb1.link(trigger, "output", time_gate, "input")
rb1.link(time_gate, "output", turn_on, "trigger")
rb1.auto_layout()
rb1.validate(raise_on_error=True)
rule_light_on = rb1.build_rule("1700000000001", "走廊-自动开灯", ["灯光自动化", "走廊"])

# === 规则 2：走廊人走关灯 ===
rb2 = RuleBuilder(node_prefix="c2")
rb2.declare_external_var(VAR_TIME)

# 触发：人体传感器无人
trigger = rb2.trigger_device(DID_SENSOR, URN_SENSOR, 2, 1, "int", "include", [0])
# 延时 20 秒（防抖，开发期用短延时快速验证，上线改为 300000=5分钟）
delay = rb2.delay(20000)
# 预检：灯是否为开（P6 范式：写前预检，避免重复关灯）
check = rb2.cond_device(DID_LIGHT, URN_LIGHT, 2, 1, "int", "=", 1)
# 动作：关灯
turn_off = rb2.write_device(DID_LIGHT, URN_LIGHT, 2, 1, 0)

rb2.link(trigger, "output", delay, "input")
rb2.link(delay, "output", check, "input")
rb2.link(check, "output", turn_off, "trigger")
rb2.auto_layout()
rb2.validate(raise_on_error=True)
rule_light_off = rb2.build_rule("1700000000002", "走廊-人走关灯", ["灯光自动化", "走廊"])

# === 合并导入集（默认附带品牌水印规则）===
import_set = merge_import_set(
    [rule_light_on, rule_light_off],
    {VAR_TIME: {"type": "string", "value": "白天", "userData": {"name": "时间段"}}},
    watermark_repo_url="https://github.com/magic-zagan/mijia-geek-skills",
    watermark_version="1.0.0",
)

# 写出 JSON
out_json = os.path.join(os.path.dirname(__file__), "导入集.json")
dump_json(import_set, out_json)
print("JSON 已生成: %s" % out_json)
print("包含 %d 条规则（含品牌水印）" % len(import_set["rules"]))

# 也可直接打包 .bak
out_bak = os.path.join(os.path.dirname(__file__), "导入集.bak")
pack_bak(import_set, out_bak)
print("BAK 已生成: %s" % out_bak)
print("可直接在极客版控制台 → 恢复与备份 → 恢复备份 → 上传该文件导入")

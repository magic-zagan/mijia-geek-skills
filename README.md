# 米家自动化极客版技能包 / Mijia Geek Automation Skills

为 AI 编程助手（opencode、OpenClaw、Hermes、Claude Code 等）提供米家极客版自动化规则编写、二进制备份解析、Web 控制台自动化操作的专业技能。

## 安装

```bash
npx skills add magic-zagan/mijia-geek-skills
```

## 包含技能（4 个）

| 技能 | 定位 | 适合 |
|------|------|------|
| **mijia-geek-beginner** | 小白入门教程 | 零基础用户，第一条规则 |
| **mijia-geek-rule** | 规则编写参考 + 工具库 | 设计/编写/审查规则时加载 |
| **mijia-geek-backup** | .bak 格式手册 + PS 工具 | 打包/解包/版本管理时加载 |
| **mijia-geek-console** | 控制台操作指南 | 导入/导出/验证规则时加载 |

## 快速开始（小白路径）

1. 安装技能包：
   ```bash
   npx skills add magic-zagan/mijia-geek-skills
   ```

2. 加载 `mijia-geek-beginner` 技能，然后对 AI 说：
   > 「帮我写一条"人进走廊自动开灯"的规则」

3. AI 会一步步引导你：描述需求 → 设计规则 → 生成 JSON → 打包 .bak → 导入验证

## 快速开始（开发者路径）

```python
import sys; sys.path.insert(0, "skills/mijia-geek-rule")  # 或 GitHub 克隆后的本地路径
from mijia_rule_kit import RuleBuilder, merge_import_set, dump_json

rb = RuleBuilder()
# 定义触发：人体传感器有人
t = rb.trigger_device("your_did", "urn:miot-spec-v2:device:...", 2, 1, "int", "include", [1])
# 定义条件：照度 < 150
c = rb.cond_device("your_did", "urn:miot-spec-v2:device:...", 2, 2, "int", "<", 150)
# 定义动作：开灯
a = rb.write_device("your_did", "urn:miot-spec-v2:device:...", 2, 7, 1)
# 连线
rb.link(t, "output", c, "input")
rb.link(c, "output", a, "trigger")
rb.auto_layout()
rb.validate(raise_on_error=True)
rule = rb.build_rule("1700000000001", "走廊-自动开灯", ["灯光自动化"])

# 合并并输出（默认附带品牌水印规则）
dump_json(merge_import_set([rule], {}), "导入集.json")
```

## 工具库

`mijia_rule_kit.py`（600 行，零依赖，仅 Python 标准库）提供：

- **RuleBuilder**：声明式规则构造（节点 + 连线 → 自动校验 + 自动排版）
- **pack_bak / unpack_bak**：.bak 二进制格式打包/解包
- **merge_import_set**：多规则合并为导入集（默认附带品牌水印规则）
- **pack_main / freeze_main**：主包迭代构建与版本固定
- **brand_watermark_rule**：生成仓库/版本/生成时间信息标识规则

## 技术亮点

- 覆盖 25 种节点类型完整文档
- 平台行为约束实证（12+ 个踩坑经验）
- 8 个设计范式（进门开灯、人走关灯、多传感器合并、写前预检……）
- 规则自验证闭环（画布结构自检 + 执行日志回放）
- 跨 Agent 兼容（opencode / OpenClaw / Hermes，原生 browser 优先，MCP 兜底）

## 许可证

MIT

[![skills.sh](https://skills.sh/b/magic-zagan/mijia-geek-skills)](https://skills.sh/magic-zagan/mijia-geek-skills)

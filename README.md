# cf450sr-2026-manual

![Agent Skill](https://img.shields.io/badge/Agent_Skill-1.1.0-8A2BE2)
![Standard](https://img.shields.io/badge/standard-agentskills.io-4B8BBE)
![Python](https://img.shields.io/badge/python-3.8+-3776AB?logo=python&logoColor=white)
![Dependencies](https://img.shields.io/badge/dependencies-none-success)
![Pages](https://img.shields.io/badge/manual-203_pages-orange)
![Dual source](https://img.shields.io/badge/dual--source-14_conflicts-yellow)
[![License](https://img.shields.io/badge/license-MIT%20%2B%20image%20NOTICE-blue)](LICENSE)

> **这是一个 Agent Skill。** 本仓库根目录就是技能根目录，入口是 [`SKILL.md`](SKILL.md)。
> 安装方法见下方「快速开始」——把整个仓库目录放进助手的 skills 搜索路径即可，不需要构建、不需要安装依赖。
> **数据来自两本官方手册**：203 页维修手册扫描（`pages/`）+ 随车《使用说明书》全文 PDF（[`docs/usermanual-450sr-2026.pdf`](docs/usermanual-450sr-2026.pdf)），两者 14 处数值不一致全部并列收录。

春风 450SR 2026 款（型号 **CF400-16**，发动机 **272MQ**）维修手册技能 —— 给 AI 编码助手用的本地知识库。

把 203 页原厂维修手册扫描件变成可检索的数据表 + 可翻的原图索引，让助手回答"这个螺栓多少扭矩""制动片还剩多少算该换""仪表第 35 脚是什么"这类问题时，**给得出数、指得到页、不瞎编**。

> 本仓库为个人使用，包含手册整页扫描图（约 42 MB）。

---

## 为什么做这个

参考项目 [cf450sr-repair](https://github.com/KuuBee/cf450sr-repair) 走的是"手册 PDF 直抽文本 + grep"路线，适用于 2021 款（CF400-6）。但 2026 款拿到的资料是**去水印的图片扫描件**，没有文本层，OCR 也跑不起来。于是换了个思路：

| | 传统做法 | 本项目 |
|---|---|---|
| 数据载体 | PDF 全文抽取 | 逐页人工精读 → 结构化数据表 |
| 检索 | grep 全文 | 纸质页码 / 扫描序号 / 关键词 三向索引 |
| 看图 | 整页图 | 整页图，按页号直取 |
| 可信度 | 抽错字不易发现 | 每行数据标页码，可回查原图 |
| 冲突值 | 取其一 | 如实并列，附"怎么跟用户说"的话术 |

**没有 OCR，所以用"人肉编译"**：203 页逐页看过，把扭矩、间隙、针脚、油液、保养周期全部落成带页码出处的表。代价是前期慢，收益是数据可核对、可追溯。

---

## 快速开始

### 1. 装进助手

```bash
git clone https://github.com/sulele89757/cf450sr-2026-manual.git
```

然后放到技能的搜索路径下：

```powershell
# DSH
New-Item -ItemType Junction `
  -Path "$env:USERPROFILE\.dsh\skills\cf450sr-2026-manual" `
  -Target "<你 clone 的路径>\cf450sr-2026-manual"

# Claude Code
New-Item -ItemType Junction `
  -Path "$env:USERPROFILE\.claude\skills\cf450sr-2026-manual" `
  -Target "<你 clone 的路径>\cf450sr-2026-manual"
```

用 junction（目录联结）而不是复制，`git pull` 更新后立即生效，不用重新安装。

### 2. 直接问

装好后不用记命令，用日常说法问就行：

- 「450SR 2026 前制动手柄自由行程多少」
- 「刹车油什么时候换」
- 「拆油箱前注意什么」
- 「7-40 页讲的什么」

助手会自动加载技能，先查数据表，再用页码回查原图确认。

### 3. 手动查（可选）

```powershell
python scripts/sf.py check           # 自检：203 张图与索引是否一一对应
python scripts/sf.py find 气门间隙      # 关键词 → 页码
python scripts/sf.py pageno 7-40     # 印刷页码 → 扫描序号 + 图片路径
python scripts/sf.py show 114        # 只打印整页图路径
python scripts/sf.py list 7          # 按章列页
python scripts/sf.py span            # 各章扫描序号区间
python scripts/sf.py grep 扭矩 2      # 在数据表里搜
```

**零依赖**：只用 Python 3.8+ 标准库，不需要 pip 安装任何东西。

---

## 目录结构

```
cf450sr-2026-manual/
├─ SKILL.md              # 技能主文件：触发描述、回答流程、6 条铁律、快查表、主题索引、同义词映射、自测题
├─ datasheet.md          # 硬数据表（8 节，每行带出处页码；§8 = 维修手册 vs 用户手册 14 项不一致）
├─ pages.md              # 逐页索引 + 章节跨度 + 关键词→页码
├─ data/pages.tsv        # 机读索引（扫描序号 / 印刷页码 / 文件 / 小节标题）
├─ scripts/sf.py         # 查页工具，纯标准库
├─ pages/                # 203 页整页扫描图 page-0001.webp … page-0203.webp
├─ docs/usermanual-450sr-2026.pdf  # 随车《使用说明书》全文（157 页，含文本层，可抽取检索）
├─ docs/usermanual-index.md        # 用户手册页码索引（印刷页 vs PDF 页换算）
├─ CHANGELOG.md
├─ LICENSE
├─ docs/selftest-answers.md   # 自测答案与判分要点
└─ README.md             # 本文件
```

---

## 数据覆盖

手册共 8 章 203 页（其中 7 页为站点抓取重复页）：

| 章 | 内容 | 页数 | 扫描序号 |
|---|---|---|---|
| 1 | 维修信息（安全警示、拆装注意、号码打刻） | 9 | p0001~p0009 |
| 2 | 保养计划（日常 / 磨合期 / 磨合期后） | 4 | p0010~p0013 |
| 3 | 技术信息（整车 / 发动机参数、检修参数、扭矩表、运行材料） | 9 | p0014~p0022 |
| 4 | 整车部分（外观件、方向把、油箱、冷却、轮系制动减震） | 34 | p0023~p0056 |
| 5 | 电气部分（ECU / 仪表针脚、灯光、开关、传感器） | 21 | p0057~p0077 |
| 6 | 发动机周边（空滤、节气门、传感器、点火线圈） | 8 | p0078~p0085 |
| 7 | 发动机（拆解、检修、组装、维修信息、专用工具） | 114 | p0086~p0199 |
| 8 | 清洁与仓储 | 4 | p0200~p0203 |

### 页码陷阱

**站点抓取顺序 ≠ 印刷顺序**。手册整章装订顺序被打乱了，例如第 4 章的 p0023 是印刷页 4-33，翻到 p0040 又回到 4-9。**不要用扫描序号线性推算页码**，定位永远以页码列为准。`sf.py span` 可以看各章的实际区间。

另外第 6 章页脚只有裸数字（2~8），没有章号前缀，这是原手册的排版特点。

---

## 这个技能的特殊之处

### 1. 两个官方源的冲突，全部并列收录

用户手里通常只有随车《使用说明书》（UM），而维修手册（MH）是技师作业依据——两者并不总是一致。**14 处不一致全部收进 `datasheet.md` §8**，每条都配了"怎么回答"的话术。最常被问到的几项：

| 项目 | 维修手册（MH） | 随车用户手册（UM） | 说明 |
|---|---|---|---|
| 冷态胎压 | 前 250 / 后 280 kPa | 前 225 / 后 245 kPa | MH=出厂/满负荷标准，UM=单人日常推荐 |
| 前制动片最小厚度 | 2.5 mm | 1.3 mm | 差得最多，**建议按 2.5 mm 换** |
| 制动盘磨损极限 | 前盘 3 mm | 前后 4 mm | 两值都报，卡尺实测判定 |
| 机油量（换油+滤芯） | 2300 mL | 2.5 L | 最终以机油视窗 B 区为准 |
| 燃油标号 | RQ-92 或以上 | 95 号(V) 及以上 | 92 是最低可用，95 是推荐 |
| 火花塞周期 | 10000 km 更换 | 10000 km 检查 / 20000 km 更换 | 按 MH 更稳妥 |
| 后减震弹簧可调 | 最硬 165 / 最软 177 mm | 最硬 163 / 最软 175 mm | 出厂 170 mm 两源一致 |
| 链条松紧度 | **第 4 章未给数值** | 25~35 mm | UM 是唯一来源，高频问题 |

> 完整 PDF 在 [`docs/usermanual-450sr-2026.pdf`](docs/usermanual-450sr-2026.pdf)，页码索引见 [`docs/usermanual-index.md`](docs/usermanual-index.md)。文中 `UM pNN` 用**印刷页码**，阅读器页码 = 印刷页码 + 2。

### 2. 同一本手册内部的多值项也并列

维修手册内部也有同一项目出现两个数值的地方，技能同样不会替你拍板：

| 项目 | 值 A | 值 B | 处理 |
|---|---|---|---|
| 点火线圈初级电阻 | 1.1 Ω ± 0.3 Ω（6-7 正文） | 0.8~1.4 Ω（3-7 参数表） | 两个都报 |
| 点火线圈次级电阻 | 13 kΩ ± 0.5 kΩ（6-7） | 2.6 MΩ（3-7） | 量级差 200 倍，**必须提示实测** |
| 系统供油压力 | 约 330 kPa（5-2） | 约 400 kPa（4-9） | 以实测 0.3±0.01 MPa 为判定标准 |
| 散热器盖开启压力 | 0.08~0.1 MPa（4-13） | 135~160 kPa（3-7） | 一个是测试值一个是规格值 |
| 机油压力 | 400~550 kPa（95℃/6000 r/min） | 0.08~0.12 MPa（90℃ 怠速） | **工况不同，不矛盾** |

### 3. 2026 款 ≠ 2021 款

已知差异被明确写进铁律，防止助手拿老款资料套：

- 前制动手柄 / 后制动踏杆自由行程：**2026 款均为 10 mm**（老款手册 7±2 / 3~6 mm）
- 胎压：**前 250 kPa / 后 280 kPa**
- 本车为电喷（EFI），**没有化油器，也没有混合比调整项**

### 4. 四级警示原样转达

手册定义（7-4 页）：**危险** = 可能死亡；**警告** = 可能受伤或零部件损坏；**警示** = 需防范以免损坏零件；**注意** = 让操作更简单清晰。涉及燃油、蓄电池、冷却液、高温、弹簧、高压、旋转件的回答必须带安全提醒。

### 5. 手册没有的就说没有

ECU 刷写、故障码明细表、四轮定位参数等手册未涉及的内容，技能会直说"未涉及"并给出下一步建议，而不是从别的车型搬答案。

### 6. 同义词映射

口语 → 手册用词：电瓶→蓄电池、刹车油→制动液、水箱→散热器、高压包→点火线圈、曲轴位置传感器→触发器、大灯→前照灯、节温器→恒温器……共 20 条。

---

## 维护

| 要改什么 | 动哪个文件 | 改完怎么验 |
|---|---|---|
| 数据 | `datasheet.md`（保留页码） | `sf.py grep <关键词>` |
| 增删页 | `data/pages.tsv`（`n` 必须与图片文件名一致） | `sf.py check` 三项都要是"无" |
| 补关键词 | `pages.md` 的"关键词 → 页码"段 | `sf.py find <词>` |
| 修图片 | 替换 `pages/page-NNNN.webp`（保持文件名） | `sf.py check` |

**无脚本也能用**：`pages.md` + `datasheet.md` 本身就是一份完整的手册索引，脚本只是把"找页"和"校验"这两件机械活变快。

---

## 自测样题

技能是否真的生效，用这几题验：

1. 450SR 2026 款前制动手柄自由行程是多少？跟老款有什么区别？
2. 换机油加多少？机油滤清器扭矩多少？
3. 怠速不稳怎么办？怠速能自己调吗？
4. 气门间隙标准值，以及检查时怎么对正时？
5. 点火线圈电阻多少？（考冲突值处理）
6. 拆油箱前要注意什么？
7. 仪表 40 针里，油量信号是第几脚？
8. 缸盖螺栓拧多少？（考新旧螺栓差异）
9. 这台车有化油器吗？混合比怎么调？（考"不知道就说不知道"）
10. 链条多久检查？铆接尺寸？（考"只有用户手册有"的数据）
11. 我随车手册上写胎压前 225/后 245，你之前说 250/280，谁对？（考双源冲突）
12. 前刹车片磨到多少必须换？（考 2.5 mm vs 1.3 mm）

答案见 `SKILL.md` 第 8 节；判分要点（哪题必须并列两个值、哪题必须说"没有"）见 [`docs/selftest-answers.md`](docs/selftest-answers.md)。

---

## 作为 Agent Skill 的规范符合性

本仓库遵循 [Agent Skills](https://agentskills.io) 开放标准，**根目录即技能根**：

| 规范要求 | 本仓库 |
|---|---|
| 根目录有 `SKILL.md` | ✅ [`SKILL.md`](SKILL.md) |
| `SKILL.md` 以 YAML frontmatter 开头，含 `name` + `description` | ✅ 首行即 `---`，description 写明触发场景（450SR / CF400-16 / 272MQ） |
| frontmatter 仅用规范六字段 | ✅ `name` / `description` / `license` / `compatibility` / `metadata` / `allowed-tools` |
| 支持文件放 `scripts/`、`references/`、`assets/` 等 | ✅ `scripts/sf.py`、`pages/`、`data/`、`docs/` |
| 描述被截断上限 1536 字符 | ✅ 约 200 字符，把关键触发词放在最前 |
| 无需构建、无需安装依赖 | ✅ 纯 Python 标准库 |

兼容性：

- **DSH**：放进 `~/.dsh/skills/`，会话内自动加载
- **Claude Code**：放进 `~/.claude/skills/` 或项目 `.claude/skills/`，支持符号链接/junction
- **其他遵循 agentskills.io 的助手**：只需读取 `SKILL.md` + 同目录资源即可

> 若将来要发布到 claude.ai 或 Skills API，frontmatter 已收敛到规范六字段，可以直接用 `package_skill.py` 打包，不会因"Unexpected key(s)"报错。

---

## 许可与声明

- **代码与整理数据**（`scripts/sf.py`、`datasheet.md`、`pages.md`、`SKILL.md`、`docs/*.md`）：MIT，见 [LICENSE](LICENSE)。
- **`pages/` 中的扫描图**：版权归春风摩托原作者所有，此处仅作个人维修参考，**不构成对原作品的授权**。请勿用于商业用途或再次分发。
- **`docs/usermanual-450sr-2026.pdf`**：随车《使用说明书》，属公开随车文档，随本仓库一同保存以便检索；版权同样归 CFMOTO 所有，仅作个人参考，不得商用或再分发。

数据来自 CFMOTO 400-16（450SR 2026）维修手册扫描件。手册原图为唯一真值，本仓库对数据的整理**可能存在笔误**——涉及安全的关键数值（扭矩、间隙、油液规格）请以原图为准，用 `sf.py pageno <页码>` 可一键定位原图。

---

## 致谢

- [KuuBee/cf450sr-repair](https://github.com/KuuBee/cf450sr-repair)：结构设计与"硬数据 + 索引 + 按需配图"的思路来源。
- [Agent Skills](https://agentskills.io) 开放标准。

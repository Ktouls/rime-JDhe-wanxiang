# 简单鹤·万象（rime-JDhe-wanxiang）

在 [简单鹤](https://github.com/Ktouls/rime-JDhe-mobile) 方案基础上，融合 [万象](https://github.com/amzxyz/rime-wanxiang-data) 词库的中文输入方案。

**以简单鹤为主**：简单鹤原有的词条、编码、候选顺序原样保留；万象词库只作为补充候选，排在简单鹤原词之后。

### 方案亮点（速览）

- **候选更丰富**：补充约 **288 万**词（万象 48GB 语料 + 雾凇拼音 + 小鹤音形热词），按简单鹤编码规则自动生成；原词优先、补充词排后，不干扰原有候选
- **下一词预测**：上屏一个词自动弹出预测的下一词，可连续预测；三档开关（关闭/上下文调频/弹出预测，默认弹出）
- **整句智能**：挂 48GB 万象语法模型，整句更合理；模型 366MB 不随包，需在 Release 单独下载放到 Rime 根目录（不装不影响其它功能）
- **English 方案**：连写英文自动切分（`helloworld` → `hello world`）+ 词组间自动空格
- **中英混输**：中文方案里直接打英文（≥4 字母或含大写）即出英文候选并带补充码
- **分词键**：Shift 插 `'` 分段，整句里打简码不乱蹦
- **自动更新**：每天自动跟随万象上游更新词库

打法与简单鹤完全一致，老用户零学习成本。详见下文各节。

## 为什么做这个

纯 Rime 的简单鹤方案只能打出词库里已有的词，遇到词库外的词语（新词、专有名词、长尾表达）时候选很少。万象词库基于 48GB 语料构建，覆盖面广、词频质量好。本方案把万象词库中简单鹤没有的词，按简单鹤的编码规则自动生成编码后补充进来，让候选更丰富——**开箱即用**。

## 特点

- 简单鹤原方案完整保留：字词避重、简词、魔然 Lua、拆分注释、拼音/部件反查、整句等全部原样
- 补充约 **288 万**词条（万象：基础词库/地名/名人/化学/医学/动植物/诗词等；雾凇拼音 rime-ice：基础/扩展/腾讯词向量等；小鹤音形：搜狗热词）
- 补充词编码由简单鹤单字主码按规则自动生成，与简单鹤编码风格一致
- **补充词独立翻译器（`jde_extra`，initial_quality=0.1）**：候选顺序为「简单鹤原词 → 整句补全 → 补充词」，补充词不干扰原方案
- 简单鹤原词库词条带权重 `1`，确保 by_weight 排序时永远优先于补充词（负权重）
- 去重：简单鹤已有的词、以及缺字的词不重复补充（约 2260 个含生僻字的词跳过）

## 编码规则（补充词）

与简单鹤 encoder 规则一致：

- 二字词：首字前 2 码 + 次字前 2 码
- 三字词：各字首码
- 四字词：各字首码
- 五字及以上：前 3 字首码 + 末字首码

## 词库构成

| 词库 | 说明 |
|---|---|
| `cn_dicts/jde/jde`、`jde_ext`、`my_user` | 简单鹤原有词库（原样保留，约 19.9 万词条） |
| `cn_dicts/wanxiang/wanxiang_a` | 补充词库 a 档（词频 ≥1000，约 17 万） |
| `cn_dicts/wanxiang/wanxiang_b` | 补充词库 b 档（词频 300-999，约 60 万） |
| `cn_dicts/wanxiang/wanxiang_c` | 补充词库 c 档（词频 100-299，约 122 万） |
| `cn_dicts/wanxiang/wanxiang_d` | 补充词库 d 档（词频 <100，约 89 万） |
| `jde_extra.dict.yaml` / `jde_extra.schema.yaml` | 补充词独立翻译器入口（import 上面四档，低 quality 挂在 jde 方案末尾） |
| `cn_dicts/wanxiang/wanxiang_extra` | 备用壳（当前 `jde_fixed` 直接导入 a/b/c/d，避免两层嵌套 import） |

补充词库由 `build_wanxiang_jde.py` 生成：解析简单鹤单字主码 → 遍历万象词库去重/缺字过滤 → 按规则生成编码 → 权重 = 词频 − 10,000,000。

> **部署提示**：Rime 客户端（如小狐狸）按文件时间戳判断是否重编词库。用 zip 解压时源文件时间戳可能比旧 `build/` 产物还早，导致不重新编译。更新词库后请确保 `build/` 里的旧产物被删除（或在客户端点「重新部署」强制重编），否则补充词不会生效。

## 英文输入（English 方案）

仓库内置独立英文方案 **English**（`english.schema.yaml` + `english.dict.yaml`，74 万词，来源 [rime-easy-en](https://github.com/BlindingDark/rime-easy-en)）。

- 部署后在方案选单选择「English」即可当英文键盘用
- 输入字母出英文单词候选（前缀补全），例如打 `hel` 出 `hello`
- **连写自动切分**：打 `helloworld` 直接给出 `hello world` 候选；连续输入时词组间自动补空格。由 `lua/english_split.lua`（词频 DP 分词）+ `lua/english_spacing.lua`（前导空格）+ `lua/en_freq.lua`（从词库提取的常用词频表）实现，无需外部分词库。开关 `english_split` 可关。
- 词库由自动更新每天从上游重新生成

说明：简单鹤是小鹤双拼+字根的音形方案，中文整句里混入英文单词会与编码冲突，所以英文用独立的 English 方案；简单鹤方案内另通过 `melt_eng` 提供受控的中英混输（≥4 字母或含大写才触发）。

## 自动跟随万象更新

中文补充词数据源三个：万象 [amzxyz/rime-wanxiang-data](https://github.com/amzxyz/rime-wanxiang-data)、雾凇拼音 [iDvel/rime-ice](https://github.com/iDvel/rime-ice)、小鹤音形 [boomker/Rime-flyhe-dict](https://github.com/boomker/Rime-flyhe-dict)（仅取搜狗热词，长尾/股票不纳入）。
英文词库 [BlindingDark/rime-easy-en](https://github.com/BlindingDark/rime-easy-en)（74 万词，大语料词频排序）+ 精选专有名词表（`tools/proper_nouns.txt`，GitHub/ChatGPT/Gemini 等品牌/IT 词）。**自动更新直接跟踪这三个官方仓库**，不依赖任何 fork 镜像。

本仓库内置 GitHub Actions（`.github/workflows/update-wanxiang.yml`）：

- **每天北京时间 04:00** 自动拉取上游最新词库，重新生成 `wanxiang_a/b` 补充词库，有变化就自动提交
- 也可在仓库 **Actions 页面手动触发**（Run workflow），可选强制提交
- 上游词库更新后，无需手动操作，仓库会自动跟上

> 若想立即同步一次，进入 Actions → 「自动跟随万象词库更新」→ Run workflow。

## 整句智能（语法模型）

主方案已挂上**万象语法模型**（48GB 语料训练），打整句时自动启用智能候选，并可用简单鹤字根在整句中筛字——**不用切换方案**，打单字/词仍是原来的简单鹤打法。

> ⚠️ **模型文件较大（366MB），不放在 zip 里**，已在 [Release 页面](https://github.com/Ktouls/rime-JDhe-wanxiang/releases/tag/v9.3) 单独提供：`wanxiang-lts-zh-hans.gram`。下载后放到 Rime 用户目录根目录，重新部署即可启用整句智能。
>
> 文件名必须是 `wanxiang-lts-zh-hans.gram`。没有这个模型不影响其它功能，只是整句不那么智能。

## 上下文预测（下一词联想）

主方案集成万象 v18.4.0 的 `user_predict` 组件，提供三种模式（方案开关里切换，默认「弹出预测」）：

- **弹出预测**：上屏一个词后，候选栏自动弹出预测的下一词（基于你自己上屏历史的 1-Gram/2-Gram 学习），选词后继续预测，显著提升连打速度。
- **上下文调频**：只把你打过、候选里已有的词按上下文习惯提前，不弹出新候选。
- **关闭预测**：不启用。

预测库（`predict.userdb`）是学习型的：先正常上屏几次，它记住接续关系后才会冒出联想词。空格键行为：手机联想栏按空格输入空格（可在 `user_predict` 配置里改）。


## 安装

1. 把本仓库全部文件放进 Rime 用户目录（如 Android 上小狐狸、同文、仓、CyIME 等的 rime 目录）
2. 重新部署（编译词库；因词库较大，手机端首次部署可能需要几十秒到数分钟）
3. 方案选单选择「**简单鹤·万象**」

> 本方案与 `schema_id: jde` 的简单鹤方案共用，装本方案即覆盖原简单鹤方案。

## 来源与协议

- 简单鹤：<https://github.com/Ktouls/rime-JDhe-mobile>（上游 [rimeinn/rime-JDhe](https://github.com/rimeinn/rime-JDhe)，GPL-3.0，码表作者「简单」）
- 万象词库：<https://github.com/amzxyz/rime-wanxiang-data>（词库协议见其仓库 LICENSE）

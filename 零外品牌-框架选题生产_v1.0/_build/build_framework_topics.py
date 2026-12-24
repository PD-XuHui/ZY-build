#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build 零外DD · 框架选题生产 v1.0.

Sources:
  零外品牌-人货场工作SOP_v0.1/人货场工作总框架.html (12 blocks / 3 links / 1 loop)
  零外品牌-DD素材内容体系_v0.1/01-内容定位与三条内容线.md, 02-母题库_v0.1.md,
  03-脚本模板与钩子库.md, 06-创始人IP内容线_v0.2.md
  plus 06-零外落地事实与红线.md for facts.
"""
from __future__ import annotations

import csv
import html
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent

TOPICS = [
    {
        "id": "X01", "title": "我不是配方师，为什么敢做这盒面膜？",
        "hook": "我不是配方师。这盒面膜，我为什么敢做？",
        "line": "A轨 · 这次我为什么说不",
        "node": "人-02 谁在讲 × 货-01 卖什么",
        "status": "可排", "group": "ready",
        "question": "你又不是配方师，凭什么做面膜？",
        "judgment": "我不是配方师。零外没有自有工厂；这盒由广东伊美生物科技有限公司（清远）ODM 生产。产品定义、验收、说出去的话，归品牌负责。",
        "evidence": "06 已核：创始人不是医生/配方师/科学家；ODM 广东伊美（清远）；无自有工厂；品牌对产品定义与验收负责",
        "why": "回答“你懂什么”，不靠头衔。先承认不是配方师，再讲清品牌负责什么。这是“谁在讲”的第一块牌。",
        "gap": "",
        "avoid": "不说“自研 / 自有工厂 / 研发团队”；不提“十年渠道”；不称医生、配方师、科学家。",
    },
    {
        "id": "X02", "title": "这盒面膜，我劝这3种人先别买",
        "hook": "这盒面膜，我劝这3种人先别买。",
        "line": "A轨 · 这次我为什么说不",
        "node": "人-01 谁在看 × 货-02 凭什么信",
        "status": "可排", "group": "ready",
        "question": "我适合用这盒面膜吗？",
        "judgment": "三种人先别买：想靠一片解决所有皮肤问题的；对香味很介意的；希望一敷就马上看见变化的。",
        "evidence": "06 已核：备案六项；成分含白花春黄菊花油、雪松木油；没有见效时点承诺；个体差异",
        "why": "从“谁在看”长出来：不扩人群，先劝退错的人，留下能接受真实边界的人。",
        "gap": "",
        "avoid": "不把“敏感肌 / 修护 / 急救”等词说进来；不把备案六项扩写；不承诺时点；不嘲笑想变好的人。",
    },
    {
        "id": "X03", "title": "我的视频里，为什么没有“前后对比”？",
        "hook": "我的视频里，没有“前后对比”。以后也不会有。",
        "line": "A轨 · 这次我为什么说不",
        "node": "人-03 凭什么信 × 场-01 在哪看见",
        "status": "可排", "group": "ready",
        "question": "别人都放前后对比，你为什么不放？",
        "judgment": "一张前后对比，证明不了你用了会怎样。每个人皮肤不同、环境不同；我不做效果保证，只把备案六项和成分表摊开。",
        "evidence": "06 已核：不做前后对比 / 效果保证；备案六项；个体差异",
        "why": "别人用“对比”抢信任，我们用“不做对比”建立另一套信任：把证据摆出来，把结果留给你自己说。",
        "gap": "",
        "avoid": "不做前后对比、不承诺效果、不把别人的体验当你的保证；不使用未授权的人脸。",
    },
    {
        "id": "X04", "title": "收到货，先别急着用。先对这三处。",
        "hook": "收到货，先别急着用。先对这三处。",
        "line": "B轨 · 把背面摊开",
        "node": "场-03 在哪买 × 货-02 凭什么信",
        "status": "可排", "group": "ready",
        "question": "怎么知道收到的和直播间看到的是同一盒？",
        "judgment": "先对产品名称、备案号、生产企业；和包装 / 页面 / 直播对得上，再用。对不上，先别用，回来问我。",
        "evidence": "06 已核：产品名 零外舒缓保湿面膜；备案号 粤G妆网备字2026255966；生产企业 广东伊美生物科技有限公司（清远）",
        "why": "把“在哪买”延伸成买后的第一步：收到先核对；把交易信任变成可见动作。",
        "gap": "",
        "avoid": "不承诺未核的退换 / 赔付；对不上时只让用户先别用、先核实，不甩锅。",
    },
    {
        "id": "X05", "title": "第一次来？30秒带你看完一盒面膜的背面",
        "hook": "第一次来？30秒，带你看完这盒面膜的背面。",
        "line": "B轨 · 把背面摊开",
        "node": "场-01 在哪看见 × 货-02 凭什么信",
        "status": "可排", "group": "ready",
        "question": "第一次刷到你，我该先看什么？",
        "judgment": "看四行：产品全名 + 备案号；备案原文六项；成分表（第一位、第7/8位、精油等）；生产企业。",
        "evidence": "06 已核：产品名 / 备案号 / 六项 / 成分表 / 生产企业（第一行、7/8位、精油见已写脚本）",
        "why": "场-01 的置顶导览：把已经写过的证据串成一张“先看这条”的入口，给新顾客、也当账号置顶。",
        "gap": "",
        "avoid": "不发明包装上没有的字；六项照原文；这是导览，不是新证据。",
    },
    {
        "id": "X06", "title": "我不会拿一条好评，当1000个人的效果",
        "hook": "我不会拿一条好评，当1000个人的效果。",
        "line": "A轨 · 这次我为什么说不",
        "node": "人-03 凭什么信 × 人-04 谁留下",
        "status": "可排", "group": "ready",
        "question": "好评这么多，我用了也会一样吗？",
        "judgment": "一条好评只说明那一个人觉得好；不能代表你。个体差异；备案只写六项；我不会拿个例当保证。",
        "evidence": "06 已核：不编用户评价；不能用一条好评推导普遍效果；备案六项",
        "why": "接住“别人说好，我用了也会好吗”；不拿个例当承诺，也保护真实好评。",
        "gap": "",
        "avoid": "不用单个好评推导普遍效果；不编评价；不对个别用户说“你也会一样”。",
    },
    {
        "id": "X07", "title": "膜布厚不厚、精华多不多？我不说，你自己看",
        "hook": "膜布厚不厚、精华多不多？我不说，你自己看。",
        "line": "B轨 · 把背面摊开",
        "node": "货-01 卖什么 × 评论区问我",
        "status": "可排", "group": "ready",
        "question": "膜布厚不厚？精华多不多？",
        "judgment": "不靠形容词：实物摊开、镜头给近景；不跟别家比、不说“最”。",
        "evidence": "实物展示：膜布、袋内液体；06 已核：不夸大、不用绝对化",
        "why": "评论池里的真实问题。用实物演示替代形容词，镜头本身就是证据。",
        "gap": "需拍实物；不配比较级字幕",
        "avoid": "不跟别家比、不说“最 / 最多 / 最好”；只展示实物，不把显示效果当功效。",
    },
    {
        "id": "X08", "title": "我为什么不在视频里教你护肤？",
        "hook": "我为什么不在视频里教你护肤？",
        "line": "A轨 · 这次我为什么说不",
        "node": "人-02 谁在讲 × 场-01 在哪看见",
        "status": "可排", "group": "ready",
        "question": "你怎么不教点护肤知识？",
        "judgment": "我不是医生，也不是配方师；不装专家。我只讲我能核对的：包装、备案、成分、生产企业。",
        "evidence": "06 已核：创始人不是医生 / 配方师 / 科学家；不装专家；只说可核对的",
        "why": "说清“谁在讲”的边界：不装作什么都懂，账号的可信度来自不越界。",
        "gap": "",
        "avoid": "不贬低其他认真做护肤的人；不假装专家；不把“不教护肤”说成“护肤没用”。",
    },
    {
        "id": "X09", "title": "这盒面膜，我劝你别一次囤",
        "hook": "这盒面膜，我劝你别一次囤。",
        "line": "A轨 · 这次我为什么说不",
        "node": "人-04 谁留下 × 场-02 在哪相信",
        "status": "可排", "group": "ready",
        "question": "多买是不是更划算？",
        "judgment": "先按包装用法用，先看合不合适；每个人的皮肤状态不一样；我不劝你多买。",
        "evidence": "06 已核：按包装用法；个体差异；不承诺效果",
        "why": "从“谁留下”反推：不靠多买，靠合适。它也是“不催单”的另一个说法。",
        "gap": "",
        "avoid": "不报价、不比价；不劝复购；只说按包装用法、个体差异。",
    },
    {
        "id": "X10", "title": "出了问题，你找零外，还是找工厂？",
        "hook": "出了问题，你找零外，还是找工厂？",
        "line": "A轨 · 这次我为什么说不",
        "node": "人-02 谁在讲 × 货-02 凭什么信 × 场-03 在哪买",
        "status": "可排", "group": "ready",
        "question": "出了事谁负责？",
        "judgment": "生产企业在盒子上写着，但品牌不能只挂个名字；产品定义、验收、说出去的话由零外负责。",
        "evidence": "06 已核：品牌对产品定义与验收负责；生产企业 广东伊美（清远）；无自有工厂",
        "why": "把“为什么信”翻译成出事时你会问的那句话。比再念一遍“没有工厂”更靠近人。",
        "gap": "",
        "avoid": "不承诺具体退换 / 赔付 / 时效；只说 06 已核的“品牌对产品定义与验收负责”。",
    },
    {
        "id": "X11", "title": "开播前30分钟，我只做这几件事",
        "hook": "开播前30分钟，我只做这几件事。",
        "line": "人物层 · 创始人今天在干嘛",
        "node": "场-02 在哪相信 × 人-02 谁在讲",
        "status": "可排", "group": "ready",
        "question": "老板每天到底在干嘛？",
        "judgment": "不摆拍，拍开播前的真事：摆盒、对光、对当天要读的字。",
        "evidence": "需真实现场拍摄；不写台词，不摆拍",
        "why": "人物层的固定栏目：让“人”出现在场里，而不是只在口播里。",
        "gap": "需真实场景拍摄（不写台词）",
        "avoid": "不摆拍、不编台词；只拍真实场景；直播时间 / 场地以实际为准。",
    },
    {
        "id": "X12", "title": "28ml×10片，28ml到底指什么？",
        "hook": "包装上写“28ml×10片”。28ml，到底指什么？",
        "line": "B轨 · 把背面摊开",
        "node": "货-01 卖什么 × 场-02 在哪相信",
        "status": "待核包装", "group": "wait",
        "question": "28ml 是每片净含量吗？",
        "judgment": "包装写的是“28ml×10片”。28ml 到底指什么，要按包装 / 备案原文读，不能直接说每片净含量 28ml。",
        "evidence": "06：规格 28ml×10片；28ml 是精华液规格的说法需按包装/备案原文；不得说每片净含量28ml",
        "why": "货-01 规格的最常见误读；一旦说错就是虚假标注。",
        "gap": "包装原文未核；核完再写",
        "avoid": "不把28ml说成每片净含量；照包装原文；不确定就停。",
    },
    {
        "id": "X13", "title": "敷完面膜要不要洗？先看包装这一行",
        "hook": "敷完面膜要不要洗？别听我的，先看包装这一行。",
        "line": "B轨 · 把背面摊开",
        "node": "货-01 卖什么 × 场-02 在哪相信",
        "status": "待核包装", "group": "wait",
        "question": "敷完面膜到底要不要洗？",
        "judgment": "按包装上的用法说明回答；不靠主播的习惯，也不靠网上传言。",
        "evidence": "包装用法说明（待核）",
        "why": "评论池高频问题；答案在包装，不在评论区经验里。",
        "gap": "包装用法原文未核",
        "avoid": "不凭经验答“洗 / 不洗”；照包装用法；不编频次、时长。",
    },
    {
        "id": "X14", "title": "干皮可以天天敷吗？包装比我会答",
        "hook": "干皮可以天天敷吗？这个问题，包装比我会答。",
        "line": "B轨 · 把背面摊开",
        "node": "货-01 卖什么 × 场-02 在哪相信",
        "status": "待核包装", "group": "wait",
        "question": "干皮，面膜可以天天用吗？",
        "judgment": "按包装用法；不编频次、时长。",
        "evidence": "包装用法说明（待核）",
        "why": "评论池高频问题；多一个字，就可能变成用法建议。",
        "gap": "包装用法原文未核；不得编频次 / 时长",
        "avoid": "不编频次、时长；不承诺效果；照包装原文。",
    },
    {
        "id": "X15", "title": "这盒面膜的钱，到底花在哪？",
        "hook": "这盒面膜的钱，到底花在哪？没算清的，我不报数。",
        "line": "人物层 · 做品牌后才明白的账",
        "node": "货-04 算不算得过账",
        "status": "待财务", "group": "wait",
        "question": "一盒面膜的钱，都花哪儿了？",
        "judgment": "不报未核成本。先讲逻辑：一盒的钱不只算料体，还看包装、履约、平台、退款、售后、人工；数字要财务确认。",
        "evidence": "06：部分成本为口述 / 查得、未经财务确认；完整成本缺",
        "why": "货-04 的账本来是内部工作；只有财务确认，才可能变成《做品牌后才明白的账》。",
        "gap": "财务完整成本 + 可公开口径",
        "avoid": "不报未核数字；不把口述成本当财务口径；只讲逻辑时也要标明“还没算清”。",
    },
    {
        "id": "X16", "title": "为什么叫“零外”？",
        "hook": "“零外”这个名字，到底什么意思？",
        "line": "人物层 · 我和零外",
        "node": "人-02 谁在讲",
        "status": "待访谈", "group": "wait",
        "question": "零外是什么意思？",
        "judgment": "「向外归零，向内新生」是官方主张；但为什么起这个名字，要老板本人讲。",
        "evidence": "06：官方主张可原样引用；不能把“零外在压力”当官方释义；起名起点待访谈",
        "why": "《我和零外》的入口；先有本人真实起点，再拍。",
        "gap": "创始人访谈：起名起点 / 当时场景",
        "avoid": "不把官方主张当起名故事；不编年份、场景。",
    },
    {
        "id": "X17", "title": "当年没人告诉我：做渠道，第一课是看背面",
        "hook": "做了美妆渠道我才知道：正面是给顾客看的，背面才是给做事的人看的。",
        "line": "人物层 · 当年没人告诉我",
        "node": "人-02 谁在讲",
        "status": "待访谈", "group": "wait",
        "question": "你做过美妆渠道，学到的最重要一件事？",
        "judgment": "看货先看包装背面；但要有真实案例。暂不写死。",
        "evidence": "待：10 年美妆渠道本人确认 + 时间线证据 + 1 个具体案例",
        "why": "栏目《当年没人告诉我》的头号候选；没有事实卡就不能拍。",
        "gap": "本人确认 + 时间线 / 案例 / 证据",
        "avoid": "未确认前不能说“十年渠道”；不编经历。",
    },
    {
        "id": "X18", "title": "我为什么先只做这一盒面膜？",
        "hook": "别人问我为什么不做水乳，先只做这一盒面膜？",
        "line": "A轨 · 这次我为什么说不",
        "node": "人-02 谁在讲",
        "status": "待访谈", "group": "wait",
        "question": "为什么不做水乳，先只做这一盒？",
        "judgment": "需要创始人真实决策；不能替他说“专注”。",
        "evidence": "无：待事实卡",
        "why": "S-06 一直是待事实卡；它其实最能讲“取与舍”的人。",
        "gap": "创始人访谈：真实决策与代价",
        "avoid": "不编“专注一个 SKU”的动机。",
    },
    {
        "id": "X19", "title": "我从渠道出来，为什么自己做品牌？",
        "hook": "我从渠道出来，为什么自己做品牌？",
        "line": "人物层 · 我和零外",
        "node": "人-02 谁在讲",
        "status": "待访谈", "group": "wait",
        "question": "渠道做得好好的，为什么自己出来做品牌？",
        "judgment": "真实起点：年份、场景、代价；不能编。",
        "evidence": "待创始人访谈 + 可公开证据",
        "why": "《我和零外》的起点故事；也是人物层置顶候选。",
        "gap": "90 分钟访谈；不先给台词",
        "avoid": "不编起点、不卖惨；不编辞职故事。",
    },
    {
        "id": "X20", "title": "30天，15条视频，7单：这笔账我摊开给你看",
        "hook": "30天，15条视频，7单。这笔账，我摊开给你看。",
        "line": "人物层 · 做品牌后才明白的账",
        "node": "场-04 在哪放大 × 人-02 谁在讲",
        "status": "待授权", "group": "wait",
        "question": "投流到底花了多少，赚了吗？",
        "judgment": "只算创始人账号的 15 条视频：30 天消耗 ¥568.63、7 单、GMV ¥329.30、整体 ROI 0.58。不能拿全账户 / 官方号混算。",
        "evidence": "12-24 00:20 千川快照；30 天 2026-11-24 → 12-23；15 条视频",
        "why": "场-04 的数据能变成最强的“老板认账”故事；但先本人同意公开、并带上统计范围。",
        "gap": "本人同意公开 + 数据口径复核",
        "avoid": "只算创始人账号 15 条视频，不外推全账户；ROI 不是利润；7 单样本小；需本人同意。",
    },
    {
        "id": "X21", "title": "一个用了没感觉的人，后来怎么样了？",
        "hook": "一个用了没感觉的人，后来怎么样了？",
        "line": "人物层 · 用户给我上的一课",
        "node": "人-04 谁留下",
        "status": "待回访", "group": "wait",
        "question": "用了没感觉的人，后来呢？",
        "judgment": "先回访 3–5 位买家，拿真实原话；没有就不写。",
        "evidence": "待：回访 / 授权",
        "why": "人-04 的缺口；不能编用户故事。",
        "gap": "回访 3–5 位买家（脱敏 / 授权）",
        "avoid": "不编用户故事；需授权 / 脱敏。",
    },
    {
        "id": "X22", "title": "买过的人，为什么还会回来？",
        "hook": "买过的人，为什么还会回来？",
        "line": "人物层 · 用户给我上的一课",
        "node": "人-04 谁留下",
        "status": "待回访", "group": "wait",
        "question": "复购的人，为什么回来？",
        "judgment": "先有 90 天复购数据 / 回访，才知道答案；现在不知道。",
        "evidence": "待：复购数据 / 回访",
        "why": "留存是“谁留下”的主问题；没数据不出稿。",
        "gap": "90 天复购 / 3–5 位买家回访",
        "avoid": "没有复购数据就答不了；不编。",
    },
    {
        "id": "X23", "title": "评论区最常问的三个问题，我一次答",
        "hook": "评论区最常问的三个问题，我一次答。",
        "line": "问答线 · 评论区问我",
        "node": "场-02 在哪相信 × 评论问题池",
        "status": "待评论整理", "group": "wait",
        "question": "评论区问得最多的是什么？",
        "judgment": "先把 307 条可见评论按问题归类，照着用户原话回答；不编问题。",
        "evidence": "评论问题池 + 307 条可见评论（待整理）",
        "why": "场-02 的切片来源；比另起新题更贴近真实买家。",
        "gap": "评论导出 / 归类；平台评论尚未接入数据中台",
        "avoid": "不编评论；引用要脱敏；不把未整理的数据当结论。",
    },
]

MATRIX = [
    ("人-01", "谁在看", "“我是需要这盒面膜的人吗？”", ["X02"],
     "缺 3–5 位买家回访；只出自我筛查/劝退题，不编人群场景"),
    ("人-02", "谁在讲", "“为什么是你讲？”", ["X01", "X08", "X10", "X11", "X16", "X17", "X18", "X19", "X20"],
     "本批最大出题区；不能编经历；待访问题先占位"),
    ("人-03", "凭什么信", "“凭什么信你？”", ["X03", "X06"],
     "用“证据的边界”“个例的边界”出声，不用好评代替证明"),
    ("人-04", "谁留下", "“用过的人会回来吗？”", ["X09", "X21", "X22"],
     "缺回访；先出立场题，回访题待补"),
    ("货-01", "卖什么", "“它是什么、怎么用？”", ["X07", "X12", "X13", "X14"],
     "实物可拍；规格 / 用法全部等包装原文"),
    ("货-02", "凭什么信", "“证据在哪？”", ["X02", "X04", "X05", "X06"],
     "备案号、六项原文、成分表、生产企业——只读已核"),
    ("货-03", "值不值", "“值不值这个价？”", [],
     "停：29.9/12 与 35.9/15 倒挂未裁决；不出题"),
    ("货-04", "算不算得过账", "“一盒的钱花在哪？”", ["X15"],
     "只有财务确认后，才可做人物层《做品牌后才明白的账》"),
    ("场-01", "在哪看见", "“为什么在这里这样讲？”", ["X03", "X05", "X08"],
     "账号自白 / 置顶导览 / 内容方法"),
    ("场-02", "在哪相信", "“直播里怎么信？”", ["X09", "X11", "X13", "X14", "X23"],
     "只拍真实现场 / 真实评论；不摆拍"),
    ("场-03", "在哪买", "“怎么确认买对？”", ["X04", "X10"],
     "收到先核对；售后口径先确认"),
    ("场-04", "在哪放大", "“投了多少钱，值吗？”", ["X20"],
     "需本人同意公开 + 口径；日常不出内部投放题"),
]

TOP5 = [
    {
        "id": "X01", "angle": "人-02 谁在讲 × 货-01 卖什么",
        "why": "先立“谁在讲”：我不是配方师，但我把该负责的说清楚。",
        "body": [
            "我不是配方师。这个我得先承认。",
            "这盒零外舒缓保湿面膜，由广东伊美生物科技有限公司（清远）ODM 生产。零外没有自己的工厂。",
            "那零外负责什么？产品定义、验收、说出去的话。配方我不装懂，这三件事我得管。",
            "不信，你翻到背面：生产企业、备案号，都写着。",
        ],
        "live": "把包装翻到背面，指“生产企业”；问：那我负责什么？",
    },
    {
        "id": "X02", "angle": "人-01 谁在看 × 货-02 凭什么信",
        "why": "先劝退错的人：受众不是越大越好，是能接受真实边界的人。",
        "body": [
            "第一种，想靠一片解决所有皮肤问题的。备案里就六项，它不是万能的。",
            "第二种，对香味很介意的。成分表里有白花春黄菊花油、雪松木油。",
            "第三种，希望一敷马上就变的。备案里没有写时间，我不承诺。",
            "你要不是这三种，再往下看。",
        ],
        "live": "让观众自己对号入座：你介意哪一种？评论区说。",
    },
    {
        "id": "X03", "angle": "人-03 凭什么信 × 场-01 在哪看见",
        "why": "别人用对比抢信任，我们用“不做对比”建立另一套信任。",
        "body": [
            "不是我拍不出来。是一张前后对比，代表不了你的脸。",
            "每个人的皮肤、环境、用法都不一样；备案里也就六项。",
            "所以我不放对比、不承诺效果；我把备案六项、成分表摊开。",
            "你用完之后怎么样，只能你自己说。",
        ],
        "live": "字卡：不做前后对比；讲为什么，再邀请观众说想看哪一项证据。",
    },
    {
        "id": "X04", "angle": "场-03 在哪买 × 货-02 凭什么信",
        "why": "把“在哪买”延伸成买后的第一步：收到先核对。",
        "body": [
            "收到货，先别急着用。拿盒子，对三处。",
            "第一，产品全称：零外舒缓保湿面膜。第二，备案号：粤G妆网备字2026255966。第三，生产企业：广东伊美生物科技有限公司。",
            "和直播间里看到的一样吗？对不上，先别用，回来问我。",
            "备案号还能去国家药监局官网，或者“化妆品监管”APP 查。",
        ],
        "live": "直播里拿一盒真货，近景对这三处；评论区接“你收到了吗？”",
    },
    {
        "id": "X05", "angle": "场-01 在哪看见 × 货-02 凭什么信",
        "why": "新客置顶导览：把已经写过的证据串成一条“先看这条”。",
        "body": [
            "第一次来，30 秒，带你看完这盒面膜的背面。",
            "产品全名、备案号，是一行；备案原文，就六项；成分表，先看第一位，再看第7、第8位；最后，生产企业。",
            "记不住也没关系，先记住：买东西，翻到背面看一眼。",
            "想看原文，直播间我一行一行念。",
        ],
        "live": "做成置顶；直播间用它开场“新来的先看这条”。",
    },
]

READY = [t for t in TOPICS if t["group"] == "ready"]
WAIT = [t for t in TOPICS if t["group"] == "wait"]
BY_ID = {t["id"]: t for t in TOPICS}


def build_pool_md() -> str:
    L = [
        "# 02 · 从人货场 × 素材体系出来的 23 个选题",
        "",
        "> 2026-12-24 · **v1.0** · 基于 [人货场工作总框架](../零外品牌-人货场工作SOP_v0.1/人货场工作总框架.html) 的 12 个工作块 + [零外DD 素材内容体系](../零外品牌-DD素材内容体系_v0.1/README.md) 的三条内容线 / 母题四件套。",
        "> 这 23 条**与 v0.1 的 R01–R10、v0.2.1 的 R11–R22 已写脚本不重复**；其中部分来自原母题库里一直没写的待核题（如 S-16 / S-02 / S-06）。**都还是候选选题，不是脚本，也不是合规放行。**",
        "",
        "**看顺序：先拍 X01 → X02 → X03 → X04 → X05。**",
        "",
        "## 一、先看：能排的 11 条（事实基本齐，可写脚本 / 过合规）",
        "",
        "| 编号 | 选题（主钩子） | 内容线 / 轨道 | 来源工作块 | 用户问题 | 证据 |",
        "|---|---|---|---|---|---|",
    ]
    for t in READY:
        L.append(
            f"| **{t['id']}** | {t['title']}<br>**钩子：**{t['hook']} | {t['line']} | {t['node']} | {t['question']} | {t['evidence']} |"
        )
    L += [
        "",
        "> X11 是人物层现场题：**需真实场景拍摄**（不写台词）；其余 10 条可先进合规终审。",
        "",
        "## 二、再看：待补的 12 条（缺什么，先补什么）",
        "",
        "| 编号 | 选题（主钩子） | 内容线 / 轨道 | 来源工作块 | 缺什么 | 状态 |",
        "|---|---|---|---|---|---|",
    ]
    for t in WAIT:
        L.append(
            f"| **{t['id']}** | {t['title']}<br>**钩子：**{t['hook']} | {t['line']} | {t['node']} | {t['gap']} | {t['status']} |"
        )
    L += [
        "",
        "## 三、每条为什么是它",
        "",
    ]
    for t in TOPICS:
        L.append(f"- **{t['id']} {t['title']}** — {t['why']}")
    L += [
        "",
        "## 四、每一格能出什么（含不能出的）",
        "",
        "> 详细推导见 [01-从人货场到选题_生产逻辑.md](01-从人货场到选题_生产逻辑.md)。",
        "",
        "| 工作块 | 对应的用户问题 | 本批选题 | 说明 |",
        "|---|---|---|---|",
    ]
    for code, name, q, xs, note in MATRIX:
        ids = " ".join(xs) if xs else "—"
        L.append(f"| {code} {name} | {q} | **{ids}** | {note} |")
    L += [
        "",
        "## 五、先别写的那几条",
        "",
        "- **价格 / 值不值**（货-03）：29.9 元/12 片与 35.9 元/15 片倒挂未裁决——不出题。",
        "- **完整成本 / 保本 ROI**（货-04）：内部账，未财务确认前不对外报数；只有 X15 可以先占位。",
        "- **投流复盘**（场-04）：X20 有数据，但先要本人同意公开、并写清“只算创始人账号 15 条视频”。",
        "- **洁面 / 十年渠道 / 删掉的那句话**：状态没变；不碰。",
        "",
        "> 以上 23 条是“从框架里长出来的候选”。先让你从 X01–X05 里选；选中后我再按 v0.2.1 的老板口吻标准写成逐字口播。",
    ]
    return "\n".join(L) + "\n"


def build_top5_md() -> str:
    L = [
        "# 03 · 先拍这 5 条（框架选题·首批选题卡）",
        "",
        "> 选这 5 条，是因为它们分别来自不同的工作块：**谁在讲 / 谁在看 / 凭什么信 / 在哪买 / 在哪看见**。",
        "> 每条给：主钩子、30 秒骨架、证据、不能越线、直播怎么接。不是完整逐字稿。",
        "",
    ]
    for c in TOP5:
        t = BY_ID[c["id"]]
        L += [
            f"## {c['id']} · {t['title']}",
            "",
            f"- **来源**：{c['angle']} · {t['line']}",
            f"- **主钩子**：{t['hook']}",
            f"- **为什么先拍**：{c['why']}",
            f"- **证据**：{t['evidence']}",
            f"- **不能越线**：{t['avoid']}",
            "",
            "**30 秒骨架（口播）**",
            "",
        ]
        for i, line in enumerate(c["body"], 1):
            L.append(f"{i}. {line}")
        L += [
            "",
            f"**直播怎么接**：{c['live']}",
            "",
            "---",
            "",
        ]
    return "\n".join(L) + "\n"


def build_csv():
    path = OUT / "04-选题池_v1.0.csv"
    cols = ["编号", "选题", "主钩子", "内容线/轨道", "来源工作块", "状态", "分组",
            "用户问题", "一句话判断", "证据", "缺口", "为什么是它", "不能越线"]
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for t in TOPICS:
            w.writerow([t["id"], t["title"], t["hook"], t["line"], t["node"], t["status"],
                        t["group"], t["question"], t["judgment"], t["evidence"], t["gap"],
                        t["why"], t["avoid"]])
    return path


EXTRA_CSS = """
.stat-big{font-family:Georgia,serif;font-size:42px;line-height:1;color:var(--deep)}
.logic-steps{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin:12px 0}
.logic-step{background:var(--card);border:1px solid var(--line);padding:13px 15px;font-size:10.5px;line-height:1.65;color:#4A5B3D}
.logic-step b{display:block;font-size:10px;color:var(--green);letter-spacing:.08em;margin-bottom:4px}
.logic-step h3{font-size:17px;margin-bottom:4px}
.formula{background:var(--deep);color:#fff;padding:15px 19px;margin:12px 0;font-size:14px;line-height:1.75}
.formula b{color:#D5ECB8}
.six-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin:10px 0}
.six-cell{background:var(--card);border:1px solid var(--line);padding:10px 13px;font-size:10.5px;line-height:1.6;color:#4A5B3D}
.six-cell b{display:block;color:var(--deep);font-size:12px}
.six-cell.off{border-style:dashed;background:var(--grey);color:var(--muted)}
.node-table td:nth-child(1){white-space:nowrap;font-family:Georgia,serif;color:var(--muted)}
.node-table td:nth-child(1) b{font-family:"Microsoft YaHei",sans-serif;color:var(--deep);font-size:11px}
.node-table td:nth-child(3){white-space:nowrap;color:var(--green);font-weight:800}
.node-table .xs{letter-spacing:.02em}
.mini-topic{display:block;margin:2px 0;color:var(--deep);font-weight:800}
.mini-topic span{color:var(--muted);font-weight:400;font-size:10px}
.top5-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.top-card{background:var(--card);border:1px solid var(--line);border-top:4px solid var(--green);padding:15px 18px}
.top-card .tid{font-family:Georgia,serif;font-size:11px;color:var(--muted)}
.top-card h3{font-size:19px;margin:3px 0 7px}
.top-card .angle{font-size:10px;color:var(--green);font-weight:800;margin-bottom:7px}
.top-card .thook{background:var(--pale);border-left:3px solid var(--sage);padding:8px 10px;font-size:12px;line-height:1.7;margin-bottom:8px}
.top-card ol{padding-left:19px;margin:5px 0 7px;font-size:11px;line-height:1.75;color:#3E4E34}
.top-card .tiny{margin:0}
.topic-pill{display:inline-block;font-size:9.5px;font-weight:800;padding:1px 5px;border:1px solid var(--line);background:var(--card);white-space:nowrap}
.topic-pill.ready{background:var(--pale);border-color:var(--sage);color:var(--deep)}
.topic-pill.wait{background:var(--amberbg);border-color:#E5C783;color:var(--amber)}
.all-table td:nth-child(2){min-width:220px}
.all-table td:nth-child(3){min-width:140px}
.all-table td:nth-child(4){min-width:110px}
.all-table .sub{font-size:9.8px}
.gap-list{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
.gap-card{background:var(--card);border:1px solid var(--line);padding:12px 15px;font-size:10.5px;line-height:1.65;color:#4A5B3D}
.gap-card b{display:block;color:var(--deep);font-size:12px}
@media(max-width:1050px){.logic-steps,.six-grid,.gap-list{grid-template-columns:repeat(2,minmax(0,1fr))}.top5-grid{grid-template-columns:1fr}}
@media(max-width:750px){.logic-steps,.six-grid,.gap-list{grid-template-columns:1fr}}
"""


def build_html() -> str:
    ready_rows = "\n".join(
        f'<tr id="{t["id"].lower()}"><td class="num">{t["id"]}</td>'
        f'<td><b>{html.escape(t["title"])}</b><span class="sub">钩子：{html.escape(t["hook"])}</span></td>'
        f'<td>{html.escape(t["line"])}</td><td>{html.escape(t["node"])}</td>'
        f'<td>{html.escape(t["evidence"])}</td><td><span class="topic-pill ready">可排</span></td></tr>'
        for t in READY
    )
    wait_rows = "\n".join(
        f'<tr id="{t["id"].lower()}"><td class="num">{t["id"]}</td>'
        f'<td><b>{html.escape(t["title"])}</b><span class="sub">钩子：{html.escape(t["hook"])}</span></td>'
        f'<td>{html.escape(t["line"])}</td><td>{html.escape(t["node"])}</td>'
        f'<td>{html.escape(t["gap"])}</td><td><span class="topic-pill wait">{html.escape(t["status"])}</span></td></tr>'
        for t in WAIT
    )
    matrix_rows = []
    for code, name, q, xs, note in MATRIX:
        if xs:
            links = "".join(
                f'<a class="topic-pill ready" href="#{x.lower()}" title="{html.escape(BY_ID[x]["title"])}">{x}</a> '
                for x in xs
            )
        else:
            links = '<span class="topic-pill">—</span>'
        if code == "货-03":
            note = f'<span style="color:var(--red);font-weight:800">{html.escape(note)}</span>'
        matrix_rows.append(
            f'<tr><td><b>{code}</b> {html.escape(name)}</td><td>{html.escape(q)}</td>'
            f'<td class="xs">{links}</td><td>{note}</td></tr>'
        )
    matrix_html = "\n".join(matrix_rows)

    top_cards = []
    for c in TOP5:
        t = BY_ID[c["id"]]
        body = "".join(f"<li>{html.escape(x)}</li>" for x in c["body"])
        top_cards.append(
            f'''<div class="top-card" id="top{c['id'].lower()}">
  <div class="tid">{c['id']} · {html.escape(c['angle'])}</div>
  <h3>{html.escape(t['title'])}</h3>
  <div class="angle">{html.escape(t['line'])}</div>
  <div class="thook"><b>主钩子：</b>{html.escape(t['hook'])}</div>
  <ol>{body}</ol>
  <p class="tiny"><b>证据：</b>{html.escape(t['evidence'])}</p>
  <p class="tiny"><b>不能越线：</b>{html.escape(t['avoid'])}</p>
  <p class="tiny"><b>直播怎么接：</b>{html.escape(c['live'])}</p>
</div>'''
        )
    top_html = "\n".join(top_cards)

    all_rows = []
    for t in TOPICS:
        cls = "ready" if t["group"] == "ready" else "wait"
        all_rows.append(
            f'<tr><td class="num">{t["id"]}</td><td><b>{html.escape(t["title"])}</b>'
            f'<span class="sub">钩子：{html.escape(t["hook"])}</span></td>'
            f'<td>{html.escape(t["line"])}</td><td>{html.escape(t["node"])}</td>'
            f'<td><span class="topic-pill {cls}">{html.escape(t["status"])}</span></td>'
            f'<td>{html.escape(t["gap"] or "—")}</td></tr>'
        )
    all_html = "\n".join(all_rows)

    why_html = "".join(
        f'<div class="gap-card"><b>{t["id"]} {html.escape(t["title"])}</b>{html.escape(t["why"])}</div>'
        for t in TOPICS
    )

    return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>零外DD · 框架选题生产 v1.0 · 2026-12-24</title>
<link rel="stylesheet" href="assets/style.css">
<style>{EXTRA_CSS}</style>
</head>
<body>
<div class="wrap">
  <div class="topbar">
    <a class="brand" href="../README.md"><span class="mk">零</span><span><b>零外 LINGWAI</b><small>FRAMEWORK → TOPICS v1.0 · 2026-12-24</small></span></a>
    <nav>
      <a href="#logic">生产逻辑</a>
      <a href="#matrix">12 个工作块</a>
      <a href="#top5">先拍 5 条</a>
      <a href="#pool">23 条选题</a>
      <a href="#gaps">缺口</a>
      <a href="../零外品牌-人货场工作SOP_v0.1/人货场工作总框架.html">← 人货场框架</a>
    </nav>
  </div>

  <header class="hero">
    <div>
      <div class="eyebrow">FRAMEWORK → TOPICS · 23 CANDIDATES · 2026-12-24 · v1.0</div>
      <h1>从 12 个工作块里，<br>长 23 个选题。</h1>
      <p>不是拍脑袋想选题。用 <a href="../零外品牌-人货场工作SOP_v0.1/人货场工作总框架.html"><b>人货场工作总框架</b></a> 的 12 个工作块，找出用户真正会问的问题；用 <a href="../零外品牌-DD素材内容体系_v0.1/README.md"><b>零外DD 素材内容体系</b></a> 的三条内容线 + 母题四件套过一遍：有证据的，排队；没证据的，先标缺什么；不该出的，刹车。</p>
    </div>
    <div class="side">
      <div class="k">这一批</div>
      <b>23 个候选选题</b>
      <small>11 条可排 · 12 条待补。与 v0.1 R01–R10、v0.2.1 R11–R22 已写脚本不重复。</small>
      <div class="k">先拍</div>
      <b>X01 → X02 → X03<br>→ X04 → X05</b>
      <small>谁在讲 · 谁在看 · 凭什么信 · 在哪买 · 在哪看见</small>
    </div>
  </header>

  <div class="kpi-grid">
    <div class="kpi green"><div class="l">候选选题</div><div class="v">23</div><div class="s">从 12 个工作块里长出来</div></div>
    <div class="kpi green"><div class="l">可排</div><div class="v">11</div><div class="s">可写脚本 / 进合规终审</div></div>
    <div class="kpi amber"><div class="l">待补</div><div class="v">12</div><div class="s">包装 / 财务 / 访谈 / 授权 / 回访 / 评论</div></div>
    <div class="kpi"><div class="l">先拍</div><div class="v">5</div><div class="s">分别来自 5 个不同工作块</div></div>
    <div class="kpi"><div class="l">不重复已写脚本</div><div class="v">22</div><div class="s">v0.1 十条 + v0.2.1 十二条</div></div>
    <div class="kpi"><div class="l">先停的工作块</div><div class="v">1</div><div class="s">货-03 值不值：价格倒挂未裁决</div></div>
  </div>

  <div class="callout amber"><b>先看一句：框架不是拿来“凑选题”的。</b> 人货场 12 格，不是 12 个视频题；能翻成“用户会问的问题”的，才进选题池。翻不成、缺证据、越边界——就停在“待补”，不硬写。</div>

  <section class="section" id="logic">
    <div class="sec-head"><div><div class="title"><span class="no">01</span><h2>选题是怎么“生产”出来的</h2></div><p>同一套公式，从工作块走到选题卡。</p></div><span class="tag green">生产逻辑</span></div>
    <div class="formula"><b>候选选题</b> = 工作块里的<b>用户真问题</b> × <b>创始人能说的判断</b> × <b>已核产品证据</b> × <b>能拍 / 能直播承接的场</b>　→　四件套齐 → 母题；缺一件 → 待补；越线 → 停。</div>
    <div class="logic-steps">
      <div class="logic-step"><b>STEP 01</b><h3>翻成用户问题</h3>从 12 格问：人-01 谁在看？人-03 凭什么信？货-02 证据在哪？场-03 怎么确认买对？<b>不是问“我们内部缺什么”，而是问“用户会问我什么”。</b></div>
      <div class="logic-step"><b>STEP 02</b><h3>找老板能说的判断</h3>只能用 06 已核事实 + 12-22 直播原稿里能用的说法；不能把“十年渠道 / 亲历故事”编出来。<b>没有真实经历，就写立场题，不写故事题。</b></div>
      <div class="logic-step"><b>STEP 03</b><h3>配证据，决定内容线</h3>能摊开包装 / 原文 → <b>B轨《把背面摊开》</b>；能说“为什么不说” → <b>A轨《这次我为什么说不》</b>；有真实评论 → <b>问答线《评论区问我》</b>；有人物现场 → 人物层栏目。</div>
      <div class="logic-step"><b>STEP 04</b><h3>标状态，不许硬拍</h3><b>可排</b> = 可进合规终审；<b>待核包装 / 待财务 / 待访谈 / 待授权 / 待回访 / 待评论</b> = 只占位，不写死；<b>停</b> = 价格倒挂等未决项。</div>
    </div>
    <div class="callout"><b>为什么不是把 12 个工作块都配一条视频？</b> 货-03（值不值）有价格倒挂，先停；货-04（算账）和场-04（放大）本来是内部工作，不是用户内容；货-02 才是能给用户看的证据。<b>能出题 ≠ 每个工作块都要出题。</b></div>
  </section>

  <section class="section" id="matrix">
    <div class="sec-head"><div><div class="title"><span class="no">02</span><h2>12 个工作块 → 用户问题 → 本批选题</h2></div><p>人 / 货 / 场各 4 格。绿色的编号可以点进下方选题池。</p></div><span class="tag green">人货场 × 素材体系</span></div>
    <div class="tbl-wrap"><table class="node-table">
      <thead><tr><th>工作块</th><th>从这一格长出的用户问题</th><th>本批选题</th><th>读法 / 刹车</th></tr></thead>
      <tbody>{matrix_html}</tbody>
    </table></div>
    <div class="callout"><b>三处连接：</b> 人×货（为什么信）→ X01 / X03 / X06 / X10；货×场（为什么买）→ X04 / X05 / X07 / X12–X14；场×人（为什么留）→ X09 / X21 / X22 / X23。<b>先跑通 1 个母题的 2A+2B+1 场直播，再谈复制。</b></div>
  </section>

  <section class="section" id="top5">
    <div class="sec-head"><div><div class="title"><span class="no">03</span><h2>先拍这 5 条</h2></div><p>不是按编号顺序，是按 5 个不同工作块各取一条。</p></div><span class="tag green">首批选题卡</span></div>
    <div class="top5-grid">{top_html}</div>
    <div class="callout"><b>完整 30 秒骨架：</b>见 <a href="03-首批5条选题卡.md">03-首批5条选题卡.md</a>。这 5 条还没写成逐字稿；先定题，再按 12-22 原稿的老板口吻写。</div>
  </section>

  <section class="section" id="pool">
    <div class="sec-head"><div><div class="title"><span class="no">04</span><h2>23 个候选选题 · 全部在这里</h2></div><p>可排 11 条 + 待补 12 条。状态不是“拍不拍”，是“能不能进入脚本”。</p></div><span class="tag green">选题池</span></div>
    <h3 style="font-size:18px;margin:4px 0 8px">可排 11 条</h3>
    <div class="tbl-wrap"><table class="all-table">
      <thead><tr><th>编号</th><th>选题 / 主钩子</th><th>内容线</th><th>来源工作块</th><th>证据</th><th>状态</th></tr></thead>
      <tbody>{ready_rows}</tbody>
    </table></div>
    <h3 style="font-size:18px;margin:20px 0 8px">待补 12 条</h3>
    <div class="tbl-wrap"><table class="all-table">
      <thead><tr><th>编号</th><th>选题 / 主钩子</th><th>内容线</th><th>来源工作块</th><th>缺口</th><th>状态</th></tr></thead>
      <tbody>{wait_rows}</tbody>
    </table></div>
    <div class="callout amber"><b>待补的不等于是坏题。</b> X15 / X17 / X20 这些可能是最像“人”的题；但它们缺的是事实、不是文案。<b>先补采访/财务/授权，再写。</b></div>
  </section>

  <section class="section" id="gaps">
    <div class="sec-head"><div><div class="title"><span class="no">05</span><h2>还缺的 6 件东西（先补，再产）</h2></div><p>人货场工作清单说得很清楚：缺输入就标“待补”，不编。</p></div><span class="tag amber">待补清单</span></div>
    <div class="gap-list">
      <div class="gap-card"><b>① 包装原文</b>用法、28ml 到底是什么、膜布/规格原文——照实物核。缺：X12、X13、X14。</div>
      <div class="gap-card"><b>② 财务</b>完整成本、保本 ROI、可公开口径——缺：X15。未核前不报数。</div>
      <div class="gap-card"><b>③ 创始人访谈</b>零外名字、从渠道出来、为什么先做这一盒、当年没人告诉我——缺：X16–X19。</div>
      <div class="gap-card"><b>④ 用户回访</b>3–5 位买家：为什么买、为什么没感觉、为什么回来——缺：X21、X22。</div>
      <div class="gap-card"><b>⑤ 评论整理</b>307 条可见评论按问题归类；平台评论未接入数据中台——缺：X23。</div>
      <div class="gap-card"><b>⑥ 公开授权</b>30 天投流数据（15 条/7 单/¥568.63/¥329.30/ROI 0.58）要本人同意 + 口径复核——缺：X20。</div>
    </div>
    <div class="callout red"><b>一直不能碰的：</b> 价格倒挂未裁决前不出「值不值」；不说“十年渠道 / 一两百万 / 团队人数”等未核信息；不编用户故事、不编前后对比；不把「舒缓」当功效；不承诺效果、不承诺时点。</div>
  </section>

  <section class="section" id="why">
    <div class="sec-head"><div><div class="title"><span class="no">06</span><h2>每条为什么是它 · 一句话</h2></div><p>选题卡全量字段见 <a href="04-选题池_v1.0.csv">04-选题池_v1.0.csv</a>。</p></div><span class="tag green">逐条理由</span></div>
    <div class="gap-list">{why_html}</div>
  </section>

  <div class="foot">
    <div>零外 LINGWAI · 框架选题生产 v1.0 · 2026-12-24 · 依据：人货场工作总框架 / 零外DD 素材内容体系 v0.1 / 06 已核事实与红线</div>
    <nav>
      <a href="README.md">说明</a>
      <a href="01-从人货场到选题_生产逻辑.md">生产逻辑</a>
      <a href="02-选题池_23条.md">选题池 MD</a>
      <a href="03-首批5条选题卡.md">首批 5 条</a>
      <a href="04-选题池_v1.0.csv">CSV</a>
    </nav>
  </div>
</div>
</body>
</html>'''


if __name__ == "__main__":
    (OUT / "02-选题池_23条.md").write_text(build_pool_md(), encoding="utf-8")
    (OUT / "03-首批5条选题卡.md").write_text(build_top5_md(), encoding="utf-8")
    build_csv()
    (OUT / "框架选题_总览_v1.0.html").write_text(build_html(), encoding="utf-8")
    print("built framework topics:", len(TOPICS), "ready", len(READY), "wait", len(WAIT))

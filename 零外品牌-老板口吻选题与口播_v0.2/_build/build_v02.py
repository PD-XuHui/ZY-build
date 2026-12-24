#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build 老板口吻 · 选题与口播 v0.2 (markdown / csv / html).

Single source of truth for the 12 scripts. Timings are estimated from spoken
character count at 3.8 chars/sec (including short pauses); real read time
must be checked with the founder.
"""
from __future__ import annotations

import csv
import html
import re
from pathlib import Path

BUILD = Path(__file__).resolve().parent
OUT = BUILD.parent

STATUS_GREEN = "可进合规终审"
STATUS_AMBER = "待合规确认"

SCRIPTS = [
    {
        "rid": "R11",
        "title": "做生意以后，我越来越不敢说大话",
        "kind": "A",
        "track": "A轨 · 这次我为什么说不",
        "mother": "老板原稿话题30 / S-10",
        "state": STATUS_GREEN,
        "question": "为什么只敢念备案六项，不敢多说一点？",
        "audience": "怕被大话打动、也怕被大话骗的面膜用户；31–50 岁女性优先（方向假设）",
        "evidence": "老板原稿话题30（第232–239行）原话化用；备案功效原文六项；备案号 粤G妆网备字2026255966",
        "avoid": "不把“敢说大话”说成别人都这样；不提“十年渠道”、创业亏钱；不承诺效果；不报价。",
        "why": "这是老板自己在直播里说过的话，不是我们编的。它把“信任”这个抽象词，讲成了他自己的变化；又自然接到备案六项。第一批先拍它，立人，再给证。",
        "beats": [
            {"stage": "钩子", "visual": "正脸，手举盒；字幕：这盒面膜，我只敢念六项", "line": "这盒面膜，我只敢念六项。"},
            {"stage": "补刀", "visual": "正脸；字幕：第七项，一个字都不敢加", "line": "第七项，我一个字都不敢加。"},
            {"stage": "铺开", "visual": "正脸，语速放慢；字幕：做生意以后，我越来越不敢说大话", "line": "做生意以后，我越来越不敢说大话了。刚接触一个行业的时候，你会觉得很多事情都很简单；真正做进去才知道，里面有多少细节——产品、供应链、售后，每一块都不简单。"},
            {"stage": "接题", "visual": "正脸，手举盒子；字幕：能说清楚的，说清楚", "line": "所以现在你再问：这盒零外舒缓保湿面膜到底怎么样？能说清楚的，说清楚；不能保证的，不乱保证。"},
            {"stage": "证据", "visual": "镜头压近包装背面；手指逐项点过六项原文；字幕同步六项", "line": "你看，包装背面，备案上写的是这六项：柔和水润、密集滋润、改善干燥粗糙、清爽沁透补水、焕发水嫩美颜、细嫩光滑。"},
            {"stage": "边界", "visual": "正脸；字幕：没写在上面的，我不替你加", "line": "这六项，照原文念，念完就到这儿了；没写在上面的，我不替你加。"},
            {"stage": "判断", "visual": "正脸，停一拍；字幕：信任比一次成交重要", "line": "你越做事情，越知道自己不知道什么。做生意到最后，信任比一次成交重要。"},
            {"stage": "收口", "visual": "举盒；字幕：今晚直播间，一行一行念", "line": "你买不买都没关系。今晚来直播间，这些字一行一行念给你听。"},
        ],
        "caption": "做生意以后，我越来越不敢说大话了。备案里写六项，我就念六项；没写在上面的，我不替你加。今晚直播间，我把包装背面的字一行一行念给你听。",
        "cover": "做生意以后 / 我越来越不敢说大话",
        "comment": "备案号：粤G妆网备字2026255966（可查）。",
    },
    {
        "rid": "R12",
        "title": "买面膜前，先想清楚两件事",
        "kind": "A",
        "track": "A轨 · 这次我为什么说不",
        "mother": "旧#2 重做 / S-04 边",
        "state": STATUS_GREEN,
        "question": "买面膜之前，到底该先想什么？",
        "audience": "正在挑面膜、怕买错的人；31–50 岁女性优先（方向假设）",
        "evidence": "成分表含白花春黄菊花油、雪松木油；备案功效原文六项；备案号；06 不适先停用口径",
        "avoid": "不替用户判断肤质；不延伸功效；不说“敏感肌适用”；不承诺“一定适合”；不报价。",
        "why": "旧 15 条里唯一拿到 2 单的是《买面膜前，先想清楚这两件事》（2 单 / ROI 1.32 / 女性曝光 91.7%）。样本很小，只能当方向。这条保留“买前想清楚”的母题，把口播改成老板会说的话，也保留旧文案里“香味、精油先留意”的那一层。",
        "beats": [
            {"stage": "钩子", "visual": "正脸，手指往镜头点点；字幕：这盒面膜，我劝你先别急着买", "line": "这盒面膜，我劝你先别急着买。先想清楚两件事。"},
            {"stage": "第一件", "visual": "正脸；画面字卡：一、你现在需要什么", "line": "一个是，你现在到底需要什么。你是觉得脸干、摸着粗糙，还是只是今天想敷一下？你需要什么，就去看它备案里写了什么，别被一句好听的话带着走。"},
            {"stage": "第二件", "visual": "手举盒，指到成分表“白花春黄菊花油、雪松木油”两行；镜头压近", "line": "还有一个，你有没有什么是自己介意的，比如香味。这盒零外舒缓保湿面膜，成分表里有白花春黄菊花油、雪松木油；你如果平时就不喜欢有香味的东西，这个就先看清楚。"},
            {"stage": "动作", "visual": "正脸；字幕：第一次用，先局部试", "line": "第一次用，你先在耳后或者下颌试一下；有不适，就停。"},
            {"stage": "判断", "visual": "正脸；字幕：别人用着好，也不一定适合你", "line": "面膜不是越贵越好，也不是包装上写得越多越好；别人用着好，也不一定就适合你。"},
            {"stage": "互动", "visual": "正脸，看镜头；字幕：你更信哪一个？", "line": "你买面膜更信成分表，还是包装上写的那几句话？评论区说说。"},
            {"stage": "收口", "visual": "举盒；字幕：今晚直播间，念原文", "line": "想看原文的，今晚直播间，念给你听。"},
        ],
        "caption": "买面膜之前，先想清楚两件事：你现在到底需要什么？你有没有什么是在意的，比如香味？这盒面膜成分表里有白花春黄菊花油、雪松木油；在意的，先看清楚。",
        "cover": "买面膜前 / 先想清楚两件事",
        "comment": "你买面膜更信成分表，还是包装上写的那几句？",
    },
    {
        "rid": "R13",
        "title": "做产品，我不怕把缺点讲出来",
        "kind": "A",
        "track": "A轨 · 这次我为什么说不",
        "mother": "S-04",
        "state": STATUS_AMBER,
        "question": "面膜里有香味、有精油，我能不能用？",
        "audience": "对香味 / 成分有顾虑、正在犹豫的人；31–50 岁女性优先（方向假设）",
        "evidence": "成分表含白花春黄菊花油、雪松木油；06 已核：精油不可与“敏感肌适用”并存；不适先停用；按包装用法",
        "avoid": "“香味/精油”表述先过合规；不说“香精=不好”或“精油=安全”；不说适应所有人；不承诺不过敏；不延伸功效。",
        "why": "“做产品，我也不怕把缺点讲出来”是老板原稿第237行的话。它比“品牌很有诚意”这种自夸有力量：先承认有人不耐受，再让人自己决定。旧#1《一款面膜加不加香精，我们聊了很久》拿过最大曝光和 3 单，但把“舒缓补水”当功效被要求复核；这条把功效的话全收掉，只讲成分与边界。",
        "beats": [
            {"stage": "钩子", "visual": "正脸，手拿盒子；字幕：先说一个可能劝退你的点", "line": "我先说一个可能劝退你的点：这盒零外舒缓保湿面膜，有植物精油。"},
            {"stage": "点名", "visual": "手指成分表“白花春黄菊花油、雪松木油”一行；镜头压近", "line": "成分表里写着两个名字：白花春黄菊花油、雪松木油。"},
            {"stage": "共情", "visual": "正脸；字幕：有人不介意，也有人很在意香味", "line": "有人不介意，也有人对香味比较在意，这很正常。"},
            {"stage": "立场", "visual": "正脸；字幕：做产品，我不怕把缺点讲出来", "line": "做产品，我不怕把缺点讲出来。不能因为怕影响你买，就把这两个名字藏起来。"},
            {"stage": "边界", "visual": "正脸；字幕：我不说它适合所有人", "line": "但也不能说它适合所有人；每个人的皮肤状态都不一样。"},
            {"stage": "动作", "visual": "手举盒，指成分表；字幕：先看表 → 局部试 → 不舒服就停", "line": "你自己看：先翻到成分表，看有没有你平时就介意的成分；第一次用，先在耳后或者下颌试一下；用着不舒服，就停下来。"},
            {"stage": "判断", "visual": "正脸，停一拍；字幕：不是它不好，是有人就是不耐受", "line": "不是它不好，是有人就是不耐受。"},
            {"stage": "收口", "visual": "举盒；字幕：用不用，你自己决定", "line": "能做的，是把成分表先摊开给你看；用不用，你自己决定。今晚直播间，这一行指给你看。"},
        ],
        "caption": "做产品，我不怕把缺点讲出来。这盒面膜成分表里有白花春黄菊花油、雪松木油，有人会对香味比较在意。不是它不好，是有人就是不耐受。先看成分表，第一次先局部试。",
        "cover": "做产品 / 我不怕把缺点讲出来",
        "comment": "成分表：白花春黄菊花油、雪松木油。介意香味的，先看清楚。",
    },
    {
        "rid": "R14",
        "title": "生产企业那一行，写的不是零外",
        "kind": "B",
        "track": "B轨 · 把背面摊开",
        "mother": "S-05（新增一个 B 钩子）",
        "state": STATUS_GREEN,
        "question": "为什么包装上的生产企业不是零外？",
        "audience": "看到生产企业不是零外、心里会打问号的人；31–50 岁女性优先（方向假设）",
        "evidence": "包装“生产企业”：广东伊美生物科技有限公司（清远）；ODM；零外无自有工厂；品牌对产品定义与验收负责（06 已核）",
        "avoid": "不说自有工厂 / 自有实验室 / 自研 / 大牌同厂 / 平替；不说“严格筛选、层层把关”这类未核；不评价别的品牌。",
        "why": "S-05 已有 2A+2B（《没有自己的工厂，怎么负责？》）。这条不另起母题，只换一个更“贴身”的入口：先从消费者真的会在盒子上看到的“生产企业写的不是零外”讲起。先接住那个问号，再讲责任。",
        "beats": [
            {"stage": "钩子", "visual": "手举盒背面，镜头压近；字幕：这盒零外面膜，不是零外生产的", "line": "这盒零外的面膜，不是零外生产的。"},
            {"stage": "证据", "visual": "手指“生产企业”一行；字幕照着包装原文", "line": "生产企业那一行，写的是广东伊美生物科技有限公司，在清远。"},
            {"stage": "接住", "visual": "正脸；字幕：你心里是不是也打了个问号", "line": "你可能心里会打个问号：这是怎么回事？"},
            {"stage": "直说", "visual": "正脸，手举盒；字幕：零外没有自己的工厂", "line": "说白了：零外没有自己的工厂，这款面膜由这家企业生产，这种模式叫 ODM。"},
            {"stage": "责任", "visual": "正脸；字幕：产品定义 · 验收 · 对说出去的话负责", "line": "你可能会问，那零外做什么？产品定义、验收，对说出去的每一句话负责——这些是品牌的事。"},
            {"stage": "边界", "visual": "正脸，停一拍；字幕：没有就是没有", "line": "这不是零外的厂，也不是零外自己研发的——没有就是没有。"},
            {"stage": "担当", "visual": "正脸；字幕：该担的，不推给谁", "line": "但反过来，零外也不会因为没工厂，就把该担的责任推给谁。"},
            {"stage": "收口", "visual": "手指回指“生产企业”那一行；字幕：今晚直播间，就看这一行", "line": "你可以把盒子翻过来，对着这一行看；今晚直播间，就对着你手上那一行看。"},
        ],
        "caption": "盒子背面“生产企业”那一行，写的不是零外，是广东伊美生物科技有限公司（清远）。零外没有自己的工厂，这款面膜由这家企业 ODM 生产；产品定义和验收，品牌负责。",
        "cover": "生产企业那一行 / 写的不是零外",
        "comment": "生产企业：广东伊美生物科技有限公司（清远）。零外没有自有工厂，本品为 ODM 生产。",
    },
    {
        "rid": "R15",
        "title": "积雪草、马齿苋，写在成分表第7、第8位",
        "kind": "B",
        "track": "B轨 · 把背面摊开",
        "mother": "S-12",
        "state": STATUS_GREEN,
        "question": "积雪草、马齿苋到底排在第几位？",
        "audience": "会看成分表、对“明星成分”好奇的人；31–50 岁女性优先（方向假设）",
        "evidence": "成分表：积雪草、马齿苋在第 7/8 位，排卡波姆之后（06 已核；拍前照实际包装再核）",
        "avoid": "不说高浓度 / 足量 / 核心成分；不说具体功效；不把“排第7、第8”说成“多厉害”；包装顺序有出入就停拍。",
        "why": "这两个是消费者会主动搜的名字。这条不卖“它们有多厉害”，只教消费者看“位置”。它和 R01「第一行不是水」是同一个阅读方法：看名称，也看它在成分表里的位置。",
        "beats": [
            {"stage": "钩子", "visual": "正脸，手举盒；字幕：积雪草、马齿苋，你刷到过吧", "line": "积雪草、马齿苋，你刷到过吧？"},
            {"stage": "证据", "visual": "镜头压近成分表第7、第8位；手指依次点；字幕：第7位、第8位", "line": "这盒零外舒缓保湿面膜，成分表里也有——排第7位、第8位，在卡波姆后面。"},
            {"stage": "边界", "visual": "正脸；字幕：有 ≠ 浓度高 ≠ 一定有效", "line": "写在成分表里，说明这个配方里有它们。可它没有告诉你浓度是多少，也不能说明你用了，就一定有什么感觉。"},
            {"stage": "判断", "visual": "正脸；字幕：不替它讲备案里没写的事", "line": "所以别拿这两个名字，替它讲备案里没写的事。"},
            {"stage": "教方法", "visual": "镜头压近整张成分表；手指从前往后滑", "line": "成分表不是拿来吓人的。它至少能告诉你：一个东西在不在里面，排在哪儿。你以后看成分表，也别只找一个名字。往前看看，往后看看，看整张表。"},
            {"stage": "收口", "visual": "举盒；字幕：今晚直播间，读完整表", "line": "想知道还有哪些，今晚直播间，完整表读给你听。"},
        ],
        "caption": "积雪草、马齿苋，在这盒面膜的成分表里。在第7位、第8位，排在卡波姆后面。写在里面，说明配方里有；但别把“有”说成“多”，也别替它讲备案里没写的事。",
        "cover": "积雪草、马齿苋 / 在第7、第8位",
        "comment": "成分表顺序以实际包装为准：积雪草、马齿苋，第7、第8位（排卡波姆之后）。",
    },
    {
        "rid": "R16",
        "title": "有备案号，不等于谁都有效",
        "kind": "B",
        "track": "B轨 · 把背面摊开",
        "mother": "新增 N-01",
        "state": STATUS_GREEN,
        "question": "有备案号，就说明效果被认证了吗？",
        "audience": "把“备案可查”当“效果保证”的人；想学会自己判断的人",
        "evidence": "备案号 粤G妆网备字2026255966；备案功效原文六项；06 “不把备案号当疗效认证”",
        "avoid": "不说“备案不重要”；不暗示其他品牌不合规；不把备案说成审批 / 认证；不承诺效果。",
        "why": "很多人把“备案号可查”听成“官方认证了效果”。把它讲开，既纠偏，又反衬出我们“只念原文”的做法。这是从已核事实里新长出来的母题，不靠新故事。",
        "beats": [
            {"stage": "钩子", "visual": "正脸，手举盒；字幕：备案号，不是效果保证", "line": "备案号，不是效果保证。"},
            {"stage": "补刀", "visual": "正脸；字幕：别看到“备案可查”就闭眼买", "line": "别一看到“备案可查”，就闭眼买。"},
            {"stage": "说清", "visual": "正脸；字幕：能查到 ≠ 保证有效", "line": "其实，备案号能说明的是：这盒产品备了案，信息能查到。它不能说明，你用了就一定有效，也不能说明它比别的产品好。"},
            {"stage": "证据", "visual": "手指依次滑过备案号、六项原文；字幕同步六项", "line": "这盒零外舒缓保湿面膜，备案号是：粤G妆网备字2026255966。备案里写的就六项：柔和水润、密集滋润、改善干燥粗糙、清爽沁透补水、焕发水嫩美颜、细嫩光滑。"},
            {"stage": "判断", "visual": "正脸；字幕：线内是备案，线外我不说", "line": "这六项念给你听，不是让你听完就下单。是想让你知道，它旁边有一条线：线上写的，是备案里有的；线外没写的，不替它说。"},
            {"stage": "教方法", "visual": "正脸；字幕：别只看“备案可查”", "line": "你以后买别的面膜，也能这么看。别只看见“备案可查”四个字，翻过去，看它到底备了什么。"},
            {"stage": "收口", "visual": "举盒；字幕：今晚直播间，念原文", "line": "今晚直播间，打开包装，念原文给你听。"},
        ],
        "caption": "有备案号，不等于谁用了都有效。备案号能说明：这盒产品备了案、信息能查到；它不能说明你用了就一定有效，也不能说明它比别的产品好。备案里写的六项，我念原文。",
        "cover": "有备案号 / 不等于谁都有效",
        "comment": "备案号 粤G妆网备字2026255966（可查）。备案里写的六项，就是这六项。",
    },
    {
        "rid": "R17",
        "title": "我不会为了留住你，让你再买几盒试试",
        "kind": "A",
        "track": "A轨 · 这次我为什么说不",
        "mother": "S-19",
        "state": STATUS_GREEN,
        "question": "用了没感觉，你打算怎么回答我？",
        "audience": "用过但没感觉的人；买前担心“没效果怎么办”的人",
        "evidence": "备案功效原文六项；个体差异；不适先停用；按包装用法（06 已核）",
        "avoid": "不编用户评价；不承诺见效；不否定对方感受；不劝复购；不推荐具体时长、频次；按包装说明使用。",
        "why": "用了没感觉，是买后最容易掉信任的时刻。v0.1 的 R08 已经写过；这条只用老板的口吻重新讲一遍，把它从“政策回答”变成“一个生意人怎么对待没感觉的客人”。",
        "beats": [
            {"stage": "钩子", "visual": "正脸；字幕：用了没感觉，先别急着再买", "line": "用了没感觉，先别急着再买。"},
            {"stage": "补刀", "visual": "正脸；字幕：我不会为了留住你，让你再买几盒试试", "line": "我不会为了留住你，让你再买几盒试试。"},
            {"stage": "先问", "visual": "正脸，手指数三下；字幕：用法？多久？不舒服？", "line": "先问三句：你是按包装上的用法用的吗？用了多久？有没有哪里不舒服？"},
            {"stage": "实话", "visual": "正脸；字幕：备案就六项，不能保证你一定有明显感觉", "line": "如果用法没问题，还是跟你说实话：每个人的皮肤状态不一样；备案里能写的，就那六项。不能保证你用完，一定会有明显感觉。"},
            {"stage": "处理", "visual": "正脸；字幕：不舒服先停用，拿不准问专业人士", "line": "你用着不舒服，就先停用；拿不准，就去问专业的人。"},
            {"stage": "回应", "visual": "正脸；字幕：把“哪里没感觉”讲具体", "line": "你可以把哪里没感觉讲具体一点。别只说没效果，按原文和用法，一条一条回你；做生意到最后，信任比一次成交重要。"},
            {"stage": "收口", "visual": "举盒；字幕：今晚直播，也会讲", "line": "今晚直播，也讲这个问题。"},
        ],
        "caption": "用了没感觉怎么办？先问三句：按包装用法用的吗？用了多久？有没有不舒服？如果用法没问题，我还是说实话：每个人皮肤状态不一样，备案里能写的就那六项，我不能保证你一定有明显感觉。我也不会为了留住你，让你再买几盒试试。",
        "cover": "用了没感觉 / 我会怎么回答",
        "comment": "把“哪里没感觉”讲具体一点，我按原文和用法，一条一条回。",
    },
    {
        "rid": "R18",
        "title": "“舒缓”两个字，只是产品名的一部分",
        "kind": "B",
        "track": "B轨 · 把背面摊开",
        "mother": "S-07（原状态：待合规）",
        "state": STATUS_AMBER,
        "question": "产品名里有“舒缓”，为什么功效里没有？",
        "audience": "看到产品名会问“是不是能舒缓”的人；31–50 岁女性优先（方向假设）",
        "evidence": "产品全名：零外舒缓保湿面膜；备案功效原文六项（其中没有“舒缓”）；06 “舒缓只作产品名”",
        "avoid": "整条先交合规定稿；标题、字幕、口播里的“舒缓”只指产品名；不延伸功效；不用它做否定式钩子；合规认为风险高就不拍。",
        "why": "这是最容易被问、也最容易讲错的一个词。v0.1 在“不能说”里反复提醒“舒缓只作产品名”，但从没正面解释；这条用一条专门讲清楚，总比每条都绕着走好。",
        "beats": [
            {"stage": "钩子", "visual": "正脸，手举盒正面；字幕：产品名里有“舒缓”两个字", "line": "产品名里有“舒缓”两个字。"},
            {"stage": "补刀", "visual": "镜头压近包装；字幕：备案里写的六项，没有这两个字", "line": "可备案里写的六项，没有这两个字。"},
            {"stage": "回答", "visual": "正脸；字幕：只是产品名的一部分", "line": "先把话说清楚：“舒缓”这两个字，是产品名的一部分。"},
            {"stage": "证据", "visual": "镜头压近包装 / 六项原文；字幕同步六项", "line": "这盒面膜，备案里写的六项：柔和水润、密集滋润、改善干燥粗糙、清爽沁透补水、焕发水嫩美颜、细嫩光滑。"},
            {"stage": "划界", "visual": "正脸，停一拍；字幕：这六项里，没有这两个字", "line": "这六项里，没有这两个字。"},
            {"stage": "判断", "visual": "正脸；字幕：名字是名字，备案是备案", "line": "所以别拿产品名里的字，替它多讲一个功效。名字是名字，备案是备案。"},
            {"stage": "说人话", "visual": "正脸；字幕：上脸的东西，按字来", "line": "这不是跟你咬文嚼字。你买的是上脸的东西，它按什么说的，就该按什么字来。"},
            {"stage": "收口", "visual": "举盒；字幕：今晚直播，一行行指给你看", "line": "还有拿不准的，评论区问我；今晚直播，包装上的字一行行指给你看。"},
        ],
        "caption": "“舒缓”两个字，是产品名的一部分。这盒零外舒缓保湿面膜，备案里写的六项是：柔和水润、密集滋润、改善干燥粗糙、清爽沁透补水、焕发水嫩美颜、细嫩光滑。名字是名字，备案是备案。",
        "cover": "“舒缓”两个字 / 只是产品名的一部分",
        "comment": "产品名是零外舒缓保湿面膜。备案里的六项，照原文念。",
    },
    {
        "rid": "R19",
        "title": "我们为什么不说“零添加”",
        "kind": "B",
        "track": "B轨 · 把背面摊开",
        "mother": "S-17（原状态：待合规）",
        "state": STATUS_AMBER,
        "question": "你们是不是“零添加”？",
        "audience": "看到“零添加”就安心、也想知道真相的人",
        "evidence": "06 已核：可说“没用传统防腐剂组合”；不可说无防腐剂 / 零添加 / 纯天然；不建议首期作主卖点",
        "avoid": "先过合规；不把“零添加”放进标题、封面、置顶；不说“无防腐剂 / 纯天然”；不评价其他品牌；不制造“防腐剂恐慌”。",
        "why": "很多消费者把“零添加”当安全感。这条不是争辩，是把“没用传统防腐剂组合”和“没有防腐剂”的区别讲清楚。06 说得很明白：这不是首期主卖点——所以它排后，过审再拍。",
        "beats": [
            {"stage": "钩子", "visual": "正脸；字幕（合规审后再定）：“零添加”这三个字", "line": "“零添加”这三个字，最容易让人放心。"},
            {"stage": "补刀", "visual": "正脸；字幕：我们偏偏不说", "line": "我们偏偏不说。"},
            {"stage": "可说", "visual": "正脸；字幕：没有用传统防腐剂组合", "line": "这盒面膜，我们说得出的是：没有用传统防腐剂那一套组合。"},
            {"stage": "划界", "visual": "正脸；字幕：没用传统组合 ≠ 没有防腐剂", "line": "但“没用传统防腐剂组合”，不等于“没有防腐剂”——这中间差得远。"},
            {"stage": "解释", "visual": "手举盒，指成分表；字幕：用了什么，成分表一行行写着", "line": "为什么？一个产品要放得住、要能用，它得有自己的一整套配方；具体用了什么，成分表一行一行写着，你去看。"},
            {"stage": "判断", "visual": "正脸，停一拍；字幕：这盒是什么，我就说什么", "line": "不玩文字游戏，也不愿意因为这三个字，让你觉得它好像比别人都干净。这盒是什么，就说什么。"},
            {"stage": "收口", "visual": "举盒；字幕：今晚直播间，翻完整成分表", "line": "想看完整成分表，今晚直播间，翻给你看。"},
        ],
        "caption": "我们为什么不说“零添加”？这盒面膜，我们说得出的是：没有用传统防腐剂那一套组合。但“没用传统防腐剂组合”，不等于“没有防腐剂”。成分表一行行写着，你自己看。",
        "cover": "这句话 / 我们不说",
        "comment": "成分表全文，直播间照原文念。",
    },
    {
        "rid": "R20",
        "title": "敏感肌问我能不能用，我会这样回答",
        "kind": "B",
        "track": "B轨 · 把背面摊开",
        "mother": "S-11（原状态：待合规）",
        "state": STATUS_AMBER,
        "question": "敏感肌能用吗？",
        "audience": "皮肤容易不舒服、正犹豫能不能试的人",
        "evidence": "06 已核：敏感肌建议先耳后试；我们不说敏感肌适用；成分含白花春黄菊花油、雪松木油；不适先停用；必要时问专业人士",
        "avoid": "先过合规；不说敏感肌适用 / 抗敏 / 温和不刺激；不承诺不过敏；不替代医生；不建议具体时长、频次。",
        "why": "这是消费评论里真实的高频问题。不粗暴答“能/不能”，也不说“适用”，把步骤和边界讲清楚。排在待合规组：这句话口径必须先钉死。",
        "beats": [
            {"stage": "钩子", "visual": "正脸；字幕：敏感肌能用吗？", "line": "敏感肌能用吗？"},
            {"stage": "补刀", "visual": "正脸；字幕：不会张嘴就说能 / 不能", "line": "不会张嘴就说“能”，也不会说“不能”。"},
            {"stage": "情况", "visual": "手举盒，指成分表精油两行；字幕：白花春黄菊花油、雪松木油", "line": "这盒零外舒缓保湿面膜，成分表里有白花春黄菊花油、雪松木油。每个人的皮肤状态都不一样，我不知道你现在具体是什么情况。"},
            {"stage": "步骤", "visual": "正脸，手指数三下；字幕：局部试 → 不适停 → 拿不准问专业人士", "line": "第一次用，先在耳后或者下颌，局部试一下；有不适，就停用；要是拿不准，去问专业的人。"},
            {"stage": "边界", "visual": "正脸，停一拍；字幕：“你肯定能用”——这句我们不说", "line": "这句话，我们不会说：“你肯定能用。”备案里没有这个说法，不能替它下这个结论。"},
            {"stage": "回应", "visual": "正脸；字幕：把情况说具体，我更好回你", "line": "你把情况说具体一点：是最近状态不好，还是平时就容易不舒服？越具体，越好回你。"},
            {"stage": "收口", "visual": "举盒；字幕：今晚直播，对着成分表看", "line": "今晚直播间，成分表摊开，咱们对着看。"},
        ],
        "caption": "敏感肌能用吗？我不会张嘴就说能，也不会说不能。这盒面膜成分表里有白花春黄菊花油、雪松木油；每个人皮肤状态不一样。第一次先在耳后或下颌局部试，有不适就停；拿不准，问专业人士。“你肯定能用”这句话，我们不会说。",
        "cover": "敏感肌能用吗？/ 我会这样回答",
        "comment": "第一次用先在耳后或下颌局部试；有不适先停用；拿不准，问专业人士。",
    },
    {
        "rid": "R21",
        "title": "备案号怎么查：你花一分钟，自己查",
        "kind": "B",
        "track": "B轨 · 把背面摊开",
        "mother": "新增 N-02",
        "state": STATUS_GREEN,
        "question": "你说备案号能查，到底怎么查？",
        "audience": "不信口播、想自己验证的人；喜欢收藏“怎么查”的人",
        "evidence": "备案号 粤G妆网备字2026255966；产品名；生产企业；官方查询路径：国家药监局官网 → 化妆品查询；或“化妆品监管”APP（官方渠道，2025-05 广东省药监局提示）",
        "avoid": "不替用户下“正品”结论；不展示未核实截图；不输入别的产品；不把备案说成认证 / 审批；不承诺效果。",
        "why": "“备案号可以查”这句话，v0.1 的脚本每条都在说，但从来没有教用户怎么查。这条把一句口号变成一个可执行的动作。用户会收藏，也会真的去对。它对“信任”的作用比再念一遍六项更直接。",
        "beats": [
            {"stage": "钩子", "visual": "正脸，手指点一下镜头；字幕：你别急着信我", "line": "你别急着信我。"},
            {"stage": "出示", "visual": "包装备案号特写；字幕：粤G妆网备字2026255966", "line": "先拿手机，查一下这串号：粤G妆网备字2026255966。"},
            {"stage": "入口", "visual": "字卡：① 国家药监局官网 → 化妆品查询 ② “化妆品监管”APP；不露未核实截图", "line": "你手机里如果有“化妆品监管”这个 APP，打开它；没有的话，上国家药监局的官网，找到化妆品查询。"},
            {"stage": "对照", "visual": "包装正面 / 生产企业 / 备案信息三处依次特写；字幕：对三样", "line": "查出来之后，对三样东西：产品名称，是不是零外舒缓保湿面膜；生产企业，是不是广东伊美生物科技有限公司；还有备案信息，和盒子背面是不是对得上。"},
            {"stage": "结论", "visual": "正脸；字幕：查不到 / 对不上，就别买", "line": "你查不到，或者对不上，就别买。"},
            {"stage": "立场", "visual": "正脸；字幕：你自己查一遍，比我讲十遍都强", "line": "我不会说“我肯定没问题”。你自己查一遍，比我讲十遍都强。"},
            {"stage": "价值", "visual": "正脸；字幕：收藏这条，买别的也能查", "line": "你可以把这条收藏起来，买别的化妆品，也能这么查。要找不到入口，评论区留言，步骤写给你。"},
        ],
        "caption": "我这条备案号，你现在就可以自己查：国家药监局官网 → 化妆品查询，或者“化妆品监管”APP；输入 粤G妆网备字2026255966，对产品名称、生产企业、备案信息。查不到，或者对不上，就别买。",
        "cover": "备案号怎么查 / 花一分钟，自己查",
        "comment": "官方入口：国家药监局官网 → 化妆品 → 化妆品查询；或“化妆品监管”APP。",
    },
    {
        "rid": "R22",
        "title": "正面可以打动人，背面才经得起查",
        "kind": "A",
        "track": "A轨 · 这次我为什么说不",
        "mother": "新增 N-03（系列定调）",
        "state": STATUS_GREEN,
        "question": "你为什么老是拍包装背面？",
        "audience": "刷到过零外、还不太懂我们为什么总拍背面的路人；想养成看标签习惯的人",
        "evidence": "包装上有备案号、成分表、生产企业（已核）；这是内容方法 / 品牌态度，不是新功效事实",
        "avoid": "不贬低别的品牌；不说“正面都是假的”；不说“唯一 / 最”；不承诺效果；不把“看背面”说成万能。",
        "why": "把“为什么总让你看背面”说破。它替全系列建立了一个可以长期重复的内容母题，同时不依赖任何新的产品证据。适合做置顶或 A 主片：先让人觉得这个账号有点看头，再看他讲的货。",
        "beats": [
            {"stage": "钩子", "visual": "正脸，手举盒；字幕：你买面膜，只看正面吗？", "line": "你买面膜，是不是只看正面？"},
            {"stage": "补刀", "visual": "正脸；字幕：我拍视频，偏要让你翻到背面", "line": "我拍视频，偏要让你翻到背面。"},
            {"stage": "翻面", "visual": "盒子正面 → 背面翻转；字幕：正面是品牌想让你看见的，背面是你该知道的", "line": "正面当然重要：名字、颜色、好记的话，都在正面；可正面是品牌想让你看见的，背面才是你自己该知道的。"},
            {"stage": "实物", "visual": "手指依次滑过备案号、成分表、生产企业；镜头压近", "line": "你看这盒零外舒缓保湿面膜：背面有备案号、成分表、生产企业。它不好看，也不一定好读，但它经得起你查。"},
            {"stage": "对照", "visual": "正脸；字幕：好话你刷得还少吗", "line": "当然也可以只讲正面，捡好听的说；可你刷到的好话还少吗？"},
            {"stage": "判断", "visual": "正脸，语速放慢；字幕：不管买不买零外，先翻到背面", "line": "我更希望你以后买面膜，不管买不买零外，都先养成一个习惯：拿起来，翻到背面，看一眼。"},
            {"stage": "金句", "visual": "正脸；字幕：正面可以打动人，背面才经得起查", "line": "正面可以打动人，背面才经得起查。"},
            {"stage": "收口", "visual": "举盒；字幕：今晚直播间，我们只看背面", "line": "今晚直播间，只看背面。"},
        ],
        "caption": "正面可以打动人，背面才经得起查。我总让你看盒子背面，是因为那里有备案号、成分表、生产企业。不管买不买零外，以后买面膜，先翻到背面看一眼。",
        "cover": "正面可以打动人 / 背面才经得起查",
        "comment": "今晚直播间，我们只看背面。",
    },
]

REWRITES = [
    (
        "我只把原文读清楚。想看整张表，来我直播间，我把背面逐行念给你听。（R01）",
        "这六项，我照原文念。念完，就到这儿了。没写在上面的，我不替你加。你买不买都没关系。今晚来直播间，我把这些字，一行一行念给你听。（R11）",
        "把“我念原文”的宣誓，改成“你买不买都没关系”的聊天；一句“到这儿了”，比“我只”更像他。",
    ),
    (
        "每个人皮肤状态不一样，我不承诺你用了一定会怎样。（R02）",
        "如果用法没问题，我还是会说实话：每个人的皮肤状态不一样。备案里能写的，就那六项。我不能保证你用完，一定会有明显感觉。（R17）",
        "先承认你的感受，再说边界；不是用一句“不承诺”把话堵回去。",
    ),
    (
        "这能证明的是：备案写的是这六项。没写进去的，我不替它加，也不把它说成别的。（R02）",
        "备案号能说明的是：这盒产品备了案，信息能查到。它不能说明，你用了就一定有效，也不能说明它比别的产品好。（R16）",
        "用“能说明 / 不能说明”的日常说法，替掉“证明”这种书面词。",
    ),
    (
        "新品牌的底气，不是说自己多好。（R06）",
        "很多人觉得，做生意得会说。可我越做，越不敢说大话了。（R11）",
        "同一层意思，但这是老板原稿第232行的原话化用；不是我们替他写的漂亮口号。",
    ),
    (
        "先看位置：泛醇、甘草酸二钾写在成分表的“其他微量成分”里。写的是“有”，不是写得多。（R03）",
        "写在成分表里，说明这个配方里有它们。可它没有告诉你浓度是多少，也不能说明你用了，就一定有什么感觉。（R15）",
        "把“有≠多”的结论，改成一句完整的、能听懂的判断。",
    ),
    (
        "先看位置：……写的是“有”，不是写得多。",
        "你以后看成分表，也别只找一个名字。往前看看，往后看看，看整张表。",
        "多一个“你”的动作，多一步可执行的方法；这才叫把话说给对面的人听。",
    ),
    (
        "新品牌凭什么让你信？我不说“放心”，我把背面摊开。（R09）",
        "正面可以打动人，背面才经得起查。（R22）",
        "把“我不说放心”改成一句可以被人复述的判断；短，但不喊。",
    ),
    (
        "我们不敢说：敷完就不干。（R04）",
        "我不会为了留住你，让你再买几盒试试。（R17）",
        "“不敢说”是给镜头看的姿态；“不让你再买几盒试试”是对着人说的。",
    ),
]

HOOK_TYPE = {
    "R11": "数字反差",
    "R12": "劝退反钩",
    "R13": "自曝劝退点",
    "R14": "身份错位",
    "R15": "数字反差",
    "R16": "认知纠偏",
    "R17": "劝退复购",
    "R18": "名称错位",
    "R19": "反话术",
    "R20": "问题直击",
    "R21": "验证挑战",
    "R22": "当面提问",
}

HOOK_ALT = {
    "R11": [
        "很多人觉得，做生意得会说。我卖面膜，反而越来越不敢说大话了。",
        "做生意以后，我越来越不敢说大话了。这盒面膜，我只敢念备案里那六项。",
    ],
    "R12": [
        "买面膜之前，先看成分表里这两个名字：白花春黄菊花油、雪松木油。",
        "先别急着下单。这盒面膜里有两个名字，很多人买之前不看。",
    ],
    "R13": [
        "做产品，我不怕把缺点讲出来。这盒面膜的“缺点”，我先说：有植物精油。",
        "这盒面膜有香味。我先告诉你，免得你买回去才介意。",
    ],
    "R14": [
        "你把盒子翻到背面，看“生产企业”那一行——写的不是零外。",
        "零外没有自己的工厂。这盒面膜，是广东伊美生物科技有限公司生产的。",
    ],
    "R15": [
        "积雪草、马齿苋，排在第7位、第8位。你还会把它当卖点吗？",
        "很多人把积雪草、马齿苋当宝贝。翻到这盒面膜背面一看：第7位、第8位。",
    ],
    "R16": [
        "有备案号，就等于谁用了都有效吗？不是。",
        "有备案号，只能说明它备了案。不能说明你用了就一定有效。",
    ],
    "R17": [
        "我不会为了留住你，让你再买几盒试试。用了没感觉，先别急着复购。",
        "有人用完说没感觉。你问我怎么办？我会先问你三句。",
    ],
    "R18": [
        "你看到“零外舒缓保湿面膜”这个名字，可能会问：“舒缓”两个字，是不是它的功效？",
        "“舒缓”两个字，为什么只出现在产品名里？",
    ],
    "R19": [
        "“零添加”三个字，为什么我们不敢说？",
        "这盒面膜，我们不说“零添加”。为什么？",
    ],
    "R20": [
        "敏感肌问我能不能用。我给你的回答，可能两边都不满意。",
        "有人问：敏感肌能用吗？我不会说能，也不会说不能。",
    ],
    "R21": [
        "这个备案号，你现在就可以自己查。",
        "别光听我说。把手机拿出来，查一下这串号。",
    ],
    "R22": [
        "正面写得越漂亮，我越想让你看背面。",
        "我拍视频，为什么老让你把盒子翻到背面？",
    ],
}

HOOK_BEATS = {
    "R11": 2, "R14": 2, "R15": 2, "R16": 2, "R17": 2,
    "R18": 2, "R19": 2, "R20": 2, "R21": 2, "R22": 2,
}


def spoken_chars(text: str) -> int:
    return len(re.findall(r"[\u4e00-\u9fffA-Za-z0-9]", text))


def sentence_stats(text: str) -> dict:
    sents = [s for s in re.split(r"[。！？]", text) if s.strip()]
    return {
        "chars": len(text),
        "spoken": spoken_chars(text),
        "ni": text.count("你"),
        "wo": text.count("我"),
        "sents": len(sents),
        "avg_sentence": round(sum(len(s) for s in sents) / len(sents), 1) if sents else 0,
    }


def timed(beats, rate=3.8):
    t = 0
    out = []
    for b in beats:
        d = max(2, round(spoken_chars(b["line"]) / rate))
        out.append({**b, "t": f"{t}–{t + d}s", "start": t, "end": t + d})
        t += d
    return out, t


for _s in SCRIPTS:
    _s["beats_t"], _s["seconds"] = timed(_s["beats"])
    _s["stats"] = sentence_stats("".join(b["line"] for b in _s["beats"]))


def all_stats():
    text = "".join(b["line"] for s in SCRIPTS for b in s["beats"])
    return sentence_stats(text)


def md_escape_cell(value: str) -> str:
    return value.replace("|", "／").replace("\n", " ")


def build_scripts_md() -> str:
    lines = [
        "# 零外DD · 老板口吻口播脚本 12 条（v0.2.1 钩子加强版）",
        "",
        "> 2026-12-24 · 接 v0.1 的 R01–R10（那 10 条母题不重复）。这 12 条是**新选题 + 新逐字口播**。",
        "> **v0.2.1：只重写 12 条的开头钩子与衔接；事实、证据、合规边界没动。** 每条给 1 个主钩子 + 2 个备选钩子；详见 [05-钩子重写_v0.2.1.md](05-钩子重写_v0.2.1.md)。",
        "> 口吻依据：[老板 12-22 直播原稿](../零外品牌-创始人IP双轨操盘_v1.0/数据附件/直播原稿_20261222/原始直播稿_Code_20261222.txt)；事实只用 [06 已核事实与红线](../零外品牌-创始人IP双轨操盘_v1.0/06-零外落地事实与红线.md)。",
        "> 全部是**脚本草稿**：8 条可进合规终审；R13 / R18 / R19 / R20 这 4 条要等合规口径，未过审不拍。",
        "> 时长按口播 3.8 字/秒估算（含短停顿），不是实测；以老板本人试读为准。",
        "",
        "## 先拍哪 5 条",
        "",
        "**R11 → R22 → R14 → R12 → R15**。R11 是老板原稿话题30 的原话化用；R22 是全系列的定调；R14 从“生产企业写的不是零外”接住最现实的疑问；R12 重做旧 15 条里唯一 2 单的母题；R15 教人看成分表的位置。",
        "",
        "## 合规总闸（先在脑子里过一遍）",
        "",
        "- 功效只念备案原文六项：柔和水润、密集滋润、改善干燥粗糙、清爽沁透补水、焕发水嫩美颜、细嫩光滑。",
        "- 「舒缓」只出现在产品全名「零外舒缓保湿面膜」中；不当功效讲。R18 是专门解释这一点，必须合规先过。",
        "- 不说修护 / 急救 / 敏感肌适用 / 高浓度 / 无添加 / 纯天然 / 十年研发 / 自有工厂 / 自研；不报价、不比价、不提洁面。",
        "- 不适先停用；不承诺任何人用了会怎样；第一次用先在耳后或下颌局部试（需要时）。",
        "- 标题、口播、字幕、置顶评论、封面都要过同一套检查；不要用否定句夹带禁用词做钩子。",
        "- 包装原文、生产企业、备案号、成分表顺序：拍前逐项对照实物；有一处不一致，停拍。",
        "",
    ]
    for s in SCRIPTS:
        lines += [
            f"## {s['rid']} · {s['title']}",
            "",
            f"- **轨道**：{s['track']} · **时长**：约 {s['seconds']} 秒（{s['stats']['chars']} 字，口播估时）",
            f"- **状态**：{s['state']}" + (" · 先过合规，未过审不拍" if s["state"] == STATUS_AMBER else " · 仍需合规终审"),
            f"- **母题 / 来源**：{s['mother']}",
            f"- **钩子类型**：{HOOK_TYPE[s['rid']]}",
            f"- **备选钩子**：① {HOOK_ALT[s['rid']][0]} ② {HOOK_ALT[s['rid']][1]}",
            f"- **对谁说话（本轮假设）**：{s['audience']}",
            f"- **用户的问题**：{s['question']}",
            f"- **证据 / 出处**：{s['evidence']}",
            f"- **不能说 / 注意**：{s['avoid']}",
            f"- **为什么写这条**：{s['why']}",
            f"- **口吻自检**：你 {s['stats']['ni']} 次 · 我 {s['stats']['wo']} 次 · 平均句长 {s['stats']['avg_sentence']} 字",
            "",
            "| 时间 | 阶段 | 画面 / 动作 | 口播（逐字） |",
            "|---|---|---|---|",
        ]
        for b in s["beats_t"]:
            lines.append(
                f"| {b['t']} | {b['stage']} | {md_escape_cell(b['visual'])} | {md_escape_cell(b['line'])} |"
            )
        lines += [
            "",
            f"- **发布文案（备选）**：{s['caption']}",
            f"- **封面大字**：{s['cover']}",
            f"- **置顶评论**：{s['comment']}",
            "",
            "> 状态：脚本草稿 · 未拍 · 待合规终审。",
            "",
        ]
    return "\n".join(lines) + "\n"


def build_teleprompter_md() -> str:
    lines = [
        "# 零外DD · 口播提词版（v0.2.1 钩子加强版）",
        "",
        "> 只留口播。拍摄时看这一份。时间按 3.8 字/秒估，以老板试读为准。",
        "> **v0.2.1：开头钩子已重写**；每条脚本后面附 2 个备选钩子（同一条只换钩子，别的不动）。",
        "> **状态**：8 条可进合规终审；R13 / R18 / R19 / R20 等合规确认后再拍。",
        "",
    ]
    for s in SCRIPTS:
        lines += [
            f"## {s['rid']} · {s['title']}",
            "",
            f"*{s['track']} · 约 {s['seconds']} 秒 · {s['state']}*",
            "",
        ]
        for b in s["beats_t"]:
            lines.append(f"- {b['line']}")
        lines += [
            "",
            f"**备选钩子（只换第一句）**：① {HOOK_ALT[s['rid']][0]}　② {HOOK_ALT[s['rid']][1]}",
            "",
            "---",
            "",
        ]
    return "\n".join(lines) + "\n"


def build_topics_csv() -> str:
    path = OUT / "选题表_v0.2.csv"
    cols = [
        "编号", "标题", "轨道", "对应母题", "状态", "用户问题", "钩子类型",
        "主钩子", "备选钩子1", "备选钩子2", "证据",
        "为什么写", "口播主线", "预估时长(秒)", "字数", "你", "我",
        "发布文案", "封面大字", "置顶评论",
    ]
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for s in SCRIPTS:
            w.writerow([
                s["rid"], s["title"], s["kind"], s["mother"], s["state"],
                s["question"], HOOK_TYPE[s["rid"]],
                " ".join(b["line"] for b in s["beats_t"][:HOOK_BEATS.get(s["rid"], 1)]),
                HOOK_ALT[s["rid"]][0], HOOK_ALT[s["rid"]][1],
                s["evidence"], s["why"],
                " / ".join(b["line"] for b in s["beats"]),
                s["seconds"], s["stats"]["chars"], s["stats"]["ni"], s["stats"]["wo"],
                s["caption"], s["cover"], s["comment"],
            ])
    return str(path)


ORDER = ["R11", "R22", "R14", "R12", "R15", "R16", "R17", "R21", "R13", "R18", "R19", "R20"]
BY_RID = {s["rid"]: s for s in SCRIPTS}

EV_SHORT = {
    "R11": "老板原稿话题30；备案六项；备案号",
    "R22": "已核：背面有备案号、成分表、生产企业",
    "R14": "广东伊美生物科技有限公司（清远）；ODM；无自有工厂",
    "R12": "精油两个成分名；备案六项；备案号",
    "R15": "成分表第7/8位，排卡波姆之后",
    "R16": "备案号；备案六项；06 口径",
    "R17": "备案六项；个体差异；不适先停用",
    "R21": "备案号；产品名；生产企业；官方查询路径",
    "R13": "白花春黄菊花油、雪松木油；不适先停用",
    "R18": "产品全名；备案六项原文；06 口径",
    "R19": "06：可说“没用传统防腐剂组合”",
    "R20": "06：先耳后试；不说敏感肌适用；含两种精油",
}

HABITS = [
    (
        "01",
        "先接住常见想法，再翻面",
        "“很多人以为，有勇气的人就是不紧张、不害怕。其实不是。”",
        "第81行 · 话题10",
        "先写“很多人觉得……”，再用“其实”翻面。R11 的开头就是这么来的。",
    ),
    (
        "02",
        "“不是……是……”是他的定义句",
        "“心力不是每天都很兴奋，而是你明明知道很难，还是能把自己稳住。”",
        "第62行 · 话题7；另见第83、124行",
        "一句里先否掉一个误会，再给朴素的解释。R13：“不是它不好，是有人就是不耐受。”",
    ),
    (
        "03",
        "大道理一定落到一个小动作上",
        "“货出问题要找你，团队有矛盾要找你，客户半夜发消息，你也会下意识看一眼。”",
        "第26行 · 话题3；另见第90行",
        "少写形容词，多写“翻到背面、指这一行、停一下”。R21 把“备案号可查”落成三步。",
    ),
    (
        "04",
        "话不说满，给自己留一点余地",
        "“没有哪一种一定更好，只是累的地方不一样。”",
        "第46行 · 话题5；正文“可能”12次、“不一定”7次",
        "把“肯定、必然、一定有效”换成“可能、不一定、我不敢说”。R12：“别人用着好，也不一定就适合你。”",
    ),
    (
        "05",
        "敢认“我不知道”“我做不到”",
        "“人越做事情，越知道自己不知道什么。”",
        "第239行 · 话题30；另见第124、235行",
        "不装专家，也不把“不知道”说成委屈。“这个我不确定，我去核实”本身就是可信的话。",
    ),
    (
        "06",
        "“你”在句子中间，“我”不端着",
        "“你得先弄明白，自己到底是想换一种活法，还是只是现在上得有点烦。”",
        "第10行 · 话题1；正文 69 次“你”、13 次“我”",
        "一段里至少一个“你”的动作。把“我承诺”换成“你翻到背面看”。R12 有 10 个“你”，R14 有 5 个“你”、0 个“我”。",
    ),
    (
        "07",
        "结尾留一句短话，不喊口号",
        "“所以赚钱是结果，创业是过程。” / “信任比一次成交重要。”",
        "第19行 · 话题2；第239行 · 话题30",
        "前面铺长句，最后用一句 15–25 字的判断收。R22：“正面可以打动人，背面才经得起查。”",
    ),
    (
        "08",
        "先让一步，不催",
        "“刚进来的朋友，不用特意打招呼，也不用急着买东西。”",
        "第1行 · 开场白；另见第90、171行",
        "CTA 写“买不买没关系”“你可以先看看”。不写“最后 X 单、赶紧下单、错过就没了”。",
    ),
]

EXTRA_CSS = """
.voice-meter{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin:12px 0 16px}
.meter-card{background:var(--card);border:1px solid var(--line);padding:15px 18px}
.meter-card h3{font-size:16px;margin-bottom:9px}
.meter-card .m-sub{font-size:10.5px;color:var(--muted);margin-bottom:6px}
.m-row{display:grid;grid-template-columns:88px minmax(0,1fr) 58px;gap:8px;align-items:center;margin:6px 0;font-size:10.5px}
.m-row .who{color:var(--muted)}
.m-row.now .who{color:var(--deep);font-weight:800}
.m-track{height:13px;background:var(--grey);position:relative;border:1px solid #E8E2D5}
.m-fill{display:block;height:100%;background:#C8BFA8}
.m-fill.boss{background:var(--sage)}
.m-fill.v01{background:#E3B7B7}
.m-fill.v02{background:var(--green)}
.m-row b{font-family:Georgia,serif;color:var(--deep);font-size:15px;text-align:right}
.m-val{font-size:9.5px;color:var(--muted);font-weight:400;margin-left:3px}
.habit-card{position:relative;padding-top:18px}
.habit-card .hn{position:absolute;top:13px;right:15px;font-family:Georgia,serif;font-size:20px;color:#D8D1BE}
.habit-card h3{font-size:18px;padding-right:32px}
.habit-card .hq{margin:8px 0 5px;padding:9px 11px;background:var(--pale);border-left:3px solid var(--sage);font-size:12px;line-height:1.75;color:#34472A}
.habit-card .hs{font-size:9.5px;color:var(--muted);margin-bottom:6px}
.habit-card .hw{font-size:11px;line-height:1.7;color:#4A5B3D;margin:0}
.script-question{font-size:11px;color:var(--muted);padding:8px 18px 0}
.script-question b{color:var(--deep)}
.topic-table td:nth-child(3){min-width:190px}
.topic-table td:nth-child(5){min-width:130px}
.topic-table td:nth-child(6){min-width:145px}
.topic-table a{color:inherit;font-weight:800}
.topic-table .pri{font-family:Georgia,serif;color:var(--green);font-weight:800}
.first-five{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:8px;margin:10px 0 14px}
.first-five .ff{background:var(--card);border:1px solid var(--line);border-top:3px solid var(--green);padding:10px 11px;font-size:10.5px;line-height:1.55;color:#4A5B3D}
.first-five .ff b{display:block;font-family:Georgia,serif;color:var(--green);font-size:17px;line-height:1.2}
.first-five .ff span{display:block;color:var(--muted);font-size:9.5px;margin-top:3px}
.rewrite-table td:nth-child(1){width:42%}
.rewrite-table td:nth-child(2){width:43%}
.quote-src{color:var(--muted);font-size:9.5px}
.minilink{font-size:10.5px}
.voice-callout{display:flex;gap:16px;align-items:baseline;flex-wrap:wrap}
.voice-callout b{font-size:15px}
@media(max-width:1100px){.first-five{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:800px){.voice-meter{grid-template-columns:1fr}.first-five{grid-template-columns:1fr}}
"""


def _tag(state: str) -> str:
    if state == STATUS_GREEN:
        return '<span class="tag green">可进合规终审</span>'
    return '<span class="tag amber">待合规确认</span>'


def build_html() -> str:
    s = all_stats()
    total_chars = s["chars"]
    v02_ni = round(s["ni"] / total_chars * 1000, 1)
    v02_wo = round(s["wo"] / total_chars * 1000, 1)
    voice_rows = [
        ("每千字“你”", 14.7, 11.2, v02_ni, "把话递回给“你”"),
        ("每千字“我”", 2.8, 22.5, v02_wo, "v0.1 是第一人称宣誓；v0.2 把“我”收回来"),
        ("平均句长（字）", 27.0, 19.7, s["avg_sentence"], "v0.1 切得太碎；v0.2 往回调，还留一点短句"),
        ("“其实”", 9, 0, "".join(b["line"] for x in SCRIPTS for b in x["beats"]).count("其实"), "先绕到背面，再翻过来"),
        ("“可能”", 12, 0, "".join(b["line"] for x in SCRIPTS for b in x["beats"]).count("可能"), "话不说满"),
        ("“不是”", 36, 5, "".join(b["line"] for x in SCRIPTS for b in x["beats"]).count("不是"), "“不是……是……”的定义句"),
    ]
    voice_table_rows = "\n".join(
        f'<tr><td><b>{html.escape(a)}</b></td><td class="num">{b}</td>'
        f'<td class="num">{c}</td><td class="num" style="color:var(--deep);font-weight:800">{d}</td>'
        f'<td>{html.escape(e)}</td></tr>'
        for a, b, c, d, e in voice_rows
    )

    habit_cards = "\n".join(
        f'''<div class="card habit-card">
  <div class="hn">{n}</div>
  <h3>{html.escape(title)}</h3>
  <div class="hq">{html.escape(q)}</div>
  <div class="hs">{html.escape(src)}</div>
  <p class="hw">{html.escape(how)}</p>
</div>'''
        for n, title, q, src, how in HABITS
    )

    def meter_card(title, sub, rows):
        body = []
        for who, val, cls in rows:
            pct = min(100, val / 30 * 100)
            body.append(
                f'<div class="m-row {cls}"><span class="who">{who}</span>'
                f'<span class="m-track"><i class="m-fill {cls}" style="width:{pct:.1f}%"></i></span>'
                f'<b>{val}<span class="m-val">次</span></b></div>'
            )
        return (
            f'<div class="meter-card"><h3>{title}</h3><div class="m-sub">{sub}</div>'
            + "".join(body)
            + "</div>"
        )

    meters = (
        '<div class="voice-meter">'
        + meter_card(
            "每千字“我”的出现次数",
            f"v0.2.1 写完后为 {v02_wo}；原稿 2.8；v0.1 22.5。",
            [("老板原稿", 2.8, "boss"), ("v0.1 十条", 22.5, "v01"), ("v0.2 十二条", v02_wo, "v02")],
        )
        + meter_card(
            "每千字“你”的出现次数",
            f"原稿 14.7；v0.1 11.2；v0.2.1 {v02_ni}。不是越多越好——只是别把自己当主角。",
            [("老板原稿", 14.7, "boss"), ("v0.1 十条", 11.2, "v01"), ("v0.2 十二条", v02_ni, "v02")],
        )
        + "</div>"
    )

    rewrite_rows = "\n".join(
        f"<tr><td>{html.escape(a)}</td><td>{html.escape(b)}</td><td>{html.escape(c)}</td></tr>"
        for a, b, c in REWRITES
    )

    topic_rows = []
    for idx, rid in enumerate(ORDER, 1):
        x = BY_RID[rid]
        topic_rows.append(
            f'<tr><td class="pri">{idx}</td><td><b>{rid}</b></td>'
            f'<td><a href="#{rid.lower()}">{html.escape(x["title"])}</a></td>'
            f'<td>{"A" if x["kind"] == "A" else "B"} 轨</td>'
            f'<td>{html.escape(x["question"])}</td>'
            f'<td>{html.escape(EV_SHORT[rid])}</td>'
            f'<td>{_tag(x["state"])}</td></tr>'
        )
    topic_table = "\n".join(topic_rows)

    first_five = "".join(
        f'<div class="ff"><b>{rid}</b>{html.escape(BY_RID[rid]["title"])}<span>{html.escape(BY_RID[rid]["kind"])} 轨 · {BY_RID[rid]["state"]}</span></div>'
        for rid in ORDER[:5]
    )

    nav = "\n".join(
        f'<a href="#{rid.lower()}"><b>{rid} · {BY_RID[rid]["kind"]}轨</b>{html.escape(BY_RID[rid]["title"])}</a>'
        for rid in ORDER
    )

    cards = []
    for rid in ORDER:
        x = BY_RID[rid]
        rows = "\n".join(
            f'<tr><td>{b["t"]}</td><td>{html.escape(b["stage"])}</td>'
            f'<td>{html.escape(b["visual"])}</td><td>{html.escape(b["line"])}</td></tr>'
            for b in x["beats_t"]
        )
        track_cls = "track b" if x["kind"] == "B" else "track"
        cards.append(
            f'''<article class="script-card" id="{rid.lower()}">
  <div class="script-card-head">
    <div>
      <div class="script-code"><b>{rid}</b> · 母题 {html.escape(x["mother"])} · {html.escape(x["state"])}</div>
      <h2>{html.escape(x["title"])}</h2>
    </div>
    <div class="script-badge"><span class="{track_cls}">{html.escape(x["track"])}</span><span class="dur">约 {x["seconds"]} 秒 · {x["stats"]["chars"]} 字 · 竖屏 9:16</span></div>
  </div>
  <div class="script-question"><b>用户的问题：</b>{html.escape(x["question"])}　<b>钩子类型：</b>{html.escape(HOOK_TYPE[rid])}</div>
  <div class="script-meta">
    <div><b>对谁说话（本轮假设）</b>{html.escape(x["audience"])}</div>
    <div><b>证据 / 出处</b>{html.escape(x["evidence"])}</div>
    <div><b>不能说 / 注意</b>{html.escape(x["avoid"])}</div>
  </div>
  <div class="script-body"><table><thead><tr><th>时间</th><th>阶段</th><th>画面 / 动作</th><th>口播（逐字）</th></tr></thead><tbody>{rows}</tbody></table></div>
  <div class="script-quote">
    <p><b>为什么写这条：</b>{html.escape(x["why"])}</p>
    <p><b>备选钩子（只换第一句）：</b>① {html.escape(HOOK_ALT[rid][0])}　② {html.escape(HOOK_ALT[rid][1])}</p>
    <p><b>发布文案：</b>{html.escape(x["caption"])}</p>
    <p><b>封面大字：</b>{html.escape(x["cover"])}　<b>置顶评论：</b>{html.escape(x["comment"])}</p>
  </div>
  <div class="script-note">
    <div><b>怎么拍</b>固定机位、同一件衣服、同一张干净白桌；翻到背面 → 指一行 → 读原文 → 说边界 → 收口。少演，别即兴加话。</div>
    <div class="warn"><b>拍前必须核对</b>包装原文、备案号、生产企业、成分表位置。与本文不一致 → 停拍，先找产品 / 合规。未过合规不拍、不发、不投。</div>
  </div>
  <div class="section-foot">口吻自检：你 {x["stats"]["ni"]} 次 · 我 {x["stats"]["wo"]} 次 · 平均句长 {x["stats"]["avg_sentence"]} 字 · 状态：脚本草稿，待合规终审。事实边界见 <a href="../零外品牌-创始人IP双轨操盘_v1.0/06-零外落地事实与红线.md">06 已核事实与红线</a>。</div>
</article>'''
        )
    cards_html = "\n".join(cards)

    return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>零外DD · 老板口吻 · 选题与口播 v0.2.1 · 2026-12-24</title>
<link rel="stylesheet" href="assets/style.css">
<style>{EXTRA_CSS}</style>
</head>
<body>
<div class="wrap">
  <div class="topbar">
    <a class="brand" href="../README.md"><span class="mk">零</span><span><b>零外 LINGWAI</b><small>BOSS VOICE · 选题与口播 v0.2.1 · 2026-12-24</small></span></a>
    <nav>
      <a href="#voice">口吻</a>
      <a href="#topics">选题</a>
      <a href="#scripts">12 条口播</a>
      <a href="#rewrite">改写对照</a>
      <a href="#gate">合规闸</a>
      <a href="../零外品牌-素材五维与10条脚本_v0.1/index.html">← 素材复盘</a>
    </nav>
  </div>

  <header class="hero">
    <div>
      <div class="eyebrow">BOSS VOICE · 12 SCRIPTS · 2026-12-24 · v0.2.1 钩子加强版</div>
      <h1>把老板的话，<br>写回老板嘴里。</h1>
      <p>v0.1 的十条脚本，事实和边界都对；但口播里有 <b>42 个“我”、只有 21 个“你”</b>，句子也比老板本人短了一截——读起来像“品牌声明”，不像零外DD 坐在那儿跟你聊。这一版，用<a href="../零外品牌-创始人IP双轨操盘_v1.0/数据附件/直播原稿_20261222/原始直播稿_Code_20261222.txt">老板 12-22 直播原稿</a>的 30 个话题、5,438 字，拆他的说话习惯，写 <b>12 个新选题的逐字口播</b>。事实仍只用 <a href="../零外品牌-创始人IP双轨操盘_v1.0/06-零外落地事实与红线.md">06 已核</a>；4 条合规没过的，先别拍。</p>
    </div>
    <div class="side">
      <div class="k">这一批</div>
      <b>12 个新选题</b>
      <small>5 条 A 轨 + 7 条 B 轨。接 v0.1 的 R01–R10，不重复那 10 个母题。</small>
      <div class="k">先拍</div>
      <b>R11 → R22 → R14<br>→ R12 → R15</b>
      <small>8 条可进合规终审 · 4 条待合规确认先别拍</small>
    </div>
  </header>

  <div class="kpi-grid">
    <div class="kpi green"><div class="l">新选题 = 新口播</div><div class="v">12</div><div class="s">5 条 A 轨 + 7 条 B 轨</div></div>
    <div class="kpi green"><div class="l">可进合规终审</div><div class="v">8</div><div class="s">仍要合规签字，不是放行</div></div>
    <div class="kpi amber"><div class="l">待合规确认</div><div class="v">4</div><div class="s">R13 R18 R19 R20 先不拍</div></div>
    <div class="kpi"><div class="l">每千字“我”</div><div class="v">{v02_wo}</div><div class="s">v0.1 是 22.5 · 原稿 2.8</div></div>
    <div class="kpi"><div class="l">每千字“你”</div><div class="v">{v02_ni}</div><div class="s">v0.1 是 11.2 · 把话递回给“你”</div></div>
    <div class="kpi"><div class="l">平均句长（字）</div><div class="v">{s["avg_sentence"]}</div><div class="s">v0.1 19.7 · 老板原稿 27.0</div></div>
  </div>

  <div class="callout amber"><b>先看一句最要紧的：不是老板不会说，是 v0.1 没照着他说话。</b> 这批做的，是把事实用他的说法讲出来；<b>不是降低合规标准</b>。所有引文 / 数据口径在 <a href="01-老板口吻拆解.md">01 口吻拆解</a> 与 <a href="../零外品牌-创始人IP双轨操盘_v1.0/06-零外落地事实与红线.md">06 红线</a> 里。全部仍是脚本草稿。<br><b>v0.2.1：12 条开头钩子全部重写</b>（主钩子 + 2 个备选）；见 <a href="05-钩子重写_v0.2.1.md">05-钩子重写</a>。</div>

  <section class="section" id="voice">
    <div class="sec-head"><div><div class="title"><span class="no">01</span><h2>老板怎么说话：8 个习惯</h2></div><p>同一把尺：原稿正文 4,678 字 / v0.1 口播 1,867 字 / v0.2 口播 {total_chars} 字。简单字符串计数，只作方向。</p></div><span class="tag green">口吻依据</span></div>
    <div class="tbl-wrap"><table>
      <thead><tr><th>同一把尺</th><th>老板原稿（正文）</th><th>v0.1 十条</th><th>v0.2 这十二条</th><th>读法</th></tr></thead>
      <tbody>{voice_table_rows}</tbody>
    </table></div>
    {meters}
    <div class="grid2">{habit_cards}</div>
    <div class="callout">一句话：v0.1 是“我要把原文读给你听”；v0.2 是“<b>你自己翻到背面看一眼</b>”。完整拆解见 <a href="01-老板口吻拆解.md">01-老板口吻拆解.md</a>。</div>
  </section>

  <section class="section" id="topics">
    <div class="sec-head"><div><div class="title"><span class="no">02</span><h2>12 个选题：先拍哪 5 条</h2></div><p>不是“有话题就拍”：每条都要离买面膜近、老板能说、证据能拍、能过合规。</p></div><span class="tag green">选题表</span></div>
    <div class="callout"><b>数据底色：</b>30 天旧素材 ¥568.63 / 7 单 / GMV ¥329.30 / ROI 0.58；<b>0 条可放量、10 条不合格、2 条观察、3 条样本不足</b>。产品/信任组 3 条拿 6/7 单，但 <b>7 单只算方向</b>。这 12 条不靠泛情绪、不靠编故事、不碰价格与洁面。</div>
    <div class="first-five">{first_five}</div>
    <div class="tbl-wrap"><table class="topic-table">
      <thead><tr><th>拍序</th><th>编号</th><th>对外标题（暂定）</th><th>轨</th><th>用户的问题</th><th>证据</th><th>状态</th></tr></thead>
      <tbody>{topic_table}</tbody>
    </table></div>
    <div class="callout amber"><b>4 条待合规先别拍：</b>R13（S-04 香味/精油）、R18（S-07“舒缓”）、R19（S-17“零添加”）、R20（S-11 敏感肌）。文字都写好放在下面的脚本里，是给合规看的工作稿；未过审不拍、不发、不投。完整取舍理由见 <a href="02-选题表_v0.2.md">02-选题表_v0.2.md</a>。</div>
  </section>

  <section class="section" id="scripts">
    <div class="sec-head"><div><div class="title"><span class="no">03</span><h2>12 条逐字口播 · 钩子加强版</h2></div><p>时间按 3.8 字/秒估算，含短停顿；以老板本人试读为准。只改一个变量时，不要顺手改别的。</p></div><span class="tag green">可拍版</span></div>
    <div class="script-intro"><b>用法：</b>先看每条的“用户的问题 / 证据 / 不能说”；试读用 <a href="04-提词版_12条.md">04-提词版</a>；拍时看下面的画面 / 动作。状态是“待合规确认”的 4 条，未过审不拍。<br><b>口径：</b>功效只念备案原文六项；「舒缓」只作产品全名的一部分；不承诺效果；不报价；不适先停用；拍前照实物再核包装原文。</div>
    <div class="script-nav">{nav}</div>
    {cards_html}
  </section>

  <section class="section" id="rewrite">
    <div class="sec-head"><div><div class="title"><span class="no">04</span><h2>改写对照：同一件事，老板会怎么说</h2></div><p>左：v0.1 的口播。右：v0.2 的口播。最后列：改了什么。</p></div><span class="tag green">前 / 后</span></div>
    <div class="tbl-wrap"><table class="rewrite-table">
      <thead><tr><th>v0.1 的口播</th><th>口播 2.0</th><th>改了什么</th></tr></thead>
      <tbody>{rewrite_rows}</tbody>
    </table></div>
  </section>

  <section class="section" id="gate">
    <div class="sec-head"><div><div class="title"><span class="no">05</span><h2>红线与拍前核对</h2></div><p>口吻是说法，不是证据。下列一条不能松。</p></div><span class="tag red">硬闸</span></div>
    <div class="grid3">
      <div class="card"><h3>可以说（已核）</h3><ul style="font-size:11.5px;line-height:1.8;padding-left:18px;margin:5px 0 0;color:#4A5B3D">
        <li>产品全名：零外舒缓保湿面膜</li>
        <li>备案号：粤G妆网备字2026255966</li>
        <li>备案原文六项：柔和水润、密集滋润、改善干燥粗糙、清爽沁透补水、焕发水嫩美颜、细嫩光滑</li>
        <li>成分：库拉索芦荟叶水（第一位）；积雪草、马齿苋（第7/8位，排卡波姆后）；白花春黄菊花油、雪松木油；泛醇、甘草酸二钾等</li>
        <li>生产企业：广东伊美生物科技有限公司（清远）；ODM；无自有工厂；品牌对产品定义与验收负责</li>
      </ul></div>
      <div class="card"><h3>不能说 / 不能延伸</h3><ul style="font-size:11.5px;line-height:1.8;padding-left:18px;margin:5px 0 0;color:#4A5B3D">
        <li>修护 / 急救 / 敏感肌适用 / 抗敏 / 高浓度 / 无添加 / 纯天然</li>
        <li>舒缓当功效（只可产品全名）</li>
        <li>十年研发 / 自有工厂 / 自研 / 大牌同厂 / 平替</li>
        <li>美白 / 祛痘 / 抗老 / 缩毛孔（无备案）</li>
        <li>“敷完不干 / 明天不卡粉 / 立刻有效”</li>
        <li>价格 / 比价 / 最低 / 亏本；洁面</li>
      </ul></div>
      <div class="card"><h3>拍前 5 个核对</h3><ul style="font-size:11.5px;line-height:1.8;padding-left:18px;margin:5px 0 0;color:#4A5B3D">
        <li>产品名 / 备案号 / 生产企业，和实物一致</li>
        <li>六项原文逐字，不加字（含标点）</li>
        <li>成分表顺序：第一行；第7/8位；精油两行</li>
        <li>“舒缓”只出现在产品全名</li>
        <li>标题 / 封面 / 字幕 / 置顶：同一套合规检查</li>
      </ul></div>
    </div>
    <div class="callout"><b>原稿能借的只有“说法”。</b>洁面 / 洗面奶的语句、家庭与创业内容、“十年渠道”、任何原稿没写过的经历，都不能搬进面膜素材。R21 的查询路径参考 <a href="http://mpa.gd.gov.cn/gkmlpt/content/4/4706/post_4706679.html">广东省药监局 2025-05-06 科普</a>：国家药监局官网 → 化妆品查询，或“化妆品监管”APP。只拍官方入口，不放未核实截图。</div>
    <div class="callout red"><b>数据结论的边界：</b>本批没有“爆款预测”。旧素材只有 7 单，单条最多 3 单；<b>&lt;10 单只读方向</b>。ROI 是整体支付 ROI，不是 7 日结算，也不是利润。先拍、先审、先看数据；不要用“我觉得会爆”加预算。</div>
  </section>

  <div class="foot">
    <div>零外 LINGWAI · 老板口吻 · 选题与口播 v0.2.1 · 2026-12-24 · 事实只用 06 已核；口吻只借原稿说法；不新增故事。</div>
    <nav>
      <a href="README.md">说明</a>
      <a href="01-老板口吻拆解.md">口吻拆解</a>
      <a href="02-选题表_v0.2.md">选题表</a>
      <a href="03-口播脚本_12条.md">拍摄版 MD</a>
      <a href="04-提词版_12条.md">提词版</a>
      <a href="05-钩子重写_v0.2.1.md">钩子重写</a>
      <a href="选题表_v0.2.csv">CSV</a>
    </nav>
  </div>
</div>
</body>
</html>'''


if __name__ == "__main__":
    (OUT / "03-口播脚本_12条.md").write_text(build_scripts_md(), encoding="utf-8")
    (OUT / "04-提词版_12条.md").write_text(build_teleprompter_md(), encoding="utf-8")
    build_topics_csv()
    (OUT / "选题与口播_v0.2.html").write_text(build_html(), encoding="utf-8")
    print("wrote scripts md, teleprompter md, topics csv")
    a = all_stats()
    print("ALL STATS:", a)
    for s in SCRIPTS:
        print(s["rid"], s["seconds"], "s", s["stats"])
    print("total seconds", sum(s["seconds"] for s in SCRIPTS))

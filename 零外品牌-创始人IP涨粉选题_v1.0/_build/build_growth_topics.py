#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build 零外DD · 创始人 IP 涨粉选题 v1.0.

Source of truth for the 18 topics: only the 12-22 live transcript's own topics
(no invented experiences, no product claims) + the IP content line v0.2.
No product selling points, no price, no Qianchuan conversion promises.
"""
from __future__ import annotations

import csv
import html
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent

# group: main / backup. tier: "先拍" for the first five.
TOPICS = [
    {
        "id": "G01", "title": "上班的累，和创业的累，不是一种累",
        "series": "《一个老板的实话》", "group": "main", "tier": "先拍",
        "audience": "打工人 × 创业者",
        "hook": "上班累了，可以下班；创业累了，人回家了，脑子还在公司。",
        "quote": "没有哪一种一定更好，只是累的地方不一样。", "src": "原稿话题5 · 第39–46行",
        "outline": [
            "上班的累，很多时候是事情不由你决定：任务压下来，你得接着，下班还能跟朋友吐槽两句。",
            "创业的累不一样。很多时候没人逼你，是你自己不敢停：公司是你的，方向是你定的，结果不好也没人替你扛。",
            "上班累了，可以把工作先放下；创业累了，人坐在家里，脑子里还是公司的事。没有哪一种一定更好，只是累的地方不一样。",
        ],
        "why": "打工人、创业者都能认领；最容易转发给同事 / 老板，也最容易在评论区吵起来。",
        "follow": "关注我，听一个正在创业的人，说点实话。",
        "note": "不要站队说哪种更高级；以“没有哪一种一定更好”收尾。",
    },
    {
        "id": "G02", "title": "做老板以后，为什么越来越难跟人说心里话",
        "series": "《一个老板的实话》", "group": "main", "tier": "先拍",
        "audience": "企业主 / 管理者 / 合伙人",
        "hook": "老板看起来认识很多人。但能说心里话的，反而没几个。",
        "quote": "不是身边没人，而是你讲出去的每一句话，都可能影响别人怎么判断这件事。", "src": "原稿话题6 · 第48–55行",
        "outline": [
            "有些话不能跟员工说，怕影响团队状态；有些话不能跟合伙人全说；家里人也不一定适合听，说了只会让他们担心。",
            "不是身边没人，而是你讲出去的每一句话，都可能影响别人怎么判断这件事。",
            "所以老板看起来认识很多人，真正能放心说两句心里话的人，反而不多。",
        ],
        "why": "老板群体的隐秘心事；同行会评论“这就是我”，普通人也会想看完：老板到底在想什么。",
        "follow": "你也有这种时候吗？评论区说说。关注我，下一条接着聊。",
        "note": "不卖惨、不控诉员工 / 家人；原意是“说话要负责”，不是“当老板很苦”。",
    },
    {
        "id": "G03", "title": "创业到最后，拼的其实是心力",
        "series": "《一个老板的实话》", "group": "main", "tier": "",
        "audience": "创业者 / 业务负责人",
        "hook": "很多人不是输在不会做，是人先撑不住了。",
        "quote": "心力不是每天都很兴奋，而是你明明知道很难，还是能把自己稳住。", "src": "原稿话题7 · 第57–62行",
        "outline": [
            "能力当然重要，资源、产品、投放都重要。但事情做到后面你会发现，很多人不是输在不会做，而是人先撑不住了。",
            "事情顺的时候，谁都有干劲。难的是连续几个月没有结果，货压在那里，投流亏了，团队也给不出方向，这时候还能不能每天起床，把今天该做的事做好。",
            "心力不是每天都很兴奋，而是你明明知道很难，还是能把自己稳住。",
        ],
        "why": "创业者的“心力”共鸣；“不是输在不会做，是人先撑不住”适合截图转发。",
        "follow": "关注我，听一个还在路上的老板说点实话。",
        "note": "不编具体亏损数字；不说“心力决定一切”。",
    },
    {
        "id": "G04", "title": "现在的我，不想再跟别人比快慢了",
        "series": "《一个老板的实话》", "group": "main", "tier": "先拍",
        "audience": "在比较中焦虑的 25–45 岁",
        "hook": "以前看谁起号、谁卖得好，我心里就急。现在不看了。",
        "quote": "每个人手里的牌不一样，阶段也不一样。有人跑得快，有人走得稳。", "src": "原稿话题18 · 第140–145行",
        "outline": [
            "以前会一直看别人：谁起了一个号，谁的品牌卖得好，谁又拿到结果了。看完心里就急。",
            "现在觉得，每个人手里的牌不一样，阶段也不一样。有人跑得快，有人走得稳。",
            "我只要知道自己今天比昨天多做了一点什么，就够了。一直盯着别人，路反而会越走越窄。",
        ],
        "why": "反内卷、反比较的大共鸣；25–45 职场人收藏；金句密度高。",
        "follow": "你现在最容易被谁“比”到？评论区说。关注我，看一个不急着比快慢的老板。",
        "note": "不是“躺平”；不嘲讽努力的人。",
    },
    {
        "id": "G05", "title": "人真正成熟，是从承认自己有限开始",
        "series": "《一个老板的实话》", "group": "main", "tier": "先拍",
        "audience": "30+ 成长中的人",
        "hook": "年轻的时候，总觉得只要够努力，什么都能做好。后来才知道，有些事，你就是做不好。",
        "quote": "承认有限，不是认输。是知道什么该认真做，什么该放下，不再跟所有事情硬顶。", "src": "原稿话题15 · 第119–124行",
        "outline": [
            "年轻的时候，总觉得只要够努力，什么都能做好。后来才知道，人的时间、精力、能力都是有限的。",
            "有些事你就是做不好，有些人你就是留不住，有些机会错过了，也不一定还会再来。",
            "承认有限，不是认输。是知道什么该认真做，什么该放下，不再跟所有事情硬顶。做产品也一样：有些事做不了，我不硬揽。",
        ],
        "why": "30+ 的成长顿悟；“承认有限，不是认输”很利于收藏 / 转发。",
        "follow": "关注我，一个还在学着承认有限的老板。",
        "note": "用“我后来才知道”，不用“你应该”；别写成成功学。",
    },
    {
        "id": "G06", "title": "越长大，越不想急着解释自己",
        "series": "《一个老板的实话》", "group": "main", "tier": "",
        "audience": "被误解过的人 / 30+",
        "hook": "以前被误解，我恨不得把前因后果全讲清楚。现在，不讲了。",
        "quote": "不是变得冷漠了，是精力有限。", "src": "原稿话题13 · 第105–110行",
        "outline": [
            "以前被人误解，恨不得把前因后果全讲清楚。现在慢慢觉得，有些人不需要懂你，有些事也不是解释清楚就有用。",
            "你讲得越多，别人反而越容易按自己的想法理解你。",
            "不是变得冷漠了，是精力有限。懂你的人，说几句就够；不懂的人，把事情做好，比反复证明自己更省力。",
        ],
        "why": "被误解、被贴标签的共鸣；评论区天然有故事，话题能延续。",
        "follow": "关注我，听一个越来越不爱解释的老板，慢慢说。",
        "note": "不冷漠、不说“沉默更高级”；落点是精力有限。",
    },
    {
        "id": "G07", "title": "当爸以后，我才听懂父母当年的啰嗦",
        "series": "《当爸以后》", "group": "main", "tier": "",
        "audience": "有孩子的人 / 30+ 子女",
        "hook": "年轻的时候，父母一说话我就嫌啰嗦。等自己当了爸，我才听懂。",
        "quote": "你开始能看见，那些话背后其实是担心。", "src": "原稿话题16 · 第126–131行",
        "outline": [
            "年轻的时候，父母讲很多话，我们会觉得啰嗦。等自己到了这个位置才发现，他们当年担心的事情，很多不是随便说说。",
            "一个人要把另一个人照顾大，背后有多少没睡好的夜、没说出来的压力，不到那个时候，确实很难懂。",
            "不是说我们一定要走他们走过的路，而是你开始能看见，那些话背后其实是担心。",
        ],
        "why": "父母与子女的普遍情绪；催泪点，容易转发给家人——先确认家庭公开范围。",
        "follow": "你哪一刻突然听懂了父母的话？评论区讲给我听。",
        "note": "家庭 / 父亲话题先经本人同意；不编具体场景、家人细节。",
    },
    {
        "id": "G08", "title": "有了孩子以后，朋友为什么慢慢就少了",
        "series": "《当爸以后》", "group": "main", "tier": "",
        "audience": "父母 / 30+ 的朋友圈",
        "hook": "有了孩子以后，有些朋友不是吵散的，是慢慢没话了。",
        "quote": "关系不一定是断了，只是从天天见，变成偶尔问一句。", "src": "原稿话题17 · 第133–138行",
        "outline": [
            "不是谁做错了什么，而是每个人的生活重心不一样了。",
            "以前一个电话，大家就能出来坐到半夜。现在有人要带孩子，有人忙工作，时间对不上，聊天也会变少。",
            "关系不一定是断了，只是从天天见，变成偶尔问一句。朋友不是变少了，而是关系慢慢沉下来了。",
        ],
        "why": "30+ 有孩子的人共同处境；评论区容易 @ 朋友；可与 G07 组成“当爸以后”系列。",
        "follow": "把这条转给那个很久没见的朋友吧。关注我，听老板讲点真心话。",
        "note": "家庭 / 孩子话题先经本人同意；不编具体故事或朋友身份。",
    },
    {
        "id": "G09", "title": "我为什么还在坚持早上健身",
        "series": "《老板也是普通人》", "group": "main", "tier": "",
        "audience": "想自律 / 想找回掌控感的人",
        "hook": "每天的事那么多，我为什么还要早起健身？不只是为了身材。",
        "quote": "每天事情那么多，你得有一件事，是自己能说了算的。", "src": "原稿话题19 · 第147–152行",
        "outline": [
            "每天事情那么多，你得有一件事，是自己能说了算的。",
            "早上起来练一会儿，身体醒过来，人也没那么沉。这段时间不回消息，不处理工作，就跟自己待着。",
            "健身到最后，练的不只是肌肉，也是每天把自己重新拉回来。",
        ],
        "why": "自律 / 精力管理；“有一件事是自己能说了算的”有记忆点，也有追更感。",
        "follow": "关注我，看一个每天想把自己重新拉回来的老板。",
        "note": "只讲个人感受；不编健身数据、不给健康建议。",
    },
    {
        "id": "G10", "title": "低成本变帅，先改生活习惯",
        "series": "《老板也是普通人》", "group": "main", "tier": "先拍",
        "audience": "男生 / 想收拾好自己的人（女性也会转给伴侣）",
        "hook": "变帅，真不是先买一堆东西。",
        "quote": "很多时候，变帅不是往身上加东西，而是把那些让你显累、显邋遢的东西去掉。", "src": "原稿话题20 · 第154–161行",
        "outline": [
            "你连续熬夜，再贵的东西也盖不住脸上的累；你一直含胸，再合身的衣服也撑不起来。",
            "先把觉睡好，把脸洗干净，头发整理利落，走路把头抬起来一点。这些事不怎么花钱，但会直接改变一个人的状态。",
            "很多时候，变帅不是往身上加东西，而是把那些让你显累、显邋遢的东西去掉。",
        ],
        "why": "最实用的收藏项；也能破圈到男用户 / 女性转给伴侣；跟护肤品牌气质相合，但不卖货。",
        "follow": "关注我，下一条讲讲：为什么我还在坚持早上健身。",
        "note": "不推荐产品、不谈功效；不嘲笑长相；“干净”不是外貌焦虑。",
    },
    {
        "id": "G11", "title": "少刷一会儿手机，人真的会安静下来",
        "series": "《老板也是普通人》", "group": "main", "tier": "",
        "audience": "刷手机停不下来的人",
        "hook": "你说累，很多时候不是身体累，是脑子一直没停。",
        "quote": "人得有一点安静的时候，不然你都不知道自己最近到底在想什么。", "src": "原稿话题27 · 第211–216行",
        "outline": [
            "有时候我们说自己累，其实不是身体累，是脑子一直没停。",
            "短视频一条接一条，好像看了很多东西，放下手机以后，心里反而更空。",
            "可以给自己留一点时间，睡前半小时少看手机。不是让你干什么大事，就是发发呆，坐一会儿。人得有一点安静的时候。",
        ],
        "why": "所有人刷手机后的疲惫；宽人群共鸣；收藏 + 转发。",
        "follow": "今晚少刷十分钟，关注我，听一个老板慢慢说。",
        "note": "不承诺“治好焦虑 / 失眠”；只说自己的经验。",
    },
    {
        "id": "G12", "title": "勇气不是不害怕",
        "series": "《一个老板的实话》", "group": "main", "tier": "",
        "audience": "正准备开始做点什么的人",
        "hook": "很多人以为，有勇气的人就不害怕。其实，不是。",
        "quote": "勇气不是没有怕，是你怕归怕，手还是伸出去了，话还是讲出来了，人还是站上去了。", "src": "原稿话题10 · 第80–85行",
        "outline": [
            "你第一次站到台前，第一次跟人谈合作，第一次把产品推出去，心里都会慌。",
            "勇气不是没有怕，是你怕归怕，手还是伸出去了，话还是讲出来了，人还是站上去了。",
            "很多事不是等你完全不怕了再做，而是你带着一点怕，先做第一步。",
        ],
        "why": "给“不敢开始”的人；转行、创业、第一次上台都能代入；金句强。",
        "follow": "关注我，一个带着怕也还在往前走的老板。",
        "note": "不道德绑架；不说“不勇敢就失败”。",
    },
    {
        "id": "G13", "title": "月薪3万，为什么还会想出来创业？",
        "series": "《一个老板的实话》", "group": "backup", "tier": "",
        "audience": "打工人 / 想辞职的人",
        "hook": "月薪 3 万，为什么还想出来创业？",
        "quote": "想创业，不代表现在的工作不好，只是你心里可能想要的，已经不只是一份工资了。", "src": "原稿话题1 · 第3–10行（公屏观众故事，需脱敏）",
        "outline": [
            "有人跟我说：月薪 3 万，但觉得到天花板了，想出来创业。",
            "月薪 3 万已经不算低。想创业，不代表现在的工作不好；只是你心里想要的，已经不只是一份工资了。",
            "但你也不能因为“上到头了”，第二天就辞职。你得先弄明白，自己到底是想换一种活法，还是只是现在上得有点烦。",
        ],
        "why": "收入 + 创业的天然争论话题；打工人和创业者都会留言。",
        "follow": "关注我，下一条聊：创业和赚钱，真不是一回事。",
        "note": "公屏观众故事需脱敏 + 授权；不能写成“我月薪3万”；不给职业建议。",
    },
    {
        "id": "G14", "title": "创业和赚钱，真不是一回事",
        "series": "《一个老板的实话》", "group": "backup", "tier": "",
        "audience": "想创业 / 搞钱的人",
        "hook": "创业和赚钱，真不是一回事。",
        "quote": "所以赚钱是结果，创业是过程。", "src": "原稿话题2 · 第12–19行",
        "outline": [
            "上班的时候，你把本职工作做好，公司到时间给你发工资。创业是你先把事情做出来，再看市场愿不愿意为它付钱。",
            "你可能每天都很忙，流水看着也不小，但扣掉货、投流、人工、场地以后，真正落进自己兜里的，未必比上班多。",
            "所以赚钱是结果，创业是过程。",
        ],
        "why": "搞钱人群的强共鸣；也立住“不吹创业”的人设。",
        "follow": "关注我，听一个还没赚到大钱的老板说实话。",
        "note": "不报个人流水 / 收入；不推荐项目、不贬低上班。",
    },
    {
        "id": "G15", "title": "创业以后，时间到底自不自由？",
        "series": "《一个老板的实话》", "group": "backup", "tier": "",
        "audience": "想辞职 / 羡慕自由职业的人",
        "hook": "很多人以为，创业以后时间自由。其实，时间是你自己的了，心里那根弦反而松不下来。",
        "quote": "创业自由的，是你可以决定先做哪件事；不自由的，是这些事最后都得做完。", "src": "原稿话题3 · 第21–28行",
        "outline": [
            "很多人觉得创业以后时间自由，想几点起就几点起。表面确实是这样，不用等谁安排任务，也不用请假。",
            "但实际上，时间是你自己的了，心里那根弦反而松不下来。货出问题要找你，团队有矛盾要找你，客户半夜发消息，你也会下意识看一眼。",
            "创业自由的，是你可以决定先做哪件事；不自由的，是这些事最后都得做完。",
        ],
        "why": "打工人向往的“自由” vs 创业者的现实；对比强、讨论度高。",
        "follow": "关注我，听一个没有真正“下班”的老板说点实话。",
        "note": "不卖惨；不说创业一定好 / 一定差。",
    },
    {
        "id": "G16", "title": "做老板最贵的成本，不写在账单上",
        "series": "《一个老板的实话》", "group": "backup", "tier": "",
        "audience": "生意人 / 准备创业的人",
        "hook": "创业不是没有成本，只是有些成本，不写在账单上。",
        "quote": "创业不是没有成本，只是有些成本，不写在账单上。", "src": "原稿话题4 · 第30–37行",
        "outline": [
            "坏处很现实：收入不稳定，事情没有真正下班的时候。",
            "还有一笔隐性成本，很多人不算：你自己每天工作十几个小时，这些时间本来可以陪家人、休息，或者拿去学别的东西。",
            "还有试错的钱。很多经验不是看书看来的，是真金白银踩坑踩出来的。创业不是没有成本，只是有些成本，不写在账单上。",
        ],
        "why": "生意人共鸣；“不写在账单上的成本”是金句。",
        "follow": "关注我，看一个还在算账的老板怎么继续走。",
        "note": "不编具体金额 / 代价；不要写成“创业惨”故事。",
    },
    {
        "id": "G17", "title": "什么是真正的韧性",
        "series": "《一个老板的实话》", "group": "backup", "tier": "",
        "audience": "正在低谷 / 坚持一件事的人",
        "hook": "真正的韧性，不是永远不倒。是你晚上难受一会儿，第二天还能回来。",
        "quote": "韧性就是你垮一下，还能慢慢把自己拼回来，然后继续走。", "src": "原稿话题8 · 第64–69行",
        "outline": [
            "韧性不是永远不倒，也不是每天都喊口号。",
            "真正的韧性，是今天这件事把你打疼了，你晚上难受一会儿，第二天还能回来；这次做砸了，你不否认自己难受，但也不会因为一次失败，就把所有事情全停掉。",
            "韧性就是你垮一下，还能慢慢把自己拼回来，然后继续走。",
        ],
        "why": "泛人群励志；适合截图 / 收藏 / 转发。",
        "follow": "关注我，一个也在学着“第二天还能回来”的老板。",
        "note": "不喊口号；不要求所有人坚强。",
    },
    {
        "id": "G18", "title": "人为什么会突然想证明自己",
        "series": "《一个老板的实话》", "group": "backup", "tier": "",
        "audience": "心里憋着一口气的人",
        "hook": "有时候人拼命，不是因为多喜欢钱，是心里憋着一口气。",
        "quote": "真正重要的，不是所有人都看见你，而是几年以后，你自己知道这几年没有白过。", "src": "原稿话题9 · 第71–78行",
        "outline": [
            "有时候人拼命，不只是因为多喜欢钱，而是心里憋着一口气。",
            "可能是以前被人看轻过，也可能是不想让家里人失望，或者自己心里有个声音：不想这辈子就这样。",
            "这口气能推着你往前走，但你也别让它把自己拖进去。走到最后你会发现，真正重要的，不是所有人都看见你，而是几年以后，你自己知道这几年没有白过。",
        ],
        "why": "“想证明自己”是很多人心里的秘密；评论区会讲自己的故事。",
        "follow": "关注我，听一个还在证明自己的老板，慢慢说。",
        "note": "别给别人灌鸡汤；承认那口气也会把人拖进去（原稿有这句）。",
    },
]

MAIN = [t for t in TOPICS if t["group"] == "main"]
BACKUP = [t for t in TOPICS if t["group"] == "backup"]
BY_ID = {t["id"]: t for t in TOPICS}

GROUPS = {
    "《一个老板的实话》": [t for t in TOPICS if t["series"] == "《一个老板的实话》"],
    "《当爸以后》": [t for t in TOPICS if t["series"] == "《当爸以后》"],
    "《老板也是普通人》": [t for t in TOPICS if t["series"] == "《老板也是普通人》"],
}


def build_cards_md() -> str:
    L = [
        "# 01 · 创始人IP涨粉选题卡（主推 12 条）",
        "",
        "> 依据：[12-22 直播原稿](../零外品牌-创始人IP双轨操盘_v1.0/数据附件/直播原稿_20261222/原始直播稿_Code_20261222.txt) 与 [06 · 创始人IP内容线 v0.2](../零外品牌-DD素材内容体系_v0.1/06-创始人IP内容线_v0.2.md)。",
        "> **只做人物涨粉，不挂车、不报价、不讲产品功效。** 引文是原稿原话 / 化用；未新增老板经历。",
        "",
        "**先拍：G01 → G02 → G04 → G05 → G10。** G07 / G08 家庭题要本人确认公开范围后再拍。",
        "",
    ]
    for t in MAIN:
        L += [
            f"## {t['id']} · {t['title']}",
            "",
            f"- **栏目**：{t['series']} · **对谁**：{t['audience']} · **优先级**：{t['tier'] or '主推'}",
            f"- **0–3s 钩子**：{t['hook']}",
            f"- **原稿金句**：“{t['quote']}” — {t['src']}",
            f"- **为什么利于涨粉**：{t['why']}",
            f"- **关注理由**：{t['follow']}",
            f"- **注意**：{t['note']}",
            "",
            "**口播骨架**",
            "",
        ]
        for i, line in enumerate(t["outline"], 1):
            L.append(f"{i}. {line}")
        L += ["", "---", ""]
    return "\n".join(L) + "\n"


def build_backup_md() -> str:
    L = [
        "# 02 · 涨粉选题备用 6 条",
        "",
        "> 同源、同口吻、同标准：**不挂车、不报价、不讲产品功效**。适合在主推 12 条上线后，轮换追更。",
        "",
        "| 编号 | 选题 | 0–3s 钩子 | 栏目 | 来自原稿 | 为什么利于涨粉 | 注意 |",
        "|---|---|---|---|---|---|---|",
    ]
    for t in BACKUP:
        L.append(
            f"| **{t['id']}** | {t['title']} | {t['hook']} | {t['series']} | {t['src']} | {t['why']} | {t['note']} |"
        )
    L += ["", "## 口播骨架", ""]
    for t in BACKUP:
        L += [f"### {t['id']} · {t['title']}", "", f"- **金句**：“{t['quote']}”", ""]
        for i, line in enumerate(t["outline"], 1):
            L.append(f"{i}. {line}")
        L += [""]
    return "\n".join(L) + "\n"


def build_csv():
    path = OUT / "涨粉选题_v1.0.csv"
    cols = ["编号", "选题", "栏目", "分组", "优先级", "对谁", "0-3s钩子",
            "原稿金句", "原稿出处", "口播骨架", "为什么利于涨粉", "关注理由", "注意"]
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for t in TOPICS:
            w.writerow([t["id"], t["title"], t["series"], t["group"], t["tier"], t["audience"],
                        t["hook"], t["quote"], t["src"], " / ".join(t["outline"]),
                        t["why"], t["follow"], t["note"]])
    return path


EXTRA_CSS = """
.formula{background:var(--deep);color:#fff;padding:15px 19px;margin:12px 0;font-size:14px;line-height:1.75}
.formula b{color:#D5ECB8}
.logic-steps{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin:12px 0}
.logic-step{background:var(--card);border:1px solid var(--line);padding:13px 15px;font-size:10.5px;line-height:1.65;color:#4A5B3D}
.logic-step b{display:block;font-size:10px;color:var(--green);letter-spacing:.08em;margin-bottom:4px}
.logic-step h3{font-size:17px;margin-bottom:4px}
.growth-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.gcard{background:var(--card);border:1px solid var(--line);border-top:4px solid var(--green);padding:14px 17px 12px}
.gcard.backup{border-top-color:#C18B1A}
.gcard .gmeta{font-family:Georgia,serif;font-size:10px;color:var(--muted);display:flex;gap:6px;align-items:center;flex-wrap:wrap}
.gcard .gmeta .gid{color:var(--green);font-weight:800}
.gcard h3{font-size:18px;margin:4px 0 6px;line-height:1.4}
.gcard .ghook{background:var(--pale);border-left:3px solid var(--sage);padding:8px 10px;font-size:12px;line-height:1.75;margin:5px 0 8px}
.gcard .gline{font-size:10.5px;line-height:1.65;color:#4A5B3D;margin:4px 0}
.gcard .gquote{font-size:11px;line-height:1.7;color:var(--deep);margin:5px 0}
.gcard .gquote span{display:block;font-size:9.5px;color:var(--muted);margin-top:2px}
.gcard ol{padding-left:19px;margin:6px 0;font-size:10.8px;line-height:1.78;color:#3E4E34}
.gcard .gnote{font-size:10px;line-height:1.6;color:var(--muted);border-top:1px solid var(--line);padding-top:6px;margin-top:7px}
.gcard .tier{display:inline-block;font-size:9px;font-weight:800;padding:1px 6px;background:var(--deep);color:#fff;letter-spacing:.04em}
.series-block{margin:18px 0 6px}
.series-block h3{font-size:20px;margin-bottom:4px}
.series-block p{font-size:10.5px;color:var(--muted);line-height:1.6}
.g-table td:nth-child(2){min-width:190px}
.g-table td:nth-child(3){min-width:220px}
.g-table td:nth-child(5){min-width:130px}
.g-table th{font-size:10px}
.metric-table td:nth-child(1){white-space:nowrap;font-weight:800;color:var(--deep)}
.boundary li{font-size:11px;line-height:1.8;color:#4A5B3D;margin-bottom:2px}
.split-note{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin:10px 0}
.split-note .sn{background:var(--card);border:1px solid var(--line);padding:12px 15px;font-size:11px;line-height:1.7;color:#4A5B3D}
.split-note .sn b{color:var(--deep)}
@media(max-width:1000px){.growth-grid,.split-note,.logic-steps{grid-template-columns:1fr}}
"""


def build_html() -> str:
    def card(t: dict) -> str:
        ol = "".join(f"<li>{html.escape(x)}</li>" for x in t["outline"])
        tier = f'<span class="tier">{html.escape(t["tier"])}</span>' if t["tier"] else ""
        return f'''<article class="gcard {('' if t['group']=='main' else 'backup')}">
  <div class="gmeta"><span class="gid">{t['id']}</span><span>{html.escape(t['series'])}</span>{tier}<span>· {html.escape(t['audience'])}</span></div>
  <h3>{html.escape(t['title'])}</h3>
  <div class="ghook"><b>0–3s 钩子：</b>{html.escape(t['hook'])}</div>
  <div class="gline"><b>为什么利于涨粉：</b>{html.escape(t['why'])}</div>
  <div class="gline"><b>关注理由：</b>{html.escape(t['follow'])}</div>
  <div class="gquote">“{html.escape(t['quote'])}”<span>{html.escape(t['src'])}</span></div>
  <ol>{ol}</ol>
  <div class="gnote"><b>注意：</b>{html.escape(t['note'])}</div>
</article>'''

    main_cards = "\n".join(card(t) for t in MAIN)
    backup_cards = "\n".join(card(t) for t in BACKUP)
    series_blocks = []
    series_desc = {
        "《一个老板的实话》": "给打工人 / 创业者 / 30+ 的实话：不吹创业，不卖惨。每一条都能独立看，也能连着追。",
        "《当爸以后》": "家庭、父母、朋友。先把本人同意公开范围确认了，再拍——效果可能最大，但边界要先讲清楚。",
        "《老板也是普通人》": "健身、变帅、少刷手机。让人看见老板也过日子，拉近距离，破圈到不买面膜的人。",
    }
    for name, items in GROUPS.items():
        ids = " ".join(f'<a class="topic-pill" href="#{t["id"].lower()}">{t["id"]}</a>' for t in items)
        series_blocks.append(
            f'<div class="series-block"><h3>{html.escape(name)}</h3><p>{html.escape(series_desc[name])}</p><p style="margin-top:5px">成员：{ids}</p></div>'
        )
    series_html = "\n".join(series_blocks)

    all_rows = "\n".join(
        f'<tr id="{t["id"].lower()}"><td class="num">{t["id"]}</td>'
        f'<td><b>{html.escape(t["title"])}</b><span class="sub">钩子：{html.escape(t["hook"])}</span></td>'
        f'<td>{html.escape(t["series"])}</td><td>{html.escape(t["audience"])}</td>'
        f'<td>{html.escape(t["why"])}</td><td>{html.escape(t["note"])}</td></tr>'
        for t in TOPICS
    )

    return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>零外DD · 创始人IP涨粉选题 v1.0 · 2026-12-24</title>
<link rel="stylesheet" href="assets/style.css">
<style>{EXTRA_CSS}</style>
</head>
<body>
<div class="wrap">
  <div class="topbar">
    <a class="brand" href="../README.md"><span class="mk">零</span><span><b>零外 LINGWAI</b><small>FOUNDER IP · 涨粉选题 v1.0 · 2026-12-24</small></span></a>
    <nav>
      <a href="#why">涨粉逻辑</a>
      <a href="#top5">先试 5 条</a>
      <a href="#main">12 主推</a>
      <a href="#backup">6 备用</a>
      <a href="#metric">看什么数据</a>
      <a href="../零外品牌-DD素材内容体系_v0.1/06-创始人IP内容线_v0.2.md">← IP 内容线</a>
    </nav>
  </div>

  <header class="hero">
    <div>
      <div class="eyebrow">FOUNDER IP · GROWTH TOPICS · 12 MAIN + 6 BACKUP · 2026-12-24</div>
      <h1>先让人记住你，<br>再让人来找你。</h1>
      <p>上一批 23 条是给千川投放的“货品证据”。这一批是创始人 IP 的<strong>涨粉选题</strong>——从 <a href="../零外品牌-创始人IP双轨操盘_v1.0/数据附件/直播原稿_20261222/原始直播稿_Code_20261222.txt">老板 12-22 直播原稿</a> 里，挑出能让人停下来、对号入座、愿意追下一条的题目。<strong>不挂车、不报价、不塞产品功效。</strong>先靠“这个人说话有意思、像真的”涨粉；再用 [这次我为什么说不] / [把背面摊开] 承接。</p>
    </div>
    <div class="side">
      <div class="k">这一批</div>
      <b>12 条主推 + 6 条备用</b>
      <small>全部来自原稿里老板自己的话题；不编经历、不编用户故事。</small>
      <div class="k">先试</div>
      <b>G01 → G02 → G04<br>→ G05 → G10</b>
      <small>共鸣 · 老板 · 反比较 · 成长 · 实用</small>
    </div>
  </header>

  <div class="kpi-grid">
    <div class="kpi green"><div class="l">主推涨粉选题</div><div class="v">12</div><div class="s">先拍 5 条，其余轮换</div></div>
    <div class="kpi"><div class="l">备用选题</div><div class="v">6</div><div class="s">主推上线后补位</div></div>
    <div class="kpi green"><div class="l">来自老板原稿</div><div class="v">18</div><div class="s">原话 / 化用；不编</div></div>
    <div class="kpi"><div class="l">新栏目</div><div class="v">3</div><div class="s">一个老板的实话 · 当爸以后 · 老板也是普通人</div></div>
    <div class="kpi amber"><div class="l">不挂车 / 不报价</div><div class="v">0</div><div class="s">涨粉向，不按 GMV 判</div></div>
    <div class="kpi amber"><div class="l">家人话题需授权</div><div class="v">2</div><div class="s">G07 / G08 先本人确认</div></div>
  </div>

  <div class="callout amber"><b>先把两条账分开：</b>千川投放看的是 3 秒 / CTR / 成交 / ROI；创始人 IP 涨粉看的是 <b>完播、主页访问、关注转化、评论/收藏/转发</b>。上一轮“情绪 / 生活 8 条只出 1 单”是按 GMV 判的——<b>不等于它在涨粉上不行</b>。这批用 A 轨规则考核，别拿去跟货品素材比 ROI。</div>

  <section class="section" id="why">
    <div class="sec-head"><div><div class="title"><span class="no">01</span><h2>涨粉不是“讲干货”，是让“你”被代入</h2></div><p>这批只从 12-22 原稿的 30 个话题里选材，不改写成硬广。</p></div><span class="tag green">涨粉逻辑</span></div>
    <div class="formula"><b>涨粉题材</b> = 一个能对号入座的<b>处境</b> × 一句反常识的<b>判断</b> × 一句能被转述的<b>金句</b> × 一条<b>追更理由</b></div>
    <div class="logic-steps">
      <div class="logic-step"><b>01 · 被代入</b><h3>“这说的就是我”</h3>打工人、老板、当爸的人、30+、被误解的人——先让一类人觉得你在讲他。</div>
      <div class="logic-step"><b>02 · 被记住</b><h3>“这句话我认同”</h3>一句能截图的金句，比十个道理更容易被记住、被转发。</div>
      <div class="logic-step"><b>03 · 想评论</b><h3>“我有话要说”</h3>两种累、不解释、承认有限——留一点空间给别人讲自己的故事。</div>
      <div class="logic-step"><b>04 · 想追更</b><h3>“下一条我想看”</h3>固定栏目 + 下一条预告，把一次观看看成连续剧的入口。</div>
    </div>
    <div class="callout"><b>人设锚点只用已有的：</b>敢讲真话（不吹创业、不装专家）· 认真负责（说话算数、不硬承诺）· 一个还在路上的老板。<b>不写成“成功导师”，不卖惨，不打“行业揭秘”。</b></div>
  </section>

  <section class="section" id="top5">
    <div class="sec-head"><div><div class="title"><span class="no">02</span><h2>先试这 5 条</h2></div><p>5 条分别打 5 种涨粉动机；先在自然流发，不加销售引导。</p></div><span class="tag green">先拍</span></div>
    <div class="growth-grid">
      {card(BY_ID['G01'])}
      {card(BY_ID['G02'])}
      {card(BY_ID['G04'])}
      {card(BY_ID['G05'])}
      {card(BY_ID['G10'])}
    </div>
  </section>

  <section class="section" id="main">
    <div class="sec-head"><div><div class="title"><span class="no">03</span><h2>主推 12 条 · 全部来自原稿</h2></div><p>每一条都有“钩子 / 骨架 / 金句 / 为什么涨粉 / 注意”。完整版见 <a href="01-涨粉选题卡_12条.md">01-涨粉选题卡_12条.md</a>。</p></div><span class="tag green">主推</span></div>
    <div class="growth-grid">
      {main_cards}
    </div>
  </section>

  <section class="section" id="backup">
    <div class="sec-head"><div><div class="title"><span class="no">04</span><h2>备用 6 条</h2></div><p>和主推同一口吻、同一素材来源。主推发完之后轮换。</p></div><span class="tag amber">备用</span></div>
    <div class="growth-grid">
      {backup_cards}
    </div>
  </section>

  <section class="section" id="series">
    <div class="sec-head"><div><div class="title"><span class="no">05</span><h2>三个能做成“追更”的栏目</h2></div><p>不是新开五个号，只是让同一个人反复出现。</p></div><span class="tag green">栏目</span></div>
    {series_html}
    <div class="tbl-wrap"><table class="g-table">
      <thead><tr><th>编号</th><th>选题</th><th>0–3s 钩子</th><th>栏目</th><th>对谁</th><th>为什么利于涨粉</th></tr></thead>
      <tbody>{all_rows}</tbody>
    </table></div>
  </section>

  <section class="section" id="metric">
    <div class="sec-head"><div><div class="title"><span class="no">06</span><h2>涨粉看什么数据，不看什么</h2></div><p>用 A 轨（IP 内容）规则，不用千川 ROI。</p></div><span class="tag red">别混账</span></div>
    <div class="split-note">
      <div class="sn"><b>看这些：</b> 3 秒 / 5 秒完播 · 完整播放率 · 主页访问率 · 关注转化率（新增关注 ÷ 播放）· 评论 / 收藏 / 转发 · 评论关键词（“这就是我 / 太真实 / 关注了 / 下一条呢”）· 7 日后回看。</div>
      <div class="sn"><b>不看这些：</b> 千川成交 ROI、订单成本、GMV。这批不挂车、不报价、不带商品链接；它们是“被认识 / 被记住 / 被喜欢”的 A 轨，不是卖货素材。</div>
    </div>
    <div class="callout"><b>样本纪律：</b> &lt;30 条有效评论、&lt;100 次主页访问 → 只写方向，不下结论；同一批 / 同栏目比较，两周看一次，四周再决定换不换栏目。别拿一条爆了或一条没量，就否定整个人设方向。</div>
    <div class="callout amber"><b>一条内容只干一件事：</b> 先发这批涨粉题；等有了一定关注 / 评论，再用 v0.1–v0.2.1 的“把背面摊开”证据视频和直播做承接。‘人→货’中间要有桥，不是直接摆商品。</div>
  </section>

  <section class="section" id="boundary">
    <div class="sec-head"><div><div class="title"><span class="no">07</span><h2>边界：涨粉，不靠编</h2></div><p>这批全部来自原稿，但原稿也有不能直接搬的东西。</p></div><span class="tag red">红线</span></div>
    <div class="grid2">
      <div class="card"><h3>可以按原稿讲</h3><ul class="boundary">
        <li>自己当爸后的体会、早上健身、变帅、少刷手机、创业心情——都在原稿里，有原话。</li>
        <li>面对镜头，讲“我怎么想”；用第一人称，不用“你应该”。</li>
        <li>观点可以有锋芒；金句可以截图；但不要把别人的生活当素材。</li>
      </ul></div>
      <div class="card"><h3>不能直接搬 / 要确认</h3><ul class="boundary">
        <li>G07 / G08 涉及家人与孩子：先经本人确认公开范围，不编细节。</li>
        <li>G13 是“公屏上兄弟”的故事：脱敏 + 授权，不能写成老板本人月薪 3 万。</li>
        <li>“十年美妆渠道”“一两百万”“团队人数”原稿没提/未核——一律不用。</li>
        <li>不带货、不报价、不讲功效；不证明产品好——这不是这批的任务。</li>
        <li>不假装专家、不卖惨、不打“行业内幕 / 揭秘”的旗。</li>
      </ul></div>
    </div>
    <div class="callout red"><b>特别提醒：</b> 这些内容是“老板的原话”，不是“老板的全部真实生活”。原稿里的“当爸”“健身”“创业”如果要拍成场景，必须本人确认并真实拍摄；不能找演员演，也不能补写细节。</div>
  </section>

  <div class="foot">
    <div>零外 LINGWAI · 创始人IP涨粉选题 v1.0 · 2026-12-24 · 口吻/素材全部来自 12-22 直播原稿；人物层依据 06 创始人IP内容线 v0.2</div>
    <nav>
      <a href="README.md">说明</a>
      <a href="01-涨粉选题卡_12条.md">主推 12 条</a>
      <a href="02-涨粉选题备用_6条.md">备用 6 条</a>
      <a href="03-涨粉指标与边界.md">指标与边界</a>
      <a href="涨粉选题_v1.0.csv">CSV</a>
    </nav>
  </div>
</div>
</body>
</html>'''


if __name__ == "__main__":
    (OUT / "01-涨粉选题卡_12条.md").write_text(build_cards_md(), encoding="utf-8")
    (OUT / "02-涨粉选题备用_6条.md").write_text(build_backup_md(), encoding="utf-8")
    build_csv()
    (OUT / "创始人IP涨粉选题_总览_v1.0.html").write_text(build_html(), encoding="utf-8")
    print("built growth topics:", len(TOPICS), "main", len(MAIN), "backup", len(BACKUP))

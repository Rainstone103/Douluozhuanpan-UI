bbh="0.1.2  公测  260930  花雨桐"
show_bbh="0.1.2 月圆中秋"

import pygame
import tkinter as tk
import multiprocessing
from multiprocessing import Manager
import dlc
import os
import sys
import shutil
import random
import time
import json
import base64
import getpass
import platform
import hashlib
import hmac
import struct
import re
import webbrowser





_更新检测_地址="https://raw.githubusercontent.com/Yamgchenghu/Douluozhuanpan-UI/empty-version-check-pygame/version.txt"
_GitHub下载地址="https://github.com/Yamgchenghu/Douluozhuanpan-UI/releases"
_夸克下载地址="https://pan.quark.cn/s/04a863e70b69#/list/share/d2b493e6d804438bb328def57d964749"
_作者主页地址="https://space.bilibili.com/1510143749"
_QQ频道地址="https://pd.qq.com/s/fwjrtgnfs"

def _更新检测_读取(_队列):
    try:
        import urllib.request
        _请求=urllib.request.Request(_更新检测_地址,headers={"User-Agent":"Mozilla/5.0"})
        _文本=urllib.request.urlopen(_请求,timeout=8).read().decode("utf-8","ignore")
        _队列.put(_文本)
    except:
        try:
            _队列.put(None)
        except:
            pass

_公告检测_地址="https://raw.githubusercontent.com/Yamgchenghu/Douluozhuanpan-UI/empty-version-check-pygame/ad.txt"

def _公告_读取(_队列):
    try:
        import urllib.request
        _请求=urllib.request.Request(_公告检测_地址,headers={"User-Agent":"Mozilla/5.0"})
        _文本=urllib.request.urlopen(_请求,timeout=8).read().decode("utf-8","ignore")
        _队列.put(_文本)
    except:
        try:
            _队列.put(None)
        except:
            pass

def _公告_日期段(_文本):
    _行文=str(_文本)
    try:
        _左=_行文.index("[")
        _右=_行文.index("]",_左+1)
    except:
        return None
    _内=_行文[_左+1:_右]
    _日=[]
    for _段 in re.findall(r"\d{4}[-/.]\d{1,2}[-/.]\d{1,2}|\d{8}|\d{6}",_内):
        _纯="".join(_ch for _ch in _段 if _ch.isdigit())
        if len(_纯)==6:
            _日.append(int(_纯))
        elif len(_纯)==8:
            _日.append(int(_纯[2:]))
    if not _日:
        return None
    if len(_日)==1:
        return (_日[0],_日[0])
    return (_日[0],_日[1])

def _公告_解析(_文本):
    if not _文本:
        return []
    _行=[_行文.strip() for _行文 in str(_文本).replace("\r","").split("\n")]
    _列表=[]
    _当前=None
    for _行文 in _行:
        _段=_公告_日期段(_行文)
        if _段:
            _当前={"段":_行文.split("[",1)[-1].split("]",1)[0],
                   "起":_段[0],"止":_段[1],
                   "标题":_行文.split("]",1)[-1].strip(),"正文":[]}
            _列表.append(_当前)
        elif _当前 is not None and _行文:
            _当前["正文"].append(_行文)
    _列表.sort(key=lambda _项:_项["起"])
    return _列表

def _版本号解析(_文):
    _数字=""
    for _ch in str(_文):
        if _ch.isdigit() or _ch==".":
            _数字+=_ch
        elif _数字:
            break
    try:
        return tuple(int(_段) for _段 in _数字.split(".") if _段!="")
    except:
        return ()

def _发布日(_版本文本):
    for _词 in str(_版本文本 or "").split():
        if len(_词)==6 and _词.isdigit():
            return int(_词)
    return 0

def _未到发布日(_版本文本):
    _日=_发布日(_版本文本)
    if not _日:
        return False
    try:
        return int(time.strftime("%y%m%d"))<_日
    except:
        return False

_水印_零="\u200b"
_水印_一=" "

def _版本水印_编码(_版本文本):
    _位=_水印_零
    for _ch in str(_版本文本):
        _位+=format(ord(_ch),"016b").replace("0",_水印_零).replace("1",_水印_一)
    return _位

def _版本水印_解码(_行文):
    _行文=str(_行文 or "").rstrip("\r\n")
    if _水印_零 not in _行文:
        return ""
    try:
        _位="".join("0" if _c==_水印_零 else "1" for _c in _行文.split(_水印_零,1)[1])
        _文本="".join(chr(int(_位[_i:_i+16],2)) for _i in range(0,len(_位)//16*16,16))
        return _文本 if _版本号解析(_文本) else ""
    except:
        return ""

def _读取版本水印():
    try:
        with mopen(可写路径("settings.txt"),encoding="utf-8") as f:
            return _版本水印_解码(f.readline())
    except:
        return ""

令牌_密钥文本=""
令牌_密钥密文="hQ7KcGtL0AjYua/=;K)]$:=.+):c,wRE"
_密钥_基表="".join(chr(_c) for _c in range(33,127) if _c not in (34,39,92))
_密钥_基序=dict((_c,_i) for _i,_c in enumerate(_密钥_基表))
_密钥_模=len(_密钥_基表)
_密钥_初钥=41
_密钥_换位=(2,0,4,1,3)

def _密钥_层1_解(_文):
    _出=""
    _钥=_密钥_初钥
    for _i,_c in enumerate(_文):
        _v=_密钥_基序[_c]
        _p=(_v-_钥-_i*13)%_密钥_模
        _出+=_密钥_基表[_p]
        _钥=(_钥*7+_p+11)%_密钥_模
    return _出

def _密钥_层2_解(_文):
    _出=""
    for _b in range((len(_文)+4)//5):
        _新=list(_文[_b*5:_b*5+5])
        if _b%2:
            _新.reverse()
        _序=[_i for _i in _密钥_换位 if _i<len(_新)]
        _块=[None]*len(_新)
        for _位,_i in enumerate(_序):
            _块[_i]=_新[_位]
        _出+="".join(_块)
    return _出

_密钥_替表="#[H8q)&7+K^S1FPJDM;`l6Th.r<e/~@]g,*%_{XuNw=Ut0A4R}afWcLGO5YE!?boVI92p(>|$xCvBnzy3j-s:imQdkZ"
_密钥_替逆=dict((_c,_i) for _i,_c in enumerate(_密钥_替表))

def _密钥_层3_解(_文):
    return "".join(_密钥_基表[_密钥_替逆[_c]] for _c in _文)

def 令牌_解密密钥():
    global 令牌_密钥文本
    if 令牌_密钥文本:
        return 令牌_密钥文本
    _明文=_密钥_层1_解(_密钥_层2_解(_密钥_层3_解(令牌_密钥密文)))
    if not _明文 or any(_c not in "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567" for _c in _明文):
        return ""
    令牌_密钥文本=_明文
    return 令牌_密钥文本
令牌_位数=8
令牌_周期=120
令牌_容错=1

def 令牌_计算(_计数器):
    try:
        if not 令牌_密钥文本:
            令牌_解密密钥()
        _补=(-len(令牌_密钥文本))%8
        _密钥=base64.b32decode(令牌_密钥文本+("="*_补))
        _摘要=hmac.new(_密钥,struct.pack(">Q",int(_计数器)),hashlib.sha1).digest()
        _偏移=_摘要[-1]&0x0F
        _截断=struct.unpack(">I",_摘要[_偏移:_偏移+4])[0]&0x7FFFFFFF
        return str(_截断%(10**令牌_位数)).zfill(令牌_位数)
    except:
        return ""

def 令牌_剩余秒():
    try:
        return 令牌_周期-int(time.time())%令牌_周期
    except:
        return 0

def 令牌_校验(_输入):
    _码="".join(_c for _c in str(_输入 or "") if _c.isdigit())
    if len(_码)!=令牌_位数 or not 令牌_计算(0):
        return False
    try:
        _计数器=int(time.time())//令牌_周期
    except:
        return False
    for _偏移 in range(-令牌_容错,令牌_容错+1):
        if 令牌_计算(_计数器+_偏移)==_码:
            return True
    return False

def _更新检测_解析(_文本):
    if not _文本:
        return None
    _行=[_行文.strip() for _行文 in str(_文本).replace("\r","").split("\n")]
    _版本=""
    for _行文 in _行:
        if _行文.startswith("最新版本"):
            _版本=_行文.split("：",1)[-1].split(":",1)[-1].strip()
            break
    if not _版本:
        return None
    _日志块={}
    _当前=None
    for _行文 in _行:
        if _行文.startswith("-") and "版本日志" in _行文:
            _当前=_行文.strip("-").split("版本日志")[0].strip()
            _日志块.setdefault(_当前,[])
        elif _当前 is not None and _行文:
            _日志块[_当前].append(_行文)
    if not _日志块:
        return None
    _目标号=_版本号解析(_版本)
    _最新=[]
    _命中=False
    for _块名,_块行 in _日志块.items():
        if _目标号 and _版本号解析(_块名)==_目标号:
            _最新=_块行
            _命中=True
            break
    if not _命中:
        _最新=list(_日志块.values())[-1]
    if not _最新:
        return None
    return (_版本,_最新[:8])

def mopen(absroute, mode="r", encoding="utf-8"):
    return open(absroute, mode, encoding=encoding)

def resource_path(relative_path):
    if getattr(sys, 'frozen', False):
        base_path = getattr(sys, '_MEIPASS', os.path.abspath("."))
    else:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

def 可写路径(relative_path):
    return os.path.join(os.path.abspath("."), relative_path)

def 读取配置txt(absroute):
    config={}
    try:
        with mopen(absroute, encoding="utf-8") as f:
            lines=f.read().splitlines()
    except:
        return config
    cur_key=None
    for s in lines:
        if _水印_零 in s:
            s=s.split(_水印_零)[0]
        s=s.strip()
        if not s or s.startswith("#"):
            continue
        if "：" in s:
            k,v=s.split("：",1)
            v=v.strip()
            if v and v.lower()!="none":
                config[k.strip()]=v
            else:
                cur_key=k.strip()
                config.setdefault(cur_key,"")
        elif cur_key is not None:
            config[cur_key]="" if s.lower()=="none" else s
            cur_key=None
    return config

厂商昵称表={
    "大肥鱼":"deepseek",
    "毛线团":"openai",
    "Moonshot":"moonshot",
    "千问":"qwen",
    "GLM":"glm",
    "糖包":"doubao",
    "小米MIMO":"xiaomimimo",
}
官方厂商地址={
    "deepseek":"https://api.deepseek.com/v1",
    "openai":"https://api.openai.com/v1",
    "moonshot":"https://api.moonshot.cn/v1",
    "qwen":"https://dashscope.aliyuncs.com/compatible-mode/v1",
    "glm":"https://open.bigmodel.cn/api/paas/v4",
    "doubao":"https://ark.cn-beijing.volces.com/api/v3",
    "xiaomimimo":"https://api.xiaomimimo.com/v1",
}
官方模型列表={
    "deepseek":["deepseek-v4-flash","deepseek-v4-pro"],
    "openai":["gpt-4o","gpt-4o-mini","gpt-4.1"],
    "moonshot":["kimi-latest","moonshot-v1-8k","moonshot-v1-128k"],
    "qwen":["qwen-turbo","qwen-plus","qwen-max"],
    "glm":["glm-4-flash","glm-4-air","glm-4-plus"],
    "doubao":["doubao-1.5-pro-32k","doubao-lite-32k"],
    "xiaomimimo":["mimo-v2-pro","mimo-v2.5-pro"],
}

def 读取接口配置(自动补全=True):
    接口_临时配置字典=读取配置txt(可写路径("my_api.txt"))
    _平台原文=接口_临时配置字典.get("平台","")
    配置={
        "模式":int(接口_临时配置字典.get("模式","1") or "1"),
        "平台":厂商昵称表.get(_平台原文,_平台原文),
        "密钥":接口_临时配置字典.get("key",""),
        "模型":接口_临时配置字典.get("模型",""),
        "地址":接口_临时配置字典.get("base_url",""),
        "随机性":float(接口_临时配置字典.get("temperature","0.7") or "0.7"),
        "最大输出":int(接口_临时配置字典.get("max_tokens","2048") or "2048"),
        "核采样":float(接口_临时配置字典.get("top_p","1") or "1"),
        "话题新鲜度":float(接口_临时配置字典.get("presence_penalty","0") or "0"),
        "重复惩罚":float(接口_临时配置字典.get("frequency_penalty","0") or "0"),
    }
    if 自动补全 and 配置["模式"]==1 and not 配置["地址"]:
        配置["地址"]=官方厂商地址.get(配置["平台"],"")
    return 配置

def 提取错误码(结果):
    if isinstance(结果, dict):
        结果=str(结果.get("error",结果))
    结果=str(结果)
    if "HTTP " in 结果:
        return "".join(c for c in 结果.split("HTTP ",1)[1] if c.isdigit())
    for _词,_码 in [("调取异常","配置异常"),("网络异常","网络异常"),("AI调用异常","调用异常")]:
        if 结果.startswith(_词):
            return _码
    return "未知"

image_paths = [
    "魂环s/原稿/十年魂环.png",
    "魂环s/原稿/百年魂环.png",
    "魂环s/原稿/千年魂环.png",
    "魂环s/原稿/万年魂环.png",
    "魂环s/原稿/十万年魂环.png",
    "魂环s/原稿/二十万年.png",
    "魂环s/原稿/百万年魂环.png"
]
size_list = [480]
for i in range(9):
    size_list.append(int(size_list[-1]*0.81))

def prepare_images(image_paths, size_list):
    images_2d = []
    for path in image_paths:
        image = pygame.image.load(path).convert_alpha()
        images_2d.append([pygame.transform.smoothscale(image, (size, size)) for size in size_list])
    return images_2d

def clear_pict_folder():
    pict_path = 可写路径("pict")
    if os.path.exists(pict_path):
        for file in os.listdir(pict_path):
            file_path = os.path.join(pict_path, file)
            if os.path.isfile(file_path):
                os.remove(file_path)
    else:
        os.makedirs(pict_path)

def run_pygame_window(shared_data, refresh_queue, ai_lock, ai_seq, ai_task_list, ai_result_list, ai_通知):
    允许内测=0

    show_器武魂_角标=6
    show_角标_位置=4
    show_each_角标_版本=[3,3,3,3,3,3,3,3,3,4]

    最终获取的魂环年份=-1
    设置_忽略版本=""
    设置_显示公告=1
    设置_显示武魂角标=1
    设置_忽略公告=""
    设置_版本水印=""
    设置_令牌解锁=False
    设置_令牌输入=""
    设置_令牌提示=""
    _令牌弹窗=False
    设置_临时配置字典=读取配置txt(可写路径("settings.txt"))
    _初始值=str(设置_临时配置字典.get("初始设定阶段自动记录","1") or "1").strip().lower()
    设置_初始设定阶段自动记录=_初始值 in ("1","true")
    设置_变量导入方向=设置_临时配置字典.get("变量导入方向","向后") or "向后"
    设置_导入留空=int(设置_临时配置字典.get("导入留空","0") or "0")
    设置_读取前缓存=int(设置_临时配置字典.get("读取前缓存","0") or "0")
    设置_虚拟机器码=int(设置_临时配置字典.get("虚拟机器码","0") or "0")
    设置_忽略版本=str(设置_临时配置字典.get("忽略版本","") or "").strip()
    设置_显示公告=int(设置_临时配置字典.get("显示公告","1") or "1")
    设置_显示武魂角标=int(设置_临时配置字典.get("显示武魂角标","1") or "1")
    设置_忽略公告=str(设置_临时配置字典.get("忽略公告","") or "").strip()
    设置_版本水印=_读取版本水印()
    接口配置字典=读取接口配置()
    接口模式=接口配置字典["模式"]
    接口平台=接口配置字典["平台"]
    接口密钥=接口配置字典["密钥"]
    接口模型=接口配置字典["模型"]
    接口地址=接口配置字典["地址"]
    接口随机性=接口配置字典["随机性"]
    接口最大输出=接口配置字典["最大输出"]
    接口核采样=接口配置字典["核采样"]
    接口话题新鲜度=接口配置字典["话题新鲜度"]
    接口重复惩罚=接口配置字典["重复惩罚"]
    dlc.AI配置=接口配置字典
    def ai请求_pygame(类型, prompt, output_settings=None, 配置=None):
        return ai请求(ai_lock, ai_seq, ai_task_list, "pygame", 类型, prompt, output_settings, 配置)
    def ai获取_pygame(编号):
        return ai获取(ai_result_list, 编号)
    def ai有新结果_pygame(上次通知值):
        return ai有新结果(ai_通知, 上次通知值)
    pygame.init()
    screen = pygame.display.set_mode((1280,720))
    pygame.display.set_caption(f"斗罗转盘辅助系统   v{show_bbh}")
    tick = pygame.time.Clock()
    _水印强制=bool(_版本号解析(设置_版本水印)) and _版本号解析(设置_版本水印)>_版本号解析(bbh)
    _更新队列=multiprocessing.Queue()
    if not _水印强制:
        try:
            multiprocessing.Process(target=_更新检测_读取,args=(_更新队列,),daemon=True).start()
        except:
            pass
    _更新已检查=_水印强制
    _水印已检查=False
    _公告队列=multiprocessing.Queue()
    if 设置_显示公告==1:
        try:
            multiprocessing.Process(target=_公告_读取,args=(_公告队列,),daemon=True).start()
        except:
            pass
    _公告已检查=设置_显示公告!=1
    _公告弹窗=None
    _内测_提示文本=""
    _更新弹窗={"版本":设置_版本水印,"条目":[],"离线":True,"不可忽略":True} if (_水印强制 and not 设置_令牌解锁) else None
    if _更新弹窗:
        令牌_解密密钥()
    
    font_path = resource_path("systemfont.ttf")
    dlc.fontupload(font_path, 12)
    dlc.fontupload(font_path, 19, 1)
    dlc.fontupload(font_path, 29, 2)
    
    设置_背景列表=[]
    _底纹目录=resource_path("底纹")
    if os.path.isdir(_底纹目录):
        for _底纹文件 in sorted(os.listdir(_底纹目录)):
            if _底纹文件.lower().endswith((".png",".jpg",".jpeg")):
                _底纹名=os.path.splitext(_底纹文件)[0]
                if _底纹名 not in 设置_背景列表:
                    设置_背景列表.append(_底纹名)
    try:
        设置_背景名称=设置_临时配置字典.get("背景名称","瀚海城与海边") or "瀚海城与海边"
    except:
        设置_背景名称="瀚海城与海边"
    def _加载背景(_名称):
        if _名称 in 设置_背景列表:
            for _后缀 in (".png",".jpg",".jpeg"):
                _背景路径=os.path.join(_底纹目录,_名称+_后缀)
                if os.path.exists(_背景路径):
                    return pygame.image.load(_背景路径).convert_alpha()
        return None
    bg_image=_加载背景(设置_背景名称)
    if bg_image is None:
        bg_image_path = resource_path("2.png")
        if os.path.exists(bg_image_path):
            bg_image = pygame.image.load(bg_image_path).convert_alpha()
        else:
            bg_image = None
    if os.path.exists(resource_path(image_paths[0])):
        images_2d = prepare_images([resource_path(p) for p in image_paths], size_list)
    else:
        images_2d = []
    try:
        雨花_images={}
        for _雨花名 in ["00","01","02","03","04","无魂环","白","黄","紫","黑","红","橙","金"]:
            _雨花路径=resource_path(f"雨花s/WPS图片批量处理/{_雨花名}.png")
            if os.path.exists(_雨花路径):
                雨花_images[_雨花名]=pygame.image.load(_雨花路径).convert_alpha()
    except:
        pass
    ui_year_image=None
    _ui_year路径=resource_path("ui_year.png")
    if os.path.exists(_ui_year路径):
        ui_year_image=pygame.image.load(_ui_year路径).convert_alpha()
    def 绘制魂环(类型,序号,初始坐标):
        overlay_surface = pygame.Surface((410,410), pygame.SRCALPHA)
        尺寸索引 = 10 - 序号
        尺寸 = size_list[尺寸索引]
        image = images_2d[类型][尺寸索引]
        overlay_surface.blit(image, ((410 - int(尺寸*1.005))//2, (410 - int(尺寸*0.9))//2))
        screen.blit(overlay_surface, 初始坐标)
    num=0
    shuru = ""
    def set_shuru(value):
        nonlocal shuru
        shuru = value
        shared_data[0] = value
    def _设输入框(_文本):
        nonlocal shuru
        shuru=_文本
        try:
            while len(shared_data)<2:
                shared_data.append("")
            shared_data[1]="\x01"+_文本
        except:
            pass
    page="启动页面"
    display_ui=1
    设置_来源="启动页面"
    考核_提示=""
    display_soul=1
    display_雨花=-1
    main_display_choices="主页"
    choice = -1
    _api_初始配置=读取接口配置(自动补全=False)
    api_模式="自定义" if _api_初始配置["模式"]==2 else "官方"
    api_厂商=厂商昵称表.get(_api_初始配置["平台"],_api_初始配置["平台"])
    if api_厂商 not in 官方模型列表:
        api_厂商="deepseek"
    api_地址=_api_初始配置["地址"]
    api_密钥=_api_初始配置["密钥"]
    api_模型=_api_初始配置["模型"] if _api_初始配置["模型"] else 官方模型列表[api_厂商][0]
    api_随机性=str(_api_初始配置["随机性"])
    api_最大输出=str(_api_初始配置["最大输出"])
    api_核采样=str(_api_初始配置["核采样"])
    api_话题新鲜度=str(_api_初始配置["话题新鲜度"])
    api_重复惩罚=str(_api_初始配置["重复惩罚"])
    api_测试状态="无提示"
    api_测试详情=""
    api_测试配置=None
    api_测试编号1=-1
    api_测试编号2=-1
    api_测试txt结果=None
    api_可以保存=False
    api_检测状态="无"
    api_检测编号=-1
    ai续写_状态="未开始"
    ai续写_编号=-1
    ai续写_题目=""
    ai续写_选项=[""]*6
    ai续写_原始结果=""
    ai续写_提示=""
    自设_选中=-1
    自设_提示=""
    自设_页=1
    自设_详情槽=0
    存读档_名称=""
    存读档_排序="时间"
    存读档_滚动=0
    存读档_缓存=None
    存读档_提示=""
    进程存档_提示=""
    进程_初始设定完成=0
    进程存档_来源="main"
    进程存档_槽=0
    移除绑定_提示=""
    移除绑定_来源="进程存档"
    _开源发布=0
    def _清理显示码(_文本):
        import re
        return re.sub(r"#(?:[RGBHZc][0-9]*|[xyl](?:[+-]=)?[0-9]*|[nptm][0-9=]*|[0-9]{1,2}|##)", "", str(_文本)).strip()
    def _拆分导入文本(_文本):
        import re
        _文本=_清理显示码(_文本).strip()
        if not _文本:
            return []
        _句组=[]
        _缓冲=""
        for _c in _文本:
            if _c=="。":
                if _缓冲.strip():
                    _句组.append(_缓冲.strip())
                _缓冲=""
            else:
                _缓冲+=_c
        if _缓冲.strip():
            _句组.append(_缓冲.strip())
        _结果=[]
        for _句 in _句组:
            _句=_句.strip()
            if not _句:
                continue
            _候选=[_句]
            if len(_句)>24 and re.search(r"[，；,;]", _句):
                _候选=[_短.strip() for _短 in re.split(r"[，；,;]+", _句) if _短.strip()]
            for _短 in _候选:
                while len(_短)>24:
                    _结果.append(_短[:20])
                    _短=_短[20:]
                if _短:
                    _结果.append(_短)
        return _结果
    def _自设_默认值(_类型):
        return {"int":0,"float":0.0,"string":"","bool":0}[_类型]
    def _自设_转类型(_值,_新类型):
        try:
            if _新类型=="int":
                return int(_值) if not isinstance(_值,str) else int(float(_值))
            if _新类型=="float":
                return float(_值)
            if _新类型=="bool":
                return 1 if _值 else 0
            if _新类型=="string":
                if isinstance(_值,float):
                    return "%g"%_值
                return str(_值)
        except:
            pass
        return _自设_默认值(_新类型)
    def _自设_值文本(_项):
        _值=_项["值"]
        if _项["类型"]=="bool":
            return "开(1)" if _值 else "关(0)"
        if _项["类型"]=="float":
            return "%g"%_值
        return str(_值)
    def _自设_算数值(_项):
        _值=_项["值"]
        if _项["类型"]=="bool":
            return "1" if _值 else "0"
        if _项["类型"]=="float":
            return "%g"%_值
        return str(_值)
    import re as _re
    _算式正则=_re.compile(r"^[\s\d\.\+\-eE*/%()]+$")
    def _自设_是纯算式(_s):
        return bool(_算式正则.match(_s))
    def _自设_求算式(_s):
        try:
            _结果=eval(_s,{"__builtins__":{}},{})
        except:
            return None
        if isinstance(_结果,bool):
            return "1" if _结果 else "0"
        if isinstance(_结果,int):
            return str(_结果)
        if isinstance(_结果,float):
            return "%g"%_结果
        return str(_结果)
    def _自设_找配对(_文本,_i,_开,_闭):
        _深度=0
        for _j in range(_i,len(_文本)):
            if _文本[_j]==_开:
                _深度+=1
            elif _文本[_j]==_闭:
                _深度-=1
                if _深度==0:
                    return _j
        return -1
    def _自设_取索引值(_解析):
        _s=_解析.strip()
        if _s.isdigit() or (_s.startswith("-") and _s[1:].isdigit()):
            _序号=int(_s)-1
            if 0<=_序号<len(自定义变量):
                return _自设_算数值(自定义变量[_序号]), True
        return _解析, False
    def _自设_取花括号值(_解析):
        _s=_解析.strip()
        for _项 in 自定义变量:
            if _项["名称"]==_s:
                return _自设_值文本(_项), True
        _替换=_s
        _命中=False
        for _项 in sorted(自定义变量,key=lambda _e:len(_e["名称"]),reverse=True):
            if _项["名称"] and _项["名称"] in _替换:
                _替换=_替换.replace(_项["名称"],_自设_算数值(_项))
                _命中=True
        if _命中 or _自设_是纯算式(_替换):
            _算式=_自设_求算式(_替换)
            if _算式 is not None:
                return _算式, True
            if _命中:
                return _替换, True
        return _s, False
    def _自设_取切片(_值,_文本,_pos):
        _消耗=0
        while _pos<len(_文本) and _文本[_pos]=="<":
            _j=_文本.find(">",_pos)
            if _j==-1:
                break
            _spec=_文本[_pos+1:_j]
            try:
                _部分=_spec.split(":")
                if len(_部分)==1:
                    _idx=int(_部分[0])
                    if abs(_idx)<len(_值):
                        _值=_值[_idx]
                elif len(_部分)==2:
                    _值=_值[int(_部分[0]):int(_部分[1])]
                elif len(_部分)==3:
                    _值=_值[int(_部分[0]):int(_部分[1]):int(_部分[2])]
                else:
                    break
            except:
                break
            _消耗+=_j-_pos+1
            _pos=_j+1
        return _值,_消耗
    def _自设_解析(_文本):
        _i=0
        _out=""
        _n=len(_文本)
        while _i<_n:
            _ch=_文本[_i]
            if _ch=="\x01":
                _out+=_文本[_i:_i+2]
                _i+=2
                continue
            if _ch=="[" or _ch=="{":
                _开=_ch
                _闭="]" if _ch=="[" else "}"
                _j=_自设_找配对(_文本,_i,_开,_闭)
                if _j==-1:
                    _out+=_文本[_i:]
                    break
                _解析=_自设_解析(_文本[_i+1:_j])
                if _开=="[":
                    _值,_ok=_自设_取索引值(_解析)
                else:
                    _值,_ok=_自设_取花括号值(_解析)
                if _ok:
                    _值,_消耗=_自设_取切片(_值,_文本,_j+1)
                    _out+=_值
                    _i=_j+1+_消耗
                else:
                    _out+=_开+_解析+_闭
                    _i=_j+1
            else:
                _out+=_ch
                _i+=1
        return _out
    def _自设_槽文本(_槽文):
        if not _槽文:
            return ""
        _结果=_槽文
        _结果=_结果.replace("##[","\x01[").replace("##]","\x01]")
        _结果=_结果.replace("【","[").replace("】","]")
        _结果=_自设_解析(_结果)
        _结果=_结果.replace("\x01[","[").replace("\x01]","]")
        return _结果
    def _自设_计位(_文本):
        _宽=0
        for _ch in str(_文本):
            if ord(_ch)>255 or _ch in "@%&￥¥":
                _宽+=2
            else:
                _宽+=1
        return _宽
    _自设_水平尺="4444455555555555555555999999999666666777"
    _自设_水平色={4:(0,0,200),5:(0,150,150),9:(255,200,0),6:(255,140,0),7:(200,0,0)}
    def _自设_结果色(_结果):
        _宽=_自设_计位(_结果)
        if _宽<=0:
            return (0,120,60)
        if _宽>len(_自设_水平尺):
            return (139,69,19)
        return _自设_水平色.get(int(_自设_水平尺[_宽-1]),(0,120,60))
    def _自设_插入换行(_文本,_限=79):
        _结果=""
        _行=""
        _行宽=0
        for _ch in str(_文本):
            _w=2 if (ord(_ch)>255 or _ch in "@%&￥¥") else 1
            if _行宽+_w>_限:
                if _行宽==_限-1 and _w==2:
                    _行+=_ch
                    _行宽+=_w
                    continue
                _结果+=_行+"#n"
                _行=_ch
                _行宽=_w
            else:
                _行+=_ch
                _行宽+=_w
        _结果+=_行
        return _结果
    def _自设_截断(_文本,_限=31):
        _结果=""
        _宽=0
        for _ch in str(_文本):
            _w=2 if (ord(_ch)>255 or _ch in "@%&￥¥") else 1
            if _宽+_w>_限:
                if _宽==_限-1 and _w==2:
                    _结果+=_ch
                break
            _结果+=_ch
            _宽+=_w
        return _结果
    def _自设按钮(_文,_x,_y,_w,_h,_底色=None,_字色=(0,0,0)):
        _底=pygame.Surface((_w,_h),pygame.SRCALPHA)
        _底.fill(_底色 if _底色 else (200,200,210,130))
        screen.blit(_底,(_x,_y))
        pygame.draw.rect(screen,(0,0,0),(_x,_y,_w,_h),2)
        dlc.output(screen,_文,_字色,(_x+_w//2-dlc.mlength(_文,1)//2,_y+_h//2-8),205,1)
    def _自设_替换插入按钮(_坐标):
        _小底=pygame.Surface((70,30),pygame.SRCALPHA)
        _小底.fill((210,210,220,160))
        for _i,_文 in enumerate(["替换","插入"]):
            screen.blit(_小底,(_坐标[0]+_i*80,_坐标[1]))
            pygame.draw.rect(screen,(0,0,0),(_坐标[0]+_i*80,_坐标[1],70,30),2)
            dlc.output(screen,_文,(0,0,0),(_坐标[0]+_i*80+35-dlc.mlength(_文,1)//2,_坐标[1]+5),205,1)
    def _自设_平移序号(_文本,_移量,_上限):
        if not _文本:
            return _文本
        _out=[]
        _i=0
        _n=len(_文本)
        while _i<_n:
            if _i+2<_n and _文本[_i:_i+2]=="##" and _文本[_i+2] in "[]":
                _out.append(_文本[_i:_i+3])
                _i+=3
                continue
            _c=_文本[_i]
            if _c in ("[","【"):
                _闭="]" if _c=="[" else "】"
                _j=_i+1
                while _j<_n and _文本[_j].isdigit():
                    _j+=1
                if _j>_i+1 and _j<_n and _文本[_j]==_闭:
                    _原号=_文本[_i+1:_j]
                    _k=int(_原号)
                    if 1<=_k<=_上限:
                        _新=str(_k+_移量)
                        if len(_原号)==2 and _原号[0]=="0":
                            _新=_新.zfill(2)
                        _out.append(_c+_新+_闭)
                        _i=_j+1
                        continue
            _out.append(_c)
            _i+=1
        return "".join(_out)
    def _加密存档(_数据):
        return base64.b64encode(json.dumps(_数据,ensure_ascii=False).encode("utf-8")).hex()[::-1]
    def _解密存档(_密文):
        try:
            return json.loads(base64.b64decode(bytes.fromhex(_密文[::-1])).decode("utf-8"))
        except:
            return None
    def _存档目录():
        _目录=可写路径("自定义存档")
        try:
            if not os.path.isdir(_目录):
                os.makedirs(_目录)
        except Exception:
            pass
        return _目录
    def _进程存档目录():
        _目录=可写路径("进程存档")
        try:
            if not os.path.isdir(_目录):
                os.makedirs(_目录)
        except Exception:
            pass
        return _目录
    def _当前机器码(_槽号=0):
        try:
            _真码=getpass.getuser()+"@"+platform.node()+"%d"%_槽号
            if 设置_虚拟机器码==1:
                return _真码[::-1]
            return _真码
        except Exception:
            return "unknown%d"%_槽号
    def _进程_收集数据():
        return {
            "机器码":_当前机器码(进程存档_槽),
            "槽位":进程存档_槽,
            "时间":时间,"魂力":魂力,"坐标":坐标,
            "类别":类别,"性别":性别,"年龄":年龄,"颜值":颜值,
            "_状态_bool_时间年龄同步":_状态_bool_时间年龄同步,
            "魂力上限":魂力上限,"精神力":精神力,"体质":体质,
            "财富":财富,"亲和度":亲和度,"势力":势力,
            "自创魂技":自创魂技,"信仰之力":信仰之力,
            "神考":神考,"神考进度":神考进度,"海神岛考核":海神岛考核,"海神岛考核已完成":海神岛考核已完成,"神位":神位,
            "武魂":list(武魂),"武魂类别":list(武魂类别),"武魂数量":武魂数量,
            "魂环1":list(魂环1),"魂环2":list(魂环2),"魂环3":list(魂环3),
            "魂环4":list(魂环4),"魂环5":list(魂环5),"魂环6":list(魂环6),
            "魂环1p":list(魂环1p),"魂环2p":list(魂环2p),"魂环3p":list(魂环3p),
            "魂环4p":list(魂环4p),"魂环5p":list(魂环5p),"魂环6p":list(魂环6p),
            "十年魂骨":十年魂骨,"百年魂骨":百年魂骨,"千年魂骨":千年魂骨,
            "万年魂骨":万年魂骨,"十万年魂骨":十万年魂骨,"外附魂骨":外附魂骨,
            "记录":list(记录),"撤回暂存":撤回暂存,
            "自定义变量":[dict(_v) for _v in 自定义变量],"自定义槽":list(自定义槽),
        }
    def _进程_应用数据(_数据):
        nonlocal 类别,性别,时间,年龄,颜值,魂力,魂力上限,精神力,体质,财富,亲和度,势力,坐标
        nonlocal 自创魂技,信仰之力,神考,神考进度,海神岛考核,海神岛考核已完成,神位
        nonlocal 武魂,武魂类别,武魂数量,魂环1,魂环2,魂环3,魂环4,魂环5,魂环6
        nonlocal 魂环1p,魂环2p,魂环3p,魂环4p,魂环5p,魂环6p
        nonlocal 十年魂骨,百年魂骨,千年魂骨,万年魂骨,十万年魂骨,外附魂骨
        nonlocal 记录,撤回暂存,自定义变量,自定义槽,_状态_bool_时间年龄同步
        类别=_数据.get("类别",类别)
        性别=_数据.get("性别",性别)
        时间=int(_数据.get("时间",时间))
        年龄=int(_数据.get("年龄",年龄))
        颜值=int(_数据.get("颜值",颜值))
        _状态_bool_时间年龄同步=int(_数据.get("_状态_bool_时间年龄同步",_状态_bool_时间年龄同步))
        魂力=int(_数据.get("魂力",魂力))
        魂力上限=int(_数据.get("魂力上限",魂力上限))
        精神力=int(_数据.get("精神力",精神力))
        体质=int(_数据.get("体质",体质))
        财富=int(_数据.get("财富",财富))
        亲和度=int(_数据.get("亲和度",亲和度))
        势力=_数据.get("势力",势力)
        坐标=_数据.get("坐标",坐标)
        自创魂技=int(_数据.get("自创魂技",自创魂技))
        信仰之力=int(_数据.get("信仰之力",信仰之力))
        神考=_数据.get("神考",神考)
        神考进度=int(_数据.get("神考进度",神考进度))
        海神岛考核=_数据.get("海神岛考核",海神岛考核)
        海神岛考核已完成=int(_数据.get("海神岛考核已完成",海神岛考核已完成))
        神位=_数据.get("神位",神位)
        武魂=[str(_v) for _v in _数据.get("武魂",武魂)]
        武魂类别=[str(_v) for _v in _数据.get("武魂类别",武魂类别)]
        武魂数量=int(_数据.get("武魂数量",武魂数量))
        魂环1=[int(_v) for _v in _数据.get("魂环1",魂环1) if str(_v).strip().lstrip("-").isdigit()]
        魂环2=[int(_v) for _v in _数据.get("魂环2",魂环2) if str(_v).strip().lstrip("-").isdigit()]
        魂环3=[int(_v) for _v in _数据.get("魂环3",魂环3) if str(_v).strip().lstrip("-").isdigit()]
        魂环4=[int(_v) for _v in _数据.get("魂环4",魂环4) if str(_v).strip().lstrip("-").isdigit()]
        魂环5=[int(_v) for _v in _数据.get("魂环5",魂环5) if str(_v).strip().lstrip("-").isdigit()]
        魂环6=[int(_v) for _v in _数据.get("魂环6",魂环6) if str(_v).strip().lstrip("-").isdigit()]
        魂环1p=[int(_v) for _v in _数据.get("魂环1p",魂环1p) if str(_v).strip().lstrip("-").isdigit()]
        魂环2p=[int(_v) for _v in _数据.get("魂环2p",魂环2p) if str(_v).strip().lstrip("-").isdigit()]
        魂环3p=[int(_v) for _v in _数据.get("魂环3p",魂环3p) if str(_v).strip().lstrip("-").isdigit()]
        魂环4p=[int(_v) for _v in _数据.get("魂环4p",魂环4p) if str(_v).strip().lstrip("-").isdigit()]
        魂环5p=[int(_v) for _v in _数据.get("魂环5p",魂环5p) if str(_v).strip().lstrip("-").isdigit()]
        魂环6p=[int(_v) for _v in _数据.get("魂环6p",魂环6p) if str(_v).strip().lstrip("-").isdigit()]
        十年魂骨=int(_数据.get("十年魂骨",十年魂骨))
        百年魂骨=int(_数据.get("百年魂骨",百年魂骨))
        千年魂骨=int(_数据.get("千年魂骨",千年魂骨))
        万年魂骨=int(_数据.get("万年魂骨",万年魂骨))
        十万年魂骨=int(_数据.get("十万年魂骨",十万年魂骨))
        外附魂骨=int(_数据.get("外附魂骨",外附魂骨))
        记录=[str(_r) for _r in _数据.get("记录",记录)]
        撤回暂存=_数据.get("撤回暂存",撤回暂存)
        自定义变量=[dict(_v) for _v in _数据.get("自定义变量",自定义变量)]
        自定义槽=[str(_s) for _s in _数据.get("自定义槽",自定义槽)]
    def _进程_解析头(_头文本):
        _信息={"时间":"?","魂力":"?","坐标":"?","损坏":0}
        try:
            for _段 in str(_头文本).split("|"):
                if _段.startswith("时间:"):
                    _信息["时间"]=_段[3:]
                elif _段.startswith("魂力:"):
                    _信息["魂力"]=_段[3:]
                elif _段.startswith("位置:"):
                    _信息["坐标"]=_段[3:]
                elif _段.startswith("坐标:"):
                    _信息["坐标"]=_段[3:]
                elif _段.startswith("损坏:"):
                    try:
                        _信息["损坏"]=int(_段[3:] or "0")
                    except Exception:
                        pass
        except Exception:
            pass
        return _信息
    def _进程_标记损坏(_路径):
        try:
            _全部=""
            with mopen(_路径,encoding="utf-8") as _ff:
                _全部=_ff.read()
            _头文,_密=_全部.split("\n",1) if "\n" in _全部 else (_全部,"")
            _头=_进程_解析头(_头文)
            _头["损坏"]=1
            _新头="时间:%s|魂力:%s|位置:%s|损坏:%d"%(_头["时间"],_头["魂力"],_头["坐标"],1)
            with mopen(_路径,"w",encoding="utf-8") as _ff:
                _ff.write(_新头+("\n"+_密 if _密 else ""))
        except Exception:
            pass
    def _扫描进程存档():
        _列表=[]
        try:
            for _f in os.listdir(_进程存档目录()):
                if not _f.endswith(".LSTprocessSave"):
                    continue
                _槽号=-1
                _名=_f[:-len(".LSTprocessSave")]
                if _名.startswith("槽") and len(_名)==2 and _名[1].isdigit():
                    _槽号=int(_名[1])
                _路径=os.path.join(_进程存档目录(),_f)
                _mtime=os.path.getmtime(_路径)
                _全部=""
                try:
                    with mopen(_路径,encoding="utf-8") as _ff:
                        _全部=_ff.read()
                except Exception:
                    pass
                _头文=_全部.split("\n",1)[0] if "\n" in _全部 else _全部
                _密=_全部.split("\n",1)[1] if "\n" in _全部 else ""
                _头=_进程_解析头(_头文)
                _损坏=bool(_头["损坏"])
                _数据=None
                if not _损坏:
                    _数据=_解密存档(_密)
                    if _数据 is None:
                        _损坏=True
                    else:
                        if str(_头["时间"])!=str(_数据.get("时间","")) or str(_头["魂力"])!=str(_数据.get("魂力","")) or str(_头["坐标"])!=str(_数据.get("坐标","")):
                            _损坏=True
                        elif _数据.get("机器码"):
                            if _数据["机器码"]!=_当前机器码(_槽号):
                                _损坏=True
                            elif _槽号>=0 and _数据.get("槽位") is not None and int(_数据.get("槽位",_槽号))!=_槽号:
                                _损坏=True
                _列表.append({"名":_名,"槽":_槽号,"时间":_头["时间"],"魂力":_头["魂力"],"坐标":_头["坐标"],"损坏":_损坏,"数据":_数据,"路径":_路径})
        except Exception:
            pass
        _列表.sort(key=lambda _e:_e["损坏"],reverse=True)
        return _列表
    if _开源发布==0:
        _密码_盐=b"x7Kq3pLm9ZtW5rN8vBd2cF"
        def _密码_存储值(_输入):
            _哈希=hashlib.pbkdf2_hmac("sha256",str(_输入).encode("utf-8"),_密码_盐,100000)
            _层1=base64.b64encode(_哈希)
            _层2=_层1[::-1]
            _层3=_层2.hex()
            return _层3[::-1]
        _密码_校验值="b29503a7935647534377e46475662307335363e6f48463642434638755138515673303c4b456d407258476d3"
        def _解除设备绑定():
            _结果=0
            try:
                for _f in os.listdir(_进程存档目录()):
                    if not _f.endswith(".LSTprocessSave"):
                        continue
                    _路径=os.path.join(_进程存档目录(),_f)
                    try:
                        _全部=""
                        with mopen(_路径,encoding="utf-8") as _ff:
                            _全部=_ff.read()
                        _头文,_密=_全部.split("\n",1) if "\n" in _全部 else (_全部,"")
                        _数据=_解密存档(_密)
                        if _数据 is None:
                            continue
                        _头=_进程_解析头(_头文)
                        if str(_头["时间"])!=str(_数据.get("时间","")) or str(_头["魂力"])!=str(_数据.get("魂力","")) or str(_头["坐标"])!=str(_数据.get("坐标","")):
                            continue
                        _数据.pop("机器码",None)
                        _新密=_加密存档(_数据)
                        _新头="时间:%s|魂力:%s|位置:%s|损坏:0"%(_头["时间"],_头["魂力"],_头["坐标"])
                        with mopen(_路径,"w",encoding="utf-8") as _ff:
                            _ff.write(_新头+"\n"+_新密)
                        _结果+=1
                    except Exception:
                        pass
            except Exception:
                pass
            try:
                for _f in os.listdir(_存档目录()):
                    if not _f.endswith(".LSTsystemSave"):
                        continue
                    _路径=os.path.join(_存档目录(),_f)
                    try:
                        _全部=""
                        with mopen(_路径,encoding="utf-8") as _ff:
                            _全部=_ff.read()
                        _头文,_密=_全部.split("\n",1) if "\n" in _全部 else (_全部,"")
                        _数据=_解密存档(_密)
                        if _数据 is None:
                            continue
                        _数据.pop("机器码",None)
                        _新密=_加密存档(_数据)
                        with mopen(_路径,"w",encoding="utf-8") as _ff:
                            _ff.write(_头文+"\n"+_新密)
                        _结果+=1
                    except Exception:
                        pass
            except Exception:
                pass
            return _结果
    def _扫描存档():
        _列表=[]
        _目录=_存档目录()
        try:
            for _f in os.listdir(_目录):
                if not _f.endswith(".LSTsystemSave"):
                    continue
                _路径=os.path.join(_目录,_f)
                _mtime=os.path.getmtime(_路径)
                _全部=""
                try:
                    with mopen(_路径,encoding="utf-8") as _ff:
                        _全部=_ff.read()
                except:
                    pass
                _密=_全部.split("\n",1)[1] if "\n" in _全部 else _全部
                _数据=_解密存档(_密)
                if _数据 is None:
                    _列表.append({"名":_f[:-len(".LSTsystemSave")],"变量数":"?","槽数":"?","时间":_mtime,"损坏":True})
                    continue
                _损坏=False
                if _数据.get("机器码") and _数据["机器码"]!=_当前机器码():
                    _损坏=True
                _N=_M=-1
                _头=_全部.split("\n",1)[0]
                try:
                    _N=int(_头.split("变量数:")[1].split("|")[0])
                    _M=int(_头.split("槽数:")[1])
                except:
                    _N=len(_数据.get("变量",[]))
                    _M=sum(1 for _s in _数据.get("槽",[]) if _s.strip())
                _列表.append({"名":_f[:-len(".LSTsystemSave")],"变量数":_N,"槽数":_M,"时间":_mtime,"损坏":_损坏,"数据":_数据})
        except Exception:
            pass
        if 存读档_排序=="名称":
            _列表.sort(key=lambda _e:_e["名"])
        elif 存读档_排序=="数量":
            _列表.sort(key=lambda _e:str(_e["变量数"]))
        else:
            _列表.sort(key=lambda _e:_e["时间"],reverse=True)
        return _列表
    def _插入可行(_存):
        if _存.get("损坏"):
            return False
        _N=len(自定义变量)
        _M=len(_存["数据"].get("变量",[]))
        _槽现有=sum(1 for _s in 自定义槽 if _s.strip())
        _槽存档=sum(1 for _s in _存["数据"].get("槽",[]) if _s.strip())
        return (_N+设置_导入留空+_M<=32) and (_槽现有+_槽存档<=5)
    def _自设_槽空位():
        for _i in range(5):
            if not 自定义槽[_i].strip():
                return _i
        return -1
    def _自设_槽块(_存档槽,_移量=0,_上限=32):
        _块=[_自设_平移序号(_s,_移量,_上限) for _s in _存档槽]
        while _块 and not _块[-1].strip():
            _块.pop()
        _空闲=5-sum(1 for _s in 自定义槽 if _s.strip())
        while len(_块)>_空闲:
            _删=False
            for _i in range(len(_块)):
                if not _块[_i].strip():
                    del _块[_i]
                    _删=True
                    break
            if not _删:
                break
        return _块
    def _写设置():
        try:
            _水印=_版本水印_编码(设置_版本水印) if 设置_版本水印 else ""
            with mopen(可写路径("settings.txt"),"w",encoding="utf-8") as f:
                f.write(f"初始设定阶段自动记录：{_水印}\n{int(设置_初始设定阶段自动记录)}\n")
                f.write(f"变量导入方向：\n{设置_变量导入方向}\n")
                f.write(f"导入留空：\n{设置_导入留空}\n")
                f.write(f"读取前缓存：\n{设置_读取前缓存}\n")
                f.write(f"虚拟机器码：\n{设置_虚拟机器码}\n")
                f.write(f"背景名称：\n{设置_背景名称}\n")
                f.write(f"忽略版本：\n{设置_忽略版本}\n")
                f.write(f"显示公告：\n{设置_显示公告}\n")
                f.write(f"显示武魂角标：\n{设置_显示武魂角标}\n")
                f.write(f"忽略公告：\n{设置_忽略公告}\n")
        except:
            pass
    def _清版本水印():
        nonlocal 设置_版本水印
        if not 设置_版本水印:
            return
        设置_版本水印=""
        _写设置()
    def _令牌解锁尝试(_文本):
        nonlocal 设置_令牌解锁,设置_令牌输入,设置_令牌提示,_令牌弹窗,_更新弹窗
        if not (_更新弹窗 and _更新弹窗.get("不可忽略")):
            设置_令牌提示="当前没有强制更新，无需令牌"
            return False
        _码="".join(_c for _c in str(_文本 or "") if _c.isdigit())
        if len(_码)!=令牌_位数:
            设置_令牌提示=f"请输入{令牌_位数}位数字令牌"
            return False
        if 令牌_校验(_码):
            设置_令牌解锁=True
            设置_令牌输入=""
            设置_令牌提示=""
            _令牌弹窗=False
            _更新弹窗=None
            return True
        设置_令牌输入=""
        设置_令牌提示="令牌错误或已过期"
        return False
    def _令牌弹窗_布局():
        _宽,_高=560,316
        _x,_y=(1280-_宽)//2,(720-_高)//2
        _输入=(_x+110,_y+118,340,46)
        _按钮=[("验证并解锁",(_x+110,_y+196,160,38),(120,190,140,190),(10,60,30)),
               ("取消",(_x+290,_y+196,160,38),(200,200,210,160),(0,0,0))]
        return (_x,_y,_宽,_高,_输入,_按钮)
    def _更新弹窗_行数():
        if _更新弹窗 and _更新弹窗.get("离线"):
            return 2
        return len(_更新弹窗["条目"]) if _更新弹窗 else 0
    def _更新弹窗_布局(_条目数=4,_可忽略=True):
        _行数=max(0,min(8,int(_条目数 or 0)))
        _预留行数=_行数 if (_更新弹窗 and _更新弹窗.get("离线")) else 8
        _宽=640
        _按钮1y=78+_预留行数*26+34
        _按钮2y=_按钮1y+44
        _高=_按钮2y+36+14
        _x,_y=(1280-_宽)//2,(720-_高)//2
        if _更新弹窗 and _更新弹窗.get("预告"):
            _按钮=[("我已收到，继续",(_x+20,_y+_按钮2y,_宽-40,36),None,(205,205,205,64),(90,90,90),True)]
            return (_x,_y,_宽,_高,_按钮,_y+_按钮1y)
        _按钮=[("从GitHub release下载（beta）",(_x+20,_y+_按钮1y,290,36),_GitHub下载地址,(30,30,30,64),(30,30,30),True),
               ("从夸克下载",(_x+330,_y+_按钮1y,290,36),_夸克下载地址,(20,40,130,64),(20,40,130),True),
               ("访问作者主页获取详细公告",(_x+20,_y+_按钮2y,290,36),_作者主页地址,(235,120,170,64),(160,40,90),True),
               ("忽略此版本" if _可忽略 else "验证并忽略",(_x+330,_y+_按钮2y,290,36),None,
                (200,200,210,64) if _可忽略 else (245,206,212,150),(0,0,0) if _可忽略 else (150,20,60),True)]
        return (_x,_y,_宽,_高,_按钮,_y+_按钮1y)
    def _公告弹窗_布局():
        _项=_公告弹窗["列表"][_公告弹窗["页"]]
        _行数=len(_项["正文"])
        _宽=640
        _按钮y=52+_行数*26+26
        _高=_按钮y+78
        _x,_y=(1280-_宽)//2,(720-_高)//2
        if _更新弹窗:
            _上高=_更新弹窗_布局(_更新弹窗_行数(),not _更新弹窗.get("不可忽略"))[3]
            _y=(720-_上高)//2+_上高+8
            if _y+_高>712:
                _y=712-_高
        _有后续=_公告弹窗["页"]<len(_公告弹窗["列表"])-1
        if _公告弹窗.get("帮助"):
            if _有后续:
                _按钮=[("确认",(_x+20,_y+_按钮y,290,36),(205,205,205,64),(90,90,90),True),
                       ("下一项",(_x+330,_y+_按钮y,290,36),(150,120,190,64),(90,60,130),True)]
            else:
                _按钮=[("确认",(_x+(_宽-290)//2,_y+_按钮y,290,36),(205,205,205,64),(90,90,90),True)]
        else:
            _按钮=[("确认",(_x+20,_y+_按钮y,290,36),(205,205,205,64),(90,90,90),True),
                   ("下一项" if _有后续 else "下次不展示",(_x+330,_y+_按钮y,290,36),(150,120,190,64),(90,60,130),True)]
        return (_x,_y,_宽,_高,_按钮,_y+_按钮y)
    def _公告_点按钮(_按钮文):
        nonlocal 设置_忽略公告,_公告弹窗
        if _按钮文=="下一项":
            if _公告弹窗["页"]<len(_公告弹窗["列表"])-1:
                _公告弹窗["页"]+=1
            else:
                _公告弹窗=None
            return
        if _按钮文=="确认":
            _公告弹窗=None
            return
        _项=_公告弹窗["列表"][_公告弹窗["页"]]
        _已=[_段 for _段 in str(设置_忽略公告).split("|") if _段]
        if _项["段"] not in _已:
            _已.append(_项["段"])
            设置_忽略公告="|".join(_已)
            _写设置()
        _公告弹窗=None
    _角标_类别表=[("植物",1),("器",None),("兽",2),("极致",8),("变异",10),("本体",4),("邪灵",9),("神级",5),("食物",7)]
    _角标_缓存={}
    def _武魂角标_取图(_文件夹,_版本):
        _键=(_文件夹,_版本)
        if _键 in _角标_缓存:
            return _角标_缓存[_键]
        _图=None
        try:
            _路径=resource_path(os.path.join("武魂角标",str(_文件夹),"%d.png"%int(_版本)))
            if os.path.isfile(_路径):
                _原图=pygame.image.load(_路径).convert_alpha()
                _宽=max(1,int(_原图.get_width()*20/_原图.get_height()))
                _图=pygame.transform.smoothscale(_原图,(_宽,20))
                _图.set_alpha(102)
        except:
            _图=None
        _角标_缓存[_键]=_图
        return _图
    def _武魂角标_绘制(_槽号,_箱x,_箱y):
        if 设置_显示武魂角标!=1:
            return
        try:
            _类别=str(武魂类别[_槽号-1]).strip()
        except:
            _类别=""
        _文件夹=None
        _序号=0
        for _i,(_名,_夹) in enumerate(_角标_类别表):
            if _名 in _类别:
                _序号=_i
                _文件夹=show_器武魂_角标 if _夹 is None else _夹
                break
        if not _文件夹:
            return
        try:
            _版本=int(show_each_角标_版本[_序号])
        except:
            _版本=1
        _图=_武魂角标_取图(_文件夹,_版本)
        if _图 is None:
            return
        _宽,_高=_图.get_width(),_图.get_height()
        if show_角标_位置==3:
            _zx,_zy=_箱x+2,_箱y+30-_高-1
        elif show_角标_位置==4:
            _zx,_zy=_箱x+120-_宽-2,_箱y+30-_高-1
        else:
            _zx,_zy=_箱x+122,_箱y+(30-_高)//2
        screen.blit(_图,(_zx,_zy))
    def _内测_设置项(_名称,_值文本):
        nonlocal 允许内测,设置_忽略版本,设置_显示公告,设置_显示武魂角标,设置_忽略公告,设置_版本水印
        nonlocal 设置_令牌解锁,设置_读取前缓存,设置_虚拟机器码,设置_导入留空
        nonlocal show_器武魂_角标,show_角标_位置,show_each_角标_版本
        try:
            _数=int(str(_值文本).strip())
        except:
            _数=None
        if _名称=="允许内测" and _数 is not None:允许内测=1 if _数 else 0
        elif _名称=="设置_显示公告" and _数 is not None:设置_显示公告=1 if _数 else 0
        elif _名称=="设置_显示武魂角标" and _数 is not None:设置_显示武魂角标=1 if _数 else 0
        elif _名称=="设置_读取前缓存" and _数 is not None:设置_读取前缓存=1 if _数 else 0
        elif _名称=="设置_虚拟机器码" and _数 is not None:设置_虚拟机器码=1 if _数 else 0
        elif _名称=="设置_导入留空" and _数 is not None:设置_导入留空=_数
        elif _名称=="设置_令牌解锁":设置_令牌解锁=bool(_数)
        elif _名称=="设置_忽略版本":设置_忽略版本=str(_值文本).strip()
        elif _名称=="设置_忽略公告":设置_忽略公告=str(_值文本).strip()
        elif _名称=="设置_版本水印":设置_版本水印=str(_值文本).strip()
        elif _名称=="show_器武魂_角标" and _数 is not None:show_器武魂_角标=_数
        elif _名称=="show_角标_位置" and _数 is not None:show_角标_位置=_数
        elif _名称=="show_each_角标_版本":
            try:
                show_each_角标_版本=[int(_v) for _v in json.loads(str(_值文本).strip())]
            except:
                return False
        else:
            return False
        return True
    def _内测_设置变量(_变量名,_值文本):
        try:
            if _内测_设置项(_变量名,_值文本):
                _设输入框("")
                return
            _值=_值文本
            try:
                _值=json.loads(_值文本)
            except:
                pass
            _数据=_进程_收集数据()
            if _变量名 in _数据:
                _数据[_变量名]=_值
                _进程_应用数据(_数据)
            else:
                raise Exception()
            _设输入框("")
        except:
            _设输入框("变量不存在")
    def _内测_转化单个(_类型,_名称):
        try:
            if str(_类型).strip()=="1":
                _路径=os.path.join(_进程存档目录(),str(_名称).strip()+".LSTprocessSave")
                with mopen(_路径,encoding="utf-8") as _ff:
                    _全部=_ff.read()
                _头文,_密=_全部.split("\n",1) if "\n" in _全部 else (_全部,"")
                _数据=_解密存档(_密)
                if _数据 is None:
                    return False
                _数据.pop("机器码",None)
                _头=_进程_解析头(_头文)
                _新头="时间:%s|魂力:%s|位置:%s|损坏:0"%(_头["时间"],_头["魂力"],_头["坐标"])
                with mopen(_路径,"w",encoding="utf-8") as _ff:
                    _ff.write(_新头+"\n"+_加密存档(_数据))
                return True
            _路径=os.path.join(_存档目录(),str(_名称).strip()+".LSTsystemSave")
            with mopen(_路径,encoding="utf-8") as _ff:
                _全部=_ff.read()
            _头文,_密=_全部.split("\n",1) if "\n" in _全部 else (_全部,"")
            _数据=_解密存档(_密)
            if _数据 is None:
                return False
            _数据.pop("机器码",None)
            with mopen(_路径,"w",encoding="utf-8") as _ff:
                _ff.write(_头文+"\n"+_加密存档(_数据))
            return True
        except:
            return False
    def _内测_帮助():
        nonlocal _公告弹窗
        _指令=["set 变量名 值!@#",
               "设置 变量名 值!@#",
               "通用存档!@#",
               "通用存档 存档类型 存档名称!@#",
               "  存档类型：1=进程 2=变量；名称不含后缀",
               "显示当前2FA密钥!@#",
               "变量名称!@#"]
        _列表=[]
        for _起 in range(0,len(_指令),10):
            _列表.append({"段":"help%d"%_起,"起":0,"止":0,"标题":"内测指令公示","正文":_指令[_起:_起+10]})
        if _列表:
            _公告弹窗={"列表":_列表,"页":0,"帮助":True}
        _设输入框("")
    def _内测_变量名称():
        nonlocal _公告弹窗
        _名单=["允许内测","设置_显示公告","设置_显示武魂角标","设置_读取前缓存","设置_虚拟机器码",
               "设置_导入留空","设置_令牌解锁","设置_忽略版本","设置_忽略公告","设置_版本水印",
               "show_器武魂_角标","show_角标_位置","show_each_角标_版本"]
        try:
            for _键 in _进程_收集数据():
                if _键 not in _名单:
                    _名单.append(_键)
        except:
            pass
        _列表=[]
        for _起 in range(0,len(_名单),10):
            _列表.append({"段":"变量%d"%_起,"起":0,"止":0,"标题":"变量名称公示","正文":_名单[_起:_起+10]})
        if _列表:
            _公告弹窗={"列表":_列表,"页":0,"帮助":True}
        _设输入框("")
    def _内测_执行(_指令文本):
        nonlocal 允许内测
        _文本=str(_指令文本 or "").strip()
        if _文本.startswith("密钥"):
            try:
                if _密码_存储值(_文本[2:].strip())==_密码_校验值:
                    允许内测=1
                    _设输入框("密钥正确，内测已解锁")
                else:
                    _设输入框("密钥错误")
            except:
                _设输入框("密钥错误")
            return
        try:
            _已解锁=int(允许内测)==1
        except:
            _已解锁=False
        if not _已解锁:
            _设输入框('删除此行，输入”密钥 <存档解锁密钥>!@#"进行解锁')
            return
        _参数=_文本.split(None,1)
        _头=_参数[0] if _参数 else ""
        _余=_参数[1].strip() if len(_参数)>1 else ""
        if _头 in ("help","帮助"):
            _内测_帮助()
            return
        if _头=="变量名称":
            _内测_变量名称()
            return
        if _头 in ("set","设置"):
            _名值=_余.split(None,1)
            if len(_名值)<2:
                _设输入框("格式：set 变量名 值!@#")
                return
            _内测_设置变量(_名值[0],_名值[1])
            return
        if _头=="通用存档":
            _名值=_余.split(None,1)
            if len(_名值)<2:
                try:
                    _设输入框("已将 %d 个存档转化为通用存档"%_解除设备绑定())
                except:
                    _设输入框("转化失败")
                return
            if _内测_转化单个(_名值[0],_名值[1].strip()):
                _设输入框("已转化为通用存档")
            else:
                _设输入框("存档不存在或已损坏")
            return
        if _头=="显示当前2FA密钥":
            try:
                _码=令牌_计算(int(time.time())//令牌_周期)
                _失效=time.strftime("%H:%M",time.localtime(time.time()+令牌_剩余秒()))
                _设输入框(_码+"    （失效时间：%s分）"%_失效)
            except:
                _设输入框("2FA密钥不可用")
            return
        _设输入框("未知指令，输入 help!@# 查看全部指令")
    def _api_值显示(_值,_坐标):
        _文本=_值 if _值 else "（空）"
        if len(_文本)>28:
            _文本=_文本[:28]+"..."
        dlc.output(screen,_文本,(70,70,70),_坐标,205,1)
    def _api_覆盖插入按钮(_坐标):
        _api_小底=pygame.Surface((70,30),pygame.SRCALPHA)
        _api_小底.fill((210,210,220,160))
        for _i,_文 in enumerate(["覆盖","插入"]):
            screen.blit(_api_小底,(_坐标[0]+_i*80,_坐标[1]))
            pygame.draw.rect(screen,(0,0,0),(_坐标[0]+_i*80,_坐标[1],70,30),2)
            dlc.output(screen,_文,(0,0,0),(_坐标[0]+_i*80+35-dlc.mlength(_文,1)//2,_坐标[1]+5),205,1)
    def _组装测试配置():
        def _转(_值,_默认,_转换):
            try:
                return _转换(_值)
            except:
                return _默认
        _地址=api_地址
        if api_模式=="官方":
            _地址=官方厂商地址.get(api_厂商,"")
        return {
            "模式":1 if api_模式=="官方" else 2,
            "平台":api_厂商,
            "密钥":api_密钥,
            "模型":api_模型,
            "地址":_地址,
            "随机性":_转(api_随机性,0.7,float),
            "最大输出":_转(api_最大输出,2048,int),
            "核采样":_转(api_核采样,1,float),
            "话题新鲜度":_转(api_话题新鲜度,0,float),
            "重复惩罚":_转(api_重复惩罚,0,float),
        }
    def _组装检测候选():
        _候选=[]
        for _真名,_地址 in 官方厂商地址.items():
            _候选.append({"地址":_地址,"厂商":_真名})
        if api_地址:
            _候选.append({"地址":api_地址,"厂商":""})
        return _候选
    def _保存my_api():
        _内容=("模式：\n{模式}\n"
              "##========================================================\n"
              "## AI接口配置说明\n"
              "## 模式：1=官方直连（大厂发行key，只需填[厂商][key][模型]，接口地址自动补全）\n"
              "##       2=自定义（小众厂商/中转站，需填完整OpenAI协议，下面字段缺哪个补哪个）\n"
              "## 注意：每个输入值独占一行，没有输入的统一写 None\n"
              "##========================================================\n"
              "## 平台：官方模式填写真实平台名：deepseek/openai/moonshot/qwen/glm/doubao/xiaomimimo\n"
              "##（界面展示昵称：大肥鱼(deepseek)/毛线团(GPT)/Moonshot/千问/GLM/糖包(豆包)/小米MIMO）\n"
              "平台：\n{平台}\n"
              "## key：你的API密钥（官方key或中转站key）\n"
              "key：\n{密钥}\n"
              "## 模型：模型名\n"
              "模型：\n{模型}\n"
              "##========================================================\n"
              "## 以下为OpenAI协议动态参数（调用AI时传入json的动态部分，均已读入变量）\n"
              "##========================================================\n"
              "## base_url：OpenAI兼容接口地址（官方模式留None自动按[平台]补全；自定义模式必填）\n"
              "base_url：\n{地址}\n"
              "## temperature：回复随机性 0~2，默认 0.7\n"
              "temperature：\n{随机性}\n"
              "## max_tokens：单次最大回复长度，默认 2048\n"
              "max_tokens：\n{最大输出}\n"
              "## top_p：核采样 0~1，默认 1\n"
              "top_p：\n{核采样}\n"
              "## presence_penalty：话题新鲜度惩罚 -2~2，默认 0\n"
              "presence_penalty：\n{话题新鲜度}\n"
              "## frequency_penalty：重复度惩罚 -2~2，默认 0\n"
              "frequency_penalty：\n{重复惩罚}\n").format(
            模式=1 if api_模式=="官方" else 2,平台=api_厂商,密钥=api_密钥 if api_密钥 else "None",
            模型=api_模型,地址=api_地址 if api_地址 else "None",随机性=api_随机性,最大输出=api_最大输出,
            核采样=api_核采样,话题新鲜度=api_话题新鲜度,重复惩罚=api_重复惩罚)
        with mopen(可写路径("my_api.txt"),"w",encoding="utf-8") as f:
            f.write(_内容)
    running = True
    main_display_12choose_xm={
        "主页":["  传送","","","","#Z  魂环","#O  魂骨","","#R武魂觉醒","#R 存读档","","","#B1/3"],
        "主页2":["#R ai续写","","#R撤回年表","#B加回年表","#Z自设变量","","","","","","#Z 设置","#B2/3"],
        "主页3":["#R加入势力","","","#B  考核","","","","","","","","#B3/3"],
        "加入势力1":[" 天斗帝国"," 星罗帝国"," 昊天宗","七宝琉璃","蓝电霸王"," 白虎宗"," 风剑宗"," 象甲宗"," 火豹宗"," 武魂殿","","#B1/3","#R拿AI生成的势力名称，未考证，若有错漏请指出"],
        "加入势力2":["史莱克","天斗皇家"," 天水学院"," 神风学院"," 炽火学院"," 雷霆学院"," 苍晖学院"," 象甲学院"," 海神岛"," 杀戮之都","","#B2/3"],
        "加入势力3":[" 日月帝国","星罗帝国"," 天魂帝国"," 斗灵帝国"," 明德堂","  唐门"," 本体宗"," 圣灵教"," 传灵塔","史莱克","","#B3/3"],
        "性别":["#c000000120男","#c120030030女","#c120060000双性","#c120120120无性","#c000000120#tm=085雄","#c120030030雌","#c120060000雌雄同体","#c120120120非雌非雄","#R#tm=185斗罗大陆","#tm=049#c000000010切换","","","#R请抽取性别"],
        "穿越时期":["唐晨时代","比比东青年","前10年","穿越前","刚出生","$6岁","$12岁","魂师大赛","#tm=168#H七怪分别","#H七怪重聚","#H海神岛","#H神战","#R请抽取穿越时期"],
        "年龄":["#R  0","#R  6","  12","  15","  18","  25","$  40","  50","#H  80","  100","","","#R请抽取年龄"],
        "颜值":["  F","  E","  D","  C","  B","  A","$  S","  SS","  炸天","","","","#R请抽取颜值"],
        "出生地1":["星罗帝国","天斗帝国","海外","邪魔森林","明都","天斗城","星罗城","索托城","日月帝国","圣魂村","","#B1/3","#R请选择出生地"],
        "出生地2":["蓝电霸王龙","七宝琉璃宗","昊天宗","杀戮之都","落日森林","极北之地","星斗大森林","武魂殿","海神岛","瀚海城","","#B2/3","#R请选择出生地"],
        "出生地3":["冰海","明斗山脉","诺丁城","武魂城","史莱克城","天魂帝国","斗灵帝国","奥克城","东阳城","景阳山脉","","#B3/3","#R请选择出生地"],

        "魂兽穿越时期":["斗罗元年","2000","1500","1200","1000","800","600","400","200","100","前50年","前20年","出生时","  6岁","#R魂兽：请抽取穿越时期"],

        "新武魂":["植物武魂"," 器武魂"," 兽武魂","  极致","  变异","  本体","  邪灵","  神级","  食物","","","","#R  请在输入区输入武魂，然后点击下方类别"],
        "魂骨":["  十年","  #c222255031百年","  #Z千年","  万年"," #R十万年","","","#O外附魂骨","","","","#H我点错了"],
        "坐标1":["星罗帝国","天斗帝国","  海外","邪魔森林","  明都"," 天斗城"," 星罗城"," 索托城","日月帝国","圣魂村","","#B1/3"],"坐标2":["蓝电霸王龙","七宝琉璃","昊天宗","杀戮之都","落日森林","极北之地","星斗大森林","武魂殿","海神岛","瀚海城","","#B2/3"],"坐标3":["冰海","明斗山脉","诺丁城","武魂城","史莱克城","天魂帝国","斗灵帝国","奥克城","东阳城","景阳山脉","","#B3/3"],
        
        "魂环10":["   10","  100","  200","  300","  400","  423","  424","  500","  600","  775","  850","#B献祭/#R指定","#R请抽取10级体质魂环，此处按钮只写最小值"],"魂环20":["   10","  100","  400","  700","  764","  765","  800","  900","  1000","  1500","  1667","#B献祭/#R指定","#R请抽取20级体质魂环，此处按钮只写最小值"],"魂环30":["   10","  100","  600","  1000","  1760","  1761","  2000","  2200","  2400","  2700","  2889","#B献祭/#R指定","#R请抽取30级体质魂环，此处按钮只写最小值"],"魂环40":["   10","  100"," 1000"," 3000"," 5000"," 5001"," 6000"," 7000"," 8000"," 10000"," 10500","#B献祭/#R指定","#R请抽取40级体质魂环，此处按钮只写最小值"],"魂环50":["  100"," 1000"," 5000"," 10000"," 12000"," 12001"," 20000"," 25000"," 30000"," 33000"," 34000","#B献祭/#R指定","#R请抽取50级体质魂环，此处按钮只写最小值"],"魂环60":[" 4000"," 10000"," 15000"," 20000"," 20001"," 25000"," 30000"," 35000"," 40000"," 44000"," 46889","#B献祭/#R指定","#R请抽取60级体质魂环，此处按钮只写最小值"],"魂环70":[" 8888"," 10000"," 25000"," 38000"," 50000"," 50001"," 57000"," 63000"," 70000"," 76000"," 81000","#B献祭/#R指定","#R请抽取70级体质魂环，此处按钮只写最小值"],"魂环80":[" 10000"," 25000"," 38000"," 50000"," 60000"," 70000"," 70001"," 77778"," 84665"," 91332","100000","#B献祭/#R指定","#R请抽取80级体质魂环，此处按钮只写最小值"],"魂环85":[" 25000"," 38000"," 50000"," 60000"," 70000"," 80000"," 80001"," 87000"," 94332","100000","125000","#B献祭/#R指定","#R请抽取85级体质魂环，此处按钮只写最小值"],"魂环90":["   10","  100","  1000"," 10000"," 50000"," 80000","100000","130000","160000","180000","200000","#B献祭/#R指定","#R请抽取90级体质魂环，此处按钮只写最小值"],"魂环95":["   10","  100","  1000"," 10000"," 70000","100000","130000","160000","180000","200000"," 205000","#B献祭/#R指定","#R请抽取95级体质魂环，此处按钮只写最小值"],"魂环99":["   10","  100","  1000"," 10000","100000","160000","200000","210000","220000","230000","235000","#B献祭/#R指定","#R请抽取99级体质魂环，此处按钮只写最小值"],"魂环100":["  1000"," 10000","100000","200000","220000","240000","260000","280000","300000","305000","308000","#B献祭/#R指定","#R请抽取100级体质魂环，此处按钮只写最小值"],

        "附加武魂":["","","","","","","","#R放弃附加","","","","",""],
        "普通越级魂环":["#R  成功","#R 成功+1","#R 成功+2","","#Z  逃跑","#Z  打伤","#Z 反噬-1","#Z 反噬-2","","","","",""],
        "十万年越级魂环":["#R  成功","#R 成功+2","#R 成功+4,","","#Z  逃跑","#Z  失败-4","#Z 失败-8","","","","","",""],
        "十万年献祭":["#R  红","  2金","  3金","  4金","#x+=008$5金/#c255160098橙红","  6金","  7金","  8金","  9金","#x-=020#c255255200白金#c000000000/#R赤金#c000000000/#c230210028金"," #O 橙金"," #Z自定义","#x-=011自定义魂环年限请输入魂环年限后点击[自定义]"],
        
        
        }
    _势力表={
        "加入势力1":["天斗帝国","星罗帝国","昊天宗","七宝琉璃宗","蓝电霸王龙宗","白虎宗","风剑宗","象甲宗","火豹宗","武魂殿"],
        "加入势力2":["史莱克学院","天斗皇家学院","天水学院","神风学院","炽火学院","雷霆学院","苍晖学院","象甲学院","海神岛","杀戮之都"],
        "加入势力3":["日月帝国","星罗帝国","天魂帝国","斗灵帝国","明德堂","唐门","本体宗","圣灵教","传灵塔","史莱克学院"],
    }
    _坐标表={
        "坐标1":["星罗帝国","天斗帝国","海外","邪魔森林","明都","天斗城","星罗城","索托城","日月帝国","圣魂村"],
        "坐标2":["蓝电霸王龙宗","七宝琉璃宗","昊天宗","杀戮之都","落日森林","极北之地","星斗大森林","武魂殿","海神岛","瀚海城"],
        "坐标3":["冰海","明斗山脉","诺丁城","武魂城","史莱克城","天魂帝国","斗灵帝国","奥克城","东阳城","景阳山"],
    }
    _海神岛考核等级表=["白级1考","黄级1考","黄级2考","黄级3考","紫级3考","紫级4考","紫级5考","黑级5考","黑级6考","顶级7考","顶级1考","海神9考"]
    _海神岛考核色码={"白级":"#L","黄级":"#Y","紫级":"#Z","黑级":"#c000000000","顶级":"#R","海神":"#c255192000"}
    类别=""
    性别=""

    时间=2631
    年龄=0
    _状态_bool_时间年龄同步=0

    颜值=0
    武魂=["","","","","",""]
    武魂类别=["","","","","",""]
    武魂数量=0
    魂环1=[]
    魂环2=[]
    魂环3=[]
    魂环4=[]
    魂环5=[]
    魂环6=[]
    魂环1p=[]
    魂环2p=[]
    魂环3p=[]
    魂环4p=[]
    魂环5p=[]
    魂环6p=[]
    十年魂骨=0
    百年魂骨=0
    千年魂骨=0
    万年魂骨=0
    十万年魂骨=0
    外附魂骨=0
    魂力=0
    魂力上限=99
    精神力=0
    财富=0
    势力=""
    坐标=""
    自创魂技=0
    信仰之力=0
    体质=0
    选择性忽略低品质魂环区间=[1,0.95,0.9025,0.8573,0.8145,0.7737,0.7350,0.6983,0.6634,0.6302]
    亲和度=-1
    神考=""
    神考进度=0
    海神岛考核=""
    海神岛考核已完成=-1
    神位="无"
    自定义变量=[]
    自定义槽=[""]*5
    记录=["年份%#R初始设定"]
    撤回暂存=""


    while running:
        if len(魂环1)>10:
            魂环1=魂环1[:10]
        if len(魂环2)>10:
            魂环2=魂环2[:10]
        if len(魂环3)>10:
            魂环3=魂环3[:10]
        if len(魂环4)>10:
            魂环4=魂环4[:10]
        if len(魂环5)>10:
            魂环5=魂环5[:10]
        if len(魂环6)>10:
            魂环6=魂环6[:10]
        if len(魂环1)>魂力//10:
            魂环1=魂环1[:魂力//10]
        if len(魂环2)>魂力//10:
            魂环2=魂环2[:魂力//10]
        if len(魂环3)>魂力//10:
            魂环3=魂环3[:魂力//10]
        if len(魂环4)>魂力//10:
            魂环4=魂环4[:魂力//10]
        if len(魂环5)>魂力//10:
            魂环5=魂环5[:魂力//10]
        if len(魂环6)>魂力//10:
            魂环6=魂环6[:魂力//10]
        if len(魂环1p)>len(魂环1): 魂环1p=魂环1p[:len(魂环1)]
        if len(魂环2p)>len(魂环2): 魂环2p=魂环2p[:len(魂环2)]
        if len(魂环3p)>len(魂环3): 魂环3p=魂环3p[:len(魂环3)]
        if len(魂环4p)>len(魂环4): 魂环4p=魂环4p[:len(魂环4)]
        if len(魂环5p)>len(魂环5): 魂环5p=魂环5p[:len(魂环5)]
        if len(魂环6p)>len(魂环6): 魂环6p=魂环6p[:len(魂环6)]

        while not refresh_queue.empty():
            refresh_queue.get()
            try:
                if len(shared_data) > 0:
                    shuru = shared_data[0]
            except:
                pass
        if page=="api设置":
            if api_测试编号1!=-1:
                _r1=ai获取_pygame(api_测试编号1)
                if _r1 is not None:
                    api_测试编号1=-1
                    if _r1["状态"]=="错误" or not _r1["结果"]:
                        api_测试状态="失败"
                        api_测试详情="<NOTHING RETURNED>" if not _r1["结果"] else 提取错误码(_r1["结果"])
                    else:
                        api_测试txt结果=_r1["结果"]
                        api_测试编号2=ai请求_pygame("json","请将return设置成你好，int1设置成15，score设置成1~1000之间的分数",{"return":"str","int1":"int","score":"int"},api_测试配置)
            if api_测试编号2!=-1:
                _r2=ai获取_pygame(api_测试编号2)
                if _r2 is not None:
                    api_测试编号2=-1
                    if _r2["状态"]=="错误":
                        api_测试状态="失败"
                        api_测试详情=提取错误码(_r2["结果"])
                    elif not isinstance(_r2["结果"],dict):
                        api_测试状态="错误"
                        api_测试详情="txt:"+str(api_测试txt结果)[:60]+" json:"+str(_r2["结果"])[:60]
                    else:
                        _j=_r2["结果"]
                        try:
                            _int1=int(_j.get("int1"))
                        except:
                            _int1=None
                        try:
                            _score=int(_j.get("score"))
                        except:
                            _score=None
                        if _j.get("return")=="你好" and _int1==15 and _score is not None and 1<=_score<=1000:
                            api_测试状态="成功"
                            api_可以保存=True
                        else:
                            api_测试状态="错误"
                            api_测试详情="txt:"+str(api_测试txt结果)[:60]+" json:"+str(_j)[:60]
            if api_检测编号!=-1:
                _r检=ai获取_pygame(api_检测编号)
                if _r检 is not None:
                    api_检测编号=-1
                    if _r检["状态"]=="错误":
                        api_检测状态="失败"
                    else:
                        _d检=_r检["结果"]
                        _检出厂商=_d检.get("厂商","")
                        _检出模型=_d检.get("模型",[])
                        if _检出厂商 in 官方模型列表:
                            api_模式="官方"
                            api_厂商=_检出厂商
                            api_模型=官方模型列表[api_厂商][0]
                        else:
                            api_模式="自定义"
                            if _检出模型:
                                api_模型=_检出模型[0]
                        api_检测状态="完成"
        if page=="ai续写转盘选项":
            if ai续写_编号!=-1:
                _续写结果=ai获取_pygame(ai续写_编号)
                if _续写结果 is not None:
                    ai续写_编号=-1
                    if _续写结果["状态"]=="错误":
                        ai续写_状态="调用错误"
                        ai续写_原始结果=str(_续写结果["结果"])
                    elif not isinstance(_续写结果["结果"],dict):
                        ai续写_状态="返回值错误"
                        ai续写_原始结果=str(_续写结果["结果"])
                    else:
                        _续写j=_续写结果["结果"]
                        _续写问题=str(_续写j.get("问题","")).strip()
                        _续写选项=[str(_续写j.get("选项%d"%_i,"")).strip() for _i in range(1,7)]
                        _续写有效=[_o for _o in _续写选项 if _o and _o.lower() not in ("none","null")]
                        if _续写问题 and _续写有效:
                            ai续写_状态="完成"
                            ai续写_题目=_续写问题
                            ai续写_选项=_续写选项
                            ai续写_原始结果=""
                            ai续写_提示=""
                        else:
                            ai续写_状态="返回值错误"
                            ai续写_原始结果=str(_续写j)
        if bg_image:
            screen.blit(bg_image, (0,0))
        else:
            screen.fill((255, 255, 255))
        if display_ui==1:
            pygame.draw.rect(screen, (0,0,0), (10,10,1260,700), 3)
            overlay_surface = pygame.Surface((1260, 700), pygame.SRCALPHA)
            overlay_surface.fill((255, 235, 255, 166))
            screen.blit(overlay_surface, (10, 10))
        if display_ui==2:
            pygame.draw.rect(screen, (0,0,0), (10,10,385,700), 3)
            pygame.draw.line(screen, (0,0,0), (10,595), (395,595), 2)
            pygame.draw.line(screen, (0,0,0), (10,625), (395,625), 2)
            pygame.draw.line(screen, (0,0,0), (10,655), (395,655), 2)
            pygame.draw.line(screen, (0,0,0), (10,685), (395,685), 2)

            pygame.draw.line(screen, (0,0,0), (106, 595), (106, 685), 2)
            pygame.draw.line(screen, (0,0,0), (202, 595), (202, 685), 2)
            pygame.draw.line(screen, (0,0,0), (299, 595), (299, 685), 2)
            overlay_surface = pygame.Surface((385, 700), pygame.SRCALPHA)
            overlay_surface.fill((255, 235, 255, 166))
            screen.blit(overlay_surface, (10, 10))

            pygame.draw.rect(screen, (0,0,0), (415,50,415,660), 3)
            pygame.draw.line(screen, (0,0,0), (415,380), (830,380), 2)
            overlay_surface2 = pygame.Surface((415, 660), pygame.SRCALPHA)
            overlay_surface2.fill((255, 225, 188, 93))
            screen.blit(overlay_surface2, (415, 50))
            overlay_surface2 = pygame.Surface((415, 330), pygame.SRCALPHA)
            overlay_surface2.fill((255, 225, 188, 33))
            screen.blit(overlay_surface2, (415, 50))
            pass

            pygame.draw.rect(screen, (0,0,0), (840,50,430,660), 3)
            overlay_surface3 = pygame.Surface((430, 660), pygame.SRCALPHA)
            overlay_surface3.fill((225, 225, 255, 126))
            screen.blit(overlay_surface3, (840, 50))

            pygame.draw.rect(screen, (0,0,0), (415,10,850,35), 3)
            overlay_surface3 = pygame.Surface((850,35), pygame.SRCALPHA)
            overlay_surface3.fill((255, 215, 245, 126))
            screen.blit(overlay_surface3, (415,10))
        
        if "大事年表" and display_ui==2:
            tmp_大事年表_数量=18
            show_s大事年表=[]
            if len(记录)>=tmp_大事年表_数量:
                show_s大事年表=记录[-tmp_大事年表_数量:]
            else:
                show_s大事年表=记录
            tmp_大事年表_计数=0
            tmp_初始y=60
            tmp_增加y=35
            for i in show_s大事年表:
                tmp_大事年表_计数+=1
                i_类别=i[:2]
                i_正文=i[3:]
                tmp_当前行y值=tmp_初始y+(tmp_大事年表_计数-1)*tmp_增加y
                if i_类别=="年份":
                    _ui_year_宽=ui_year_image.get_width() if ui_year_image else 0
                    if ui_year_image:
                        screen.blit(ui_year_image,(843,tmp_当前行y值-2))
                    dlc.moutput(screen,i_正文,(185,105,0),(842+_ui_year_宽//2-dlc.mlength(i_正文,1)//2,tmp_当前行y值+3),255,1)
                elif i_类别=="问题":
                    dlc.moutput(screen,i_正文,(70,20,90),(1055-dlc.mlength(i_正文,1)//2,tmp_当前行y值+4),255,1)
                elif i_类别=="结果":
                    dlc.moutput(screen,i_正文,(105,125,150),(890,tmp_当前行y值+4),255,1)
        if 性别=="男"or 性别=="雄":
            性别颜色="000000120"
        elif 性别=="女"or 性别=="雌":
            性别颜色="120030030"
        elif 性别=="双性" or 性别=="雌雄同体":
            性别颜色="120060000"
        elif 性别=="无性" or 性别=="非雌非雄":
            性别颜色="120120120"
        if 性别!="" and "显示基本信息" and display_ui==2:
            if 类别=="人类":
                if 魂力<=魂力上限:
                    if 时间>0:
                        if 精神力==魂力:
                            dlc.moutput(screen,f"斗罗历{时间}年 | 人类 | {年龄}岁 · #c{性别颜色}{性别}#c000000000 | {魂力}级",(0,0,0),(420,16),233,1)
                        if 精神力!=魂力:
                            dlc.moutput(screen,f"斗罗历{时间}年 | 人类 | {年龄}岁 · #c{性别颜色}{性别}#c000000000 | {魂力}级 魂力 |#c060060060 {精神力}级 精神力",(0,0,0),(420,16),233,1)
                    elif 时间==0:
                        if 精神力==魂力:
                            dlc.moutput(screen,f"斗罗元年 | 人类 | {年龄}岁 · #c{性别颜色}{性别}#c000000000 | {魂力}级",(0,0,0),(420,16),233,1)
                        if 精神力!=魂力:
                            dlc.moutput(screen,f"斗罗元年 | 人类 | {年龄}岁 · #c{性别颜色}{性别}#c000000000 | {魂力}级 魂力 |#c060060060 {精神力}级 精神力",(0,0,0),(420,16),233,1)
                    elif 时间>-9369:
                        if 精神力==魂力:
                            dlc.moutput(screen,f"唐三出生前{2631-时间}年 | 人类 | {年龄}岁 · #c{性别颜色}{性别}#c000000000 | {魂力}级",(0,0,0),(420,16),233,1)
                        if 精神力!=魂力:
                            dlc.moutput(screen,f"唐三出生前{2631-时间}年 | 人类 | {年龄}岁 · #c{性别颜色}{性别}#c000000000 | {魂力}级 魂力 |#c060060060 {精神力}级 精神力",(0,0,0),(420,16),233,1)
                    elif 时间==-9369:
                        if 精神力==魂力:
                            dlc.moutput(screen,f"斗罗创世元年 | 人类 | {年龄}岁 · #c{性别颜色}{性别}#c000000000 | {魂力}级",(0,0,0),(420,16),233,1)
                        if 精神力!=魂力:
                            dlc.moutput(screen,f"斗罗创世元年 | 人类 | {年龄}岁 · #c{性别颜色}{性别}#c000000000 | {魂力}级 魂力 |#c060060060 {精神力}级 精神力",(0,0,0),(420,16),233,1)
                    else:
                        if 精神力==魂力:
                            dlc.moutput(screen,f"#R斗罗创世前{-9369-时间}年 #c000000000| 人类 | {年龄}岁 · #c{性别颜色}{性别}#c000000000 | {魂力}级",(0,0,0),(420,16),233,1)
                        if 精神力!=魂力:
                            dlc.moutput(screen,f"#R斗罗创世前{-9369-时间}年 #c000000000| 人类 | {年龄}岁 · #c{性别颜色}{性别}#c000000000 | {魂力}级 魂力 |#c060060060 {精神力}级 精神力",(0,0,0),(420,16),233,1)
                else:
                    if 时间>0:
                        if 精神力==魂力:
                            dlc.moutput(screen,f"斗罗历{时间}年 | 人类 | {年龄}岁 · #c{性别颜色}{性别}#c000000000 | {魂力上限}级",(0,0,0),(420,16),233,1)
                        if 精神力!=魂力:
                            dlc.moutput(screen,f"斗罗历{时间}年 | 人类 | {年龄}岁 · #c{性别颜色}{性别}#c000000000 | {魂力上限}级 魂力 |#c060060060 {精神力}级 精神力",(0,0,0),(420,16),233,1)
                    elif 时间==0:
                        if 精神力==魂力:
                            dlc.moutput(screen,f"斗罗元年 | 人类 | {年龄}岁 · #c{性别颜色}{性别}#c000000000 | {魂力上限}级",(0,0,0),(420,16),233,1)
                        if 精神力!=魂力:
                            dlc.moutput(screen,f"斗罗元年 | 人类 | {年龄}岁 · #c{性别颜色}{性别}#c000000000 | {魂力上限}级 魂力 |#c060060060 {精神力}级 精神力",(0,0,0),(420,16),233,1)
                    elif 时间>-9369:
                        if 精神力==魂力:
                            dlc.moutput(screen,f"唐三出生前{2631-时间}年 | 人类 | {年龄}岁 · #c{性别颜色}{性别}#c000000000 | {魂力上限}级",(0,0,0),(420,16),233,1)
                        if 精神力!=魂力:
                            dlc.moutput(screen,f"唐三出生前{2631-时间}年 | 人类 | {年龄}岁 · #c{性别颜色}{性别}#c000000000 | {魂力上限}级 魂力 |#c060060060 {精神力}级 精神力",(0,0,0),(420,16),233,1)
                    elif 时间==-9369:
                        if 精神力==魂力:
                            dlc.moutput(screen,f"斗罗创世元年 | 人类 | {年龄}岁 · #c{性别颜色}{性别}#c000000000 | {魂力上限}级",(0,0,0),(420,16),233,1)
                        if 精神力!=魂力:
                            dlc.moutput(screen,f"斗罗创世元年 | 人类 | {年龄}岁 · #c{性别颜色}{性别}#c000000000 | {魂力上限}级 魂力 |#c060060060 {精神力}级 精神力",(0,0,0),(420,16),233,1)
                    else:
                        if 精神力==魂力:
                            dlc.moutput(screen,f"#R斗罗创世前{-9369-时间}年 #c000000000| 人类 | {年龄}岁 · #c{性别颜色}{性别}#c000000000 | {魂力上限}级",(0,0,0),(420,16),233,1)
                        if 精神力!=魂力:
                            dlc.moutput(screen,f"#R斗罗创世前{-9369-时间}年 #c000000000| 人类 | {年龄}岁 · #c{性别颜色}{性别}#c000000000 | {魂力上限}级 魂力 |#c060060060 {精神力}级 精神力",(0,0,0),(420,16),233,1)
            else:
                    if 时间>0:
                            dlc.moutput(screen,f"斗罗历{时间}年 | 魂兽 | 未知年龄 · #c{性别颜色}{性别}#c000000000 | {魂力}年",(0,0,0),(420,16),233,1)
                    elif 时间==0:
                            dlc.moutput(screen,f"斗罗元年 | 魂兽 | 未知年龄 · #c{性别颜色}{性别}#c000000000 | {魂力}年",(0,0,0),(420,16),233,1)
                    elif 时间>-9369:
                            dlc.moutput(screen,f"唐三出生前{2631-时间}年 | 魂兽 | 未知年龄 · #c{性别颜色}{性别}#c000000000 | {魂力}年",(0,0,0),(420,16),233,1)
                    elif 时间==-9369:
                            dlc.moutput(screen,f"斗罗创世元年 | 魂兽 | 未知年龄 · #c{性别颜色}{性别}#c000000000 | {魂力}年",(0,0,0),(420,16),233,1)
                    else:
                            dlc.moutput(screen,f"#R斗罗创世前{-9369-时间}年 #c000000000| 魂兽 | 未知年龄 · #c{性别颜色}{性别}#c000000000 | {魂力}年",(0,0,0),(420,16),233,1)
        if page=="main":
            if 魂力<=魂力上限:
                dlc.moutput(screen,f"魂力：{魂力}级",(0,0,0),(420,62),255,1)
            else:
                dlc.moutput(screen,f"魂力：{魂力上限}#c200100100#0#y+=011+{魂力-魂力上限}####1#y-=011级",(0,0,0),(420,62),255,1)
            try:
                dlc.moutput(screen,f'颜值：{["F级-7","F级-6","F级-5","F级-4","F级-3","F级-2","F级-1","F级","E级","D级","C级","B级","A级","S级","SS级","炸天级","炸天级+1","炸天级+2","炸天级+3","炸天级+4","炸天级+5","炸天级+6","炸天级+7","炸天级+8","炸天级+9","炸天级+10","炸天级+11","炸天级+12","炸天级+13","炸天级+14","炸天级+15","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","#R异常","F级-15","F级-14","F级-13","F级-12","F级-11","F级-10","F级-9","F级-8"][7+颜值]}',(0,0,0),(630,62),255,1)
            except:
                dlc.moutput(screen,f"颜值：#R异常",(0,0,0),(630,62),255,1)
        
        if page in ["main"]:
            if display_soul==1:
                count_tmp=1
                for i in 魂环1:
                    if i<100:
                        魂环颜色=0
                    elif i<1000:
                        魂环颜色=1
                    elif i<10000:
                        魂环颜色=2
                    elif i<100000:
                        魂环颜色=3
                    elif i<300000:
                        魂环颜色=4
                    elif i<1000000:
                        魂环颜色=5
                    else:
                        魂环颜色=6
                    绘制魂环(魂环颜色,count_tmp,(420,310))
                    count_tmp+=1
            elif display_soul==2:
                count_tmp=1
                for i in 魂环2:
                    if i<100:
                        魂环颜色=0
                    elif i<1000:
                        魂环颜色=1
                    elif i<10000:
                        魂环颜色=2
                    elif i<100000:
                        魂环颜色=3
                    elif i<300000:
                        魂环颜色=4
                    elif i<1000000:
                        魂环颜色=5
                    else:
                        魂环颜色=6
                    绘制魂环(魂环颜色,count_tmp,(420,310))
                    count_tmp+=1
            elif display_soul==3:
                count_tmp=1
                for i in 魂环3:
                    if i<100:
                        魂环颜色=0
                    elif i<1000:
                        魂环颜色=1
                    elif i<10000:
                        魂环颜色=2
                    elif i<100000:
                        魂环颜色=3
                    elif i<300000:
                        魂环颜色=4
                    elif i<1000000:
                        魂环颜色=5
                    else:
                        魂环颜色=6
                    绘制魂环(魂环颜色,count_tmp,(420,310))
                    count_tmp+=1
            elif display_soul==4:
                count_tmp=1
                for i in 魂环4:
                    if i<100:
                        魂环颜色=0
                    elif i<1000:
                        魂环颜色=1
                    elif i<10000:
                        魂环颜色=2
                    elif i<100000:
                        魂环颜色=3
                    elif i<300000:
                        魂环颜色=4
                    elif i<1000000:
                        魂环颜色=5
                    else:
                        魂环颜色=6
                    绘制魂环(魂环颜色,count_tmp,(420,310))
                    count_tmp+=1
            elif display_soul==5:
                count_tmp=1
                for i in 魂环5:
                    if i<100:
                        魂环颜色=0
                    elif i<1000:
                        魂环颜色=1
                    elif i<10000:
                        魂环颜色=2
                    elif i<100000:
                        魂环颜色=3
                    elif i<300000:
                        魂环颜色=4
                    elif i<1000000:
                        魂环颜色=5
                    else:
                        魂环颜色=6
                    绘制魂环(魂环颜色,count_tmp,(420,310))
                    count_tmp+=1
            elif display_soul==6:
                count_tmp=1
                for i in 魂环6:
                    if i<100:
                        魂环颜色=0
                    elif i<1000:
                        魂环颜色=1
                    elif i<10000:
                        魂环颜色=2
                    elif i<100000:
                        魂环颜色=3
                    elif i<300000:
                        魂环颜色=4
                    elif i<1000000:
                        魂环颜色=5
                    else:
                        魂环颜色=6
                    绘制魂环(魂环颜色,count_tmp,(420,310))
                    count_tmp+=1
            show_雨花_pos=(559,541)
            try:
                if display_雨花!=-1:
                    if display_雨花==0:
                        screen.blit(雨花_images["00"],show_雨花_pos)
                    elif display_雨花==1:
                        screen.blit(雨花_images["01"],show_雨花_pos)
                    elif display_雨花==2:
                        screen.blit(雨花_images["02"],show_雨花_pos)
                    elif display_雨花==3:
                        screen.blit(雨花_images["03"],show_雨花_pos)
                    elif display_雨花==4:
                        screen.blit(雨花_images["04"],show_雨花_pos)
                    elif display_雨花==5:
                        screen.blit(雨花_images["无魂环"],show_雨花_pos)
                    elif display_雨花==6:
                        screen.blit(雨花_images["白"],show_雨花_pos)
                    elif display_雨花==7:
                        screen.blit(雨花_images["黄"],show_雨花_pos)
                    elif display_雨花==8:
                        screen.blit(雨花_images["紫"],show_雨花_pos)
                    elif display_雨花==9:
                        screen.blit(雨花_images["黑"],show_雨花_pos)
                    elif display_雨花==10:
                        screen.blit(雨花_images["红"],show_雨花_pos)
                    elif display_雨花==11:
                        screen.blit(雨花_images["橙"],show_雨花_pos)
                    elif display_雨花==12:
                        screen.blit(雨花_images["金"],show_雨花_pos)
                else:
                    if display_soul==1:
                        maxhh_temp=-1
                        for i in 魂环1:
                            if i>maxhh_temp:
                                maxhh_temp=i
                    elif display_soul==2:
                        maxhh_temp=-1
                        for i in 魂环2:
                            if i>maxhh_temp:
                                maxhh_temp=i
                    elif display_soul==3:
                        maxhh_temp=-1
                        for i in 魂环3:
                            if i>maxhh_temp:
                                maxhh_temp=i
                    elif display_soul==4:
                        maxhh_temp=-1
                        for i in 魂环4:
                            if i>maxhh_temp:
                                maxhh_temp=i
                    elif display_soul==5:
                        maxhh_temp=-1
                        for i in 魂环5:
                            if i>maxhh_temp:
                                maxhh_temp=i
                    elif display_soul==6:
                        maxhh_temp=-1
                        for i in 魂环6:
                            if i>maxhh_temp:
                                maxhh_temp=i
                    if maxhh_temp<0:
                        screen.blit(雨花_images["无魂环"],show_雨花_pos)
                    elif maxhh_temp<100:
                        screen.blit(雨花_images["白"],show_雨花_pos)
                    elif maxhh_temp<1000:
                        screen.blit(雨花_images["黄"],show_雨花_pos)
                    elif maxhh_temp<10000:
                        screen.blit(雨花_images["紫"],show_雨花_pos)
                    elif maxhh_temp<100000:
                        screen.blit(雨花_images["黑"],show_雨花_pos)
                    elif maxhh_temp<300000:
                        screen.blit(雨花_images["红"],show_雨花_pos)
                    elif maxhh_temp<1000000:
                        screen.blit(雨花_images["橙"],show_雨花_pos)
                    else:
                        screen.blit(雨花_images["金"],show_雨花_pos)
                    
            except:
                pass
        if "补全上层透明" and display_ui==2:
            overlay_surface2 = pygame.Surface((415, 330), pygame.SRCALPHA)
            overlay_surface2.fill((255, 225, 188, 33))
            screen.blit(overlay_surface2, (415, 380))
        if page in ["main"]:
            dlc.moutput(screen,f"坐标：{坐标}",(0,0,0),(420,92),255,1)
            dlc.moutput(screen,f"财富：{财富}金魂币",(0,0,0),(630,92),255,1)
            if 势力!="":
                dlc.moutput(screen,f"加入了{势力}",(0,0,0),(420,122),255,1)
            else:
                dlc.moutput(screen,f"#c150130090暂未加入任何势力",(0,0,0),(420,122),222,1)
            dlc.moutput(screen,f"信仰之力：{信仰之力}%",(0,0,0),(630,122),255,1)
            _有神考=神考!=""
            _有海考=海神岛考核!=""
            if _有神考:
                _神考显示名=神考 if 神考.endswith("神") else 神考+"神"
                _神考进度文="已完成全部考核" if 神考进度>=9 else "第%d考"%(神考进度+1)
                dlc.moutput(screen,f"{_神考显示名} {_神考进度文}",(0,0,0),(420,152),255,1)
                dlc.moutput(screen,f"亲和度：{亲和度}",(0,0,0),(420,182),255,1)
            if _有海考:
                _海考级别=海神岛考核[:-1] if 海神岛考核.endswith("考") else 海神岛考核
                while _海考级别 and _海考级别[-1].isdigit():
                    _海考级别=_海考级别[:-1]
                _海考色码=_海神岛考核色码.get(_海考级别,"")
                _海考已完成=max(0,海神岛考核已完成)
                _海考总数="".join(_c for _c in 海神岛考核 if _c.isdigit()) or "0"
                if _有神考:
                    dlc.moutput(screen,f"海神岛历练：{_海考色码}{海神岛考核}###已完成{_海考已完成}考",(0,0,0),(420,212),255,1)
                else:
                    dlc.moutput(screen,f"海神岛历练：{_海考色码}{海神岛考核}",(0,0,0),(420,152),255,1)
                    dlc.moutput(screen,f"已完成 {_海考已完成}/{_海考总数}考",(0,0,0),(420,182),255,1)
                    dlc.moutput(screen,f"#c150130090暂未获得神考",(0,0,0),(420,212),255,1)
            elif _有神考:
                dlc.moutput(screen,f"#c150130090海神岛历练未触发",(0,0,0),(420,212),255,1)
            if not _有神考 and not _有海考:
                dlc.moutput(screen,f"#c150130090暂未获得神考",(0,0,0),(420,152),255,1)
            for _槽i,_槽文 in enumerate(自定义槽):
                _槽显示=_自设_槽文本(_槽文)
                if _槽显示:
                    dlc.moutput(screen,_槽显示,(0,0,0),(420,242+_槽i*30),255,1)

            x_tmp_wuhunshow=430
            for i in 武魂:
                if i!="":
                    wh_index=(x_tmp_wuhunshow-300)//130
                    if wh_index==1:
                        max_hh=max(魂环1, default=-1)
                    elif wh_index==2:
                        max_hh=max(魂环2, default=-1)
                    elif wh_index==3:
                        max_hh=max(魂环3, default=-1)
                    elif wh_index==4:
                        max_hh=max(魂环4, default=-1)
                    elif wh_index==5:
                        max_hh=max(魂环5, default=-1)
                    elif wh_index==6:
                        max_hh=max(魂环6, default=-1)
                    
                    if max_hh<0:
                        wh_color=(124,252,0)
                    elif max_hh<100:
                        wh_color=(135,206,250)
                    elif max_hh<1000:
                        wh_color=(205,155,29)
                    elif max_hh<10000:
                        wh_color=(160,32,240)
                    elif max_hh<100000:
                        wh_color=(0,0,0)
                    elif max_hh<300000:
                        wh_color=(255,0,0)
                    elif max_hh<1000000:
                        wh_color=(255,165,0)
                    else:
                        wh_color=(255,255,200)

                    if (x_tmp_wuhunshow-300)//130<=3:

                        if (x_tmp_wuhunshow-300)//130==display_soul:
                            pygame.draw.rect(screen, wh_color, (x_tmp_wuhunshow,397,120,30), 1)
                            overlay_surface3 = pygame.Surface((120,30), pygame.SRCALPHA)
                            overlay_surface3.fill((255, 105, 105, 74))
                            screen.blit(overlay_surface3, (x_tmp_wuhunshow,397))

                            _武魂角标_绘制((x_tmp_wuhunshow-300)//130,x_tmp_wuhunshow,397)
                            dlc.moutput(screen,i,(100,120,250),(x_tmp_wuhunshow+3,400),255,1)
                        else:
                            pygame.draw.rect(screen, wh_color, (x_tmp_wuhunshow,397,120,30), 1)
                            overlay_surface3 = pygame.Surface((120,30), pygame.SRCALPHA)
                            overlay_surface3.fill((205, 105, 255, 74))
                            screen.blit(overlay_surface3, (x_tmp_wuhunshow,397))

                            _武魂角标_绘制((x_tmp_wuhunshow-300)//130,x_tmp_wuhunshow,397)
                            dlc.moutput(screen,i,(125,25,25),(x_tmp_wuhunshow+3,400),255,1)
                    else:

                        if (x_tmp_wuhunshow-300)//130==display_soul:
                            pygame.draw.rect(screen, wh_color, (x_tmp_wuhunshow-390,437,120,30), 1)
                            overlay_surface3 = pygame.Surface((120,30), pygame.SRCALPHA)
                            overlay_surface3.fill((255, 105, 105, 74))
                            screen.blit(overlay_surface3, (x_tmp_wuhunshow-390,437))

                            _武魂角标_绘制((x_tmp_wuhunshow-300)//130,x_tmp_wuhunshow-390,437)
                            dlc.moutput(screen,i,(100,120,250),(x_tmp_wuhunshow-387,440),255,1)
                        else:
                            pygame.draw.rect(screen, wh_color, (x_tmp_wuhunshow-390,437,120,30), 1)
                            overlay_surface3 = pygame.Surface((120,30), pygame.SRCALPHA)
                            overlay_surface3.fill((205, 105, 255, 74))
                            screen.blit(overlay_surface3, (x_tmp_wuhunshow-390,437))

                            _武魂角标_绘制((x_tmp_wuhunshow-300)//130,x_tmp_wuhunshow-390,437)
                            dlc.moutput(screen,i,(125,25,25),(x_tmp_wuhunshow-387,440),255,1)
                x_tmp_wuhunshow+=130
            _当前魂环列表=[]
            _当前魂环p列表=[]
            if display_soul==1: _当前魂环列表=魂环1; _当前魂环p列表=魂环1p
            elif display_soul==2: _当前魂环列表=魂环2; _当前魂环p列表=魂环2p
            elif display_soul==3: _当前魂环列表=魂环3; _当前魂环p列表=魂环3p
            elif display_soul==4: _当前魂环列表=魂环4; _当前魂环p列表=魂环4p
            elif display_soul==5: _当前魂环列表=魂环5; _当前魂环p列表=魂环5p
            elif display_soul==6: _当前魂环列表=魂环6; _当前魂环p列表=魂环6p
            _魂环信息_y=480
            _魂环信息_h=23*min(len(_当前魂环列表),10)
            if _魂环信息_h>0:
                _最高魂环年=max(_当前魂环列表) if _当前魂环列表 else 0
                if _最高魂环年<100: _边框色=(200,200,200)
                elif _最高魂环年<1000: _边框色=(255,215,0)
                elif _最高魂环年<10000: _边框色=(160,32,240)
                elif _最高魂环年<100000: _边框色=(50,50,50)
                elif _最高魂环年<300000: _边框色=(255,0,0)
                elif _最高魂环年<1000000: _边框色=(255,165,0)
                else: _边框色=(180,150,0)
                _魂环信息_底=pygame.Surface((200,_魂环信息_h),pygame.SRCALPHA)
                _魂环信息_底.fill((255,235,210,100))
                pygame.draw.rect(_魂环信息_底,_边框色,(0,0,200,_魂环信息_h),1)
                screen.blit(_魂环信息_底,(420,_魂环信息_y))
            tmp_count_hhxx=0
            for _环i in range(len(_当前魂环列表)):
                _环年=_当前魂环列表[_环i]
                _环p=_当前魂环p列表[_环i] if _环i<len(_当前魂环p列表) else 0
                _行y=_魂环信息_y+tmp_count_hhxx*23
                if _环年<100: _环色=(200,200,200)
                elif _环年<1000: _环色=(255,215,0)
                elif _环年<10000: _环色=(160,32,240)
                elif _环年<100000: _环色=(50,50,50)
                elif _环年<300000: _环色=(255,0,0)
                elif _环年<1000000: _环色=(255,165,0)
                else: _环色=(180,150,0)
                _行底=pygame.Surface((200,23),pygame.SRCALPHA)
                _行底.fill((_环色[0],_环色[1],_环色[2],40))
                screen.blit(_行底,(422,_行y+1))
                if _环p==0:
                    dlc.moutput(screen,f"第{_环i+1}魂环：{_环年}年",(0,0,0),(430,_行y+3),225,0)
                else:
                    dlc.moutput(screen,f"第{_环i+1}魂环：{_环年+_环p}年(+{_环p}年)",(0,0,0),(430,_行y+3),225,0)
                tmp_count_hhxx+=1
            魂骨_x=625
            魂骨_y=480
            魂骨_data=[("十年魂骨",十年魂骨,(200,200,200)),("百年魂骨",百年魂骨,(255,215,0)),("千年魂骨",千年魂骨,(160,32,240)),("万年魂骨",万年魂骨,(50,50,50)),("十万年魂骨",十万年魂骨,(255,0,0)),("外附魂骨",外附魂骨,(255,165,0))]
            魂骨_显示=[(_骨名,_骨数,_骨色) for _骨名,_骨数,_骨色 in 魂骨_data if _骨数>0]
            魂骨_h=23*len(魂骨_显示)
            if 魂骨_h>0:
                最高魂骨色=魂骨_显示[-1][2]
                魂骨_底=pygame.Surface((200,魂骨_h),pygame.SRCALPHA)
                魂骨_底.fill((255,235,210,100))
                pygame.draw.rect(魂骨_底,最高魂骨色,(0,0,200,魂骨_h),1)
                screen.blit(魂骨_底,(魂骨_x,魂骨_y))
                for _骨i,(_骨名,_骨数,_骨色) in enumerate(魂骨_显示):
                    _骨y=魂骨_y+_骨i*23
                    _行底=pygame.Surface((200,23),pygame.SRCALPHA)
                    _行底.fill((_骨色[0],_骨色[1],_骨色[2],40))
                    screen.blit(_行底,(魂骨_x+2,_骨y+1))
                    dlc.moutput(screen,f"{_骨名}：{_骨数}",(0,0,0),(魂骨_x+10,_骨y+3),225,0)            




        if page!="启动页面":
            dlc.output(screen,"输入内容 "+shuru,(50,0,0),(15,687),255,1)
        if page=="启动页面":
            dlc.output(screen,"斗罗转盘辅助UI",(0,0,75),(640-int(dlc.mlength("斗罗转盘辅助UI",2)/2),270),205,2)
            dlc.output(screen,"二创内容，切勿与原著混淆",(0,0,75),(640-int(dlc.mlength("二创内容，切勿与原著混淆",1)/2),310),205,1)
            dlc.output(screen,"仅支持斗罗1 人类魂师 剧情",(220,0,75),(640-int(dlc.mlength("仅支持斗罗1 人类魂师 剧情",1)/2),330),205,1) 
            dlc.output(screen,"须配合转盘使用",(0,0,75),(640-int(dlc.mlength("需配合转盘使用",0)/2),585),205,0)
            dlc.output(screen,"UI制作：@花雨桐",(0,10,75),(640-int(dlc.mlength("UI制作：@花雨桐",0)/2),615),105)
            dlc.output(screen,"单击任意处开始模拟",(0,0,75),(640-int(dlc.mlength("单击任意处开始模拟",0)/2),630),205)
            pygame.draw.rect(screen,(0,0,0),(1100,640,150,45),3)
            _设置按钮底=pygame.Surface((150,45),pygame.SRCALPHA)
            _设置按钮底.fill((255,235,255,166))
            screen.blit(_设置按钮底,(1100,640))
            dlc.output(screen,"设置",(0,0,75),(1175-dlc.mlength("设置",1)//2,653),205,1)
            pygame.draw.rect(screen,(0,0,0),(1100,585,150,45),3)
            _读档按钮底=pygame.Surface((150,45),pygame.SRCALPHA)
            _读档按钮底.fill((255,235,255,166))
            screen.blit(_读档按钮底,(1100,585))
            dlc.output(screen,"读档",(0,0,75),(1175-dlc.mlength("读档",1)//2,598),205,1)
        
        if page=="设置":
            dlc.output(screen,"< 返回",(0,0,75),(20,20),205,1)
            dlc.output(screen,"背景设置",(0,0,75),(20,54),205,1)
            _背景名按钮底=pygame.Surface((180,30),pygame.SRCALPHA)
            _背景名按钮底.fill((200,200,210,220))
            screen.blit(_背景名按钮底,(120,54))
            pygame.draw.rect(screen,(0,0,0),(120,54,180,30),3)
            dlc.output(screen,设置_背景名称,(0,0,0),(210-dlc.mlength(设置_背景名称,1)//2,59),205,1)
            _更换按钮底=pygame.Surface((90,30),pygame.SRCALPHA)
            _更换按钮底.fill((190,50,110,200))
            screen.blit(_更换按钮底,(310,54))
            pygame.draw.rect(screen,(0,0,0),(310,54,90,30),3)
            dlc.output(screen,"更换",(255,255,255),(355-dlc.mlength("更换",1)//2,59),205,1)
            dlc.output(screen,"初始设定阶段自动记录",(0,0,75),(20,104),205,1)
            _开关_宽,_开关_高,_开关x,_开关y=90,30,220,104
            _开关_底=pygame.Surface((_开关_宽,_开关_高),pygame.SRCALPHA)
            if 设置_初始设定阶段自动记录==1:
                _开关_底.fill((0,190,0,120))
                _开关字="[开]"
            else:
                _开关_底.fill((190,0,0,120))
                _开关字="[关]"
            screen.blit(_开关_底,(_开关x,_开关y))
            pygame.draw.rect(screen,(0,0,0),(_开关x,_开关y,_开关_宽,_开关_高),3)
            dlc.output(screen,_开关字,(0,0,0),(_开关x+_开关_宽//2-dlc.mlength(_开关字,1)//2,_开关y+5),205,1)
            dlc.output(screen,"自接api设置",(0,0,75),(20,154),205,1)
            _api按钮_宽,_api按钮_高,_api按钮x,_api按钮y=90,30,220,154
            _api按钮_底=pygame.Surface((_api按钮_宽,_api按钮_高),pygame.SRCALPHA)
            _api按钮_底.fill((190,50,110,200))
            screen.blit(_api按钮_底,(_api按钮x,_api按钮y))
            pygame.draw.rect(screen,(0,0,0),(_api按钮x,_api按钮y,_api按钮_宽,_api按钮_高),3)
            dlc.output(screen,">>>",(255,255,255),(_api按钮x+_api按钮_宽//2-dlc.mlength(">>>",1)//2,_api按钮y+5),205,1)
            dlc.output(screen,"-------- 自定义变量导入 --------",(120,120,120),(640-dlc.mlength("-------- 自定义变量导入 --------",1)//2,204),205,1)
            dlc.output(screen,"变量导入方向",(0,0,75),(40,254),205,1)
            _向滑左底=pygame.Surface((70,30),pygame.SRCALPHA)
            _向滑右底=pygame.Surface((70,30),pygame.SRCALPHA)
            if 设置_变量导入方向=="向后":
                _向滑左底.fill((170,230,170,255))
                _向滑右底.fill((200,200,210,255))
                _左字色=(0,0,160)
                _右字色=(0,0,0)
            else:
                _向滑左底.fill((200,200,210,255))
                _向滑右底.fill((170,230,170,255))
                _左字色=(0,0,0)
                _右字色=(0,0,160)
            screen.blit(_向滑左底,(260,254))
            screen.blit(_向滑右底,(330,254))
            dlc.output(screen,"向后",_左字色,(295-dlc.mlength("向后",1)//2,259),205,1)
            dlc.output(screen,"向前",_右字色,(365-dlc.mlength("向前",1)//2,259),205,1)
            dlc.output(screen,"导入留空间隔",(0,0,75),(40,304),205,1)
            _开关_宽,_开关_高,_开关x,_开关y=90,30,260,304
            _开关_底=pygame.Surface((_开关_宽,_开关_高),pygame.SRCALPHA)
            if 设置_导入留空==1:
                _开关_底.fill((0,190,0,120))
                _开关字="[开]"
            else:
                _开关_底.fill((190,0,0,120))
                _开关字="[关]"
            screen.blit(_开关_底,(_开关x,_开关y))
            pygame.draw.rect(screen,(0,0,0),(_开关x,_开关y,_开关_宽,_开关_高),3)
            dlc.output(screen,_开关字,(0,0,0),(_开关x+_开关_宽//2-dlc.mlength(_开关字,1)//2,_开关y+5),205,1)
            dlc.output(screen,"读取前自动缓存",(0,0,75),(40,354),205,1)
            _开关_宽,_开关_高,_开关x,_开关y=90,30,260,354
            _开关_底=pygame.Surface((_开关_宽,_开关_高),pygame.SRCALPHA)
            if 设置_读取前缓存==1:
                _开关_底.fill((0,190,0,120))
                _开关字="[开]"
            else:
                _开关_底.fill((190,0,0,120))
                _开关字="[关]"
            screen.blit(_开关_底,(_开关x,_开关y))
            pygame.draw.rect(screen,(0,0,0),(_开关x,_开关y,_开关_宽,_开关_高),3)
            dlc.output(screen,_开关字,(0,0,0),(_开关x+_开关_宽//2-dlc.mlength(_开关字,1)//2,_开关y+5),205,1)
            dlc.output(screen,"--------系统公告--------",(120,120,120),(640-dlc.mlength("--------系统公告--------",1)//2,404),205,1)
            dlc.output(screen,"显示公告",(0,0,75),(40,454),205,1)
            _开关_宽,_开关_高,_开关x,_开关y=90,30,260,454
            _开关_底=pygame.Surface((_开关_宽,_开关_高),pygame.SRCALPHA)
            if 设置_显示公告==1:
                _开关_底.fill((0,190,0,120))
                _开关字="[开]"
            else:
                _开关_底.fill((190,0,0,120))
                _开关字="[关]"
            screen.blit(_开关_底,(_开关x,_开关y))
            pygame.draw.rect(screen,(0,0,0),(_开关x,_开关y,_开关_宽,_开关_高),3)
            dlc.output(screen,_开关字,(0,0,0),(_开关x+_开关_宽//2-dlc.mlength(_开关字,1)//2,_开关y+5),205,1)
            dlc.output(screen,"显示武魂角标",(0,0,75),(40,504),205,1)
            _开关_宽,_开关_高,_开关x,_开关y=90,30,260,504
            _开关_底=pygame.Surface((_开关_宽,_开关_高),pygame.SRCALPHA)
            if 设置_显示武魂角标==1:
                _开关_底.fill((0,190,0,120))
                _开关字="[开]"
            else:
                _开关_底.fill((190,0,0,120))
                _开关字="[关]"
            screen.blit(_开关_底,(_开关x,_开关y))
            pygame.draw.rect(screen,(0,0,0),(_开关x,_开关y,_开关_宽,_开关_高),3)
            dlc.output(screen,_开关字,(0,0,0),(_开关x+_开关_宽//2-dlc.mlength(_开关字,1)//2,_开关y+5),205,1)
            dlc.output(screen,"--------调试与内测--------",(120,120,120),(640-dlc.mlength("--------调试与内测--------",1)//2,554),205,1)
            dlc.output(screen,"虚拟机器码",(0,0,75),(40,604),205,1)
            _开关_宽,_开关_高,_开关x,_开关y=90,30,260,604
            _开关_底=pygame.Surface((_开关_宽,_开关_高),pygame.SRCALPHA)
            if 设置_虚拟机器码==1:
                _开关_底.fill((0,190,0,120))
                _开关字="[开]"
            else:
                _开关_底.fill((190,0,0,120))
                _开关字="[关]"
            screen.blit(_开关_底,(_开关x,_开关y))
            pygame.draw.rect(screen,(0,0,0),(_开关x,_开关y,_开关_宽,_开关_高),3)
            dlc.output(screen,_开关字,(0,0,0),(_开关x+_开关_宽//2-dlc.mlength(_开关字,1)//2,_开关y+5),205,1)
            _QQ行文="加入官方QQ频道一起讨论"
            dlc.output(screen,_QQ行文,(0,60,180),(40,660),205,1)
            pygame.draw.line(screen,(0,60,180),(40,680),(40+dlc.mlength(_QQ行文,1),680),1)
        if page=="api设置":
            dlc.output(screen,"< 返回",(0,0,75),(20,20),205,1)
            _api行y=54
            _api步=50
            _api_选项底=pygame.Surface((110,30),pygame.SRCALPHA)
            _厂商昵称列表=list(厂商昵称表.keys())
            dlc.output(screen,"模型配置",(0,0,75),(20,_api行y),205,1)
            for _i,_文 in enumerate(["官方模型","自定义模型"]):
                _选中 = (api_模式=="官方") if _i==0 else (api_模式=="自定义")
                _api_选项底.fill((0,190,0,120) if _选中 else (255,235,255,120))
                screen.blit(_api_选项底,(150+_i*120,_api行y))
                pygame.draw.rect(screen,(0,0,0),(150+_i*120,_api行y,110,30),2)
                dlc.output(screen,_文,(0,0,0),(150+_i*120+55-dlc.mlength(_文,1)//2,_api行y+5),205,1)
            _api行y+=_api步
            if api_模式=="官方":
                dlc.output(screen,"模型厂商",(0,0,75),(20,_api行y),205,1)
                _厂商x=150
                for _昵称,_真名 in 厂商昵称表.items():
                    _api_选项底.fill((0,190,0,120) if api_厂商==_真名 else (255,235,255,120))
                    screen.blit(_api_选项底,(_厂商x,_api行y))
                    pygame.draw.rect(screen,(0,0,0),(_厂商x,_api行y,110,30),2)
                    dlc.output(screen,_昵称,(0,0,0),(_厂商x+55-dlc.mlength(_昵称,1)//2,_api行y+5),205,1)
                    _厂商x+=116
            else:
                dlc.output(screen,"模型地址",(0,0,75),(20,_api行y),205,1)
                _api_值显示(api_地址,(150,_api行y))
                _api_覆盖插入按钮((740,_api行y))
            _api行y+=_api步
            dlc.output(screen,"密钥",(0,0,75),(20,_api行y),205,1)
            _api_值显示(api_密钥,(150,_api行y))
            _api_覆盖插入按钮((740,_api行y))
            _api_检测底=pygame.Surface((100,30),pygame.SRCALPHA)
            _api_检测底.fill((190,100,50,180) if api_检测状态=="检测中" else (160,80,180,180))
            screen.blit(_api_检测底,(900,_api行y))
            pygame.draw.rect(screen,(0,0,0),(900,_api行y,100,30),2)
            _检测字={"无":"检测厂商","检测中":"检测中...","完成":"检测完成","失败":"检测失败"}[api_检测状态]
            dlc.output(screen,_检测字,(255,255,255),(950-dlc.mlength(_检测字,1)//2,_api行y+5),205,1)
            _api行y+=_api步
            if api_模式=="官方":
                dlc.output(screen,"选择模型",(0,0,75),(20,_api行y),205,1)
                _api_模型底=pygame.Surface((330,30),pygame.SRCALPHA)
                _api_模型底.fill((255,235,205,120))
                screen.blit(_api_模型底,(150,_api行y))
                pygame.draw.rect(screen,(0,0,0),(150,_api行y,330,30),2)
                dlc.moutput(screen,api_模型+"#x358#c080020037（点击切换）",(0,0,0),(160,_api行y+5),205,1)
            else:
                dlc.output(screen,"输入模型",(0,0,75),(20,_api行y),205,1)
                _api_值显示(api_模型,(150,_api行y))
                _api_覆盖插入按钮((740,_api行y))
            _api行y+=_api步
            dlc.output(screen,"--------高级设置--------",(0,0,75),(640-dlc.mlength("--------高级设置--------",1)//2,_api行y),205,1)
            _api_恢复底=pygame.Surface((100,30),pygame.SRCALPHA)
            _api_恢复底.fill((160,160,180,180))
            screen.blit(_api_恢复底,(820,_api行y))
            pygame.draw.rect(screen,(0,0,0),(820,_api行y,100,30),2)
            dlc.output(screen,"恢复默认",(0,0,0),(870-dlc.mlength("恢复默认",1)//2,_api行y+5),205,1)
            _api行y+=_api步
            for _api_字段名,_api_字段值 in [("随机性",api_随机性),("最大输出",api_最大输出),("核采样",api_核采样),("话题新鲜度",api_话题新鲜度),("重复惩罚",api_重复惩罚)]:
                dlc.output(screen,_api_字段名,(0,0,75),(20,_api行y),205,1)
                _api_值显示(_api_字段值,(150,_api行y))
                _api_覆盖插入按钮((740,_api行y))
                _api行y+=_api步
            _api_测试按钮y=554
            _api_测试底=pygame.Surface((140,36),pygame.SRCALPHA)
            _api_测试底.fill((50,120,190,200))
            screen.blit(_api_测试底,(570,_api_测试按钮y))
            pygame.draw.rect(screen,(0,0,0),(570,_api_测试按钮y,140,36),2)
            dlc.output(screen,"测试api",(255,255,255),(640-dlc.mlength("测试api",1)//2,_api_测试按钮y+7),205,1)
            if api_可以保存:
                _api_保存底=pygame.Surface((120,36),pygame.SRCALPHA)
                _api_保存底.fill((0,190,0,200))
                screen.blit(_api_保存底,(740,_api_测试按钮y))
                pygame.draw.rect(screen,(0,0,0),(740,_api_测试按钮y,120,36),2)
                dlc.output(screen,"保存并退出",(255,255,255),(800-dlc.mlength("保存并退出",1)//2,_api_测试按钮y+7),205,1)
            if api_测试状态=="成功":
                dlc.moutput(screen,"#G测试成功，单击保存并退出",(0,0,0),(640-dlc.mlength("测试成功，单击保存并退出",1)//2,594),255,1)
            elif api_测试状态=="失败":
                dlc.moutput(screen,"#R测试失败  "+api_测试详情,(0,0,0),(640-dlc.mlength("测试失败  "+api_测试详情,1)//2,594),255,1)
            elif api_测试状态=="错误":
                dlc.moutput(screen,"#R返回异常 "+api_测试详情[:90]+"（返回结果审核不通过）",(0,0,0),(20,594),255,1)
            elif api_测试状态=="校验中":
                dlc.moutput(screen,"校验中...请稍后",(0,0,0),(640-dlc.mlength("校验中...请稍后",1)//2,594),255,1)
            else:
                dlc.output(screen,"测试api需要使用部分额度，请知晓",(130,130,130),(640-dlc.mlength("测试api需要使用部分额度，请知晓",1)//2,594),205,1)
        if page=="main":

            try:
                dlc.moutput(screen,f"{main_display_12choose_xm[main_display_choices][12]}" ,(0,0,0),(15,569),255,1)
            except:
                pass
            dlc.moutput(screen,f"###{main_display_12choose_xm[main_display_choices][0]}####x111{main_display_12choose_xm[main_display_choices][1]}####x207{main_display_12choose_xm[main_display_choices][2]}#x304###{main_display_12choose_xm[main_display_choices][3]}", (0,0,0),(15,599),255,1)
            dlc.moutput(screen,f"###{main_display_12choose_xm[main_display_choices][4]}####x111{main_display_12choose_xm[main_display_choices][5]}####x207{main_display_12choose_xm[main_display_choices][6]}#x304###{main_display_12choose_xm[main_display_choices][7]}",(0,0,0),(15,629),255,1)
            dlc.moutput(screen,f"###{main_display_12choose_xm[main_display_choices][8]}####x111{main_display_12choose_xm[main_display_choices][9]}####x207{main_display_12choose_xm[main_display_choices][10]}#x304###{main_display_12choose_xm[main_display_choices][11]}",(0,0,0),(15,659),255,1)
            
            if main_display_choices in ["年龄","颜值","出生地1","出生地2","出生地3"]:
                dlc.output(screen,"调试时间",(40,0,80),(202-int(dlc.mlength("调试时间",0)/2),39),205,0)
                dlc.output(screen,f"{时间}",(0,0,80),(202-int(dlc.mlength(f"{时间}",0)/2),50),205,0)
                dlc.moutput(screen,"-100#x080-10#x130-1#x260+1#x305+10#x350+100",(80,0,0),(30,42),233,1)
            if main_display_choices in ["颜值","出生地1","出生地2","出生地3"]:
                dlc.output(screen,"调试年龄",(40,0,80),(202-int(dlc.mlength("调试时间",0)/2),79),205,0)
                dlc.output(screen,f"{年龄}",(0,0,80),(202-int(dlc.mlength(f"{年龄}",0)/2),90),205,0)
                dlc.moutput(screen,"-20#x080-5#x130-1#x260+1#x305+5#x350+20",(80,0,0),(30,82),233,1)
            if main_display_choices in ["出生地1","出生地2","出生地3"]:
                dlc.output(screen,"调试颜值",(40,0,80),(202-int(dlc.mlength("调试时间",0)/2),119),205,0)
                dlc.output(screen,f"{颜值}",(0,0,80),(202-int(dlc.mlength(f"{颜值}",0)/2),130),205,0)
                dlc.moutput(screen,"#x080-3#x130-1#x260+1#x305+3#x350",(80,0,0),(30,122),233,1)
            if main_display_choices in ["性别","穿越时期","年龄","颜值","出生地1","出生地2","出生地3"]:
                if main_display_choices=="性别":
                    if 1<=choice<=4:
                        性别=["男","女","双性","无性"][choice-1]
                        类别="人类"
                        if 设置_初始设定阶段自动记录:
                            记录.append("问题%种族？")
                            记录.append("结果%人类")
                            记录.append("问题%性别？")
                            记录.append("结果%"+性别)
                        choice=-1
                        main_display_choices="穿越时期"
                    elif 5<=choice<=8:
                        性别=["雄","雌","雌雄同体","非雌非雄"][choice-5]
                        类别="魂兽"
                        if 设置_初始设定阶段自动记录:
                            记录.append("问题%种族？")
                            记录.append("结果%魂兽")
                            记录.append("问题%性别？")
                            记录.append("结果%"+性别)
                        choice=-1
                        main_display_choices="魂兽穿越时期"
                    elif choice==10:
                        choice=-1
                elif main_display_choices=="穿越时期":
                    _时期表=["唐晨时代","比比东青年","唐三出生前10年","唐三穿越前","唐三刚出生","唐三6岁时期","唐三12岁时期","魂师大赛时期","史莱克七怪分别时期","五年后史莱克七怪重聚时期","七怪前往海神岛时","神战时期"]
                    if 1<=choice<=12:
                        时间=[2601,2611,2621,2630,2631,2637,2643,2645,2646,2651,2651,2661][choice-1]
                        if 设置_初始设定阶段自动记录:
                            记录.append("问题%穿越的时期？")
                            记录.append("结果%"+_时期表[choice-1])
                        choice=-1
                        main_display_choices="年龄"
                elif main_display_choices=="年龄":
                    if 1<=choice<=10:
                        年龄=[0,6,12,15,18,25,40,50,80,100][choice-1]
                        if 设置_初始设定阶段自动记录:
                            记录.append("问题%穿越时年龄？")
                            记录.append("结果%"+str(年龄)+"岁")
                        choice=-1
                        main_display_choices="颜值"
                elif main_display_choices=="颜值":
                    if 1<=choice<=9:
                        颜值=choice-1
                        if 设置_初始设定阶段自动记录:
                            try:
                                记录.append("问题%你的颜值？")
                                记录.append("结果%"+["F","E","D","C","B","A","S","SS","炸天级"][颜值])
                            except:
                                pass
                        choice=-1
                        main_display_choices="出生地1"
                elif main_display_choices in ["出生地1","出生地2","出生地3"]:
                    if 1<=choice<=10:
                        _出生地表={
                            "出生地1":["星罗帝国","天斗帝国","海外","邪魔森林","明都","天斗城","星罗城","索托城","日月帝国","圣魂村"],
                            "出生地2":["蓝电霸王龙宗","七宝琉璃宗","昊天宗","杀戮之都","落日森林","极北之地","星斗大森林","武魂殿","海神岛","瀚海城"],
                            "出生地3":["冰海","明斗山脉","诺丁城","武魂城","史莱克城","天魂帝国","斗灵帝国","奥克城","东阳城","景阳山"],
                        }[main_display_choices][choice-1]
                        坐标=_出生地表
                        if 设置_初始设定阶段自动记录:
                            记录.append("问题%你的出生地？")
                            记录.append("结果%"+坐标)
                        choice=-1
                        进程_初始设定完成=1
                        main_display_choices="主页"
                    elif choice==12:
                        if main_display_choices=="出生地1":
                            main_display_choices="出生地2"
                        elif main_display_choices=="出生地2":
                            main_display_choices="出生地3"
                        elif main_display_choices=="出生地3":
                            main_display_choices="出生地1"
                        choice=-1

            if main_display_choices=="主页":
                if choice == 1:
                    main_display_choices="坐标1"
                    choice=-1
                elif choice==8:
                    main_display_12choose_xm[main_display_choices][7]="#R 新武魂"
                    main_display_choices="新武魂"
                    set_shuru("")
                    choice=-1
                elif choice==6:
                    main_display_choices="魂骨"
                    choice=-1
                elif choice==5:
                    choice=-1
                    if 体质<20:
                        main_display_choices="魂环10"
                    elif 体质<30:
                        main_display_choices="魂环20"
                    elif 体质<40:
                        main_display_choices="魂环30"
                    elif 体质<50:
                        main_display_choices="魂环40"
                    elif 体质<60:
                        main_display_choices="魂环50"
                    elif 体质<70:
                        main_display_choices="魂环60"
                    elif 体质<80:
                        main_display_choices="魂环70"
                    elif 体质<85:
                        main_display_choices="魂环80"
                    elif 体质<90:
                        main_display_choices="魂环85"
                    elif 体质<95:
                        main_display_choices="魂环90"
                    elif 体质<99:
                        main_display_choices="魂环95"
                    elif 体质<100:
                        main_display_choices="魂环99"
                    else:
                        main_display_choices="魂环100"
                elif choice==12:
                    main_display_choices="主页2"
                    choice=-1
                elif choice==9:
                    进程存档_来源=page
                    page="进程存档"
                    display_ui=1
                    进程存档_提示=""
                    choice=-1
            elif main_display_choices=="主页2":
                if choice==1:
                    choice=-1
                    page="ai续写转盘选项"
                    display_ui=1
                elif choice==3:
                    choice=-1
                    if 记录:
                        撤回暂存=记录[-1]
                        记录=记录[:-1]
                elif choice==4:
                    choice=-1
                    if 撤回暂存:
                        记录.append(撤回暂存)
                        撤回暂存=""
                elif choice==5:
                    choice=-1
                    page="自设变量"
                    display_ui=1
                    自设_选中=-1
                    自设_提示=""
                elif choice==11:
                    choice=-1
                    设置_来源="main"
                    page="设置"
                    display_ui=1
                elif choice==12:
                    choice=-1
                    main_display_choices="主页3"

            elif main_display_choices=="主页3":
                if choice==1:
                    choice=-1
                    main_display_choices="加入势力1"
                elif choice==4:
                    choice=-1
                    page="考核"
                    display_ui=1
                elif choice==12:
                    choice=-1
                    main_display_choices="主页"

            elif main_display_choices in ["加入势力1","加入势力2","加入势力3"]:
                if choice>0 and choice<=10:
                    势力=_势力表[main_display_choices][choice-1]
                    choice=-1
                    main_display_choices="主页"
                    while 势力[0] in " #RBLDZ$c0123456789":
                        势力=势力[1:]
                if choice==12:
                    if main_display_choices=="加入势力1":
                        main_display_choices="加入势力2"
                    elif main_display_choices=="加入势力2":
                        main_display_choices="加入势力3"
                    elif main_display_choices=="加入势力3":
                        main_display_choices="加入势力1"
                    choice=-1

            elif main_display_choices=="新武魂":
                if choice>0 and shuru!="":
                    武魂[武魂数量]=shuru
                    武魂类别[武魂数量]=main_display_12choose_xm[main_display_choices][choice-1]
                    while 武魂类别[武魂数量][0] in " #RBLDZ$c0123456789":
                        武魂类别[武魂数量]=武魂类别[武魂数量][1:]
                    set_shuru("")
                    choice=-1
                    武魂数量+=1
                    main_display_choices="主页"
                elif choice>0:
                    choice=-1
                elif choice>12:
                    main_display_choices="主页"
                    choice=-1
            elif main_display_choices=="魂骨":
                if 0<choice<6:
                    if choice==1:
                        十年魂骨+=1
                    elif choice==2:
                        百年魂骨+=1
                    elif choice==3:
                        千年魂骨+=1
                    elif choice==4:
                        万年魂骨+=1
                    elif choice==5:
                        十万年魂骨+=1
                    choice=-1
                    main_display_choices="主页"
                elif choice==8:
                    外附魂骨+=1
                    choice=-1
                    main_display_choices="主页"
                elif choice==12:
                    main_display_choices="主页"
                    choice=-1
            elif main_display_choices in ["坐标1","坐标2","坐标3"]:
                if choice>0 and choice<=10:
                    坐标=_坐标表[main_display_choices][choice-1]
                    choice=-1
                    main_display_choices="主页"
                    while 坐标[0] in " #RBLDZ$c0123456789":
                        坐标=坐标[1:]
                if choice==12:
                    if main_display_choices=="坐标1":
                        main_display_choices="坐标2"
                    elif main_display_choices=="坐标2":
                        main_display_choices="坐标3"
                    elif main_display_choices=="坐标3":
                        main_display_choices="坐标1"
                    choice=-1
            elif main_display_choices in ["魂环10","魂环20","魂环30","魂环40","魂环50","魂环60","魂环70","魂环80","魂环85","魂环90","魂环95","魂环99","魂环100"]:
                if main_display_choices=="魂环10":
                    if 体质<10 and 魂力<10:
                        main_display_choices="主页"
                        continue
                    if 体质<10 and 魂力>=10:
                        体质=10
                        continue
                if choice>0 :
                    if main_display_choices=="魂环10":
                        sets_years_tmp=[10,100,200,300,400,423,424,500,600,775,850,888]
                        sets_years_gailv_tmp=[
                            [10,10,10,10,10,10,7,3,2,1,1],
                            [10,10,10,10,10,10,8,3,2,1,1],
                            [10,10,10,10,10,10,8,4,2,1,1],
                            [10,10,10,10,10,10,9,4,2,1,1],
                            [10,10,10,10,10,10,10,4,2,1,1],
                            [10,10,10,10,10,10,10,5,2,1,1],
                            [10,10,10,10,10,10,10,6,2,1,1],
                            [10,10,10,10,10,10,10,7,3,1,1],
                            [10,10,10,10,10,10,10,8,3,1,1],
                            [10,10,10,10,10,10,10,9,4,1,1],
                        ]
                    elif main_display_choices=="魂环20":
                        sets_years_tmp=[10,100,400,700,764,765,800,900,1000,1500,1667,1777]
                        sets_years_gailv_tmp=[
                            [10,10,10,10,10,9,8,7,3,2,1],
                            [10,10,10,10,10,9,8,8,3,2,1],
                            [10,10,10,10,10,9,8,8,3,2,2],
                            [10,10,10,10,10,10,8,8,3,2,2],
                            [10,10,10,10,10,10,9,8,4,2,2],
                            [10,10,10,10,10,10,9,8,4,3,2],
                            [10,10,10,10,10,10,10,9,5,3,2],
                            [10,10,10,10,10,10,10,9,5,3,3],
                            [10,10,10,10,10,10,10,10,5,3,3],
                            [10,10,10,10,10,10,10,10,6,3,3],
                        ]
                    elif main_display_choices=="魂环30":
                        sets_years_tmp=[10,100,600,1000,1760,1761,2000,2200,2400,2700,2889,3000]
                        sets_years_gailv_tmp=[
                            [10,10,10,10,10,9,8,8,7,7,6],
                            [10,10,10,10,10,9,9,8,7,7,7],
                            [10,10,10,10,10,9,9,8,8,7,7],
                            [10,10,10,10,10,10,9,8,8,7,7],
                            [10,10,10,10,10,10,9,9,8,7,7],
                            [10,10,10,10,10,10,9,9,9,8,8],
                            [10,10,10,10,10,10,10,9,9,8,8],
                            [10,10,10,10,10,10,10,9,9,9,8],
                            [10,10,10,10,10,10,10,10,9,9,9],
                            [10,10,10,10,10,10,10,10,10,10,9],
                        ]
                    elif main_display_choices=="魂环40":
                        sets_years_tmp=[10,100,1000,3000,5000,5001,6000,7000,8000,10000,10500,11000]
                        sets_years_gailv_tmp=[
                            [10,10,10,10,10,9,8,8,7,7,6],
                            [10,10,10,10,10,9,9,8,7,7,7],
                            [10,10,10,10,10,9,9,8,8,7,7],
                            [10,10,10,10,10,10,9,8,8,7,7],
                            [10,10,10,10,10,10,9,9,8,7,7],
                            [10,10,10,10,10,10,9,9,9,8,8],
                            [10,10,10,10,10,10,10,9,9,8,8],
                            [10,10,10,10,10,10,10,9,9,9,8],
                            [10,10,10,10,10,10,10,10,9,9,9],
                            [10,10,10,10,10,10,10,10,10,10,9],
                        ]
                    elif main_display_choices=="魂环50":
                        sets_years_tmp=[100,1000,5000,10000,12000,12001,20000,25000,30000,33000,34000,34667]
                        sets_years_gailv_tmp=[
                            [10,10,10,10,10,7,4,4,3,2,1],
                            [10,10,10,10,10,8,4,4,3,2,1],
                            [10,10,10,10,10,8,5,4,3,2,1],
                            [10,10,10,10,10,9,5,4,3,2,1],
                            [10,10,10,10,10,10,5,4,3,2,1],
                            [10,10,10,10,10,10,6,4,3,2,2],
                            [10,10,10,10,10,10,6,5,3,3,2],
                            [10,10,10,10,10,10,7,5,3,3,3],
                            [10,10,10,10,10,10,8,6,4,3,3],
                            [10,10,10,10,10,10,9,6,4,4,3],
                        ]
                    elif main_display_choices=="魂环60":
                        sets_years_tmp=[4000,10000,15000,20000,20001,25000,30000,35000,40000,44000,46889,47777]
                        sets_years_gailv_tmp=[
                            [10,10,10,10,9,7,5,4,3,2,1],
                            [10,10,10,10,9,8,5,4,3,2,1],
                            [10,10,10,10,10,8,5,4,3,2,1],
                            [10,10,10,10,10,9,6,4,3,2,1],
                            [10,10,10,10,10,9,7,5,3,2,2],
                            [10,10,10,10,10,10,8,6,4,3,2],
                            [10,10,10,10,10,10,9,7,5,4,3],
                            [10,10,10,10,10,10,10,8,7,6,5],
                            [10,10,10,10,10,10,10,9,8,7,7],
                            [10,10,10,10,10,10,10,10,9,9,8],
                        ]
                    elif main_display_choices=="魂环70":
                        sets_years_tmp=[8888,10000,25000,38000,50000,50001,57000,63000,70000,76000,81000,85001]
                        sets_years_gailv_tmp=[
                            [10,10,10,10,10,9,8,6,4,2,1],
                            [10,10,10,10,10,9,9,7,4,2,1],
                            [10,10,10,10,10,9,9,7,5,2,2],
                            [10,10,10,10,10,10,9,8,5,2,2],
                            [10,10,10,10,10,10,9,8,6,3,2],
                            [10,10,10,10,10,10,9,8,6,4,3],
                            [10,10,10,10,10,10,10,9,6,4,4],
                            [10,10,10,10,10,10,10,9,7,4,4],
                            [10,10,10,10,10,10,10,10,8,5,4],
                            [10,10,10,10,10,10,10,10,9,5,4],
                        ]
                    elif main_display_choices=="魂环80":
                        sets_years_tmp=[10000,25000,38000,50000,60000,70000,70001,77778,84665,91332,100000,118889]
                        sets_years_gailv_tmp=[
                            [10,10,10,10,10,10,8,6,4,1,1],
                            [10,10,10,10,10,10,9,7,4,2,1],
                            [10,10,10,10,10,10,9,7,5,2,2],
                            [10,10,10,10,10,10,9,8,5,2,2],
                            [10,10,10,10,10,10,10,8,6,3,2],
                        ]
                    elif main_display_choices=="魂环85":
                        sets_years_tmp=[25000,38000,50000,60000,70000,80000,80001,87000,94332,100000,125000,140001]
                        sets_years_gailv_tmp=[
                            0,0,0,0,0,
                            [10,10,10,10,10,10,9,6,2,2,1],
                            [10,10,10,10,10,10,9,7,2,2,1],
                            [10,10,10,10,10,10,9,7,2,2,2],
                            [10,10,10,10,10,10,10,8,3,2,2],
                            [10,10,10,10,10,10,10,9,3,3,2],
                        ]
                    elif main_display_choices=="魂环90":
                        sets_years_tmp=[10,100,1000,10000,50000,80000,100000,130000,160000,180000,200000,205001]
                        sets_years_gailv_tmp=[
                            [10,10,10,10,10,10,5,4,3,2,1],
                            [10,10,10,10,10,10,5,4,3,2,1],
                            [10,10,10,10,10,10,6,5,3,2,1],
                            [10,10,10,10,10,10,6,5,3,2,2],
                            [10,10,10,10,10,10,7,5,3,2,2],
                        ]
                    elif main_display_choices=="魂环95":
                        sets_years_tmp=[10,100,1000,10000,70000,100000,130000,160000,180000,200000,205000,208889]
                        sets_years_gailv_tmp=[
                            0,0,0,0,0,
                            [10,10,10,10,10,7,5,3,2,2,1],
                            [10,10,10,10,10,7,6,3,2,2,2],
                            [10,10,10,10,10,8,7,4,3,2,2],
                            [10,10,10,10,10,9,8,5,4,3,3],
                        ]
                    elif main_display_choices=="魂环99":
                        sets_years_tmp=[10,100,1000,10000,100000,160000,200000,210000,220000,230000,235000,240001]
                        sets_years_gailv_tmp=[
                            0,0,0,0,0,0,0,0,0,
                            [10,10,10,10,10,6,5,5,4,3,2],
                        ]
                    elif main_display_choices=="魂环100":
                        sets_years_tmp=[1000,10000,100000,200000,220000,240000,260000,280000,300000,305000,308000,310001]
                        sets_years_gailv_tmp=[
                            [10,10,10,5,4,3,2,2,2,1,1],
                        ]
                     
                    if main_display_choices in ["魂环10","魂环20","魂环30","魂环40","魂环50","魂环60","魂环70"]:
                        random_seed=random.randint(int((1-选择性忽略低品质魂环区间[体质%10])*10000),10000)
                    elif main_display_choices in ["魂环80","魂环90","魂环85"]:
                        random_seed=random.randint(int((1-选择性忽略低品质魂环区间[体质%5*2])*10000),10000)
                    elif main_display_choices=="魂环95":
                        random_seed=random.randint(int((1-选择性忽略低品质魂环区间[体质%4*3])*10000),10000)
                    else:
                        random_seed=random.randint(int((1-选择性忽略低品质魂环区间[0])*10000),10000)
                    if choice<12:
                        max魂环=sets_years_tmp[choice]-1
                        min魂环=sets_years_tmp[choice-1]
                        最终获取的魂环年份=((max魂环-min魂环)*random_seed)//10000+min魂环
                        if main_display_choices in ["魂环10","魂环20","魂环30","魂环40","魂环50","魂环60","魂环70","魂环80","魂环85","魂环90","魂环95","魂环99"]:
                            if sets_years_gailv_tmp[体质%10][choice-1]==10:
                                main_display_choices="附加武魂"
                            elif 最终获取的魂环年份<100000:
                                吸收概率=sets_years_gailv_tmp[体质%10][choice-1]
                                main_display_choices="普通越级魂环"
                            else:
                                吸收概率=sets_years_gailv_tmp[体质%10][choice-1]
                                main_display_choices="十万年越级魂环"
                        else:
                            if sets_years_gailv_tmp[0][choice-1]==10:
                                main_display_choices="附加武魂"
                            elif 最终获取的魂环年份<100000:
                                吸收概率=sets_years_gailv_tmp[0][choice-1]
                                main_display_choices="普通越级魂环"
                            else:
                                吸收概率=sets_years_gailv_tmp[0][choice-1]
                                main_display_choices="十万年越级魂环"
                                
                    else:
                                main_display_choices="十万年献祭"
                    choice=-1
            elif main_display_choices=="普通越级魂环" :
                main_display_12choose_xm[main_display_choices][12]=f"#R 抽取普通{吸收概率}成池子并选择结果"
                if choice>0:
                    if choice in [1,2,3]:
                        main_display_choices="附加武魂"
                        魂力+=choice-1
                        精神力+=choice-1
                        体质+=choice-1
                    elif choice >= 5 and choice<9:
                        main_display_choices="主页"
                        if choice==6 or choice==7:
                            魂力-=1
                            精神力-=1
                            体质-=1
                        elif choice==8:
                            魂力-=2
                            精神力-=2
                            体质-=2
                    choice=-1
                    
            elif main_display_choices=="十万年越级魂环" :
                main_display_12choose_xm[main_display_choices][12]=f"#R 抽取十万年{吸收概率}成池子并选择结果"
                if choice>0:
                    if choice == 1:
                        main_display_choices="附加武魂"
                    elif choice == 2:
                        main_display_choices="附加武魂"
                        魂力+=2
                        精神力+=2
                        体质+=2
                    elif choice == 3:
                        main_display_choices="附加武魂"
                        魂力+=4
                        精神力+=4
                        体质+=4
                    elif choice == 5:
                        main_display_choices="主页"
                    elif choice == 6:
                        main_display_choices="主页"
                        魂力-=4
                        精神力-=4
                        体质-=4
                    elif choice == 7:
                        main_display_choices="主页"
                        魂力-=8
                        精神力-=8
                        体质-=8
                    choice=-1  
            elif main_display_choices=="十万年献祭":
                if choice>0:
                    if choice<10:
                        最终获取的魂环年份=random.randint(100000*choice,100000*(choice+1))     
                    elif choice==10:
                        最终获取的魂环年份=random.randint(100000*choice,1002888)
                    elif choice==11:
                        最终获取的魂环年份=random.randint(300000,1000001)
                    elif choice==12:
                        try:
                            最终获取的魂环年份=int(shuru)
                            set_shuru("")
                        except:
                            continue
                    choice=-1
                    main_display_choices="附加武魂"
                    
            elif main_display_choices=="附加武魂":
                main_display_12choose_xm[main_display_choices][0:6]=武魂
                main_display_12choose_xm[main_display_choices][12]=f"#R 请选择将这个{最终获取的魂环年份}年的魂环附加给哪个武魂"
                
                if choice==-1:
                    pass
                elif choice==1:
                    魂环1.append(最终获取的魂环年份)
                    魂环1p.append(0)
                    choice=-1
                    main_display_choices="主页"
                elif choice==2:
                    魂环2.append(最终获取的魂环年份)
                    魂环2p.append(0)
                    choice=-1
                    main_display_choices="主页"
                elif choice==3:
                    魂环3.append(最终获取的魂环年份)
                    魂环3p.append(0)
                    choice=-1
                    main_display_choices="主页"
                elif choice==4:
                    魂环4.append(最终获取的魂环年份)
                    魂环4p.append(0)
                    choice=-1
                    main_display_choices="主页"
                elif choice==5:
                    魂环5.append(最终获取的魂环年份)
                    魂环5p.append(0)
                    choice=-1
                    main_display_choices="主页"
                elif choice==6:
                    魂环6.append(最终获取的魂环年份)
                    魂环6p.append(0)
                    choice=-1
                    main_display_choices="主页"
                else:
                    choice=-1
                    main_display_choices="主页"
                    

                

            if _状态_bool_时间年龄同步:
                dlc.moutput(screen,"#R时间与年龄同步状态下仅可调整年龄",(40,0,80),(202-int(dlc.mlength("时间与年龄同步状态下仅可调整年龄",0)/2),39),205,0)
                dlc.output(screen,f"{时间}",(0,0,80),(202-int(dlc.mlength(f"{时间}",0)/2),50),205,0)
                dlc.moutput(screen,"#H-20#x080-5#x130-1#x260+1#x305+5#x350+20",(80,0,0),(30,42),33,1)
            else:
                dlc.output(screen,"调试时间",(40,0,80),(202-int(dlc.mlength("调试时间",0)/2),39),205,0)
                dlc.output(screen,f"{时间}",(0,0,80),(202-int(dlc.mlength(f"{时间}",0)/2),50),205,0)
                dlc.moutput(screen,"-100#x080-10#x130-1#x260+1#x305+10#x350+100",(80,0,0),(30,42),233,1)
            dlc.output(screen,"调试年龄",(40,0,80),(202-int(dlc.mlength("调试时间",0)/2),79),205,0)
            dlc.output(screen,f"{年龄}",(0,0,80),(202-int(dlc.mlength(f"{年龄}",0)/2),90),205,0)
            dlc.moutput(screen,"-20#x080-5#x130-1#x260+1#x305+5#x350+20",(80,0,0),(30,82),233,1)
            dlc.output(screen,"调试颜值",(40,0,80),(202-int(dlc.mlength("调试时间",0)/2),119),205,0)
            dlc.output(screen,f"{颜值}",(0,0,80),(202-int(dlc.mlength(f"{颜值}",0)/2),130),205,0)
            dlc.moutput(screen,"#x080-3#x130-1#x260+1#x305+3#x350",(80,0,0),(30,122),233,1)
            dlc.output(screen,"调试魂力",(40,0,80),(202-int(dlc.mlength("调试魂力",0)/2),159),205,0)
            dlc.output(screen,f"{魂力}",(0,0,80),(202-int(dlc.mlength(f"{魂力}",0)/2),170),205,0)
            dlc.moutput(screen,"-10#x080-3#x130-1#x260+1#x305+3#x350+10",(30,0,0),(30,162),233,1)
            dlc.output(screen,"精神力和体质",(188,0,80),(202-int(dlc.mlength("精神力和体制",0)/2),199),205,0)
            dlc.output(screen,f"随魂力同步增长",(188,0,80),(202-int(dlc.mlength(f"随魂力同步增长",0)/2),210),205,0)
            dlc.output(screen,"调试精神力",(40,0,80),(96-int(dlc.mlength("调试精神力",0)/2),199),205,0)
            dlc.output(screen,f"{精神力}",(0,0,80),(96-int(dlc.mlength(f"{精神力}",0)/2),210),205,0)
            dlc.output(screen,"调试体质",(40,0,80),(318-int(dlc.mlength("调试体质",0)/2),199),205,0)
            dlc.output(screen,f"{体质}",(0,0,80),(318-int(dlc.mlength(f"{体质}",0)/2),210),205,0)
            dlc.moutput(screen,"-1#x080#x130+1#x260-1#x305#x350+1",(0,0,0),(30,202),233,1)
            dlc.output(screen,"调金魂币",(40,0,80),(202-int(dlc.mlength("调金魂币",0)/2),239),205,0)
            dlc.output(screen,f"{财富}",(0,0,80),(202-int(dlc.mlength(f"{财富}",0)/2),250),205,0)
            dlc.moutput(screen,"-100#x080-10#x130-1#x260+1#x305+10#x350+100",(30,0,0),(30,242),233,1)
            dlc.output(screen,"展示武魂信息",(40,0,80),(202-int(dlc.mlength("展示武魂信息",0)/2),279),205,0)
            dlc.output(screen,f"{display_soul}",(0,0,80),(202-int(dlc.mlength(f"{display_soul}",0)/2),290),205,0)
            dlc.moutput(screen,"1#x0802#x1303#x2604#x3055#x3506",(30,0,0),(30,282),233,1)
        if page=="ai续写转盘选项":
            dlc.output(screen,"ai续写转盘选项",(70,20,90),(640-dlc.mlength("ai续写转盘选项",2)//2,28),205,2)
            dlc.output(screen,"ai续写转盘需要花费大量token，请阁下慎重",(220,120,0),(640-dlc.mlength("ai续写转盘需要花费大量输入token，请阁下慎重",1)//2,68),205,1)
            _续写_按钮文="重新生成" if ai续写_状态 in ("完成","调用错误","返回值错误") else "开始续写"
            _续写_开始底=pygame.Surface((200,42),pygame.SRCALPHA)
            _续写_开始底.fill((150,150,150,130) if ai续写_状态=="思考中" else (50,120,190,130))
            screen.blit(_续写_开始底,(540,102))
            pygame.draw.rect(screen,(0,0,0),(540,102,200,42),2)
            dlc.output(screen,_续写_按钮文,(255,255,255),(640-dlc.mlength(_续写_按钮文,1)//2,112),205,1)
            _续写状态词={"未开始":"#H未开始","思考中":"#B思考中","调用错误":"#R调用错误","返回值错误":"#Z返回值错误","完成":"#G完成"}[ai续写_状态]
            dlc.moutput(screen,"状态："+_续写状态词,(0,0,0),(640-dlc.mlength("状态："+_续写状态词,1)//2,164),255,1)
            if ai续写_题目:
                _续写题目显示=_清理显示码(ai续写_题目)
                if len(_续写题目显示)>80:
                    _续写题目显示=_续写题目显示[:80]+"..."
                dlc.moutput(screen,"#R"+_续写题目显示,(0,0,0),(640-dlc.mlength(_续写题目显示,1)//2,206),255,1)
            elif ai续写_状态=="未开始":
                dlc.output(screen,"<结果-题目>",(150,150,150),(640-dlc.mlength("<结果-题目>",1)//2,206),205,1)
            _续写选项y=248
            if ai续写_状态 in ("调用错误","返回值错误") and ai续写_原始结果:
                _续写原文=ai续写_原始结果
                _续写分组=[]
                while len(_续写原文)>100:
                    _续写分组.append(_续写原文[:100])
                    _续写原文=_续写原文[100:]
                if _续写原文:
                    _续写分组.append(_续写原文)
                for _i in range(6):
                    if _i<len(_续写分组):
                        dlc.output(screen,_续写分组[_i],(150,60,60),(90,_续写选项y),205,1)
                    _续写选项y+=42
            else:
                for _i in range(6):
                    _续写选项文=ai续写_选项[_i] if _i<len(ai续写_选项) else ""
                    if _续写选项文:
                        _续写选项文=_清理显示码(_续写选项文)
                        if len(_续写选项文)>58:
                            _续写选项文=_续写选项文[:58]+"..."
                        dlc.output(screen,"选项%d："%(_i+1)+_续写选项文,(0,0,80),(90,_续写选项y),205,1)
                    _续写选项y+=42
            if ai续写_题目 and len(_清理显示码(ai续写_题目))>28:
                dlc.moutput(screen,"#R！问题过长，请谨慎使用",(0,0,0),(640-dlc.mlength("！问题过长，请谨慎使用",1)//2,486),255,1)
            _续写_返回底=pygame.Surface((120,42),pygame.SRCALPHA)
            _续写_返回底.fill((200,200,210,130))
            screen.blit(_续写_返回底,(420,520))
            pygame.draw.rect(screen,(0,0,0),(420,520,120,42),2)
            dlc.output(screen,"返回",(0,0,0),(480-dlc.mlength("返回",1)//2,530),205,1)
            _续写_写入底=pygame.Surface((120,42),pygame.SRCALPHA)
            _续写_写入底.fill((0,170,80,130) if ai续写_状态=="完成" else (200,200,210,130))
            screen.blit(_续写_写入底,(580,520))
            pygame.draw.rect(screen,(0,0,0),(580,520,120,42),2)
            dlc.output(screen,"写入",(255,255,255) if ai续写_状态=="完成" else (0,0,0),(640-dlc.mlength("写入",1)//2,530),205,1)
            _续写_导出底=pygame.Surface((120,42),pygame.SRCALPHA)
            _续写_导出底.fill((210,140,40,130) if ai续写_状态=="完成" else (200,200,210,130))
            screen.blit(_续写_导出底,(740,520))
            pygame.draw.rect(screen,(0,0,0),(740,520,120,42),2)
            dlc.output(screen,"导出",(255,255,255) if ai续写_状态=="完成" else (0,0,0),(800-dlc.mlength("导出",1)//2,530),205,1)
            _续写提示文=ai续写_提示 if ai续写_提示 else "续写完成后：点击选项把题目与答案记入大事年表，[导出]输出7行文档"
            dlc.output(screen,_续写提示文,(130,130,130),(640-dlc.mlength(_续写提示文,1)//2,580),205,1)

        if page=="考核":
            dlc.output(screen,"考核",(70,20,90),(640-dlc.mlength("考核",2)//2,28),205,2)
            dlc.output(screen,"< 返回",(0,0,75),(20,20),205,1)
            dlc.output(screen,"-------- 神考 --------",(120,120,120),(640-dlc.mlength("-------- 神考 --------",1)//2,80),205,1)
            dlc.output(screen,"神考名称",(0,0,75),(60,120),205,1)
            _考核_神考文=神考 if 神考 else "（未设置，请在底部输入区输入后点[输入]）"
            if len(_考核_神考文)>40:
                _考核_神考文=_考核_神考文[:40]+"..."
            dlc.output(screen,_考核_神考文,(70,70,70),(160,120),205,1)
            _自设按钮("输入",700,116,90,30,(50,120,190,130))
            dlc.output(screen,"神考进度",(0,0,75),(60,170),205,1)
            _考核_神考进度文="已完成全部考核" if 神考进度>=9 else "第%d考"%(神考进度+1)
            dlc.output(screen,_考核_神考进度文,(70,70,70),(160,170),205,1)
            _自设按钮("-1",700,166,90,30)
            _自设按钮("+1",800,166,90,30)
            dlc.output(screen,"亲和度",(0,0,75),(60,220),205,1)
            dlc.output(screen,f"{亲和度}",(70,70,70),(160,220),205,1)
            for _i,_步 in enumerate([-15,-5,-1,1,5,15]):
                _自设按钮("%+d"%_步,700+_i*80,216,70,30)
            dlc.output(screen,"-------- 海神岛考核 --------",(120,120,120),(640-dlc.mlength("-------- 海神岛考核 --------",1)//2,280),205,1)
            dlc.output(screen,"考核等级",(0,0,75),(60,320),205,1)
            for _i,_等级 in enumerate(_海神岛考核等级表):
                _等级行=_i//6
                _等级列=_i%6
                _自设按钮(_等级,180+_等级列*130,316+_等级行*40,120,30,(0,190,0,120) if 海神岛考核==_等级 else (200,200,210,130))
            dlc.output(screen,"考核进度",(0,0,75),(60,410),205,1)
            _考核_进度文=str(海神岛考核已完成) if 海神岛考核已完成>=0 else "未开始"
            dlc.output(screen,f"已完成 {_考核_进度文} 项",(70,70,70),(160,410),205,1)
            _自设按钮("-1",700,406,90,30)
            _自设按钮("+1",800,406,90,30)
            _考核_提示文=考核_提示 if 考核_提示 else "提示：神考名称请在底部输入区输入后点[输入]；选择海神9考会同步神考为海神"
            dlc.output(screen,_考核_提示文,(130,130,130),(640-dlc.mlength(_考核_提示文,1)//2,470),205,1)

        if page=="自设变量":
            dlc.output(screen,"自定义变量",(70,20,90),(640-dlc.mlength("自定义变量",2)//2,28),205,2)
            dlc.output(screen,"最多32个变量，分2页；显示槽提示语支持{变量名}、[序号]嵌入值（运算/嵌套/切片）",(130,130,130),(640-dlc.mlength("最多32个变量，分2页；显示槽提示语支持{变量名}、[序号]嵌入值（运算/嵌套/切片）",1)//2,68),205,1)
            _自设页首=1 if (自设_页==1 or len(自定义变量)<=18) else 16
            _自设列表y=100
            for _i in range(17):
                _序号=_自设页首+_i
                _项=自定义变量[_序号-1] if _序号-1<len(自定义变量) else None
                _选中色=(0,170,80,130) if (_序号-1)==自设_选中 else (200,200,210,100)
                _自设_行底=pygame.Surface((300,28),pygame.SRCALPHA)
                _自设_行底.fill(_选中色)
                screen.blit(_自设_行底,(40,_自设列表y))
                pygame.draw.rect(screen,(0,0,0),(40,_自设列表y,300,28),1)
                _序号显示="%02d"%_序号 if _序号<10 else str(_序号)
                if _项:
                    _类型文="空" if _项["类型"] is None else _项["类型"]
                    _行文本="%s.%s(%s)=%s"%(_序号显示,_项["名称"],_类型文,_自设_值文本(_项))
                    if len(_行文本)>26:
                        _行文本=_行文本[:26]+"..."
                    dlc.output(screen,_行文本,(0,0,80),(48,_自设列表y+5),205,1)
                else:
                    dlc.output(screen,"%s.<空>"%_序号显示,(150,150,150),(48,_自设列表y+5),205,1)
                _自设列表y+=32
            _滑槽y=644
            if len(自定义变量)<=18:
                _项18=自定义变量[17] if 17<len(自定义变量) else None
                _选中色=(0,170,80,130) if 17==自设_选中 else (200,200,210,100)
                _自设_行底=pygame.Surface((300,28),pygame.SRCALPHA)
                _自设_行底.fill(_选中色)
                screen.blit(_自设_行底,(40,_滑槽y))
                pygame.draw.rect(screen,(0,0,0),(40,_滑槽y,300,28),1)
                if _项18:
                    _类型文="空" if _项18["类型"] is None else _项18["类型"]
                    _行文本="18.%s(%s)=%s"%(_项18["名称"],_类型文,_自设_值文本(_项18))
                    if len(_行文本)>26:
                        _行文本=_行文本[:26]+"..."
                    dlc.output(screen,_行文本,(0,0,80),(48,_滑槽y+5),205,1)
                else:
                    dlc.output(screen,"18.<空>",(150,150,150),(48,_滑槽y+5),205,1)
            else:
                _滑左底=pygame.Surface((150,28),pygame.SRCALPHA)
                _滑右底=pygame.Surface((150,28),pygame.SRCALPHA)
                if 自设_页==1:
                    _滑左底.fill((170,230,170,255))
                    _左字色=(0,0,160)
                else:
                    _滑左底.fill((200,200,210,255))
                    _左字色=(0,0,0)
                if 自设_页==2:
                    _滑右底.fill((170,230,170,255))
                    _右字色=(0,0,160)
                else:
                    _滑右底.fill((200,200,210,255))
                    _右字色=(0,0,0)
                screen.blit(_滑左底,(40,_滑槽y))
                screen.blit(_滑右底,(190,_滑槽y))
                dlc.output(screen,"1~17",_左字色,(115-dlc.mlength("1~17",1)//2,_滑槽y+5),205,1)
                dlc.output(screen,"16~32",_右字色,(265-dlc.mlength("16~32",1)//2,_滑槽y+5),205,1)
            _自设编辑x=380
            if 0<=自设_选中<len(自定义变量):
                _项=自定义变量[自设_选中]
                dlc.output(screen,"名称",(0,0,75),(_自设编辑x,100),205,1)
                _名文本=_项["名称"] if _项["名称"] else "（空）"
                if len(_名文本)>28:
                    _名文本=_名文本[:28]+"..."
                dlc.output(screen,_名文本,(70,70,70),(_自设编辑x+80,102),205,0)
                _自设_替换插入按钮((800,100))
                dlc.output(screen,"类型",(0,0,75),(_自设编辑x,150),205,1)
                _自设_类型底=pygame.Surface((100,30),pygame.SRCALPHA)
                for _ti,_类型 in enumerate(["int","float","string","bool"]):
                    _选中=_项["类型"]==_类型
                    _自设_类型底.fill((0,190,0,120) if _选中 else (255,235,255,120))
                    screen.blit(_自设_类型底,(_自设编辑x+80+_ti*110,150))
                    pygame.draw.rect(screen,(0,0,0),(_自设编辑x+80+_ti*110,150,100,30),2)
                    dlc.output(screen,_类型,(0,0,0),(_自设编辑x+80+_ti*110+50-dlc.mlength(_类型,1)//2,155),205,1)
                dlc.output(screen,"值",(0,0,75),(_自设编辑x,200),205,1)
                if _项["类型"]=="bool":
                    _开关_宽,_开关_高,_开关x,_开关y=90,30,_自设编辑x+80,200
                    _开关_底=pygame.Surface((_开关_宽,_开关_高),pygame.SRCALPHA)
                    if _项["值"]:
                        _开关_底.fill((0,190,0,120))
                        _开关字="[开]"
                    else:
                        _开关_底.fill((190,0,0,120))
                        _开关字="[关]"
                    screen.blit(_开关_底,(_开关x,_开关y))
                    pygame.draw.rect(screen,(0,0,0),(_开关x,_开关y,_开关_宽,_开关_高),3)
                    dlc.output(screen,_开关字,(0,0,0),(_开关x+_开关_宽//2-dlc.mlength(_开关字,1)//2,_开关y+5),205,1)
                else:
                    _api_值显示(_自设_值文本(_项),(_自设编辑x+80,200))
                    _自设_替换插入按钮((800,200))
                    if _项["类型"] in ("int","float"):
                        if _项["类型"]=="int":
                            dlc.moutput(screen,"+1#x480+5#x560+20#x640+100#x720+1000",(80,0,0),(400,262),233,1)
                            dlc.moutput(screen,"-1#x480-5#x560-20#x640-100#x720-1000",(80,0,0),(400,292),233,1)
                        else:
                            dlc.moutput(screen,"+1#x480+5#x560x10#x640x100#x720x1000",(80,0,0),(400,262),233,1)
                            dlc.moutput(screen,"-1#x480-5#x560x0.1#x640x0.01#x720x0.001",(80,0,0),(400,292),233,1)
                _自设按钮("删除此变量",_自设编辑x+80,340,140,32,(200,80,80,130))
            else:
                dlc.output(screen,"点击左侧列表选择变量，或点[新建]添加",(150,150,150),(_自设编辑x,150),205,1)
            _自设按钮("新建变量",960,100,140,36,(50,120,190,130) if len(自定义变量)<32 else (200,200,210,130))
            _自设按钮("返回",960,150,140,36)
            _自设按钮("导出/导入",960,200,140,36)
            dlc.output(screen,"显示槽（{变量名}或[序号]嵌入值，序号从1起）：",(0,0,0),(_自设编辑x,440),205,1)
            for _槽i in range(5):
                _槽文=自定义槽[_槽i]
                _槽源=_槽文 if _槽文 else "（空）"
                if _自设_计位(_槽源)>32:
                    _槽标签="槽%d %s…"%(_槽i+1,_自设_截断(_槽源,31))
                else:
                    _槽标签="槽%d %s"%(_槽i+1,_槽源)
                _自设按钮(_槽标签,_自设编辑x,470+_槽i*36,420,30)
                _槽预览=_自设_槽文本(_槽文)
                if _槽预览:
                    dlc.output(screen,_槽预览,_自设_结果色(_槽预览),(_自设编辑x+440,475+_槽i*36),205,1)
                if _自设_计位(_槽源)>32:
                    _自设按钮("详细显示",1070,470+_槽i*36,100,30,(215,215,230,170))
            _自设提示文=自设_提示 if 自设_提示 else "名称/string值输入后点[替换]/[插入]；int/float点调整按钮；bool点开关；显示槽输入[/]清空"
            dlc.output(screen,_自设提示文,(130,130,130),(755-dlc.mlength(_自设提示文,1)//2,660),205,1)

        if page=="显示槽详情":
            dlc.output(screen,"显示槽%d 详细显示"%(自设_详情槽+1),(70,20,90),(640-dlc.mlength("显示槽%d 详细显示"%(自设_详情槽+1),2)//2,28),205,2)
            _详情_源码=自定义槽[自设_详情槽] if 0<=自设_详情槽<len(自定义槽) else ""
            _详情_结果=_自设_槽文本(_详情_源码)
            _详情_结果色=_自设_结果色(_详情_结果)
            dlc.moutput(screen,"源码：#n"+_自设_插入换行(_详情_源码)+"###"+"#n结果：#n#c%03d%03d%03d"%_详情_结果色+_自设_插入换行(_详情_结果),(0,0,0),(40,100),255,1)
            _自设按钮("返回",40,660,120,36)

        if page=="存读档":
            dlc.output(screen,"自定义变量存读档",(70,20,90),(640-dlc.mlength("自定义变量存读档",2)//2,28),205,2)
            dlc.output(screen,"< 返回",(0,0,75),(20,20),205,1)
            dlc.output(screen,"导出存档（json+加密，保存至 自定义存档/ 文件夹）",(0,0,75),(20,90),205,1)
            dlc.output(screen,"名称",(0,0,75),(40,130),205,1)
            _存名=存读档_名称 if 存读档_名称 else "（空）"
            if len(_存名)>20:
                _存名=_存名[:20]+"..."
            dlc.output(screen,_存名,(70,70,70),(110,132),205,0)
            _自设_替换插入按钮((480,130))
            _自设按钮("导出存档",650,130,120,30,(50,120,190,130))
            dlc.output(screen,"存档列表",(0,0,75),(20,200),205,1)
            for _存i2,_存文 in enumerate(["时间","名称","数量"]):
                _选中=存读档_排序==_存文
                _存底=pygame.Surface((80,28),pygame.SRCALPHA)
                _存底.fill((0,190,0,120) if _选中 else (255,235,255,120))
                screen.blit(_存底,(180+_存i2*90,200))
                pygame.draw.rect(screen,(0,0,0),(180+_存i2*90,200,80,28),2)
                dlc.output(screen,_存文,(0,0,0),(180+_存i2*90+40-dlc.mlength(_存文,1)//2,205),205,1)
            _存列表=_扫描存档()
            dlc.output(screen,"共%d条"%len(_存列表),(150,150,150),(480,205),205,1)
            _存行y=248
            _后变量基=len(自定义变量)+设置_导入留空
            _后槽基=sum(1 for _s in 自定义槽 if _s.strip())
            for _存i in range(存读档_滚动,min(len(_存列表),存读档_滚动+11)):
                _存=_存列表[_存i]
                _存名文本=_存["名"]
                if len(_存名文本)>22:
                    _存名文本=_存名文本[:22]+"..."
                _红棕=(188,8,18)
                if _存.get("损坏"):
                    dlc.output(screen,_存名文本,_红棕,(40,_存行y+4),205,1)
                    _色N=_红棕
                    _色S=_红棕
                else:
                    dlc.moutput(screen,"#R"+_存名文本+"###",(0,0,75),(40,_存行y+4),205,1)
                    _后N=_后变量基+_存["变量数"]
                    _后S=_后槽基+_存["槽数"]
                    if _后N<8:
                        _色N=(0,0,75)
                    elif _后N<12:
                        _色N=(0,188,0)
                    elif _后N<=18:
                        _色N=(198,178,5)
                    elif _后N<=32:
                        _色N=(255,188,8) if _存["变量数"]<=10 else (200,60,0)
                    else:
                        _色N=(188,8,18)
                    if _后S<=2:
                        _色S=(0,0,75)
                    elif _后S<=4:
                        _色S=(0,188,0)
                    elif _后S==5:
                        _色S=(198,178,5)
                    else:
                        _色S=(188,8,18)
                dlc.output(screen,"变量%s"%_存["变量数"],_色N,(360,_存行y+4),205,1)
                dlc.output(screen,"槽%s"%_存["槽数"],_色S,(440,_存行y+4),205,1)
                if _存.get("损坏"):
                    pygame.draw.line(screen,_红棕,(40,_存行y+18),(850,_存行y+18),1)
                    _坏底=pygame.Surface((120,32),pygame.SRCALPHA)
                    _坏底.fill((160,40,220,150))
                    screen.blit(_坏底,(560,_存行y))
                    pygame.draw.rect(screen,(120,20,180),(560,_存行y,120,32),2)
                    dlc.moutput(screen,"#R存档损坏###",(255,255,255),(560+60-dlc.mlength("存档损坏",1)//2,_存行y+6),205,1)
                else:
                    _自设按钮("替换读取",560,_存行y,90,28)
                if _插入可行(_存):
                    _自设按钮("插入读取",660,_存行y,90,28)
                _自设按钮("删除",760,_存行y,90,28,(200,80,80,200))
                _存行y+=36
            _存提示文=存读档_提示 if 存读档_提示 else "输入名称后点[导出存档]；[替换读取]覆盖全部数据，[插入读取]在现有基础上追加（序号自动平移）"
            dlc.output(screen,_存提示文,(130,130,130),(640-dlc.mlength(_存提示文,1)//2,662),205,1)
            _自设按钮("撤回",950,660,120,36,(50,120,190,130) if 存读档_缓存 is not None else (200,200,210,130))
            _自设按钮("返回",1100,660,120,36)

        if page=="进程存档":
            dlc.output(screen,"进程存档",(70,20,90),(640-dlc.mlength("进程存档",2)//2,28),205,2)
            dlc.output(screen,"< 返回",(0,0,75),(20,20),205,1)
            dlc.output(screen,"保存/读取当前进程：明文存时间·魂力·位置，机器码绑定设备+槽位，对不上即损坏",(0,0,75),(40,90),205,1)
            _魂环数=sum(1 for _魂环 in [魂环1,魂环2,魂环3,魂环4,魂环5,魂环6] if _魂环)
            _年表数=len(记录)
            _武魂文="、".join(_w for _w in 武魂[:武魂数量] if _w) or "（无）"
            if len(_武魂文)>22:
                _武魂文=_武魂文[:22]+"..."
            _摘要1="时间:%s年  年龄:%d  魂力:%d/%d  精神力:%d  体质:%d"%(时间,年龄,魂力,魂力上限,精神力,体质)
            _摘要2="武魂:%s  魂环:%d个  大事年表:%d条  自定义变量:%d个  显示槽:%d个"%(_武魂文,_魂环数,_年表数,len(自定义变量),sum(1 for _s in 自定义槽 if _s.strip()))
            dlc.output(screen,_摘要1,(30,30,30),(640-dlc.mlength(_摘要1,1)//2,128),205,1)
            dlc.output(screen,_摘要2,(30,30,30),(640-dlc.mlength(_摘要2,1)//2,158),205,1)
            _可存=进程_初始设定完成==1
            _自设按钮("保存存档",560,200,140,40,(50,120,190,130) if _可存 else (200,200,210,130))
            dlc.output(screen,"槽位:",(0,0,75),(40,262),205,1)
            for _槽i in range(5):
                _槽底=pygame.Surface((56,30),pygame.SRCALPHA)
                _槽底.fill((0,190,0,130) if _槽i==进程存档_槽 else (255,235,255,140))
                screen.blit(_槽底,(90+_槽i*64,258))
                pygame.draw.rect(screen,(0,0,0),(90+_槽i*64,258,56,30),2)
                dlc.output(screen,"槽%d"%_槽i,(0,0,0),(90+_槽i*64+28-dlc.mlength("槽%d"%_槽i,1)//2,263),205,1)
            _红棕=(188,8,18)
            _进程列表=_扫描进程存档()
            dlc.output(screen,"存档列表（%d条）"%(len(_进程列表)),(0,0,75),(40,302),205,1)
            _行y=334
            if not _进程列表:
                dlc.output(screen,"（暂无存档，选好槽位后点[保存存档]）",(150,150,150),(40,334),205,1)
            for _进程 in _进程列表[:8]:
                _损=_进程["损坏"]
                _名文=_进程["名"]
                _位文=_进程["坐标"]
                if len(_位文)>12:
                    _位文=_位文[:12]+"..."
                _色=_红棕 if _损 else (0,0,75)
                dlc.output(screen,_名文,_色,(40,_行y+4),205,1)
                dlc.output(screen,"时间:%s"%_进程["时间"],_色,(180,_行y+4),205,1)
                dlc.output(screen,"魂力:%s"%_进程["魂力"],_色,(360,_行y+4),205,1)
                dlc.output(screen,"位置:%s"%_位文,_色,(480,_行y+4),205,1)
                if _损:
                    pygame.draw.line(screen,_红棕,(40,_行y+18),(950,_行y+18),1)
                    _坏底=pygame.Surface((120,32),pygame.SRCALPHA)
                    _坏底.fill((160,40,220,150))
                    screen.blit(_坏底,(700,_行y))
                    pygame.draw.rect(screen,(120,20,180),(700,_行y,120,32),2)
                    dlc.moutput(screen,"#R存档损坏###",(255,255,255),(700+60-dlc.mlength("存档损坏",1)//2,_行y+6),205,1)
                else:
                    _自设按钮("读档",700,_行y,120,32,(50,120,190,130))
                _自设按钮("删除",840,_行y,100,32,(190,60,60,130))
                _行y+=36
            _进程提示文=进程存档_提示 if 进程存档_提示 else "选槽位→点[保存存档]；点[读档]覆盖当前进程；读取失败自动标记损坏"
            dlc.output(screen,_进程提示文,(130,130,130),(640-dlc.mlength(_进程提示文,1)//2,632),205,1)
            if _开源发布==0:
                _自设按钮("移除绑定",920,660,120,36,(190,50,110,200))
            _自设按钮("返回",1100,660,120,36)

        if page=="移除绑定" and _开源发布==0:
            dlc.output(screen,"解除设备绑定",(70,20,90),(640-dlc.mlength("解除设备绑定",2)//2,28),205,2)
            dlc.output(screen,"< 返回",(0,0,75),(20,20),205,1)
            dlc.output(screen,"移除 进程存档/ 与 自定义存档/ 下全部存档密文中的机器码，变为通用存档（任何设备可读）",(0,0,75),(40,100),205,1)
            dlc.output(screen,"请输入密码（提示：雨花石大写_初中班级学号4位）",(150,30,60),(40,170),205,1)
            _密显=shuru if shuru else "（请在底部输入区输入密码）"
            dlc.output(screen,"当前输入："+_密显,(30,30,30),(40,205),205,1)
            _自设按钮("确认密码",560,300,140,40,(50,120,190,130))
            _绑定提示=移除绑定_提示 if 移除绑定_提示 else "输入密码后点[确认密码]，将同时处理 进程存档/ 与 自定义存档/ 下全部存档"
            dlc.output(screen,_绑定提示,(130,130,130),(640-dlc.mlength(_绑定提示,1)//2,400),205,1)
            _自设按钮("返回",1100,660,120,36)


        if not _水印已检查:
            _水印已检查=True
            if 设置_版本水印 and _版本号解析(设置_版本水印)<=_版本号解析(bbh):
                _清版本水印()
        if not _更新已检查:
            try:
                _更新结果=_更新队列.get_nowait()
                _更新已检查=True
                _更新解析=_更新检测_解析(_更新结果)
                if _更新解析:
                    _远端版本,_远端条目=_更新解析
                    _强制更新=_版本号解析(_远端版本)[:2]!=_版本号解析(bbh)[:2]
                    if not _强制更新:
                        _清版本水印()
                    if _版本号解析(_远端版本)>_版本号解析(bbh) and _远端版本!=设置_忽略版本 and not 设置_令牌解锁:
                        if _未到发布日(_远端版本):
                            if _强制更新:
                                _更新弹窗={"版本":_远端版本,"条目":_远端条目,"离线":False,"不可忽略":False,"预告":True}
                        else:
                            if _强制更新:
                                设置_版本水印=_远端版本
                                _写设置()
                            _更新弹窗={"版本":_远端版本,"条目":_远端条目,"离线":False,"不可忽略":_强制更新}
                            if _强制更新:
                                令牌_解密密钥()
            except:
                pass
        if not _公告已检查:
            try:
                _公告结果=_公告队列.get_nowait()
                _公告已检查=True
                _今天=int(time.strftime("%y%m%d"))
                _公告生效=[]
                for _项 in _公告_解析(_公告结果):
                    if _项["起"]<=_今天<=_项["止"] and _项["段"] not in str(设置_忽略公告).split("|"):
                        _公告生效.append(_项)
                if _公告生效:
                    _公告弹窗={"列表":_公告生效,"页":0}
            except:
                pass
        if _更新弹窗 and _更新弹窗.get("不可忽略") and "#令牌" in shuru:
            _令牌解锁尝试(shuru.split("#令牌",1)[1])
            set_shuru("")
        if not _更新弹窗 and (shuru == "截图" or shuru == "printscreen"):
            pygame.image.save(screen, 可写路径(f"pict/{num}.png"))
            num+=1
            shuru=shuru+" | <截图成功> "
        if not _更新弹窗 and shuru.rstrip().endswith("!@#"):
            _内测_执行(shuru.rstrip()[:-3])
            _内测_提示文本=shuru
        if not _更新弹窗 and "@#" in shuru and shuru!=_内测_提示文本 and not shuru.rstrip().endswith("!@#"):
            if "@@@#" in shuru:
                记录.append(f"年份%{时间} 年")
                set_shuru(shuru[:-4])
                
            elif "@@#" in shuru:
                记录.append(f"问题%{shuru[:-3]}")
                set_shuru("")
            elif "@#" in shuru:
                记录.append(f"结果%{shuru[:-2]}")
                set_shuru("")
        for event in pygame.event.get():
            if _令牌弹窗:
                if event.type==pygame.KEYDOWN:
                    _键字=getattr(event,"unicode","") or ""
                    if _键字.isdigit() and len(设置_令牌输入)<令牌_位数:
                        设置_令牌输入+=_键字
                        设置_令牌提示=""
                    elif event.key==pygame.K_BACKSPACE:
                        设置_令牌输入=设置_令牌输入[:-1]
                        设置_令牌提示=""
                    elif event.key in (pygame.K_RETURN,pygame.K_KP_ENTER):
                        _令牌解锁尝试(设置_令牌输入)
                    elif event.key==pygame.K_ESCAPE:
                        _令牌弹窗=False
                    continue
                if event.type==pygame.MOUSEBUTTONDOWN and event.button==1:
                    _令牌小窗=_令牌弹窗_布局()
                    for _令牌按钮文,_令牌按钮矩形,_令牌按钮底,_令牌按钮字色 in _令牌小窗[5]:
                        if _令牌按钮矩形[0]<event.pos[0]<_令牌按钮矩形[0]+_令牌按钮矩形[2] and _令牌按钮矩形[1]<event.pos[1]<_令牌按钮矩形[1]+_令牌按钮矩形[3]:
                            if _令牌按钮文=="验证并解锁":
                                _令牌解锁尝试(设置_令牌输入 if 设置_令牌输入 else shuru)
                            else:
                                _令牌弹窗=False
                            break
                elif event.type==pygame.QUIT:
                    running=False
                continue
            if _公告弹窗:
                if event.type==pygame.MOUSEBUTTONDOWN and event.button in (1,2,3):
                    _公告布=_公告弹窗_布局()
                    _在更新窗=False
                    if _更新弹窗:
                        _更新布=_更新弹窗_布局(_更新弹窗_行数(),not _更新弹窗.get("不可忽略"))
                        _在更新窗=_更新布[0]<event.pos[0]<_更新布[0]+_更新布[2] and _更新布[1]<event.pos[1]<_更新布[1]+_更新布[3]
                    if not _在更新窗:
                        _公告_命中=False
                        if event.button==1:
                            for _按钮文,_按钮矩形,_按钮底,_按钮字色,_按钮可用 in _公告布[4]:
                                if _按钮矩形[0]<event.pos[0]<_按钮矩形[0]+_按钮矩形[2] and _按钮矩形[1]<event.pos[1]<_按钮矩形[1]+_按钮矩形[3]:
                                    _公告_命中=True
                                    if _按钮可用:
                                        _公告_点按钮(_按钮文)
                                    break
                        if _公告_命中:
                            continue
                        _在公告窗=_公告布[0]<event.pos[0]<_公告布[0]+_公告布[2] and _公告布[1]<event.pos[1]<_公告布[1]+_公告布[3]
                        if _在公告窗:
                            continue
                        _公告_点按钮("下一项" if _公告弹窗["页"]<len(_公告弹窗["列表"])-1 else "确认")
                        continue
            if _更新弹窗:
                if event.type==pygame.MOUSEBUTTONDOWN and event.button==1:
                    for _按钮文,_按钮矩形,_按钮链接,_按钮底,_按钮字色,_按钮可用 in _更新弹窗_布局(_更新弹窗_行数(),not _更新弹窗.get("不可忽略"))[4]:
                        if _按钮矩形[0]<event.pos[0]<_按钮矩形[0]+_按钮矩形[2] and _按钮矩形[1]<event.pos[1]<_按钮矩形[1]+_按钮矩形[3]:
                            if not _按钮可用:
                                break
                            if _按钮链接:
                                webbrowser.open(_按钮链接)
                            elif _更新弹窗.get("预告"):
                                _更新弹窗=None
                            elif _更新弹窗.get("不可忽略"):
                                _令牌弹窗=True
                                设置_令牌输入=""
                                设置_令牌提示=""
                            else:
                                设置_忽略版本=_更新弹窗["版本"]
                                _写设置()
                                _更新弹窗=None
                            break
                elif event.type==pygame.QUIT:
                    running=False
                continue
            if event.type == pygame.MOUSEBUTTONDOWN :
                if event.button == 3:
                    x, y = event.pos
                    if 10<x<395 and 595<y<685:
                        choice = (y-595)//30*4+(x-10)//96+21
                if event.button == 1 :
                    x, y = event.pos
                    if page=="启动页面":
                        if 1100<x<1250 and 585<y<630:
                            进程存档_来源="启动页面"
                            page="进程存档"
                            display_ui=1
                            进程存档_提示=""
                            continue
                        if 1100<x<1250 and 640<y<685:
                            设置_来源="启动页面"
                            page="设置"
                            display_ui=1
                            continue
                        page="main"
                        display_ui=2
                        main_display_choices="性别"
                        continue
                    elif page=="设置":
                        if 20<x<110 and 20<y<60:
                            if 设置_来源=="main":
                                page="main"
                                display_ui=2
                                main_display_choices="主页2"
                            else:
                                page="启动页面"
                            continue
                        if 310<x<400 and 54<y<84:
                            if 设置_背景列表:
                                if 设置_背景名称 in 设置_背景列表:
                                    _背景索引=(设置_背景列表.index(设置_背景名称)+1)%len(设置_背景列表)
                                else:
                                    _背景索引=0
                                设置_背景名称=设置_背景列表[_背景索引]
                                bg_image=_加载背景(设置_背景名称)
                                _写设置()
                            continue
                        if 220<x<310 and 104<y<134:
                            设置_初始设定阶段自动记录=1-设置_初始设定阶段自动记录
                            _写设置()
                            continue
                        if 220<x<310 and 154<y<184:
                            page="api设置"
                            continue
                        if 254<y<284 and 260<x<400:
                            if x<330:
                                if 设置_变量导入方向!="向后":
                                    设置_变量导入方向="向后"
                                    _写设置()
                            else:
                                if 设置_变量导入方向!="向前":
                                    设置_变量导入方向="向前"
                                    _写设置()
                            continue
                        if 304<y<334 and 260<x<350:
                            设置_导入留空=1-设置_导入留空
                            _写设置()
                            continue
                        if 354<y<384 and 260<x<350:
                            设置_读取前缓存=1-设置_读取前缓存
                            _写设置()
                            continue
                        if 454<y<484 and 260<x<350:
                            设置_显示公告=1-设置_显示公告
                            _写设置()
                            continue
                        if 504<y<534 and 260<x<350:
                            设置_显示武魂角标=1-设置_显示武魂角标
                            _写设置()
                            continue
                        if 604<y<634 and 260<x<350:
                            设置_虚拟机器码=1-设置_虚拟机器码
                            _写设置()
                            continue
                        if 655<y<685 and 40<x<380:
                            webbrowser.open(_QQ频道地址)
                            continue
                    elif page=="api设置":
                        if 20<x<110 and 20<y<60:
                            page="设置"
                            continue
                        if 54<y<84:
                            if 150<x<260:
                                if api_模式!="官方":
                                    api_模式="官方"
                                    api_模型=官方模型列表[api_厂商][0]
                                continue
                            if 270<x<380:
                                api_模式="自定义"
                                continue
                        _厂商昵称列表=list(厂商昵称表.keys())
                        if api_模式=="官方":
                            if 104<y<134 and 150<x<956:
                                _i=(x-150)//116
                                if 0<=_i<len(_厂商昵称列表):
                                    api_厂商=厂商昵称表[_厂商昵称列表[_i]]
                                    api_模型=官方模型列表[api_厂商][0]
                                    continue
                            if 204<y<234 and 150<x<480:
                                _模型列表=官方模型列表[api_厂商]
                                try:
                                    _idx=_模型列表.index(api_模型)
                                except:
                                    _idx=-1
                                api_模型=_模型列表[(_idx+1)%len(_模型列表)]
                                continue
                        else:
                            if 104<y<134:
                                if 740<x<810:
                                    api_地址=shuru; continue
                                if 820<x<890:
                                    api_地址+=shuru; continue
                            if 204<y<234:
                                if 740<x<810:
                                    api_模型=shuru; continue
                                if 820<x<890:
                                    api_模型+=shuru; continue
                        if 154<y<184:
                            if 740<x<810:
                                api_密钥=shuru; continue
                            if 820<x<890:
                                api_密钥+=shuru; continue
                            if 900<x<1000:
                                api_检测状态="检测中"
                                api_检测编号=ai请求_pygame("models","",None,{"密钥":api_密钥,"候选":_组装检测候选()})
                                continue
                        if 254<y<284 and 820<x<920:
                            api_随机性="0.76"
                            api_最大输出="2048"
                            api_核采样="1"
                            api_话题新鲜度="0"
                            api_重复惩罚="0"
                            continue
                        if 304<y<334:
                            if 740<x<810: api_随机性=shuru; continue
                            if 820<x<890: api_随机性+=shuru; continue
                        if 354<y<384:
                            if 740<x<810: api_最大输出=shuru; continue
                            if 820<x<890: api_最大输出+=shuru; continue
                        if 404<y<434:
                            if 740<x<810: api_核采样=shuru; continue
                            if 820<x<890: api_核采样+=shuru; continue
                        if 454<y<484:
                            if 740<x<810: api_话题新鲜度=shuru; continue
                            if 820<x<890: api_话题新鲜度+=shuru; continue
                        if 504<y<534:
                            if 740<x<810: api_重复惩罚=shuru; continue
                            if 820<x<890: api_重复惩罚+=shuru; continue
                        if 554<y<590 and 570<x<710:
                            api_测试状态="校验中"
                            api_测试详情=""
                            api_可以保存=False
                            api_测试编号1=-1
                            api_测试编号2=-1
                            api_测试txt结果=None
                            api_测试配置=_组装测试配置()
                            api_测试编号1=ai请求_pygame("txt","请输出任意内容，10tokens以内",None,api_测试配置)
                            continue
                        if api_可以保存 and 554<y<590 and 740<x<860:
                            _保存my_api()
                            page="设置"
                            continue
                        
                    elif page=="考核":
                        if 20<x<110 and 20<y<60:
                            page="main"
                            display_ui=2
                            continue
                        if 700<x<790 and 116<y<146:
                            if shuru.strip():
                                神考=shuru.strip()
                                set_shuru("")
                            continue
                        if 700<x<790 and 166<y<196:
                            神考进度=max(0,神考进度-1)
                            continue
                        if 800<x<890 and 166<y<196:
                            神考进度=min(9,神考进度+1)
                            continue
                        if 216<y<246 and 700<x<1180:
                            if 神考!="" or 海神岛考核=="海神9考":
                                亲和度=max(0,min(100,亲和度+[-15,-5,-1,1,5,15][min(5,(x-700)//80)]))
                            continue
                        _等级序=-1
                        if 316<y<346 and 180<x<960:
                            _等级序=(x-180)//130
                        elif 356<y<386 and 180<x<960:
                            _等级序=6+(x-180)//130
                        if 0<=_等级序<len(_海神岛考核等级表):
                            _选中等级=_海神岛考核等级表[_等级序]
                            if _选中等级=="海神9考" and 神考 not in ("","海神"):
                                考核_提示="已拥有其他神考，无法设置成海神9考"
                            else:
                                if _选中等级=="海神9考":
                                    神考="海神"
                                海神岛考核=_选中等级
                                考核_提示=""
                            continue
                        if 700<x<790 and 406<y<436:
                            if 海神岛考核!="":
                                海神岛考核已完成=max(-1,海神岛考核已完成-1)
                            continue
                        if 800<x<890 and 406<y<436:
                            if 海神岛考核!="":
                                海神岛考核已完成=min(9,海神岛考核已完成+1)
                            continue
                    
                    if (x<10 and y<10) :
                        if  "<截图" not in shuru :
                            pygame.image.save(screen, 可写路径(f"pict/{num}.png"))
                            num+=1
                            shuru=shuru+" | <截图成功> "
                        else:
                            shuru=shuru[:-4]+"失败> "
                    if display_ui==2:
                        if 10<x<395 and 595<y<685:
                            choice = (y-595)//30*4+(x-10)//96+1
                        elif 30<x<400 and 42<y<58:
                            if _状态_bool_时间年龄同步:
                                if 180<x<260:
                                    _状态_bool_时间年龄同步=0
                            else:
                                if 30<x<80:
                                    时间-=100
                                elif 80<x<130:
                                    时间-=10
                                elif 130<x<180:
                                    时间-=1
                                elif 180<x<260:
                                    _状态_bool_时间年龄同步=1
                                elif 260<x<305:
                                    时间+=1
                                elif 305<x<350:
                                    时间+=10
                                elif 350<x<400:
                                    时间+=100
                        elif 30<x<400 and 82<y<98:
                            if _状态_bool_时间年龄同步:
                                if 30<x<80:
                                    年龄-=20
                                    时间-=20
                                elif 80<x<130:
                                    年龄-=5
                                    时间-=5
                                elif 130<x<180:
                                    年龄-=1
                                    时间-=1
                                elif 180<x<260:
                                    _状态_bool_时间年龄同步=0
                                elif 260<x<305:
                                    年龄+=1
                                    时间+=1
                                elif 305<x<350:
                                    年龄+=5
                                    时间+=5
                                elif 350<x<400:
                                    年龄+=20
                                    时间+=20
                            else:
                                if 30<x<80:
                                    年龄-=20
                                elif 80<x<130:
                                    年龄-=5
                                elif 130<x<180:
                                    年龄-=1
                                elif 180<x<260:
                                    _状态_bool_时间年龄同步=1
                                elif 260<x<305:
                                    年龄+=1
                                elif 305<x<350:
                                    年龄+=5
                                elif 350<x<400:
                                    年龄+=20
                        if page=="main":
                            if 30<x<400 and 122<y<138:
                                if 30<x<80:
                                    颜值-=0
                                elif 80<x<130:
                                    颜值-=3
                                elif 130<x<180:
                                    颜值-=1
                                elif 260<x<305:
                                    颜值+=1
                                elif 305<x<350:
                                    颜值+=3
                                elif 350<x<400:
                                    颜值+=0
                            elif 30<x<400 and 162<y<178:
                                if 30<x<80:
                                    魂力-=10
                                    精神力-=10
                                    体质-=10
                                elif 80<x<130:
                                    魂力-=3
                                    精神力-=3
                                    体质-=3
                                elif 130<x<180:
                                    魂力-=1
                                    精神力-=1
                                    体质-=1
                                elif 260<x<305:
                                    魂力+=1
                                    精神力+=1
                                    体质+=1
                                elif 305<x<350:
                                    魂力+=3
                                    精神力+=3
                                    体质+=3
                                elif 350<x<400:
                                    魂力+=10
                                    精神力+=10
                                    体质+=10
                            elif 30<x<400 and 202<y<218:
                                if 30<x<80:
                                    精神力-=1
                                elif 130<x<180:
                                    精神力+=1
                                elif 260<x<305:
                                    体质-=1
                                elif 350<x<400:
                                    体质+=1
                            elif 30<x<400 and 242<y<258:
                                if 30<x<80:
                                    财富-=100
                                elif 80<x<130:
                                    财富-=10
                                elif 130<x<180:
                                    财富-=1
                                elif 260<x<305:
                                    财富+=1
                                elif 305<x<350:
                                    财富+=10
                                elif 350<x<400:
                                    财富+=100
                            elif 30<x<400 and 282<y<298:
                                if 30<x<80:
                                    display_soul=1
                                elif 80<x<130:
                                    display_soul=2
                                elif 130<x<180:
                                    display_soul=3
                                elif 260<x<305:
                                    display_soul=4
                                elif 305<x<350:
                                    display_soul=5
                                elif 350<x<400:
                                    display_soul=6
                    if page=="ai续写转盘选项":
                        if 540<x<740 and 102<y<144:
                            if ai续写_编号==-1:
                                if 时间>0:
                                    _时间描述=f"斗罗历{时间}年"
                                elif 时间==0:
                                    _时间描述="斗罗元年"
                                elif 时间>-9369:
                                    _时间描述=f"唐三出生前{2631-时间}年"
                                elif 时间==-9369:
                                    _时间描述="斗罗创世元年"
                                else:
                                    _时间描述=f"斗罗创世前{-9369-时间}年"
                                _记录正文="\n".join(_清理显示码(_条) for _条 in 记录)
                                _续写提示词=(
                                    "我们现在在制作最近很火的斗罗转盘游戏，需要你根据之前的剧情记录续写1段新剧情。\n"
                                    "新剧情包含1个问题和1~6个选项：问题属于剧情的一部分（如当前场景的陈述），"
                                    "选项是玩家接下来可以选择的行动或剧情分支。\n"
                                    "注意：上一轮转盘的答案（结果）不可作为新问题。\n"
                                    "注意长度限制：问题不得超过28个token（中文约28字以内）；每条选项不得超过100个token（中文约100字以内）。\n"
                                    "如有涉及原著内容，必须严格按照斗罗大陆/绝世唐门原著的时间线与设定撰写（以我的设定为准）：\n"
                                    "斗罗历2631年：唐三出生（斗罗大陆）；\n"
                                    "斗罗历8600年：日月大陆板块碰撞；\n"
                                    "斗罗历12596年：霍雨浩出生（绝世唐门）；\n"
                                    "原著未明确的时间一律以我的设定为准，不要杜撰。\n"
                                    f"当前所处时间：{_时间描述}。\n"
                                    "以下是之前的完整剧情记录（年份%xxx为所处时间，问题%xxx为转盘问题，结果%xxx为玩家选择的答案）：\n"
                                    +_记录正文+"\n\n"
                                    "请基于以上记录续写1段剧情。只返回JSON，不要输出任何其他内容。JSON格式：\n"
                                    '{"问题":"str","选项1":"str","选项2":"str","选项3":"str","选项4":"str","选项5":"str","选项6":"str"}'
                                )
                                ai续写_编号=ai请求_pygame("json",_续写提示词,{"问题":"str","选项1":"str","选项2":"str","选项3":"str","选项4":"str","选项5":"str","选项6":"str"})
                                ai续写_状态="思考中"
                                ai续写_题目=""
                                ai续写_选项=[""]*6
                                ai续写_原始结果=""
                                ai续写_提示=""
                            continue
                        if ai续写_状态=="完成":
                            _续写命中=-1
                            for _i in range(6):
                                if 90<x and 248+_i*42<y<248+_i*42+42:
                                    _续写命中=_i
                                    break
                            if _续写命中!=-1:
                                _续写选项值=_清理显示码(ai续写_选项[_续写命中]).strip()
                                if _续写选项值:
                                    _续写问题值=_清理显示码(ai续写_题目).strip()
                                    if ("问题%"+_续写问题值) in 记录:
                                        记录.append("结果%"+_续写选项值)
                                    else:
                                        记录.append("问题%"+_续写问题值)
                                        记录.append("结果%"+_续写选项值)
                                    ai续写_提示="已记入大事年表：选项%d"%(_续写命中+1)
                                else:
                                    ai续写_提示="该选项为空"
                                continue
                        if 420<x<540 and 520<y<562:
                            page="main"
                            display_ui=2
                            main_display_choices="主页"
                            choice=-1
                            continue
                        if 580<x<700 and 520<y<562:
                            if ai续写_状态=="完成":
                                _续写问题值=_清理显示码(ai续写_题目).strip()
                                if _续写问题值:
                                    if ("问题%"+_续写问题值) in 记录:
                                        ai续写_提示="问题已在大事年表中"
                                    else:
                                        记录.append("问题%"+_续写问题值)
                                        ai续写_提示="已导入1条大事年表"
                                else:
                                    ai续写_提示="没有可导入的内容"
                            else:
                                ai续写_提示="暂无内容可导入"
                            continue
                        if 740<x<860 and 520<y<562:
                            if ai续写_状态=="完成":
                                _导出行=[_清理显示码(ai续写_题目)]+[_清理显示码(ai续写_选项[_i]) for _i in range(6)]
                                try:
                                    with mopen(可写路径("output_question.txt"),"w",encoding="utf-8") as _f:
                                        _f.write("\n".join(_导出行))
                                    ai续写_提示="已导出 output_question.txt"
                                except Exception as _e:
                                    ai续写_提示="导出失败："+str(_e)
                            else:
                                ai续写_提示="暂无内容可导出"
                            continue
                    if page=="自设变量":
                        if 40<x<340 and 100<=y<644:
                            _i=(y-100)//32
                            _序号=(1 if (自设_页==1 or len(自定义变量)<=18) else 16)+_i
                            if _序号-1<len(自定义变量):
                                自设_选中=_序号-1
                                自设_提示=""
                            continue
                        if 40<x<340 and 644<=y<672:
                            if len(自定义变量)<=18:
                                if 17<len(自定义变量):
                                    自设_选中=17
                                    自设_提示=""
                            else:
                                if x<190:
                                    if 自设_页!=1:
                                        自设_页=1
                                        自设_选中=-1
                                else:
                                    if 自设_页!=2:
                                        自设_页=2
                                        自设_选中=-1
                            continue
                        if 960<x<1100 and 100<y<136:
                            if len(自定义变量)<32:
                                自定义变量.append({"名称":"","类型":None,"值":0})
                                自设_选中=len(自定义变量)-1
                                自设_提示="已新建，请在输入区输入名称后点[替换]"
                            else:
                                自设_提示="最多32个自定义变量"
                            continue
                        if 960<x<1100 and 150<y<186:
                            page="main"
                            display_ui=2
                            main_display_choices="主页2"
                            choice=-1
                            continue
                        if 960<x<1100 and 200<y<236:
                            page="存读档"
                            display_ui=1
                            存读档_滚动=0
                            continue
                        _槽命中=-1
                        for _槽i in range(5):
                            if 380<x<800 and 470+_槽i*36<y<500+_槽i*36:
                                _槽命中=_槽i
                                break
                        if _槽命中!=-1:
                            if shuru.strip():
                                _输入=shuru.strip()
                                if _输入.lower() in ("none","空","<空>","/"):
                                    自定义槽[_槽命中]=""
                                    自设_提示="槽%d已清空"%(_槽命中+1)
                                else:
                                    自定义槽[_槽命中]=shuru
                                    自设_提示="槽%d已更新"%(_槽命中+1)
                                set_shuru("")
                            else:
                                自设_提示="请先在输入区输入提示语"
                            continue
                        _详情跳转=False
                        for _槽i in range(5):
                            _槽文=自定义槽[_槽i]
                            if 1070<x<1170 and 470+_槽i*36<y<500+_槽i*36 and _自设_计位(_槽文 if _槽文 else "（空）")>32:
                                自设_详情槽=_槽i
                                page="显示槽详情"
                                display_ui=1
                                _详情跳转=True
                                break
                        if _详情跳转:
                            continue
                        if 0<=自设_选中<len(自定义变量):
                            _项=自定义变量[自设_选中]
                            if 100<y<130 and 800<x<950:
                                if shuru.strip():
                                    if x<870:
                                        _项["名称"]=shuru.strip()
                                    else:
                                        _项["名称"]+=shuru.strip()
                                    set_shuru("")
                                    自设_提示="名称已更新"
                                else:
                                    自设_提示="请先在输入区输入名称"
                                continue
                            if 460<=x<890 and 150<y<180:
                                _ti=(x-460)//110
                                if 0<=_ti<4:
                                    _新类型=["int","float","string","bool"][_ti]
                                    if _新类型!=_项["类型"]:
                                        _项["值"]=_自设_转类型(_项["值"],_新类型)
                                        _项["类型"]=_新类型
                                        自设_提示="类型已切换为"+_新类型
                                continue
                            if _项["类型"]=="bool" and 460<x<550 and 200<y<230:
                                _项["值"]=1-_项["值"]
                                自设_提示=""
                                continue
                            if _项["类型"]!="bool" and 200<y<230 and 800<x<950:
                                if shuru.strip():
                                    _输入=shuru.strip()
                                    if _项["类型"] is None:
                                        _项["类型"]="string"
                                        if x<870:
                                            _项["值"]=_输入
                                        else:
                                            _项["值"]=_自设_值文本(_项)+_输入
                                        set_shuru("")
                                        自设_提示="类型已设为string，值已更新"
                                    elif _项["类型"]=="string":
                                        if x<870:
                                            _项["值"]=_输入
                                        else:
                                            _项["值"]+=_输入
                                        set_shuru("")
                                        自设_提示="值已更新"
                                    else:
                                        _原文=_输入 if x<870 else (_自设_值文本(_项)+_输入)
                                        try:
                                            _项["值"]=int(float(_原文)) if _项["类型"]=="int" else float(_原文)
                                            set_shuru("")
                                            自设_提示="值已更新"
                                        except:
                                            自设_提示="输入无法转为"+_项["类型"]
                                else:
                                    自设_提示="请先在输入区输入值"
                                continue
                            if _项["类型"]=="int" and 400<=x<790 and 256<=y<312:
                                _自设_int调整=[[1,5,20,100,1000],[-1,-5,-20,-100,-1000]]
                                _row=0 if y<282 else 1
                                _col=(x-400)//80
                                if 0<=_col<5 and (x-400)%80<70:
                                    _项["值"]+=_自设_int调整[_row][_col]
                                continue
                            if _项["类型"]=="float" and 400<=x<790 and 256<=y<312:
                                _自设_float调整=[[("+",1),("+",5),("x",10),("x",100),("x",1000)],[("+",-1),("+",-5),("x",0.1),("x",0.01),("x",0.001)]]
                                _row=0 if y<282 else 1
                                _col=(x-400)//80
                                if 0<=_col<5 and (x-400)%80<70:
                                    _op,_n=_自设_float调整[_row][_col]
                                    _项["值"]=_项["值"]*_n if _op=="x" else _项["值"]+_n
                                continue
                            if 460<x<600 and 340<y<372:
                                del 自定义变量[自设_选中]
                                自设_选中=-1
                                自设_提示="已删除"
                                continue
                        continue
                    if page=="显示槽详情":
                        if 40<x<160 and 660<y<696:
                            page="自设变量"
                            display_ui=1
                            continue
                    if page=="存读档":
                        if 20<x<110 and 20<y<60:
                            page="自设变量"
                            display_ui=1
                            continue
                        if 130<y<160 and 480<x<640:
                            if shuru.strip():
                                if x<560:
                                    存读档_名称=shuru.strip()
                                else:
                                    存读档_名称+=shuru.strip()
                                set_shuru("")
                                存读档_提示="名称已更新"
                            else:
                                存读档_提示="请先在输入区输入名称"
                            continue
                        if 650<x<770 and 130<y<160:
                            _名=存读档_名称.strip()
                            _名="".join(_c for _c in _名 if _c not in '\\/:*?"<>|').strip()
                            if not _名:
                                存读档_提示="请先输入存档名称"
                            else:
                                try:
                                    _数据={"变量":自定义变量,"槽":自定义槽,"机器码":_当前机器码()}
                                    _密=_加密存档(_数据)
                                    _N=len(自定义变量)
                                    _槽数=sum(1 for _s in 自定义槽 if _s.strip())
                                    with mopen(os.path.join(_存档目录(),_名+".LSTsystemSave"),"w",encoding="utf-8") as _f:
                                        _f.write("变量数:%d|槽数:%d\n%s"%(_N,_槽数,_密))
                                    存读档_提示="已导出 %s.LSTsystemSave"%_名
                                except Exception as _e:
                                    存读档_提示="导出失败："+str(_e)
                            continue
                        if 200<y<228 and 180<x<450:
                            _存i2=(x-180)//90
                            if 0<=_存i2<3:
                                存读档_排序=["时间","名称","数量"][_存i2]
                            continue
                        _存列表=_扫描存档()
                        if 248<=y<660 and 560<x<850:
                            _存i=存读档_滚动+(y-248)//36
                            if 0<=_存i<len(_存列表):
                                _存=_存列表[_存i]
                                if 760<x<850:
                                    try:
                                        os.remove(可写路径(_存["名"]+".LSTsystemSave"))
                                        存读档_提示="已删除存档 %s"%_存["名"]
                                    except Exception as _e:
                                        存读档_提示="删除失败："+str(_e)
                                    continue
                                if _存.get("损坏"):
                                    continue
                                _数据=_存["数据"]
                                if 560<x<650:
                                    if 设置_读取前缓存:
                                        存读档_缓存={"变量":[dict(_v) for _v in 自定义变量],"槽":list(自定义槽)}
                                    自定义变量=[dict(_v) for _v in _数据.get("变量",[])]
                                    自定义槽=list(_数据.get("槽",[""]*5))[:5]
                                    while len(自定义槽)<5:
                                        自定义槽.append("")
                                    自设_选中=-1
                                    自设_页=1
                                    自设_提示="已替换读取 %s"%_存["名"]
                                    存读档_提示="已替换读取 %s"%_存["名"]
                                elif 660<x<750 and _插入可行(_存):
                                    if 设置_读取前缓存:
                                        存读档_缓存={"变量":[dict(_v) for _v in 自定义变量],"槽":list(自定义槽)}
                                    _N=len(自定义变量)
                                    _M=len(_数据.get("变量",[]))
                                    _gap=设置_导入留空
                                    if 设置_变量导入方向=="向前":
                                        _移量=_M+_gap
                                        _旧变量=[dict(_v) for _v in 自定义变量]
                                        自定义变量=[dict(_v) for _v in _数据.get("变量",[])]+_旧变量
                                        for _槽i in range(5):
                                            if 自定义槽[_槽i].strip():
                                                自定义槽[_槽i]=_自设_平移序号(自定义槽[_槽i],_移量,_N)
                                        for _存槽 in _自设_槽块(_数据.get("槽",[""]*5)):
                                            _空位=_自设_槽空位()
                                            if _空位==-1:
                                                break
                                            自定义槽[_空位]=_存槽
                                    else:
                                        _移量=_N+_gap
                                        for _存变量 in _数据.get("变量",[]):
                                            自定义变量.append(dict(_存变量))
                                        for _存槽 in _自设_槽块(_数据.get("槽",[""]*5),_移量,_M):
                                            _空位=_自设_槽空位()
                                            if _空位==-1:
                                                break
                                            自定义槽[_空位]=_存槽
                                    自设_选中=-1
                                    自设_页=1
                                    自设_提示="已插入读取 %s"%_存["名"]
                                    存读档_提示="已插入读取 %s"%_存["名"]
                            continue
                        if 950<x<1070 and 660<y<696:
                            if 存读档_缓存 is not None:
                                自定义变量=[dict(_v) for _v in 存读档_缓存["变量"]]
                                自定义槽=list(存读档_缓存["槽"])
                                自设_选中=-1
                                自设_页=1
                                存读档_提示="已撤回至读取前状态"
                            else:
                                存读档_提示="暂无缓存，请先开启[读取前自动缓存]设置"
                            continue
                        if 1100<x<1220 and 660<y<696:
                            page="自设变量"
                            display_ui=1
                            continue
                    if page=="进程存档":
                        if 20<x<120 and 20<y<60:
                            if 进程存档_来源=="启动页面":
                                page="启动页面"
                            else:
                                page="main"
                                display_ui=2
                                main_display_choices="主页"
                                choice=-1
                            continue
                        if 258<y<288 and 90<=x<410:
                            _槽i=(x-90)//64
                            if 0<=_槽i<5:
                                进程存档_槽=_槽i
                                进程存档_提示="已切换到槽%d（机器码尾号%d）"%(_槽i,_槽i)
                            continue
                        if 560<x<700 and 200<y<240:
                            if 进程_初始设定完成==0:
                                进程存档_提示="初始设定未完成，不可存档"
                                continue
                            try:
                                _进程数据=_进程_收集数据()
                                _密=_加密存档(_进程数据)
                                _明文头="时间:%s|魂力:%s|位置:%s|损坏:0"%(时间,魂力,坐标)
                                with mopen(os.path.join(_进程存档目录(),"槽%d.LSTprocessSave"%进程存档_槽),"w",encoding="utf-8") as _f:
                                    _f.write(_明文头+"\n"+_密)
                                进程存档_提示="已保存到槽%d（时间:%s年，魂力:%d，位置:%s）"%(进程存档_槽,时间,魂力,坐标)
                            except Exception as _e:
                                进程存档_提示="保存失败："+str(_e)
                            continue
                        if 700<x<820 and 334<=y<622 and (y-334)%36<32:
                            _读档列表=_扫描进程存档()
                            _读档i=(y-334)//36
                            if 0<=_读档i<len(_读档列表):
                                _进程=_读档列表[_读档i]
                                if _进程["损坏"]:
                                    进程存档_提示="#R该存档已损坏，无法读取"
                                    continue
                                _备份=_进程_收集数据()
                                _数据=_进程["数据"]
                                _失败=""
                                if _数据 is None:
                                    _失败="存档损坏：密文无法解密"
                                else:
                                    if str(_进程["时间"])!=str(_数据.get("时间","")) or str(_进程["魂力"])!=str(_数据.get("魂力","")) or str(_进程["坐标"])!=str(_数据.get("坐标","")):
                                        _失败="存档被修改"
                                    elif _数据.get("机器码"):
                                        if _数据["机器码"]!=_当前机器码(_进程["槽"]):
                                            _失败="存档异常：与当前设备不匹配"
                                        elif _进程["槽"]>=0 and _数据.get("槽位") is not None and int(_数据.get("槽位",_进程["槽"]))!=_进程["槽"]:
                                            _失败="存档异常：与当前设备不匹配"
                                if _失败:
                                    _进程_标记损坏(_进程["路径"])
                                    _进程_应用数据(_备份)
                                    进程存档_提示=_失败+"，已标记损坏并恢复读取前状态"
                                else:
                                    try:
                                        _进程_应用数据(_数据)
                                        进程_初始设定完成=1
                                        进程存档_提示="已读取 %s（时间:%s，魂力:%s，位置:%s）"%(_进程["名"],_进程["时间"],_进程["魂力"],_进程["坐标"])
                                        page="main"
                                        display_ui=2
                                        main_display_choices="主页"
                                        choice=-1
                                    except Exception as _e:
                                        _进程_标记损坏(_进程["路径"])
                                        _进程_应用数据(_备份)
                                        进程存档_提示="读取应用失败："+str(_e)+"，已标记损坏并恢复读取前状态"
                            continue
                        if 840<x<940 and 334<=y<622 and (y-334)%36<32:
                            _读档列表=_扫描进程存档()
                            _读档i=(y-334)//36
                            if 0<=_读档i<len(_读档列表):
                                try:
                                    os.remove(_读档列表[_读档i]["路径"])
                                    进程存档_提示="已删除存档 %s"%_读档列表[_读档i]["名"]
                                except Exception:
                                    进程存档_提示="#R删除失败（文件不存在或被占用）"
                            continue
                        if _开源发布==0 and 920<x<1040 and 660<y<696:
                            page="移除绑定"
                            display_ui=1
                            set_shuru("")
                            移除绑定_提示=""
                            移除绑定_来源="进程存档"
                            continue
                        if 1100<x<1220 and 660<y<696:
                            if 进程存档_来源=="启动页面":
                                page="启动页面"
                            else:
                                page="main"
                                display_ui=2
                                main_display_choices="主页"
                                choice=-1
                            continue
                    if page=="移除绑定" and _开源发布==0:
                        if 20<x<120 and 20<y<60:
                            page=移除绑定_来源
                            display_ui=1
                            continue
                        if 560<x<700 and 300<y<340:
                            if _密码_存储值(shuru.strip())==_密码_校验值:
                                _n=_解除设备绑定()
                                移除绑定_提示="密码正确，已解除 %d 个存档（进程+自定义）的设备绑定（通用存档）"%_n
                                set_shuru("")
                            else:
                                移除绑定_提示="密码错误，无法解除绑定"
                            continue
                        if 1100<x<1220 and 660<y<696:
                            page=移除绑定_来源
                            display_ui=1
                            continue
                elif event.button == 3:
                    pass
                elif event.button == 4:
                    if page=="存读档":
                        存读档_滚动=max(0,存读档_滚动-1)
                elif event.button == 5:
                    if page=="存读档":
                        存读档_滚动+=1
            if event.type == pygame.QUIT:
                running = False
        
        if _公告弹窗:
            _公_x,_公_y,_公_宽,_公_高,_公_按钮,_公_按钮y=_公告弹窗_布局()
            _公_项=_公告弹窗["列表"][_公告弹窗["页"]]
            _公底=pygame.Surface((_公_宽,_公_高),pygame.SRCALPHA)
            _公底.fill((232,220,250,206))
            screen.blit(_公底,(_公_x,_公_y))
            pygame.draw.rect(screen,(130,70,190),(_公_x,_公_y,_公_宽,_公_高),3)
            _公_标题=_公_项["标题"]
            _公_字2=2
            if dlc.mlength(_公_标题,2)+48>_公_宽:
                _公_字2=1
            dlc.output(screen,_公_标题,(90,40,150),(_公_x+_公_宽//2-dlc.mlength(_公_标题,_公_字2)//2,_公_y+(12 if _公_字2==2 else 20)),205,_公_字2)
            _公_行y=_公_y+52
            for _行文 in _公_项["正文"]:
                dlc.output(screen,_行文,(70,0,40),(_公_x+24,_公_行y),205,1)
                _公_行y+=26
            if _公告弹窗.get("帮助") or len(_公告弹窗["列表"])>1:
                _公_页文="%d/%d"%(_公告弹窗["页"]+1,len(_公告弹窗["列表"]))
                dlc.output(screen,_公_页文,(130,70,190),(_公_x+_公_宽-dlc.mlength(_公_页文,2)-16,_公_按钮y+40),205,2)
            for _按钮文,_按钮矩形,_按钮底,_按钮字色,_按钮可用 in _公_按钮:
                _自设按钮(_按钮文,_按钮矩形[0],_按钮矩形[1],_按钮矩形[2],_按钮矩形[3],_按钮底,_按钮字色)
        if _更新弹窗:
            _小窗_x,_小窗_y,_小窗_宽,_小窗_高,_小窗_按钮,_小窗_按钮1y=_更新弹窗_布局(_更新弹窗_行数(),not _更新弹窗.get("不可忽略"))
            _小窗底=pygame.Surface((_小窗_宽,_小窗_高),pygame.SRCALPHA)
            _小窗底.fill((255,211,218,206))
            screen.blit(_小窗底,(_小窗_x,_小窗_y))
            pygame.draw.rect(screen,(150,60,50),(_小窗_x,_小窗_y,_小窗_宽,_小窗_高),3)
            dlc.output(screen,"发现更新",(160,0,80),(_小窗_x+_小窗_宽//2-dlc.mlength("发现更新",2)//2,_小窗_y+10),205,2)
            _条目y=_小窗_y+78
            if _更新弹窗.get("离线"):
                dlc.output(screen,"离线状态下不可用更新提示",(120,0,60),(_小窗_x+24,_小窗_y+52),205,1)
                dlc.moutput(screen,"#R为避免盗版，请及时获取官方版本",(120,0,60),(_小窗_x+24,_条目y),205,1)
                _条目y=_小窗_y+52+2*26
            else:
                dlc.output(screen,"最新版本："+_更新弹窗["版本"],(120,0,60),(_小窗_x+24,_小窗_y+52),205,1)
                for _条目 in _更新弹窗["条目"]:
                    dlc.output(screen,"· "+_条目,(70,0,40),(_小窗_x+34,_条目y),205,1)
                    _条目y+=26
            dlc.output(screen,"更多内容见GitHub、作者B站或作者QQ频道",(120,0,60),(_小窗_x+24,_条目y+6),205,1)
            if _更新弹窗.get("预告"):
                _预告文="即将发布强制更新包体，请做好准备"
                dlc.output(screen,_预告文,(150,40,10),(_小窗_x+_小窗_宽//2-dlc.mlength(_预告文,1)//2,_小窗_按钮1y+9),205,1)
            for _按钮文,_按钮矩形,_按钮链接,_按钮底,_按钮字色,_按钮可用 in _小窗_按钮:
                _自设按钮(_按钮文,_按钮矩形[0],_按钮矩形[1],_按钮矩形[2],_按钮矩形[3],_按钮底,_按钮字色)
        if _令牌弹窗:
            _令窗_x,_令窗_y,_令窗_宽,_令窗_高,_令窗_输入,_令窗_按钮=_令牌弹窗_布局()
            _令窗_遮罩=pygame.Surface((1280,720),pygame.SRCALPHA)
            _令窗_遮罩.fill((0,0,0,80))
            screen.blit(_令窗_遮罩,(0,0))
            _令窗底=pygame.Surface((_令窗_宽,_令窗_高),pygame.SRCALPHA)
            _令窗底.fill((255,241,245,238))
            screen.blit(_令窗底,(_令窗_x,_令窗_y))
            pygame.draw.rect(screen,(150,60,50),(_令窗_x,_令窗_y,_令窗_宽,_令窗_高),3)
            dlc.output(screen,"二次验证离线令牌",(160,0,80),(_令窗_x+_令窗_宽//2-dlc.mlength("二次验证离线令牌",2)//2,_令窗_y+14),205,2)
            _令窗_说明1="强制更新不可直接忽略，请输入验证器生成的8位动态令牌"
            dlc.output(screen,_令窗_说明1,(120,0,60),(_令窗_x+_令窗_宽//2-dlc.mlength(_令窗_说明1,1)//2,_令窗_y+62),205,1)
            _令窗_说明2="每120秒更换一组，验证通过后临时解除本次运行的更新限制"
            dlc.output(screen,_令窗_说明2,(140,60,60),(_令窗_x+_令窗_宽//2-dlc.mlength(_令窗_说明2,1)//2,_令窗_y+86),205,1)
            _令窗_框底=pygame.Surface((_令窗_输入[2],_令窗_输入[3]),pygame.SRCALPHA)
            _令窗_框底.fill((255,255,255,200))
            screen.blit(_令窗_框底,(_令窗_输入[0],_令窗_输入[1]))
            pygame.draw.rect(screen,(0,0,0),(_令窗_输入[0],_令窗_输入[1],_令窗_输入[2],_令窗_输入[3]),2)
            for _位i in range(令牌_位数):
                _已输入=_位i<len(设置_令牌输入)
                _位字=设置_令牌输入[_位i] if _已输入 else "_"
                dlc.output(screen,_位字,(20,20,20) if _已输入 else (175,175,175),(_令窗_输入[0]+30+_位i*37,_令窗_输入[1]+12),205,2)
            _令窗_倒计=f"本组剩余 {令牌_剩余秒()} 秒"
            dlc.output(screen,_令窗_倒计,(120,0,60),(_令窗_x+_令窗_宽//2-dlc.mlength(_令窗_倒计,1)//2,_令窗_y+170),205,1)
            for _令牌按钮文,_令牌按钮矩形,_令牌按钮底,_令牌按钮字色 in _令窗_按钮:
                _自设按钮(_令牌按钮文,_令牌按钮矩形[0],_令牌按钮矩形[1],_令牌按钮矩形[2],_令牌按钮矩形[3],_令牌按钮底,_令牌按钮字色)
            if 设置_令牌提示:
                dlc.output(screen,设置_令牌提示,(175,20,20),(_令窗_x+_令窗_宽//2-dlc.mlength(设置_令牌提示,1)//2,_令窗_y+250),205,1)
            else:
                _令窗_说明行=["可直接输入数字后回车","也可复制粘贴到下方输入区发送 #令牌 8位数字"]
                for _行i,_行文 in enumerate(_令窗_说明行):
                    dlc.output(screen,_行文,(120,80,80),(_令窗_x+_令窗_宽//2-dlc.mlength(_行文,1)//2,_令窗_y+246+_行i*24),205,1)
        pygame.display.flip()
        tick.tick(24.95)
    
    pygame.quit()


def run_tkinter_control(shared_data, refresh_queue, ai_lock, ai_seq, ai_task_list, ai_result_list, ai_通知):
    def ai请求_tkinter(类型, prompt, output_settings=None):
        return ai请求(ai_lock, ai_seq, ai_task_list, "tkinter", 类型, prompt, output_settings)
    def ai获取_tkinter(编号):
        return ai获取(ai_result_list, 编号)
    def ai有新结果_tkinter(上次通知值):
        return ai有新结果(ai_通知, 上次通知值)
    root = tk.Tk()
    root.title("辅助输入窗口 - Tkinter")
    root.geometry("400x240")
    
    input_var = tk.StringVar()
    
    tk.Label(root, text="辅助输入:", font=(None, 12)).pack(pady=10)
    input_entry = tk.Entry(root, textvariable=input_var, width=35)
    input_entry.pack(pady=5)
    
    def refresh_input():
        current_value = input_var.get()
        while len(shared_data) <= 0:
            shared_data.append("")
        shared_data[0] = current_value
        refresh_queue.put('data_updated')
    
    def reset_input():
        input_var.set("")
    
    def record_year():
        while len(shared_data) <= 0:
            shared_data.append("")
        shared_data[0] = shared_data[0] + "@@@#"
        refresh_queue.put('data_updated')
    
    def record_problem():
        while len(shared_data) <= 0:
            shared_data.append("")
        shared_data[0] = shared_data[0] + "@@#"
        refresh_queue.put('data_updated')
    
    def record_answer():
        while len(shared_data) <= 0:
            shared_data.append("")
        shared_data[0] = shared_data[0] + "@#"
        refresh_queue.put('data_updated')
    
    btn_frame1 = tk.Frame(root)
    btn_frame1.pack(pady=15)
    tk.Button(btn_frame1, text="清除", command=reset_input, width=10).pack(side=tk.LEFT, padx=5)
    tk.Button(btn_frame1, width=10, state="disabled").pack(side=tk.LEFT, padx=5)
    tk.Button(btn_frame1, text="刷新", command=refresh_input, width=10).pack(side=tk.LEFT, padx=5)
    
    btn_frame2 = tk.Frame(root)
    btn_frame2.pack(pady=5)
    tk.Button(btn_frame2, text="记录年份", command=record_year, width=10).pack(side=tk.LEFT, padx=5)
    tk.Button(btn_frame2, text="记录问题", command=record_problem, width=10).pack(side=tk.LEFT, padx=5)
    tk.Button(btn_frame2, text="记录答案", command=record_answer, width=10).pack(side=tk.LEFT, padx=5)

    def 执行代码():
        _新值 = input_var.get() + "!@#"
        input_var.set(_新值)
        while len(shared_data) <= 0:
            shared_data.append("")
        shared_data[0] = _新值
        refresh_queue.put('data_updated')

    btn_frame3 = tk.Frame(root)
    btn_frame3.pack(pady=5)
    tk.Button(btn_frame3, text="执行代码", command=执行代码, width=10).pack()

    prev_value = ""
    def update_shared_data():
        nonlocal prev_value
        if len(shared_data) > 1 and str(shared_data[1]).startswith("\x01"):
            _新文 = str(shared_data[1])[1:]
            shared_data[1] = ""
            input_var.set(_新文)
            prev_value = _新文
            shared_data[0] = _新文
            refresh_queue.put('data_updated')
        else:
            current_value = input_var.get()
            if current_value != prev_value:
                while len(shared_data) <= 0:
                    shared_data.append("")
                shared_data[0] = current_value
                refresh_queue.put('data_updated')
                prev_value = current_value
        root.after(100, update_shared_data)
    
    update_shared_data()
    root.mainloop()


def ai请求(ai_lock, ai_seq, ai_task_list, 目标进程, 类型, prompt, output_settings=None, 配置=None):
    with ai_lock:
        ai_seq.value += 1
        编号 = ai_seq.value
    ai_task_list.append({
        "编号": 编号,
        "目标进程": 目标进程,
        "类型": 类型,
        "prompt": prompt,
        "output_settings": output_settings,
        "配置": 配置,
    })
    return 编号

def ai获取(ai_result_list, 编号):
    for i in range(len(ai_result_list)):
        if ai_result_list[i]["编号"] == 编号:
            结果 = ai_result_list[i]
            del ai_result_list[i]
            return 结果
    return None

def ai有新结果(ai_通知, 上次通知值):
    _当前 = len(ai_通知)
    if _当前 > 上次通知值:
        return _当前
    return None

def _结果是否错误(类型, 结果):
    if 类型 in ("json", "models"):
        return isinstance(结果, dict) and "error" in 结果
    if isinstance(结果, str) and 结果.startswith(("调取异常", "资费不足", "HTTP", "网络异常", "AI调用异常")):
        return True
    return False

def _检测模型厂商(配置):
    _密钥=配置.get("密钥","")
    if not _密钥 or _密钥.strip().lower()=="none":
        return {"error":"调取异常：密钥为空"}
    for _候选 in 配置.get("候选",[]):
        _地址=_候选.get("地址","")
        if not _地址:
            continue
        _列表=dlc.use_ai_models(_地址,_密钥)
        if isinstance(_列表,list) and _列表:
            return {"地址":_地址,"厂商":_候选.get("厂商",""),"模型":_列表}
    return {"error":"未检测到：候选地址均无响应或无权限"}

def run_api_process(ai_task_list, ai_result_list, ai_通知):
    dlc.AI配置 = 读取接口配置()
    while True:
        try:
            if len(ai_task_list) > 0:
                任务 = ai_task_list.pop(0)
                _旧配置 = None
                if 任务.get("配置"):
                    _旧配置 = dlc.AI配置
                    dlc.AI配置 = 任务["配置"]
                try:
                    if 任务["类型"] == "json":
                        结果 = dlc.use_ai_json(任务["prompt"], 任务.get("output_settings", {}))
                    elif 任务["类型"] == "models":
                        结果 = _检测模型厂商(任务["配置"] or {})
                    else:
                        结果 = dlc.use_ai_txt(任务["prompt"])
                except Exception as e:
                    结果 = "AI调用异常：" + str(e)
                finally:
                    if _旧配置 is not None:
                        dlc.AI配置 = _旧配置
                ai_result_list.append({
                    "编号": 任务["编号"],
                    "目标进程": 任务["目标进程"],
                    "状态": "成功" if not _结果是否错误(任务["类型"], 结果) else "错误",
                    "结果": 结果,
                })
                ai_通知.append(任务["编号"])
        except Exception as e:
            print("API进程错误：", e)
        time.sleep(0.05)


if __name__ == "__main__":
    multiprocessing.freeze_support()
    clear_pict_folder()
    
    manager = Manager()
    shared_data = manager.list()
    refresh_queue = manager.Queue()
    ai_lock = manager.Lock()
    ai_seq = manager.Value('i', 0)
    ai_task_list = manager.list()
    ai_result_list = manager.list()
    ai_通知 = manager.list()
    
    shared_data.append("")
    
    p_api = multiprocessing.Process(target=run_api_process, args=(ai_task_list, ai_result_list, ai_通知))
    p_api.start()
    
    p_pygame = multiprocessing.Process(target=run_pygame_window, args=(shared_data, refresh_queue, ai_lock, ai_seq, ai_task_list, ai_result_list, ai_通知))
    p_pygame.start()
    
    run_tkinter_control(shared_data, refresh_queue, ai_lock, ai_seq, ai_task_list, ai_result_list, ai_通知)
    
    p_pygame.terminate()
    p_pygame.join()
    p_api.terminate()
    p_api.join()
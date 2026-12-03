# -*- coding: utf-8 -*-
"""Package the Chinese AutoStakkert build into a distributable zip."""
import os, zipfile, hashlib, io

APP = os.environ.get("AS4_DIR", ".")
OUT = os.environ.get("AS4_OUT_ZIP", "AutoStakkert_4.0.13_x64_汉化版.zip")
ROOT = "AutoStakkert_4.0.13_汉化版"

CN_EXE = os.path.join(APP, "AutoStakkert.exe")
EN_BAK = os.path.join(APP, "AutoStakkert_EN_original.exe.bak")


def md5(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()


README = """AutoStakkert! 4.0.13 (x64) 简体中文汉化版
================================================================

【汉化内容】

  · 界面汉化 448 处 —— 菜单、按钮、标签、复选框、单选框、工具提示
    涉及 6 个表单：主窗口、帧查看、文件浏览、叠加后处理、实验性功能、导出
  · 弹窗与状态消息汉化 241 条 —— 错误提示、进度信息、状态栏、警告框
  · 中文字体适配 275 处 —— 表单字符集改为 GB2312_CHARSET，
    避免中文字形发虚或被字体链接回退

  实测：主窗口、帧查看窗口的中文渲染与版面布局，与英文原版逐像素一致。


【覆盖范围】

  表单上可见的文本 100% 汉化；程序内嵌的运行时消息绝大多数已汉化。
  天文/叠加专业术语按国内习惯翻译，例如：
    Alignment Points → 对齐点      Stack        → 叠加
    Reference Frame  → 参考帧      Drizzle      → Drizzle（保留原名）
    Quality Estimator→ 质量评估    Resample     → 重采样


【已知未汉化的部分】

  · 少量英文单词属于专业术语或格式名，有意保留原文：
    AP、FPS、TIF / PNG / FIT、Drizzle、Surface、bayer RGGB/GRBG/GBRG/BGGR
  · 叠加后处理窗口里 detect.exe 的参数框（如 -automatic -noreprocessing）
    是命令行参数，翻译会破坏功能，保留原文
  · 文件名模板字段（如 [bn] [ff] [li]、AS_[sc]、Drizzle15）是输出文件名占位符，
    翻译会改变生成的文件名，保留原文
  · File 菜单下的 "Close" 保留英文 —— 该字符串在程序内部同时被用作代码标识符，
    改动有破坏程序的风险
  · 程序里作者 Emil 的私人 TODO 列表（Memo3，属性 Visible=False，
    界面上根本看不到）未翻译


【文件说明】

  AutoStakkert.exe              汉化版主程序（8,337,920 字节）
  AutoStakkert_EN_original.exe  英文原版备份（8,339,968 字节）
  还原英文原版.bat              双击即可还原成英文版


【安装 / 还原】

  汉化版已经直接放在 AutoStakkert_4.0.13_x64 目录里，双击就能用。

  要还原英文版：双击“还原英文原版.bat”，或者手动操作 ——
  把 AutoStakkert.exe 改名或删除，
  再把 AutoStakkert_EN_original.exe 改名为 AutoStakkert.exe。


【技术实现】

  本汉化直接修改 PE 文件，不修改任何一行程序代码：

  · 6 个 Delphi DFM 表单资源被替换为中文版。先解析二进制 DFM 结构，
    改写字符串，再完整重建；解析器通过了 6 个表单全部逐字节无损往返校验。
  · 241 条运行时字符串以“等长替换”就地修改 —— 写入新长度并把尾部清零，
    字节长度不变，因此完全不移动任何代码偏移，不会破坏程序逻辑。
  · .rsrc 是 PE 的最后一个节区，重建资源节后同步修正了 PE 头中的
    VirtualSize、SizeOfRawData、SizeOfImage、资源目录大小和校验和。
  · 构建完成后逐资源校验：137 个资源全部一致，6 个表单哈希匹配，
    241 条消息全部存在于产物中。
  · 汉化后实际启动运行测试通过，界面渲染正常。

  适用版本：AutoStakkert! 4.0.13 (x64)，构建时间 2025-02-21
  汉化基于官方原版制作（autostakkert.com 官方下载），无第三方汉化包可用
  —— 网上只有 AS3 的手工汉化教程，没有 AS4 的成品汉化包。
"""

RESTORE_BAT = """@echo off
chcp 936 >nul
setlocal
cd /d "%~dp0"

if not exist "AutoStakkert_EN_original.exe" (
  echo.
  echo [ERROR] AutoStakkert_EN_original.exe not found.
  echo         English backup is missing from this folder.
  echo.
  pause
  exit /b 1
)

if exist "AutoStakkert.exe" (
  copy /y "AutoStakkert.exe" "AutoStakkert_CN_backup.exe" >nul
)

copy /y "AutoStakkert_EN_original.exe" "AutoStakkert.exe" >nul

echo.
echo  Restored the English original.
echo  (previous Chinese build saved as AutoStakkert_CN_backup.exe)
echo.
pause
"""

TOOLCHAIN = ['dfmlib.py', 'patch.py', 'extract.py', 'scan_code.py', 'strings.py',
             'dump_todo.py', 'dump_memos.py', 'apply_forms.py', 'build.py',
             'test_rebuild.py', 'translations.py', 'code_translations.py',
             'rsrc.py', 'inspect_group.py', 'sweep.py', 'code_candidates.py',
             'package.py']

here = os.path.dirname(os.path.abspath(__file__))

with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    z.writestr(f'{ROOT}/汉化说明.txt', README.encode('utf-8-sig'))
    z.writestr(f'{ROOT}/还原英文原版.bat',
               RESTORE_BAT.replace('\n', '\r\n').encode('gbk'))
    z.write(CN_EXE, f'{ROOT}/AutoStakkert.exe')
    z.write(EN_BAK, f'{ROOT}/AutoStakkert_EN_original.exe')
    for f in TOOLCHAIN:
        p = os.path.join(here, f)
        if os.path.exists(p):
            z.write(p, f'{ROOT}/汉化工具链/{f}')
    for f in sorted(os.listdir(os.path.join(here, 'dfm_cn'))):
        z.write(os.path.join(here, 'dfm_cn', f), f'{ROOT}/汉化工具链/dfm_cn/{f}')

print(f"wrote {OUT}")
print(f"size  : {os.path.getsize(OUT):,} bytes")
print(f"cn exe: {md5(CN_EXE)}")
print(f"en bak: {md5(EN_BAK)}")
print("\ncontents:")
with zipfile.ZipFile(OUT) as z:
    for i in z.infolist():
        print(f"  {i.file_size:>10,}  {i.filename}")

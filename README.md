# AutoStakkert! 4.0.13 (x64) 汉化工具链

针对 **AutoStakkert! 4.0.13 (x64)**（Delphi x64 VCL 应用）的纯 Python 无损汉化工具链，包含：
- **DFM 二进制表单解析与重建**（6 个表单，448 条界面文本 + `Font.Charset` 调整为 `GB2312_CHARSET`）
- **代码段 UTF-16 字面量等长替换**（241 条运行时展示文本，严格保持字节长度不变以不动代码偏移）
- **PE `.rsrc` 资源节区重建**

## 界面对比

| 英文原版 | 汉化效果 |
|---|---|
| ![英文原版](docs/images/compare_en.png) | ![汉化效果](docs/images/compare_cn.png) |

## 目录结构

- `dfmlib.py` / `dfm.py`：Delphi 二进制 DFM (`TPF0`) 解析、序列化与翻译替换
- `patch.py`：PE `.rsrc` 节区解析与重建
- `scan_code.py` / `code_candidates.py` / `code_translations.py`：代码段 UTF-16 字面量扫描与翻译映射
- `apply_forms.py` / `translations.py`：DFM 表单翻译映射与应用
- `build.py`：一键构建汉化版 `AutoStakkert_cn.exe`
- `package.py`：打包分发压缩包
- `dfm/` / `dfm_cn/`：提取的英文原始 DFM 与汉化后 DFM
- `docs/技术笔记.md`：Delphi DFM/PE 格式逆向实测与关键踩坑记录

## 使用方法

仓库不包含第三方原版或修改版可执行文件。构建前请将英文原版 `AutoStakkert.exe` 复制为 `AutoStakkert_EN_original.exe.bak` 放在本目录，或通过环境变量指定路径：

```bash
# 指定英文原版路径（重要：scan_code.py / build.py 必须读取英文原版）
set AS4_EN_EXE=path\to\AutoStakkert_EN_original.exe.bak
set AS4_EXE=path\to\AutoStakkert.exe

python build.py
```

## 注意事项

1. **必须基于英文原版扫描与构建**：切勿对已汉化过的 exe 再次运行 `scan_code.py`。
2. **单英文单词字面量不要翻译**（如 `Width` / `Height` / `Close` / `StartIndex`），它们可能兼作 RTTI 属性名。
3. 详细技术细节与踩坑见 [技术笔记](docs/技术笔记.md)。

# -*- coding: utf-8 -*-
"""Translations for runtime string literals baked into the executable.

Constraint: each replacement must have at most as many UTF-16 code units as
the original, because the literal lives inline in the code/data section and
its byte footprint cannot grow without moving code. The patcher writes a new
length prefix and zero-fills the tail, so trailing padding is never visible.
"""

CT = {
    # --- status / progress ---
    'Allocating essential memory..': '正在分配必要内存..',
    'Allocating essential memory...': '正在分配必要内存...',
    '  Allocated essential memory!': '  已分配必要内存！',
    'Creating Master Stack..': '正在创建主叠加..',
    'The frames are now sorted by quality': '各帧现已按质量排序',
    'Processing was cancelled': '处理已取消',
    'Done! Click for new reference': '完成！点击设置新参考',
    'Done! Reference Rectangle Set': '完成！参考矩形已设置',
    'Pruning alignment points: ': '正在精简对齐点：',
    'Limit activated from quality graph!': '已从质量图启用限制！',
    'No limit set, limit disabled!': '未设置限制，限制已禁用！',

    # --- errors ---
    'Could not allocate essential memory!': '无法分配必要内存！',
    '  Critical Error: Could not allocate essential memory!': '  严重错误：无法分配必要内存！',
    'Could not allocate essential memory MAPStackingThreads2!':
        '无法分配必要内存 MAPStackingThreads2！',
    'Oops, error reading SER header': '糟糕，读取 SER 文件头出错',
    'Oops, there are no valid alignment points left!': '糟糕，已经没有有效的对齐点了！',
    ' There are no valid alignment points left!': ' 已经没有有效的对齐点了！',
    "Don't be silly, I need an alignmentpoint please!": '别闹，我需要一个对齐点！',
    'Invalid ZStream operation!': '无效的 ZStream 操作！',
    'Failed loading DIB': '加载 DIB 失败',
    'Failed saving file as FITS': '保存为 FITS 失败',
    'Failed to decode MJPG frame': 'MJPG 帧解码失败',
    'No valid files dropped!': '没有拖入有效文件！',
    'No rgb channels avail.': '没有可用的 RGB 通道。',
    'Frame View - no open files': '帧查看 - 没有打开的文件',
    'Sorry, there are no frames to export! ': '抱歉，没有可导出的帧！',
    'DS Not implemented!!! STOP THIS MADNESS': '双次叠加尚未实现！！！别闹了',
    'Quality Graph - All frames were rejected': '质量图 - 所有帧都被拒绝了',
    'Running low on memory before Aligning...': '对齐前内存不足...',
    'Try cropping the image size more!': '试着把图像尺寸裁得更小一些！',
    'RGB not supported for DAT frame': 'DAT 帧不支持 RGB',
    'Unsupported SER PixelDepth: ': '不支持的 SER 位深：',
    'We did our best; we tried to free as much memory as possible..':
        '我们已经尽力了，尽可能释放了内存..',
    'That is a weird one. Contact author with code 103': '这个有点奇怪。请联系作者，代码 103',
    'Invalid super index. Cannot read this file! (Contact author with code 101)':
        '无效的 super 索引，无法读取该文件！（请联系作者，代码 101）',
    'Invalid super index. Cannot read this file! (Contact author with code 103':
        '无效的 super 索引，无法读取该文件！（请联系作者，代码 103',
    'Image width/height inconsistent! Only images with same dimensions should be opened!':
        '图像宽高不一致！只能打开尺寸相同的图像！',
    'Error, Your CPU does not appear to support SSE2 instructions! SSE2 instructions are required, and the program will likely crash! ':
        '错误：您的 CPU 似乎不支持 SSE2 指令！本程序需要 SSE2，很可能会崩溃！ ',
    'Unsupported SER ColorID, expected MONO, or (RAW) RGB, but found some weird YMC stuff that I have not yet bothered to implement ':
        '不支持的 SER 颜色 ID，期望 MONO 或 (RAW) RGB，但遇到了作者尚未实现的奇怪 YMC 格式 ',
    'This particular fit format is not supported yet. If you want files like these to be supported, www.astrokraai.nl/contact.php ':
        '尚不支持这种 FIT 格式。如需支持此类文件，请联系 www.astrokraai.nl/contact.php ',
    '. AS! can only open uncompressed AVI or SER files, use PIPP for example to transform the file into something AS! can read!':
        '. AS! 只能打开未压缩的 AVI 或 SER 文件，可先用 PIPP 等工具转换成 AS! 能读的格式！',

    # --- hints / guidance ---
    'Use [Ctrl] + click to add files to your selection.':
        '按住 [Ctrl] 点击可将文件加入所选。',
    'Use [Shift] + left click to load a selection of files in AS!.':
        '按住 [Shift] 左键点击可在 AS! 中载入一批文件。',
    'Use the [up] and [down] keys to switch to a different file.':
        '使用 [上] [下] 方向键切换文件。',
    'Hint: Click once in the list below to directly open a single file.':
        '提示：在下方列表中点一下即可直接打开单个文件。',
    'The selected files (marked with x) are directly available for processing in the main window.':
        '选中的文件（标有 x）可直接在主窗口中处理。',
    'Make sure to process only very similar files in one batch for the best results!':
        '为获得最佳效果，一批只处理非常相似的文件！',
    'Analysis will apply surface alignment, and afterwards restore the used APs':
        '分析将应用表面对齐，之后会恢复所用的对齐点',
    'Usually a good idea to analyze the recording before processing':
        '处理前先分析一下录像通常是个好主意',
    'APs will be reset during batch processing': '批处理时对齐点会被重置',
    'APs will NOT be reset during batch processing, Clear all APs first':
        '批处理时对齐点不会重置，请先清空所有对齐点',
    '  skipped processing, no APs!': '  已跳过处理，没有对齐点！',
    'Click in image to add square AP': '在图像中点击以添加方形对齐点',
    'Click Bottom Right': '点击右下角',
    'Click Top Left': '点击左上角',

    # --- threads / memory ---
    'The thread pool is currently busy, you need to wait until you can reset the jobs.':
        '线程池当前正忙，请等待后再重置任务。',
    'The thread pool is currently suspended, you need to resume it first.':
        '线程池当前已挂起，请先恢复它。',
    '    Aborting memory-allocation, switching to low memory mode. ':
        '    放弃内存分配，切换到低内存模式。',
    '    Ratio is below threshold 0.4, not worth trying to buffer the images.':
        '    比率低于阈值 0.4，不值得尝试缓存这些图像。',
    'Trying to clear memory from BuildSharpnessMapForEachAP':
        '正在从 BuildSharpnessMapForEachAP 清理内存',
    '  Trying to clear memory from MAPStackingThreads2':
        '  正在从 MAPStackingThreads2 清理内存',
    'SPMS: Hopefully enough memory is cleared... ': 'SPMS：希望已清理出足够的内存... ',
    'SPMS: Clearing memory in 1 out of sectors ': 'SPMS：正在清理内存，1 / 共 ',
    ' sectors. Force free contrast: ': ' 个扇区。强制释放对比度： ',
    '   Probably not enough memory, ( expect ': '   内存可能不足，（预计需要 ',
    'MB extra) solving potential memory shortage': 'MB 额外内存）以解决潜在内存不足',
    ' MB used/available)': ' MB 已用/可用）',
    '    Memory available for ': '    可用内存：',

    # --- send-to integration ---
    'Attempting to send file to Photoshop': '正在尝试发送文件到 Photoshop',
    'Attempting to send file to Registax': '正在尝试发送文件到 Registax',
    'Attempting to send file to WaveSharp': '正在尝试发送文件到 WaveSharp',
    'DeTeCt impact detection software found! Click for settings.':
        '已找到 DeTeCt 撞击检测软件！点击进行设置。',
    'Click to open settings to locate DeTeCt impact detection software!':
        '点击打开设置，指定 DeTeCt 撞击检测软件的位置！',
    'Post Stack To Anything': '叠加后发送到',
    'Pre Stack To Anything': '叠加前发送到',

    # --- CPU / quality status readouts ---
    'Your CPU supports SSE2 instructions to speed things up!':
        '您的 CPU 支持 SSE2 指令，可以加速处理！',
    'Your CPU supports AVX2 instructions to speed things up a bit more!':
        '您的 CPU 支持 AVX2 指令，可以再快一些！',
    'Very high SNR data': '极高信噪比数据',
    'Low SNR data': '低信噪比数据',
    'Standard frame order': '标准帧顺序',
    'bayer rggb pattern': 'bayer rggb 排列',
    'bayer bggr pattern': 'bayer bggr 排列',
    'bayer grbg pattern': 'bayer grbg 排列',
    'bayer gbrg pattern': 'bayer gbrg 排列',
    'image stabilization anchor': '图像稳定锚点',
    'buffering (low memory)': '缓存中（内存不足）',
    'Retrying with improved tracking. Tracking was lost ':
        '正在用改进追踪重试。追踪丢失 ',

    # --- file / session ---
    'AutoStakkert! Lucky Imaging software - machine- and human-readable session file':
        'AutoStakkert! 幸运成像软件 - 机器与人类可读的会话文件',
    '   Session file written on ': '   会话文件写入于 ',
    'Force RGB output (3 channel. Only for TIF/PNG)': '强制 RGB 输出（3 通道，仅限 TIF/PNG）',
    'Automatic RGB/Grayscale output (either 1 or 3 channels)':
        '自动 RGB/灰度输出（1 或 3 通道）',
    'Automatic FFmpeg options': '自动 FFmpeg 选项',
    'Manual FFmpeg options ': '手动 FFmpeg 选项 ',
    'Open matching master dark frame': '打开匹配的主暗场',
    'Open matching master flat frame': '打开匹配的主平场',
    'Open matching dead pixel map': '打开匹配的坏点图',
    'Portable Network Graphics': '便携式网络图形 (PNG)',
    'AS!3 session state|*.as3': 'AS!3 会话状态|*.as3',
    'AS!3 Session|*.as3': 'AS!3 会话|*.as3',
    'you can also look at session files (as3), but these can not be batch processed.':
        '你也可以查看会话文件 (as3)，但它们不能批处理。',
    'Image data will be processed as ': '图像数据将按以下方式处理 ',

    # --- command line / log lines (leading space is part of the string) ---
    ' command line processing mode activated': ' 命令行：处理模式已激活',
    ' command line do not show interface': ' 命令行：不显示界面',
    ' command line exit when done': ' 命令行：完成后退出',
    ' command line place ap in grid': ' 命令行：按网格放置对齐点',
    ' command line surface automatic anchor': ' 命令行：表面自动锚点',

    # --- process priority readouts ---
    ' above normal process priority': ' 高于正常进程优先级',
    ' below normal process priority': ' 低于正常进程优先级',
    ' normal process priority': ' 正常进程优先级',
    ' idle process priority': ' 空闲进程优先级',
    ' monitoring mode activated, lowered priority class from below normal to idle':
        ' 已启用监控模式，进程优先级从低于正常降为空闲',
    ' monitoring no raw activated, lowered priority class from below normal to idle':
        ' 已启用监控（无原始数据），进程优先级降为空闲',

    # --- selection counts (fragments, concatenated with a filename) ---
    ' file is selected for processing': ' 个文件已选择，等待处理',
    ' files are selected': ' 个文件已选择',
    ' files are selected for batch processing': ' 个文件已选择用于批处理',
    ' files in queue': ' 个文件在队列中',
    ' finished processing container ': ' 已完成处理容器 ',
    ' frames out of ': ' 帧 / 共 ',
    'Length of selected frame list ': '所选帧列表长度 ',
    'Length of selected frame list < # frames)': '所选帧列表长度 < 帧数）',
    'Oops, Sharpness map can not be made for AP: ': '糟糕，无法为该对齐点生成锐度图：',
}

# --- second pass: status bar, log and remaining visible labels ---
CT.update({
    'Mem. usage ': '内存占用 ',
    '(used ': '（已用 ',
    ' GB, available ': ' GB，可用 ',
    'adaptive buffering': '自适应缓存',
    'no buffering': '无缓存',
    'Threads ': '线程 ',

    '  Current file:': '  当前文件：',
    '  Current file: ': '  当前文件：',
    '  Median quality ': '  帧质量中位数 ',
    '  Stack quality': '  叠加质量',
    '  Stack quality ': '  叠加质量 ',
    'Alignment Points': '对齐点',
    'Alignment Points ': '对齐点 ',
    'Disabled Frames': '禁用帧',
    'Disabled Frames ': '禁用帧 ',
    'Discarding worst ': '正在丢弃最差 ',
    'Frame View': '帧查看',
    'Quality Graph': '质量图',
    'Surface Stabilization': '表面稳定',
    'Surface Stabilization ': '表面稳定 ',
    'Planet Stabilization': '行星稳定',
    'Normal range': '常规范围',

    ' recordings open': ' 个录像已打开',
    '0 recordings open': '0 个录像已打开',
    '1 recording open': '1 个录像已打开',
    ' files selected': ' 个文件已选中',
    ' frames. Ratio: ': ' 帧。比率： ',
    '2) Analyse (Session)': '2) 分析 (会话)',
    ' (click to switch viewing mode)': ' （点击切换查看模式）',
    '( ctrl+click to set )': '（Ctrl+点击设置）',
    '% of frames': '% 的帧',

    'Limit activated!': '限制已启用！',
    'Limit disabled!': '限制已禁用！',
    'Processing Cancelled!': '处理已取消！',
    'Processing completed': '处理完成',
    'Processing started': '处理已开始',
    'Recording expanded!': '录像已扩展！',
    'Sorting Frames...': '正在排序帧...',
    'Reading session: ': '正在读取会话：',
    'Working directory: ': '工作目录：',
    'Running Detect ': '正在运行 Detect ',
    'Done, output written: ': '完成，输出写入：',
    'Done  alignment points:   ': '完成  对齐点：   ',
    'AS! execution halted. ': 'AS! 执行已中止。',
    'It is not all ok!': '并不是一切正常！',
    'Assertion failure': '断言失败',
    'System Information': '系统信息',
    'Frames captured=': '采集帧数=',
    'Sensor temperature=': '传感器温度=',
    'Start(UT)=': '开始(UT)=',
    'date modified': '修改日期',
    'Save Frame': '保存帧',
    'Save Stack': '保存叠加',
    'Layout File': '布局文件',
    'Default theme': '默认主题',
    'VCL Style': 'VCL 样式',
    'Sigma Cl. 1': 'Sigma 裁剪 1',
    'Sigma Cl. 2': 'Sigma 裁剪 2',

    'Could not open file ': '无法打开文件 ',
    'failed opening file ': '打开文件失败 ',
    'Failed writing settings file: ': '写入设置文件失败：',
    'could not create output directory: ': '无法创建输出目录：',
    'File format not supported (': '不支持的文件格式（',
    'Contact author with this message: ': '请把此消息发给作者：',
    'Check alignment anchor, tracking was lost ': '请检查对齐锚点，追踪已丢失 ',
    'Check Limit. The start frame (': '请检查限制。起始帧（',
    'Cannot find DAT frame ': '找不到 DAT 帧 ',
    'Cannot find SER frame ': '找不到 SER 帧 ',
    'Invalid biBitCount: ': '无效的 biBitCount：',
    'Invalid codec ': '无效的编码 ',

    'file error (-1)': '文件错误 (-1)',
    'stream error (-2)': '流错误 (-2)',
    'data error (-3)': '数据错误 (-3)',
    'insufficient memory (-4)': '内存不足 (-4)',
    'buffer error (-5)': '缓冲区错误 (-5)',
    'incompatible version (-6)': '版本不兼容 (-6)',
    'need dictionary (2)': '需要字典 (2)',
    'stream end (1)': '流结束 (1)',
})

# --- third pass: literals that embed CR/LF and short runtime fragments ---
CT.update({
    'Click in image\r\nto add an\r\nalignment point':
        '在图像中点击\r\n添加一个\r\n对齐点',
    'Draw in image\r\nto add single\r\nalignment point':
        '在图像中拖拽\r\n添加单个\r\n对齐点',
    'The directory :\n\r': '目录：\n\r',
    ' APs': ' 对齐点',
    'num frames': '帧数',
    ', frames: ': '，帧数：',
    ' < # frames ': ' < 帧数 ',
    'The file "': '文件 "',
    'Image files|': '图像文件|',
    '|Image files|': '|图像文件|',
    ' files': ' 个文件',
    '  file': '  文件',
    ' file ': ' 文件 ',
    'file ': '文件 ',
    'Range ': '范围 ',
    ' bit': ' 位',
    # runtime overwrites btnAnalyze with this literal, clobbering the DFM caption
    '2) Analyse': '2) 分析',
})

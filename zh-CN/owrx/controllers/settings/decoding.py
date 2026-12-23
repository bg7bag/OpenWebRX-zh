from owrx.controllers.settings import SettingsFormController, SettingsBreadcrumb
from owrx.form.section import Section
from owrx.form.input import CheckboxInput, NumberInput, DropdownInput, Js8ProfileCheckboxInput, MultiCheckboxInput, Option, TextInput, AgcInput, LoraBandwidthInput
from owrx.form.input.dab import DabOutputRateValues
from owrx.form.input.wfm import WfmTauValues
from owrx.form.input.wsjt import Q65ModeMatrix, WsjtDecodingDepthsInput
from owrx.form.input.converter import OptionalConverter
from owrx.form.input.validator import RangeValidator, UrlValidator
from owrx.wsjt import Fst4Profile, Fst4wProfile
from owrx.breadcrumb import Breadcrumb, BreadcrumbItem


class DecodingSettingsController(SettingsFormController):
    def getTitle(self):
        return '解调与解码'

    def get_breadcrumb(self) -> Breadcrumb:
        return SettingsBreadcrumb().append(BreadcrumbItem('解调与解码', "settings/decoding"))

    def getSections(self):
        return [
            Section(
                '其他',
                NumberInput(
                    "squelch_auto_margin",
                    '自动静噪门限',
                    infotext='使用自动静噪时加到当前信号电平上的偏移量',
                    append="dB",
                ),
                NumberInput(
                    "digimodes_fft_size",
                    '二级 FFT 大小',
                    infotext='数字模式下二级瀑布图的分辨率',
                    append='频点'
                ),
                AgcInput(
                    "ssb_agc_profile",
                    'SSB AGC 配置方案',
                    infotext='用于 LSB、USB 和 CW 模拟模式的 AGC 配置方案',
                ),
                AgcInput(
                    "am_agc_profile",
                    'AM AGC 配置方案',
                    infotext='用于 AM 和 SAM 模拟模式的 AGC 配置方案',
                ),
                AgcInput(
                    "nfm_agc_profile",
                    'NFM AGC 配置方案',
                    infotext='用于 NFM 模拟模式的 AGC 配置方案',
                ),
                DropdownInput(
                    "dab_output_rate",
                    'DAB 音频采样率',
                    DabOutputRateValues,
                    infotext='您当地的 DAB 电台可能使用不同的音频采样率',
                ),
                DropdownInput(
                    "wfm_deemphasis_tau",
                    'WFM（调频广播）去加重 Tau 设置',
                    WfmTauValues,
                    infotext='请参阅 <a href="https://en.wikipedia.org/wiki/FM_broadcasting#Pre-emphasis_and_de-emphasis"'
                    + ' target="_blank">这篇维基百科文章</a>。',
                ),
                CheckboxInput(
                    "wfm_rds_rbds",
                    '解码 WFM 广播中美国专用的 RBDS 信息',
                ),
                CheckboxInput(
                    "cw_showcw",
                    '解码 CW 时显示 CW 电码（点 / 划）',
                ),
                CheckboxInput(
                    "dsc_show_errors",
                    '解码 DSC 时显示不完整的消息',
                ),
                CheckboxInput(
                    "ism_report_levels",
                    '上报 ISM 信号电平（RSSI/SNR）',
                ),
                CheckboxInput(
                    "sstv_prefer_scottie_dx",
                    '将 SSTV 模式 63 视为 ScottieDX，而非 SC2-120',
                ),
            ),
            Section(
                '数字语音',
                TextInput(
                    "digital_voice_codecserver",
                    'codecserver 地址',
                    infotext='远程 codecserver 实例的地址（名称[:端口]）。留空则使用本地'
                    + " codecserver",
                    converter=OptionalConverter(),
                ),
                CheckboxInput(
                    "digital_voice_dmr_id_lookup",
                    '启用在 <a href="https://www.radioid.net/" target="_blank">'
                    + 'radioid</a> 数据库中查询 ID，以显示呼号和名称',
                ),
                CheckboxInput(
                    "digital_voice_nxdn_id_lookup",
                    '启用在 <a href="https://www.radioid.net/" target="_blank">'
                    + 'radioid</a> 数据库中查询 ID，以显示呼号和名称',
                ),
            ),
            Section(
                '后台音频录制',
                NumberInput(
                    "rec_squelch",
                    '录制静噪电平',
                    validator=RangeValidator(0, 70),
                    infotext='触发录制的信噪比（SNR）',
                    append="dB",
                ),
                NumberInput(
                    "rec_hang_time",
                    '录制静噪保持时间',
                    validator=RangeValidator(0, 15000),
                    infotext='信号消失后继续录制的时间',
                    append="ms",
                ),
                CheckboxInput(
                    "rec_produce_silence",
                    '无信号时录制静音',
                ),
            ),
            Section(
                '语音转文字',
                TextInput(
                    "speech_url",
                    'Whisper 转写服务器',
                    infotext='用于发送音频以转写为文字的服务器 URL',
                    validator=UrlValidator(),
                ),
                NumberInput(
                    "speech_squelch",
                    '转写静噪电平',
                    validator=RangeValidator(0, 70),
                    infotext='触发转写的信噪比（SNR）',
                    append="dB",
                ),
                NumberInput(
                    "speech_hang_time",
                    '转写静噪保持时间',
                    validator=RangeValidator(0, 15000),
                    infotext='信号消失后继续转写的时间',
                    append="ms",
                ),
            ),
            Section(
                '航空器消息',
                NumberInput(
                    "adsb_ttl",
                    'ADSB 和 UAT 报告过期时间',
                    validator=RangeValidator(30, 100000),
                    append="s",
                ),
                NumberInput(
                    "hfdl_ttl",
                    'HFDL 报告过期时间',
                    validator=RangeValidator(30, 100000),
                    append="s",
                ),
                NumberInput(
                    "vdl2_ttl",
                    'VDL2 报告过期时间',
                    validator=RangeValidator(30, 100000),
                    append="s",
                ),
                CheckboxInput(
                    "vdl2_ignore_acks",
                    '过滤 VDL2 确认消息',
                ),
                NumberInput(
                    "acars_ttl",
                    'ACARS 报告过期时间',
                    validator=RangeValidator(30, 100000),
                    append="s",
                ),
                CheckboxInput(
                    "acars_ignore_acks",
                    '过滤 ACARS 确认消息',
                ),
            ),
            Section(
                'LoRa 消息',
                LoraBandwidthInput(
                    "lorawan_bw",
                    'LoRa WAN 带宽',
                ),
                LoraBandwidthInput(
                    "meshtastic_bw",
                    'Meshtastic 带宽',
                ),
                LoraBandwidthInput(
                    "meshcore_bw",
                    'MeshCore 带宽',
                ),
                LoraBandwidthInput(
                    "meshcom_bw",
                    'MeshCom 带宽',
                ),
            ),
            Section(
                '寻呼消息',
                DropdownInput(
                    "paging_charset",
                    '消息字符集',
                    options=[
                        Option("US", '英语（美国）'),
                        Option("FR", '法语'),
                        Option("DE", '德语'),
                        Option("SE", '瑞典语'),
                        Option("SI", '斯洛文尼亚语'),
                    ],
                ),
                CheckboxInput(
                    "paging_filter",
                    '过滤空的、纯数字的或无法读取的寻呼机消息',
                ),
            ),
            Section(
                '传真传输',
                NumberInput(
                    "fax_lpm",
                    '传输速度',
                    validator=RangeValidator(30, 480),
                    append="lpm",
                ),
                NumberInput(
                    "fax_min_length",
                    '最小页长',
                    validator=RangeValidator(50, 450),
                    append='行',
                ),
                NumberInput(
                    "fax_max_length",
                    '最大页长',
                    validator=RangeValidator(500, 10000),
                    append='行',
                ),
                CheckboxInput("fax_postprocess", '对接收的图像进行后处理以降低噪声'),
                CheckboxInput("fax_color", '接收彩色图像'),
                CheckboxInput("fax_am", '使用调幅'),
            ),
            Section(
                '图像压缩',
                CheckboxInput("image_compress", '压缩最终图像以节省空间。'),
                DropdownInput(
                    "image_compress_level",
                    'PNG 压缩级别',
                    options=[
                        Option("0", '(0) 无压缩 - 处理最快，文件最大。'),
                        Option("1", '(1) 最小压缩 - 非常快，文件略小。'),
                        Option("2", '(2) 低压缩 - 快，体积有所减小。'),
                        Option("3", '(3) 适度压缩 - 速度与体积平衡较好。'),
                        Option("4", '(4) 中等压缩 - 开始明显减小文件体积。'),
                        Option("5", '(5) 均衡压缩 - 文件体积与性能合理。'),
                        Option("6", '(6) 良好压缩 - 比默认慢，文件体积更好。'),
                        Option("7", '(7) 高压缩 - 文件小得多，编码较慢。'),
                        Option("8", '(8) 极高压缩 - 慢，文件减小效果极佳。'),
                        Option("9", '(9) 最大压缩 - 文件最小，处理最慢。')
                    ]
                ),
                DropdownInput(
                    "image_compress_filter",
                    'PNG 压缩滤波器',
                    options=[
                        Option("0", '(0) 无 - 不滤波，最适合低熵图像。'),
                        Option("1", '(1) Sub - 基于与左侧像素的差值滤波。'),
                        Option("2", '(2) Up - 基于与上方像素的差值滤波。'),
                        Option("3", '(3) Average - 左侧与上方像素的平均值，通用性好。'),
                        Option("4", '(4) Paeth - 用周围像素的线性函数预测。'),
                        Option("5", '(5) Adaptive - 自动为每行选择最佳滤波器（许多工具的默认设置）。')
                    ]
                ),
                CheckboxInput("image_quantize", '量化最终 PNG 图像以节省空间。'),
                DropdownInput(
                    "image_quantize_colors",
                    '调色板颜色数',
                    options=[
                        Option("256", '(256) 高保真 - 损失最小，文件大，最能保留细节。'),
                        Option("128", '(128) 质量好 - 接近原图，文件体积适中。'),
                        Option("64",  '(64) 均衡 - 视觉上与原图相似，体积明显减小。'),
                        Option("32",  '(32) 紧凑 - 渐变有所损失，质量仍不错。'),
                        Option("16",  '(16) 少色 - 伪影明显，文件大幅减小。'),
                        Option("8",   '(8) 极少 - 色调分离效果，文件非常小。'),
                        Option("4",   '(4) 风格化 - 极端量化，可见伪影明显。')
                    ]
                )
            ),
            Section(
                'WSJT 解码器',
                NumberInput("decoding_queue_workers", '解码工作进程数'),
                NumberInput("decoding_queue_length", '解码任务队列的最大长度'),
                NumberInput(
                    "wsjt_decoding_depth",
                    'WSJT 默认解码深度',
                    infotext='解码深度越高，结果越多，但也会占用更多 CPU',
                ),
                WsjtDecodingDepthsInput(
                    "wsjt_decoding_depths",
                    '各模式解码深度',
                ),
                NumberInput(
                    "js8_decoding_depth",
                    'Js8Call 解码深度',
                    infotext='解码深度越高，结果越多，但也会占用更多 CPU',
                ),
                Js8ProfileCheckboxInput("js8_enabled_profiles", 'Js8Call 已启用的模式'),
                MultiCheckboxInput(
                    "fst4_enabled_intervals",
                    '已启用的 FST4 间隔',
                    [Option(v, "{}s".format(v)) for v in Fst4Profile.availableIntervals],
                ),
                MultiCheckboxInput(
                    "fst4w_enabled_intervals",
                    '已启用的 FST4W 间隔',
                    [Option(v, "{}s".format(v)) for v in Fst4wProfile.availableIntervals],
                ),
                Q65ModeMatrix("q65_enabled_combinations", '已启用的 Q65 模式组合'),
            ),
        ]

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
        return '解調與解碼'

    def get_breadcrumb(self) -> Breadcrumb:
        return SettingsBreadcrumb().append(BreadcrumbItem('解調與解碼', "settings/decoding"))

    def getSections(self):
        return [
            Section(
                '其他',
                NumberInput(
                    "squelch_auto_margin",
                    '自動靜噪門限',
                    infotext='使用自動靜噪時加到當前信號電平上的偏移量',
                    append="dB",
                ),
                NumberInput(
                    "digimodes_fft_size",
                    '二級 FFT 大小',
                    infotext='數字模式下二級瀑布圖的解析度',
                    append='頻點'
                ),
                AgcInput(
                    "ssb_agc_profile",
                    'SSB AGC 配置方案',
                    infotext='用於 LSB、USB 和 CW 模擬模式的 AGC 配置方案',
                ),
                AgcInput(
                    "am_agc_profile",
                    'AM AGC 配置方案',
                    infotext='用於 AM 和 SAM 模擬模式的 AGC 配置方案',
                ),
                AgcInput(
                    "nfm_agc_profile",
                    'NFM AGC 配置方案',
                    infotext='用於 NFM 模擬模式的 AGC 配置方案',
                ),
                DropdownInput(
                    "dab_output_rate",
                    'DAB 音頻採樣率',
                    DabOutputRateValues,
                    infotext='您當地的 DAB 電臺可能使用不同的音頻採樣率',
                ),
                DropdownInput(
                    "wfm_deemphasis_tau",
                    'WFM（調頻廣播）去加重 Tau 設置',
                    WfmTauValues,
                    infotext='請參閱 <a href="https://en.wikipedia.org/wiki/FM_broadcasting#Pre-emphasis_and_de-emphasis"'
                    + ' target="_blank">這篇維基百科文章</a>。',
                ),
                CheckboxInput(
                    "wfm_rds_rbds",
                    '解碼 WFM 廣播中美國專用的 RBDS 信息',
                ),
                CheckboxInput(
                    "cw_showcw",
                    '解碼 CW 時顯示 CW 電碼（點 / 劃）',
                ),
                CheckboxInput(
                    "dsc_show_errors",
                    '解碼 DSC 時顯示不完整的消息',
                ),
                CheckboxInput(
                    "ism_report_levels",
                    '上報 ISM 信號電平（RSSI/SNR）',
                ),
                CheckboxInput(
                    "sstv_prefer_scottie_dx",
                    '將 SSTV 模式 63 視為 ScottieDX，而非 SC2-120',
                ),
            ),
            Section(
                '數字語音',
                TextInput(
                    "digital_voice_codecserver",
                    'codecserver 地址',
                    infotext='遠程 codecserver 實例的地址（名稱[:埠]）。留空則使用本地'
                    + " codecserver",
                    converter=OptionalConverter(),
                ),
                CheckboxInput(
                    "digital_voice_dmr_id_lookup",
                    '啟用在 <a href="https://www.radioid.net/" target="_blank">'
                    + 'radioid</a> 資料庫中查詢 ID，以顯示呼號和名稱',
                ),
                CheckboxInput(
                    "digital_voice_nxdn_id_lookup",
                    '啟用在 <a href="https://www.radioid.net/" target="_blank">'
                    + 'radioid</a> 資料庫中查詢 ID，以顯示呼號和名稱',
                ),
            ),
            Section(
                '後臺音頻錄製',
                NumberInput(
                    "rec_squelch",
                    '錄製靜噪電平',
                    validator=RangeValidator(0, 70),
                    infotext='觸發錄製的信噪比（SNR）',
                    append="dB",
                ),
                NumberInput(
                    "rec_hang_time",
                    '錄製靜噪保持時間',
                    validator=RangeValidator(0, 15000),
                    infotext='信號消失後繼續錄製的時間',
                    append="ms",
                ),
                CheckboxInput(
                    "rec_produce_silence",
                    '無信號時錄製靜音',
                ),
            ),
            Section(
                '語音轉文字',
                TextInput(
                    "speech_url",
                    'Whisper 轉寫伺服器',
                    infotext='用於發送音頻以轉寫為文字的伺服器 URL',
                    validator=UrlValidator(),
                ),
                NumberInput(
                    "speech_squelch",
                    '轉寫靜噪電平',
                    validator=RangeValidator(0, 70),
                    infotext='觸發轉寫的信噪比（SNR）',
                    append="dB",
                ),
                NumberInput(
                    "speech_hang_time",
                    '轉寫靜噪保持時間',
                    validator=RangeValidator(0, 15000),
                    infotext='信號消失後繼續轉寫的時間',
                    append="ms",
                ),
            ),
            Section(
                '航空器消息',
                NumberInput(
                    "adsb_ttl",
                    'ADSB 和 UAT 報告過期時間',
                    validator=RangeValidator(30, 100000),
                    append="s",
                ),
                NumberInput(
                    "hfdl_ttl",
                    'HFDL 報告過期時間',
                    validator=RangeValidator(30, 100000),
                    append="s",
                ),
                NumberInput(
                    "vdl2_ttl",
                    'VDL2 報告過期時間',
                    validator=RangeValidator(30, 100000),
                    append="s",
                ),
                CheckboxInput(
                    "vdl2_ignore_acks",
                    '過濾 VDL2 確認消息',
                ),
                NumberInput(
                    "acars_ttl",
                    'ACARS 報告過期時間',
                    validator=RangeValidator(30, 100000),
                    append="s",
                ),
                CheckboxInput(
                    "acars_ignore_acks",
                    '過濾 ACARS 確認消息',
                ),
            ),
            Section(
                'LoRa 消息',
                LoraBandwidthInput(
                    "lorawan_bw",
                    'LoRa WAN 帶寬',
                ),
                LoraBandwidthInput(
                    "meshtastic_bw",
                    'Meshtastic 帶寬',
                ),
                LoraBandwidthInput(
                    "meshcore_bw",
                    'MeshCore 帶寬',
                ),
                LoraBandwidthInput(
                    "meshcom_bw",
                    'MeshCom 帶寬',
                ),
            ),
            Section(
                '尋呼消息',
                DropdownInput(
                    "paging_charset",
                    '消息字符集',
                    options=[
                        Option("US", '英語（美國）'),
                        Option("FR", '法語'),
                        Option("DE", '德語'),
                        Option("SE", '瑞典語'),
                        Option("SI", '斯洛維尼亞語'),
                    ],
                ),
                CheckboxInput(
                    "paging_filter",
                    '過濾空的、純數字的或無法讀取的尋呼機消息',
                ),
            ),
            Section(
                '傳真傳輸',
                NumberInput(
                    "fax_lpm",
                    '傳輸速度',
                    validator=RangeValidator(30, 480),
                    append="lpm",
                ),
                NumberInput(
                    "fax_min_length",
                    '最小頁長',
                    validator=RangeValidator(50, 450),
                    append='行',
                ),
                NumberInput(
                    "fax_max_length",
                    '最大頁長',
                    validator=RangeValidator(500, 10000),
                    append='行',
                ),
                CheckboxInput("fax_postprocess", '對接收的圖像進行後處理以降低噪聲'),
                CheckboxInput("fax_color", '接收彩色圖像'),
                CheckboxInput("fax_am", '使用調幅'),
            ),
            Section(
                '圖像壓縮',
                CheckboxInput("image_compress", '壓縮最終圖像以節省空間。'),
                DropdownInput(
                    "image_compress_level",
                    'PNG 壓縮級別',
                    options=[
                        Option("0", '(0) 無壓縮 - 處理最快，文件最大。'),
                        Option("1", '(1) 最小壓縮 - 非常快，文件略小。'),
                        Option("2", '(2) 低壓縮 - 快，體積有所減小。'),
                        Option("3", '(3) 適度壓縮 - 速度與體積平衡較好。'),
                        Option("4", '(4) 中等壓縮 - 開始明顯減小文件體積。'),
                        Option("5", '(5) 均衡壓縮 - 文件體積與性能合理。'),
                        Option("6", '(6) 良好壓縮 - 比默認慢，文件體積更好。'),
                        Option("7", '(7) 高壓縮 - 文件小得多，編碼較慢。'),
                        Option("8", '(8) 極高壓縮 - 慢，文件減小效果極佳。'),
                        Option("9", '(9) 最大壓縮 - 文件最小，處理最慢。')
                    ]
                ),
                DropdownInput(
                    "image_compress_filter",
                    'PNG 壓縮濾波器',
                    options=[
                        Option("0", '(0) 無 - 不濾波，最適合低熵圖像。'),
                        Option("1", '(1) Sub - 基於與左側像素的差值濾波。'),
                        Option("2", '(2) Up - 基於與上方像素的差值濾波。'),
                        Option("3", '(3) Average - 左側與上方像素的平均值，通用性好。'),
                        Option("4", '(4) Paeth - 用周圍像素的線性函數預測。'),
                        Option("5", '(5) Adaptive - 自動為每行選擇最佳濾波器（許多工具的默認設置）。')
                    ]
                ),
                CheckboxInput("image_quantize", '量化最終 PNG 圖像以節省空間。'),
                DropdownInput(
                    "image_quantize_colors",
                    '調色板顏色數',
                    options=[
                        Option("256", '(256) 高保真 - 損失最小，文件大，最能保留細節。'),
                        Option("128", '(128) 質量好 - 接近原圖，文件體積適中。'),
                        Option("64",  '(64) 均衡 - 視覺上與原圖相似，體積明顯減小。'),
                        Option("32",  '(32) 緊湊 - 漸變有所損失，質量仍不錯。'),
                        Option("16",  '(16) 少色 - 偽影明顯，文件大幅減小。'),
                        Option("8",   '(8) 極少 - 色調分離效果，文件非常小。'),
                        Option("4",   '(4) 風格化 - 極端量化，可見偽影明顯。')
                    ]
                )
            ),
            Section(
                'WSJT 解碼器',
                NumberInput("decoding_queue_workers", '解碼工作進程數'),
                NumberInput("decoding_queue_length", '解碼任務隊列的最大長度'),
                NumberInput(
                    "wsjt_decoding_depth",
                    'WSJT 默認解碼深度',
                    infotext='解碼深度越高，結果越多，但也會佔用更多 CPU',
                ),
                WsjtDecodingDepthsInput(
                    "wsjt_decoding_depths",
                    '各模式解碼深度',
                ),
                NumberInput(
                    "js8_decoding_depth",
                    'Js8Call 解碼深度',
                    infotext='解碼深度越高，結果越多，但也會佔用更多 CPU',
                ),
                Js8ProfileCheckboxInput("js8_enabled_profiles", 'Js8Call 已啟用的模式'),
                MultiCheckboxInput(
                    "fst4_enabled_intervals",
                    '已啟用的 FST4 間隔',
                    [Option(v, "{}s".format(v)) for v in Fst4Profile.availableIntervals],
                ),
                MultiCheckboxInput(
                    "fst4w_enabled_intervals",
                    '已啟用的 FST4W 間隔',
                    [Option(v, "{}s".format(v)) for v in Fst4wProfile.availableIntervals],
                ),
                Q65ModeMatrix("q65_enabled_combinations", '已啟用的 Q65 模式組合'),
            ),
        ]

from owrx.controllers.settings import SettingsFormController, SettingsBreadcrumb
from owrx.form.section import Section
from owrx.form.input.converter import OptionalConverter, IntConverter, TextConverter
from owrx.form.input.aprs import AprsBeaconSymbols, AprsAntennaDirections
from owrx.form.input import TextInput, CheckboxInput, DropdownInput, NumberInput, PasswordInput, Option
from owrx.form.input.validator import AddressAndOptionalPortValidator, RigCtlDeviceValidator
from owrx.breadcrumb import Breadcrumb, BreadcrumbItem
from owrx.rigcontrol import RigControl

class ReportingController(SettingsFormController):
    def getTitle(self):
        return '發現上報與報告'

    def get_breadcrumb(self) -> Breadcrumb:
        return SettingsBreadcrumb().append(BreadcrumbItem('發現上報與報告', "settings/reporting"))

    def getSections(self):
        return [
            Section(
                'APRS-IS 設定',
                CheckboxInput(
                    "aprs_igate_enabled",
                    '啟用向 APRS-IS 傳送 APRS 資料',
                ),
                TextInput(
                    "aprs_callsign",
                    'APRS 呼號',
                    infotext='此呼號將用於向 APRS-IS 網路傳送資料',
                ),
                TextInput("aprs_igate_server", 'APRS-IS 伺服器'),
                PasswordInput("aprs_igate_password", 'APRS-IS 網路密碼'),
                CheckboxInput(
                    "aprs_igate_legacy",
                    '使用 Direwolf 進行 APRS-IS 上報',
                    infotext='使用 Direwolf 上報器而非原生實現，僅限單個後臺解碼器'
                ),
                CheckboxInput(
                    "aprs_igate_beacon",
                    '將接收機位置傳送到 APRS-IS 網路',
                    infotext='啟用信標前，請確認接收機位置設定正確',
                ),
                DropdownInput(
                    "aprs_igate_symbol",
                    'APRS 信標符號',
                    AprsBeaconSymbols,
                ),
                TextInput(
                    "aprs_igate_comment",
                    'APRS 信標文本',
                    infotext='此文本將作為 APRS 注釋隨信標一起傳送',
                    converter=OptionalConverter(),
                ),
                NumberInput(
                    "aprs_igate_height",
                    '天線高度',
                    infotext='天線距平均地形的高度（HAAT）',
                    append="m",
                    converter=OptionalConverter(),
                ),
                NumberInput(
                    "aprs_igate_gain",
                    '天線增益',
                    append="dBi",
                    converter=OptionalConverter(),
                ),
                DropdownInput("aprs_igate_dir", '天線方向', AprsAntennaDirections),
            ),
            Section(
                'PSKReporter 設定',
                CheckboxInput(
                    "pskreporter_enabled",
                    '啟用向 pskreporter.info 傳送發現報告',
                ),
                TextInput(
                    "pskreporter_callsign",
                    'pskreporter 呼號',
                    infotext='此呼號將用於向 pskreporter.info 傳送發現報告',
                ),
                TextInput(
                    "pskreporter_antenna_information",
                    '天線資訊',
                    infotext='隨發現報告傳送到 pskreporter 的天線說明',
                    converter=OptionalConverter(),
                ),
                TextInput(
                    "pskreporter_rig_information",
                    '電台資訊',
                    infotext='隨發現報告傳送到 pskreporter 的 SDR 說明',
                    converter=OptionalConverter(),
                ),
            ),
            Section(
                'WSPRnet 設定',
                CheckboxInput(
                    "wsprnet_enabled",
                    '啟用向 wsprnet.org 傳送發現報告',
                ),
                TextInput(
                    "wsprnet_callsign",
                    'wsprnet 呼號',
                    infotext='此呼號將用於向 wsprnet.org 傳送發現報告',
                ),
            ),
            Section(
                'Sondehub 設定',
                CheckboxInput(
                    "sondehub_enabled",
                    '啟用 Sondehub 遙測上報',
                ),
                TextInput(
                    "sondehub_callsign",
                    '上傳者呼號',
                    infotext='向 Sondehub 上報探空儀遙測時將使用此呼號',
                ),
                TextInput(
                    "sondehub_antenna",
                    '天線資訊',
                    infotext='隨監聽報告傳送到 Sondehub 的天線說明',
                    converter=TextConverter(),
                ),
            ),
            Section(
                'AIS 上報器設定',
                CheckboxInput(
                    "aisreporter_enabled",
                    '啟用向 VesselFinder 傳送 AIS 資料',
                ),
                TextInput(
                    "aisreporter_udp_hosts",
                    'AIS UDP 主機',
                    infotext='AIS 接收機主機名清單，以逗號分隔。',
                ),
                TextInput(
                    "aisreporter_udp_ports",
                    'AIS UDP 埠',
                    infotext='AIS 接收機 UDP 埠清單，以逗號分隔',
                ),
            ),
            Section(
                'MQTT 設定',
                CheckboxInput(
                    "mqtt_enabled",
                    '啟用向 MQTT 發布報告',
                ),
                CheckboxInput(
                    "report_clients",
                    '上報連線到伺服器的用戶端（使用公共 MQTT 代理時請停用！）',
                ),
                CheckboxInput(
                    "report_radio",
                    '上報伺服器啟動和 SDR 設定檔變更（使用公共 MQTT 代理時請停用！）',
                ),
                TextInput(
                    "mqtt_host",
                    '代理位址',
                    infotext='傳送報告的目標 MQTT 代理位址（位址[:埠]）',
                    validator=AddressAndOptionalPortValidator(),
                ),
                TextInput(
                    "mqtt_client_id",
                    '用戶端 ID',
                    converter=OptionalConverter(),
                ),
                TextInput(
                    "mqtt_user",
                    '使用者名',
                    converter=OptionalConverter(),
                ),
                PasswordInput(
                    "mqtt_password",
                    '密碼',
                    converter=OptionalConverter(),
                ),
                CheckboxInput(
                    "mqtt_use_ssl",
                    '使用 SSL',
                ),
                TextInput(
                    "mqtt_topic",
                    'MQTT 主題',
                    infotext='發布報告的 MQTT 主題（預設：openwebrx）',
                    converter=OptionalConverter(),
                ),
                CheckboxInput(
                    "mqtt_chat",
                    '通過 MQTT 接收聊天消息',
                ),
                CheckboxInput(
                    "mqtt_aircraft",
                    '通過 MQTT 接收航空器資料',
                ),
                CheckboxInput(
                    "mqtt_ais",
                    '通過 MQTT 接收船舶資料',
                ),
                CheckboxInput(
                    "mqtt_aprs",
                    '通過 MQTT 接收 APRS 報告',
                ),
                CheckboxInput(
                    "mqtt_wsjt",
                    '通過 MQTT 接收 WSJT 解碼結果',
                ),
                CheckboxInput(
                    "mqtt_sonde",
                    '通過 MQTT 接收無線電探空儀報告',
                ),
                CheckboxInput(
                    "mqtt_meshtastic",
                    '通過 MQTT 接收 Meshtastic 報告',
                ),
            ),
            Section(
                'RigControl 設定',
                CheckboxInput(
                    "rig_enabled",
                    '啟用向獨立收發信機傳送變更',
                ),
                CheckboxInput(
                    "rig_tx_enabled",
                    '啟用向收發信機傳送 PTT（需要魔法金鑰）',
                ),
                DropdownInput(
                    "rig_model",
                    '收發信機型號',
                    options=[Option(str(RigControl.RIGS[x]), x) for x in RigControl.RIGS.keys()],
                    converter=IntConverter(),
                ),
                TextInput(
                    "rig_device",
                    '收發信機 CAT 裝置',
                    infotext='用於控制收發信機的裝置或 IP 位址:埠',
                    validator=RigCtlDeviceValidator(),
                ),
                NumberInput(
                    "rig_address",
                    '收發信機 CI-V 位址',
                    infotext='可選的收發信機 CI-V 位址（Icom 使用）',
                ),
            )
        ]

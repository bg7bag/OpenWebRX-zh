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
        return '发现上报与报告'

    def get_breadcrumb(self) -> Breadcrumb:
        return SettingsBreadcrumb().append(BreadcrumbItem('发现上报与报告', "settings/reporting"))

    def getSections(self):
        return [
            Section(
                'APRS-IS 设置',
                CheckboxInput(
                    "aprs_igate_enabled",
                    '启用向 APRS-IS 发送 APRS 数据',
                ),
                TextInput(
                    "aprs_callsign",
                    'APRS 呼号',
                    infotext='此呼号将用于向 APRS-IS 网络发送数据',
                ),
                TextInput("aprs_igate_server", 'APRS-IS 服务器'),
                PasswordInput("aprs_igate_password", 'APRS-IS 网络密码'),
                CheckboxInput(
                    "aprs_igate_legacy",
                    '使用 Direwolf 进行 APRS-IS 上报',
                    infotext='使用 Direwolf 上报器而非原生实现，仅限单个后台解码器'
                ),
                CheckboxInput(
                    "aprs_igate_beacon",
                    '将接收机位置发送到 APRS-IS 网络',
                    infotext='启用信标前，请确认接收机位置设置正确',
                ),
                DropdownInput(
                    "aprs_igate_symbol",
                    'APRS 信标符号',
                    AprsBeaconSymbols,
                ),
                TextInput(
                    "aprs_igate_comment",
                    'APRS 信标文本',
                    infotext='此文本将作为 APRS 注释随信标一起发送',
                    converter=OptionalConverter(),
                ),
                NumberInput(
                    "aprs_igate_height",
                    '天线高度',
                    infotext='天线距平均地形的高度（HAAT）',
                    append="m",
                    converter=OptionalConverter(),
                ),
                NumberInput(
                    "aprs_igate_gain",
                    '天线增益',
                    append="dBi",
                    converter=OptionalConverter(),
                ),
                DropdownInput("aprs_igate_dir", '天线方向', AprsAntennaDirections),
            ),
            Section(
                'PSKReporter 设置',
                CheckboxInput(
                    "pskreporter_enabled",
                    '启用向 pskreporter.info 发送发现报告',
                ),
                TextInput(
                    "pskreporter_callsign",
                    'pskreporter 呼号',
                    infotext='此呼号将用于向 pskreporter.info 发送发现报告',
                ),
                TextInput(
                    "pskreporter_antenna_information",
                    '天线信息',
                    infotext='随发现报告发送到 pskreporter 的天线说明',
                    converter=OptionalConverter(),
                ),
                TextInput(
                    "pskreporter_rig_information",
                    '电台信息',
                    infotext='随发现报告发送到 pskreporter 的 SDR 说明',
                    converter=OptionalConverter(),
                ),
            ),
            Section(
                'WSPRnet 设置',
                CheckboxInput(
                    "wsprnet_enabled",
                    '启用向 wsprnet.org 发送发现报告',
                ),
                TextInput(
                    "wsprnet_callsign",
                    'wsprnet 呼号',
                    infotext='此呼号将用于向 wsprnet.org 发送发现报告',
                ),
            ),
            Section(
                'Sondehub 设置',
                CheckboxInput(
                    "sondehub_enabled",
                    '启用 Sondehub 遥测上报',
                ),
                TextInput(
                    "sondehub_callsign",
                    '上传者呼号',
                    infotext='向 Sondehub 上报探空仪遥测时将使用此呼号',
                ),
                TextInput(
                    "sondehub_antenna",
                    '天线信息',
                    infotext='随监听报告发送到 Sondehub 的天线说明',
                    converter=TextConverter(),
                ),
            ),
            Section(
                'AIS 上报器设置',
                CheckboxInput(
                    "aisreporter_enabled",
                    '启用向 VesselFinder 发送 AIS 数据',
                ),
                TextInput(
                    "aisreporter_udp_hosts",
                    'AIS UDP 主机',
                    infotext='AIS 接收机主机名列表，以逗号分隔。',
                ),
                TextInput(
                    "aisreporter_udp_ports",
                    'AIS UDP 端口',
                    infotext='AIS 接收机 UDP 端口列表，以逗号分隔',
                ),
            ),
            Section(
                'MQTT 设置',
                CheckboxInput(
                    "mqtt_enabled",
                    '启用向 MQTT 发布报告',
                ),
                CheckboxInput(
                    "report_clients",
                    '上报连接到服务器的客户端（使用公共 MQTT 代理时请禁用！）',
                ),
                CheckboxInput(
                    "report_radio",
                    '上报服务器启动和 SDR 配置方案变更（使用公共 MQTT 代理时请禁用！）',
                ),
                TextInput(
                    "mqtt_host",
                    '代理地址',
                    infotext='发送报告的目标 MQTT 代理地址（地址[:端口]）',
                    validator=AddressAndOptionalPortValidator(),
                ),
                TextInput(
                    "mqtt_client_id",
                    '客户端 ID',
                    converter=OptionalConverter(),
                ),
                TextInput(
                    "mqtt_user",
                    '用户名',
                    converter=OptionalConverter(),
                ),
                PasswordInput(
                    "mqtt_password",
                    '密码',
                    converter=OptionalConverter(),
                ),
                CheckboxInput(
                    "mqtt_use_ssl",
                    '使用 SSL',
                ),
                TextInput(
                    "mqtt_topic",
                    'MQTT 主题',
                    infotext='发布报告的 MQTT 主题（默认：openwebrx）',
                    converter=OptionalConverter(),
                ),
                CheckboxInput(
                    "mqtt_chat",
                    '通过 MQTT 接收聊天消息',
                ),
                CheckboxInput(
                    "mqtt_aircraft",
                    '通过 MQTT 接收航空器数据',
                ),
                CheckboxInput(
                    "mqtt_ais",
                    '通过 MQTT 接收船舶数据',
                ),
                CheckboxInput(
                    "mqtt_aprs",
                    '通过 MQTT 接收 APRS 报告',
                ),
                CheckboxInput(
                    "mqtt_wsjt",
                    '通过 MQTT 接收 WSJT 解码结果',
                ),
                CheckboxInput(
                    "mqtt_sonde",
                    '通过 MQTT 接收无线电探空仪报告',
                ),
                CheckboxInput(
                    "mqtt_meshtastic",
                    '通过 MQTT 接收 Meshtastic 报告',
                ),
            ),
            Section(
                'RigControl 设置',
                CheckboxInput(
                    "rig_enabled",
                    '启用向独立收发信机发送变更',
                ),
                CheckboxInput(
                    "rig_tx_enabled",
                    '启用向收发信机发送 PTT（需要魔法密钥）',
                ),
                DropdownInput(
                    "rig_model",
                    '收发信机型号',
                    options=[Option(str(RigControl.RIGS[x]), x) for x in RigControl.RIGS.keys()],
                    converter=IntConverter(),
                ),
                TextInput(
                    "rig_device",
                    '收发信机 CAT 设备',
                    infotext='用于控制收发信机的设备或 IP 地址:端口',
                    validator=RigCtlDeviceValidator(),
                ),
                NumberInput(
                    "rig_address",
                    '收发信机 CI-V 地址',
                    infotext='可选的收发信机 CI-V 地址（Icom 使用）',
                ),
            )
        ]

from owrx.controllers.settings import SettingsFormController
from owrx.form.section import Section
from owrx.config.core import CoreConfig
from owrx.form.input import (
    CheckboxInput,
    TextInput,
    NumberInput,
    FloatInput,
    TextAreaInput,
    DropdownInput,
    PasswordInput,
    Option,
)
from owrx.form.input.validator import RangeValidator, UrlValidator
from owrx.form.input.converter import WaterfallColorsConverter, IntConverter
from owrx.form.input.receiverid import ReceiverKeysInput
from owrx.form.input.gfx import AvatarInput, TopPhotoInput
from owrx.form.input.device import WaterfallLevelsInput, WaterfallAutoLevelsInput
from owrx.form.input.location import LocationInput
from owrx.form.input.country import CountryInput
from owrx.waterfall import WaterfallOptions
from owrx.breadcrumb import Breadcrumb, BreadcrumbItem
from owrx.controllers.settings import SettingsBreadcrumb
from owrx.users import UserList, DefaultPasswordClass
import shutil
import os
import re
from glob import glob

import logging

logger = logging.getLogger(__name__)


class GeneralSettingsController(SettingsFormController):
    def getTitle(self):
        return '通用设置'

    def get_breadcrumb(self) -> Breadcrumb:
        return SettingsBreadcrumb().append(BreadcrumbItem('通用设置', "settings/general"))

    def getSections(self):
        return [
            Section(
                '接收机信息',
                TextInput("receiver_name", '接收机名称'),
                TextInput("receiver_location", '接收机位置'),
                NumberInput(
                    "receiver_asl",
                    '接收机海拔',
                    append='米（平均海平面以上）',
                ),
                TextInput("receiver_admin", '接收机管理员'),
                DropdownInput(
                    "bandplan_region",
                    '接收机波段规划',
                    options=[
                        Option("0", '默认（适用于所有区域的通用规划）'),
                        Option("1", 'ITU 1 区（非洲、欧洲、中东、北亚）'),
                        Option("2", 'ITU 2 区（北美洲、南美洲）'),
                        Option("3", 'ITU 3 区（南亚、太平洋地区）'),
                    ],
                    converter=IntConverter(),
                    infotext='波段规划色带和特定区域的默认书签将遵循'
                    + '所选的 ITU 区域。',
                ),
                CountryInput(
                    "receiver_country",
                    '接收机所在国家',
                    infotext='特定国家的默认书签将遵循所选国家。',
                ),
                LocationInput("receiver_gps", '接收机坐标'),
                CheckboxInput(
                    "gps_updates",
                    '通过 GPS 更新接收机坐标（如有设备）',
                ),
                TextInput("photo_title", '照片标题'),
                TextAreaInput("photo_desc", '照片说明', infotext='支持 HTML '),
            ),
            Section(
                '接收机图片',
                AvatarInput(
                    "receiver_avatar",
                    '接收机头像',
                    infotext='文件大小上限为 256kB。出于性能原因，图片会被缓存。'
                    + '图片可能需要几小时才会出现在网站上。',
                ),
                TopPhotoInput(
                    "receiver_top_photo",
                    '接收机全景照片',
                    infotext='文件大小上限为 2MB。出于性能原因，图片会被缓存。'
                    + '图片可能需要几小时才会出现在网站上。',
                ),
            ),
            Section(
                '接收机策略',
                NumberInput(
                    "max_clients",
                    '最大客户端数',
                    infotext='可同时连接的人数。',
                ),
                NumberInput(
                    "max_clients_per_ip",
                    '每个 IP 的客户端数',
                    infotext='可从同一 IP 地址连接的人数。',
                ),
                NumberInput(
                    "keep_files",
                    '最大文件数',
                    infotext='要保留的接收图像和其他文件的数量。',
                ),
                NumberInput(
                    "session_timeout",
                    '会话超时',
                    infotext='客户端会话超时时间（秒，0 表示禁用超时）。',
                    append="s",
                ),
                TextInput(
                    "usage_policy_url",
                    '使用政策 URL',
                    infotext='指定说明接收机使用政策的网页，'
                    + '该网页会在客户端会话超时时显示。',
                ),
                CheckboxInput(
                    "bot_ban_enabled",
                    '检测并封禁试图连接的机器人',
                ),
                CheckboxInput(
                    "allow_remote_config",
                    '允许从本地网络之外访问设置',
                ),
                CheckboxInput(
                    "allow_chat",
                    '允许用户互相聊天',
                ),
                CheckboxInput(
                    "allow_audio_recording",
                    '允许用户录制接收的音频',
                ),
                CheckboxInput(
                    "allow_center_freq_changes",
                    '允许用户更改中心频率',
                ),
                TextInput(
                    "magic_key",
                    '魔法密钥',
                    infotext='输入用户更改中心频率、'
                    + '访问锁定的设备和配置方案以及使用其他受限功能时必须提供的密钥。'
                    + '如果不想用密钥保护这些功能，请留空。'
                    + '启用后，必须将密钥加到接收机 URL 的井号'
                    + '之后：http://my.receiver.com/#key=keyvalue。',
                ),
                TextInput(
                    "banned_agents",
                    '封禁的用户代理',
                    infotext='输入要拒绝连接的用户代理字符串列表，以逗号分隔。'
                    + '此列表可包括各种机器人和滥用您的接收机、'
                    + '发起多个持久连接的第三方应用。'
                    + '',
                ),
                TextInput(
                    "banned_nets",
                    '封禁的网络',
                    infotext='输入要拒绝连接的网络地址列表，以逗号分隔。'
                    + '此列表可包括各种机器人和滥用您的接收机、'
                    + '发起多个持久连接的第三方应用的来源。'
                    + '',
                ),
            ),
            Section(
                '接收机列表收录',
                ReceiverKeysInput(
                    "receiver_keys",
                    '接收机密钥',
                ),
            ),
            Section(
                '瀑布图设置',
                DropdownInput(
                    "waterfall_scheme",
                    '瀑布图颜色主题',
                    options=WaterfallOptions,
                ),
                TextAreaInput(
                    "waterfall_colors",
                    '自定义瀑布图颜色',
                    infotext='请提供 HTML 表示法（#RRGGBB）或 HEX 表示法（0xRRGGBB）的 6 位十六进制 RGB 颜色，'
                    + '每行一个',
                    converter=WaterfallColorsConverter(),
                ),
                NumberInput(
                    "fft_fps",
                    'FFT 速度',
                    infotext='此设置指定每秒向瀑布图添加多少行。'
                    + '数值越大，瀑布图越快，但也会占用更多 CPU。',
                    append='帧/秒',
                ),
                NumberInput(
                    "fft_size",
                    'FFT 大小',
                    infotext='此设置指定瀑布图的水平分辨率。'
                    + '将其提高到 16384 个频点以上可能会导致某些网页浏览器中的瀑布图显示异常。',
                    append='频点',
                    validator=RangeValidator(256, 16384),
                ),
                FloatInput(
                    "fft_voverlap_factor",
                    'FFT 垂直重叠系数',
                    infotext='如果 fft_voverlap_factor 大于 0，将使用多个 FFT 来生成图中的一行。'
                    + '',
                    validator=RangeValidator(0.0, 0.9),
                ),
                WaterfallLevelsInput("waterfall_levels", '瀑布图电平'),
                WaterfallAutoLevelsInput(
                    "waterfall_auto_levels",
                    '自动调整余量',
                    infotext='指定自动调整瀑布图颜色时应添加的上下动态余量'
                    + '',
                ),
                CheckboxInput(
                    "waterfall_auto_level_default_mode",
                    '默认自动调整瀑布图电平',
                    infotext='启用后，页面加载时将自动启用瀑布图电平自动调整。',
                ),
                NumberInput(
                    "waterfall_auto_min_range",
                    '自动调整最小范围',
                    append="dB",
                    infotext='自动调整瀑布图颜色后，瀑布图应覆盖的最小动态范围'
                    + '',
                ),
            ),
            Section(
                '压缩',
                DropdownInput(
                    "audio_compression",
                    '音频压缩',
                    options=[
                        Option("adpcm", "ADPCM"),
                        Option("none", '无'),
                    ],
                ),
                DropdownInput(
                    "fft_compression",
                    '瀑布图压缩',
                    options=[
                        Option("adpcm", "ADPCM"),
                        Option("none", '无'),
                    ],
                ),
            ),
            Section(
                '显示设置',
                DropdownInput(
                    "ui_theme",
                    '用户界面颜色主题',
                    options=[
                        Option("default", '灰色'),
                        Option("brown", '棕色'),
                        Option("red", '红色'),
                        Option("green", '绿色'),
                        Option("khaki", '卡其色'),
                        Option("blue", '蓝色'),
                        Option("navy", '藏青色'),
                        Option("black", '黑色'),
                        Option("night", '夜间')
                    ]
                ),
                DropdownInput(
                    "tuning_precision",
                    '调谐精度',
                    options=[Option(str(i), "{} Hz".format(10 ** i)) for i in range(0, 6)],
                    converter=IntConverter(),
                ),
                NumberInput(
                    "eibi_bookmarks_range",
                    '短波书签范围',
                    infotext='指定创建自动书签时距接收机位置的距离范围，'
                    + '在此范围内搜索 EIBI 时间表中的电台。'
                    + '设为 0 可禁用自动 EIBI 书签。',
                    validator=RangeValidator(0, 25000),
                    append="km",
                ),
                NumberInput(
                    "repeater_range",
                    '中继台书签范围',
                    infotext='指定创建自动书签时距接收机位置的距离范围，'
                    + '在此范围内在 RepeaterBook.com 上搜索中继台。'
                    + '设为 0 可禁用自动中继台书签。',
                    validator=RangeValidator(0, 200),
                    append="km",
                ),
            ),
            Section(
                '地图设置',
                DropdownInput(
                    "map_type",
                    '地图类型',
                    options=[
                        Option("google", "Google Maps"),
                        Option("leaflet", 'OpenStreetMap 等'),
                    ],
                ),
                TextInput(
                    "google_maps_api_key",
                    'Google Maps API 密钥',
                    infotext='Google Maps 需要 API 密钥，请查看'
                    + '<a href="https://developers.google.com/maps/documentation/embed/get-api-key" target="_blank">'
                    + '其文档</a>了解如何获取。',
                ),
                TextInput(
                    "openweathermap_api_key",
                    'OpenWeatherMap API 密钥',
                    infotext='OpenWeatherMap 需要 API 密钥，请查看'
                    + '<a href="https://openweathermap.org/appid" target="_blank">'
                    + '其文档</a>了解如何获取。',
                ),
# Will enable once this works.
#                TextInput(
#                    "repeaterbook_api_key",
#                    "RepeaterBook API key",
#                    infotext="RepeaterBook requires an API key, check out "
#                    + '<a href="https://www.repeaterbook.com/api/token_request.php" target="_blank">'
#                    + "their documentation</a> on how to obtain one.",
#                ),
                NumberInput(
                    "map_position_retention_time",
                    '地图保留时间',
                    infotext='指定标记/网格在地图上保持可见的时长。',
                    append="s",
                ),
                NumberInput(
                    "map_call_retention_time",
                    '通联保留时间',
                    infotext='指定通联在地图上保持可见的时长。',
                    validator=RangeValidator(15, 60*60),
                    append="s",
                ),
                NumberInput(
                    "map_max_calls",
                    '显示的通联数量',
                    infotext='指定地图上网格之间可见的通联数量。',
                    validator=RangeValidator(0, 50),
                ),
                CheckboxInput(
                    "map_ignore_indirect_reports",
                    '忽略经间接路径到达的位置报告。',
                ),
                CheckboxInput(
                    "map_prefer_recent_reports",
                    '优先采用较新的位置报告，而非路径较短的报告。',
                ),
            ),
            Section(
                '外部链接',
                TextInput(
                    "callsign_url",
                    '呼号数据库 URL',
                    infotext='指定呼号查询 URL，例如 QRZ.COM'
                    + '或 QRZCQ.COM。将大括号 ({}) 放在呼号'
                    + '应出现的位置。',
                    validator=UrlValidator(),
                ),
                TextInput(
                    "vessel_url",
                    '船舶数据库 URL',
                    infotext='指定船舶查询 URL，例如 VESSELFINDER.COM，'
                    + '可通过 AIS MMSI 编号查询船舶信息。'
                    + '将大括号 ({}) 放在 MMSI 应出现的位置。',
                    validator=UrlValidator(),
                ),
                TextInput(
                    "flight_url",
                    '航班数据库 URL',
                    infotext='指定航班查询 URL，例如 FLIGHTAWARE.COM，'
                    + '可查询航班和航空器。将大括号'
                    + '({}) 放在航班或航空器标识符应出现的位置。',
                    validator=UrlValidator(),
                ),
                TextInput(
                    "modes_url",
                    '航空器数据库 URL',
                    infotext='指定航空器查询 URL，例如 PLANESPOTTERS.NET，'
                    + '可通过 Mode-S 代码查询航空器。将大括号'
                    + '({}) 放在航空器 Mode-S 代码应出现的位置。',
                    validator=UrlValidator(),
                ),
                TextInput(
                    "sonde_url",
                    '无线电探空仪数据库 URL',
                    infotext='指定无线电探空仪查询 URL，例如 SONDEHUB.ORG，'
                    + '可通过 ID 编号查询探空仪信息。'
                    + '将大括号 ({}) 放在 ID 应出现的位置。',
                    validator=UrlValidator(),
                ),
                TextInput(
                    "geoip_url",
                    'IP 地理位置 URL',
                    infotext='指定 IP 地理位置查询 URL，例如 GEOLOCATION.COM，'
                    + '可估算 IP 地址的地理位置。'
                    + '将大括号 ({}) 放在 IP 应出现的位置。',
                    validator=UrlValidator(),
                ),
            ),
            Section(
                '更改“{0}”的密码'.format(self.user.name),
                PasswordInput(
                    "admin_pass_0",
                    '当前密码',
                    infotext='输入当前密码以便更改密码。'
                ),
                PasswordInput(
                    "admin_pass_1",
                    '新密码',
                    infotext='输入非空值以便更改密码。'
                ),
                PasswordInput(
                    "admin_pass_2",
                    '重复新密码',
                    infotext='输入相同的值以便更改密码。'
                ),
            ),
        ]

    def remove_existing_image(self, image_id):
        config = CoreConfig()
        # remove all possible file extensions
        for ext in ["png", "jpg", "webp"]:
            try:
                os.unlink("{}/{}.{}".format(config.get_data_directory(), image_id, ext))
            except FileNotFoundError:
                pass

    def handle_image(self, data, image_id):
        if image_id in data:
            config = CoreConfig()
            if data[image_id] == "restore":
                self.remove_existing_image(image_id)
            elif data[image_id]:
                if not data[image_id].startswith(image_id):
                    logger.warning("invalid file name: %s", data[image_id])
                else:
                    # get file extension (at least 3 characters)
                    # should be all lowercase since they are set by the upload script
                    pattern = re.compile(".*\\.([a-z]{3,})$")
                    matches = pattern.match(data[image_id])
                    if matches is None:
                        logger.warning("could not determine file extension for %s", image_id)
                    else:
                        self.remove_existing_image(image_id)
                        ext = matches.group(1)
                        data_file = "{}/{}.{}".format(config.get_data_directory(), image_id, ext)
                        temporary_file = "{}/{}".format(config.get_temporary_directory(), data[image_id])
                        shutil.copy(temporary_file, data_file)
            del data[image_id]
            # remove any accumulated temporary files on save
            for file in glob("{}/{}*".format(config.get_temporary_directory(), image_id)):
                os.unlink(file)

    def processData(self, data):
        # Image handling
        for img in ["receiver_avatar", "receiver_top_photo"]:
            self.handle_image(data, img)
        # Handle changing admin password
        if len(data["admin_pass_1"]) > 0 or len(data["admin_pass_2"]) > 0:
            if not self.user.password.is_valid(data["admin_pass_0"]):
                raise Exception('无法更改密码。当前密码不正确。')
            if data["admin_pass_1"] != data["admin_pass_2"]:
                raise Exception('无法更改密码。新密码不一致。')
            self.user.setPassword(DefaultPasswordClass(data["admin_pass_1"]))
            UserList.getSharedInstance().store()
        del data["admin_pass_0"]
        del data["admin_pass_1"]
        del data["admin_pass_2"]
        # special handling for waterfall colors: custom colors only stay in config if custom color scheme is selected
        if "waterfall_scheme" in data:
            scheme = WaterfallOptions(data["waterfall_scheme"])
            if scheme is not WaterfallOptions.CUSTOM and "waterfall_colors" in data:
                data["waterfall_colors"] = None
        super().processData(data)

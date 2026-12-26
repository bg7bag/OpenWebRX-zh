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
        return '通用設定'

    def get_breadcrumb(self) -> Breadcrumb:
        return SettingsBreadcrumb().append(BreadcrumbItem('通用設定', "settings/general"))

    def getSections(self):
        return [
            Section(
                '接收機資訊',
                TextInput("receiver_name", '接收機名稱'),
                TextInput("receiver_location", '接收機位置'),
                NumberInput(
                    "receiver_asl",
                    '接收機海拔',
                    append='米（平均海平面以上）',
                ),
                TextInput("receiver_admin", '接收機管理員'),
                DropdownInput(
                    "bandplan_region",
                    '接收機波段規劃',
                    options=[
                        Option("0", '預設（適用於所有區域的通用規劃）'),
                        Option("1", 'ITU 1 區（非洲、歐洲、中東、北亞）'),
                        Option("2", 'ITU 2 區（北美洲、南美洲）'),
                        Option("3", 'ITU 3 區（南亞、太平洋地區）'),
                    ],
                    converter=IntConverter(),
                    infotext='波段規劃色帶和特定區域的預設書籤將遵循'
                    + '所選的 ITU 區域。',
                ),
                CountryInput(
                    "receiver_country",
                    '接收機所在國家',
                    infotext='特定國家的預設書籤將遵循所選國家。',
                ),
                LocationInput("receiver_gps", '接收機坐標'),
                CheckboxInput(
                    "gps_updates",
                    '通過 GPS 更新接收機坐標（如有裝置）',
                ),
                TextInput("photo_title", '照片標題'),
                TextAreaInput("photo_desc", '照片說明', infotext='支援 HTML '),
            ),
            Section(
                '接收機圖片',
                AvatarInput(
                    "receiver_avatar",
                    '接收機頭像',
                    infotext='檔案大小上限為 256kB。出於性能原因，圖片會被快取。'
                    + '圖片可能需要幾小時才會出現在網站上。',
                ),
                TopPhotoInput(
                    "receiver_top_photo",
                    '接收機全景照片',
                    infotext='檔案大小上限為 2MB。出於性能原因，圖片會被快取。'
                    + '圖片可能需要幾小時才會出現在網站上。',
                ),
            ),
            Section(
                '接收機策略',
                NumberInput(
                    "max_clients",
                    '最大用戶端數',
                    infotext='可同時連線的人數。',
                ),
                NumberInput(
                    "max_clients_per_ip",
                    '每個 IP 的用戶端數',
                    infotext='可從同一 IP 位址連線的人數。',
                ),
                NumberInput(
                    "keep_files",
                    '最大檔案數',
                    infotext='要保留的接收影像和其他檔案的數量。',
                ),
                NumberInput(
                    "session_timeout",
                    '會話超時',
                    infotext='用戶端會話超時時間（秒，0 表示停用超時）。',
                    append="s",
                ),
                TextInput(
                    "usage_policy_url",
                    '使用政策 URL',
                    infotext='指定說明接收機使用政策的網頁，'
                    + '該網頁會在用戶端會話超時時顯示。',
                ),
                CheckboxInput(
                    "bot_ban_enabled",
                    '檢測並封禁試圖連線的機器人',
                ),
                CheckboxInput(
                    "allow_remote_config",
                    '允許從本機網路之外存取設定',
                ),
                CheckboxInput(
                    "allow_chat",
                    '允許使用者互相聊天',
                ),
                CheckboxInput(
                    "allow_audio_recording",
                    '允許使用者錄製接收的音訊',
                ),
                CheckboxInput(
                    "allow_center_freq_changes",
                    '允許使用者變更中心頻率',
                ),
                TextInput(
                    "magic_key",
                    '魔法金鑰',
                    infotext='輸入使用者變更中心頻率、'
                    + '存取鎖定的裝置和設定檔以及使用其他受限功能時必須提供的金鑰。'
                    + '如果不想用金鑰保護這些功能，請留空。'
                    + '啟用後，必須將金鑰加到接收機 URL 的井號'
                    + '之後：http://my.receiver.com/#key=keyvalue。',
                ),
                TextInput(
                    "banned_agents",
                    '封禁的使用者代理',
                    infotext='輸入要拒絕連線的使用者代理字符串清單，以逗號分隔。'
                    + '此清單可包括各種機器人和濫用您的接收機、'
                    + '發起多個持久連線的第三方應用。'
                    + '',
                ),
                TextInput(
                    "banned_nets",
                    '封禁的網路',
                    infotext='輸入要拒絕連線的網路位址清單，以逗號分隔。'
                    + '此清單可包括各種機器人和濫用您的接收機、'
                    + '發起多個持久連線的第三方應用的來源。'
                    + '',
                ),
            ),
            Section(
                '接收機清單收錄',
                ReceiverKeysInput(
                    "receiver_keys",
                    '接收機金鑰',
                ),
            ),
            Section(
                '瀑布圖設定',
                DropdownInput(
                    "waterfall_scheme",
                    '瀑布圖色彩主題',
                    options=WaterfallOptions,
                ),
                TextAreaInput(
                    "waterfall_colors",
                    '自訂瀑布圖色彩',
                    infotext='請提供 HTML 表示法（#RRGGBB）或 HEX 表示法（0xRRGGBB）的 6 位十六進位 RGB 色彩，'
                    + '每行一個',
                    converter=WaterfallColorsConverter(),
                ),
                NumberInput(
                    "fft_fps",
                    'FFT 速度',
                    infotext='此設定指定每秒向瀑布圖新增多少行。'
                    + '數值越大，瀑布圖越快，但也會佔用更多 CPU。',
                    append='幀/秒',
                ),
                NumberInput(
                    "fft_size",
                    'FFT 大小',
                    infotext='此設定指定瀑布圖的水平解析度。'
                    + '將其提高到 16384 個頻點以上可能會導致某些網頁瀏覽器中的瀑布圖顯示異常。',
                    append='頻點',
                    validator=RangeValidator(256, 16384),
                ),
                FloatInput(
                    "fft_voverlap_factor",
                    'FFT 垂直重疊係數',
                    infotext='如果 fft_voverlap_factor 大於 0，將使用多個 FFT 來生成圖中的一行。'
                    + '',
                    validator=RangeValidator(0.0, 0.9),
                ),
                WaterfallLevelsInput("waterfall_levels", '瀑布圖電平'),
                WaterfallAutoLevelsInput(
                    "waterfall_auto_levels",
                    '自動調整餘量',
                    infotext='指定自動調整瀑布圖色彩時應新增的上下動態餘量'
                    + '',
                ),
                CheckboxInput(
                    "waterfall_auto_level_default_mode",
                    '預設自動調整瀑布圖電平',
                    infotext='啟用後，頁面載入時將自動啟用瀑布圖電平自動調整。',
                ),
                NumberInput(
                    "waterfall_auto_min_range",
                    '自動調整最小範圍',
                    append="dB",
                    infotext='自動調整瀑布圖色彩後，瀑布圖應覆蓋的最小動態範圍'
                    + '',
                ),
            ),
            Section(
                '壓縮',
                DropdownInput(
                    "audio_compression",
                    '音訊壓縮',
                    options=[
                        Option("adpcm", "ADPCM"),
                        Option("none", '無'),
                    ],
                ),
                DropdownInput(
                    "fft_compression",
                    '瀑布圖壓縮',
                    options=[
                        Option("adpcm", "ADPCM"),
                        Option("none", '無'),
                    ],
                ),
            ),
            Section(
                '顯示設定',
                DropdownInput(
                    "ui_theme",
                    '使用者介面色彩主題',
                    options=[
                        Option("default", '灰色'),
                        Option("brown", '棕色'),
                        Option("red", '紅色'),
                        Option("green", '綠色'),
                        Option("khaki", '卡其色'),
                        Option("blue", '藍色'),
                        Option("navy", '藏青色'),
                        Option("black", '黑色'),
                        Option("night", '夜間')
                    ]
                ),
                DropdownInput(
                    "tuning_precision",
                    '調諧精度',
                    options=[Option(str(i), "{} Hz".format(10 ** i)) for i in range(0, 6)],
                    converter=IntConverter(),
                ),
                NumberInput(
                    "eibi_bookmarks_range",
                    '短波書籤範圍',
                    infotext='指定建立自動書籤時距接收機位置的距離範圍，'
                    + '在此範圍內搜尋 EIBI 時間表中的電台。'
                    + '設為 0 可停用自動 EIBI 書籤。',
                    validator=RangeValidator(0, 25000),
                    append="km",
                ),
                NumberInput(
                    "repeater_range",
                    '中繼台書籤範圍',
                    infotext='指定建立自動書籤時距接收機位置的距離範圍，'
                    + '在此範圍內在 RepeaterBook.com 上搜尋中繼台。'
                    + '設為 0 可停用自動中繼台書籤。',
                    validator=RangeValidator(0, 200),
                    append="km",
                ),
            ),
            Section(
                '地圖設定',
                DropdownInput(
                    "map_type",
                    '地圖類型',
                    options=[
                        Option("google", "Google Maps"),
                        Option("leaflet", 'OpenStreetMap 等'),
                    ],
                ),
                TextInput(
                    "google_maps_api_key",
                    'Google Maps API 金鑰',
                    infotext='Google Maps 需要 API 金鑰，請參閱'
                    + '<a href="https://developers.google.com/maps/documentation/embed/get-api-key" target="_blank">'
                    + '其文檔</a>了解如何獲取。',
                ),
                TextInput(
                    "openweathermap_api_key",
                    'OpenWeatherMap API 金鑰',
                    infotext='OpenWeatherMap 需要 API 金鑰，請參閱'
                    + '<a href="https://openweathermap.org/appid" target="_blank">'
                    + '其文檔</a>了解如何獲取。',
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
                    '地圖保留時間',
                    infotext='指定標記/網格在地圖上保持可見的時長。',
                    append="s",
                ),
                NumberInput(
                    "map_call_retention_time",
                    '通聯保留時間',
                    infotext='指定通聯在地圖上保持可見的時長。',
                    validator=RangeValidator(15, 60*60),
                    append="s",
                ),
                NumberInput(
                    "map_max_calls",
                    '顯示的通聯數量',
                    infotext='指定地圖上網格之間可見的通聯數量。',
                    validator=RangeValidator(0, 50),
                ),
                CheckboxInput(
                    "map_ignore_indirect_reports",
                    '忽略經間接路逕到達的位置報告。',
                ),
                CheckboxInput(
                    "map_prefer_recent_reports",
                    '優先採用較新的位置報告，而非路徑較短的報告。',
                ),
            ),
            Section(
                '外部連結',
                TextInput(
                    "callsign_url",
                    '呼號資料庫 URL',
                    infotext='指定呼號查詢 URL，例如 QRZ.COM'
                    + '或 QRZCQ.COM。將大括號 ({}) 放在呼號'
                    + '應出現的位置。',
                    validator=UrlValidator(),
                ),
                TextInput(
                    "vessel_url",
                    '船舶資料庫 URL',
                    infotext='指定船舶查詢 URL，例如 VESSELFINDER.COM，'
                    + '可通過 AIS MMSI 編號查詢船舶資訊。'
                    + '將大括號 ({}) 放在 MMSI 應出現的位置。',
                    validator=UrlValidator(),
                ),
                TextInput(
                    "flight_url",
                    '航班資料庫 URL',
                    infotext='指定航班查詢 URL，例如 FLIGHTAWARE.COM，'
                    + '可查詢航班和航空器。將大括號'
                    + '({}) 放在航班或航空器標識符應出現的位置。',
                    validator=UrlValidator(),
                ),
                TextInput(
                    "modes_url",
                    '航空器資料庫 URL',
                    infotext='指定航空器查詢 URL，例如 PLANESPOTTERS.NET，'
                    + '可通過 Mode-S 代碼查詢航空器。將大括號'
                    + '({}) 放在航空器 Mode-S 代碼應出現的位置。',
                    validator=UrlValidator(),
                ),
                TextInput(
                    "sonde_url",
                    '無線電探空儀資料庫 URL',
                    infotext='指定無線電探空儀查詢 URL，例如 SONDEHUB.ORG，'
                    + '可通過 ID 編號查詢探空儀資訊。'
                    + '將大括號 ({}) 放在 ID 應出現的位置。',
                    validator=UrlValidator(),
                ),
                TextInput(
                    "geoip_url",
                    'IP 地理位置 URL',
                    infotext='指定 IP 地理位置查詢 URL，例如 GEOLOCATION.COM，'
                    + '可估算 IP 位址的地理位置。'
                    + '將大括號 ({}) 放在 IP 應出現的位置。',
                    validator=UrlValidator(),
                ),
            ),
            Section(
                '變更「{0}」的密碼'.format(self.user.name),
                PasswordInput(
                    "admin_pass_0",
                    '目前密碼',
                    infotext='輸入目前密碼以便變更密碼。'
                ),
                PasswordInput(
                    "admin_pass_1",
                    '新密碼',
                    infotext='輸入非空值以便變更密碼。'
                ),
                PasswordInput(
                    "admin_pass_2",
                    '重複新密碼',
                    infotext='輸入相同的值以便變更密碼。'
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
                raise Exception('無法變更密碼。目前密碼不正確。')
            if data["admin_pass_1"] != data["admin_pass_2"]:
                raise Exception('無法變更密碼。新密碼不一致。')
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

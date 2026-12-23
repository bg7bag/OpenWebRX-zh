from owrx.wifi import WiFi
from owrx.controllers.settings import SettingsFormController
from owrx.form.section import Section
from owrx.form.input.wifi import WifiSsidValidator, WifiPassValidator
from owrx.form.input import CheckboxInput, TextInput
from owrx.breadcrumb import Breadcrumb, BreadcrumbItem
from owrx.controllers.settings import SettingsBreadcrumb

import logging

logger = logging.getLogger(__name__)


class WifiSettingsController(SettingsFormController):
    def getTitle(self):
        return 'WiFi 設置'

    def get_breadcrumb(self) -> Breadcrumb:
        return SettingsBreadcrumb().append(BreadcrumbItem('WiFi 設置', "settings/wifi"))

    def getSections(self):
        return [
            Section(
                '自建接入點',
                CheckboxInput("wifi_enable_ap", '啟用接入點（192.168.10.1）'),
                TextInput("wifi_name_ap", "SSID", validator=WifiSsidValidator()),
                TextInput("wifi_pass_ap", '密碼', validator=WifiPassValidator()),
            ),
            Section(
                '連接 1',
                CheckboxInput("wifi_enable_1", '啟用此連接'),
                TextInput("wifi_name_1", "SSID", validator=WifiSsidValidator()),
                TextInput("wifi_pass_1", '密碼', validator=WifiPassValidator()),
            ),
            Section(
                '連接 2',
                CheckboxInput("wifi_enable_2", '啟用此連接'),
                TextInput("wifi_name_2", "SSID", validator=WifiSsidValidator()),
                TextInput("wifi_pass_2", '密碼', validator=WifiPassValidator()),
            ),
            Section(
                '連接 3',
                CheckboxInput("wifi_enable_3", '啟用此連接'),
                TextInput("wifi_name_3", "SSID", validator=WifiSsidValidator()),
                TextInput("wifi_pass_3", '密碼', validator=WifiPassValidator()),
            ),
            Section(
                '連接 4',
                CheckboxInput("wifi_enable_4", '啟用此連接'),
                TextInput("wifi_name_4", "SSID", validator=WifiSsidValidator()),
                TextInput("wifi_pass_4", '密碼', validator=WifiPassValidator()),
            ),
        ]

    def processData(self, data):
        # Save data to config
        super().processData(data)
        super().store()
        # Apply new WiFi settings
        WiFi.getSharedInstance().applyNewSettings()

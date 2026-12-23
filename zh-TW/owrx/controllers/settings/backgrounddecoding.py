from owrx.controllers.settings import SettingsFormController
from owrx.form.section import Section
from owrx.form.input import CheckboxInput, ServicesCheckboxInput
from owrx.breadcrumb import Breadcrumb, BreadcrumbItem
from owrx.controllers.settings import SettingsBreadcrumb


class BackgroundDecodingController(SettingsFormController):
    def getTitle(self):
        return '後臺解碼'

    def get_breadcrumb(self) -> Breadcrumb:
        return SettingsBreadcrumb().append(BreadcrumbItem('後臺解碼', "settings/backgrounddecoding"))

    def getSections(self):
        return [
            Section(
                '後臺解碼',
                CheckboxInput(
                    "services_enabled",
                    '啟用後臺解碼服務',
                ),
                ServicesCheckboxInput("services_decoders", '已啟用的服務'),
            ),
        ]

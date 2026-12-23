from owrx.controllers.settings import SettingsFormController
from owrx.form.section import Section
from owrx.form.input import CheckboxInput, ServicesCheckboxInput
from owrx.breadcrumb import Breadcrumb, BreadcrumbItem
from owrx.controllers.settings import SettingsBreadcrumb


class BackgroundDecodingController(SettingsFormController):
    def getTitle(self):
        return '后台解码'

    def get_breadcrumb(self) -> Breadcrumb:
        return SettingsBreadcrumb().append(BreadcrumbItem('后台解码', "settings/backgrounddecoding"))

    def getSections(self):
        return [
            Section(
                '后台解码',
                CheckboxInput(
                    "services_enabled",
                    '启用后台解码服务',
                ),
                ServicesCheckboxInput("services_decoders", '已启用的服务'),
            ),
        ]

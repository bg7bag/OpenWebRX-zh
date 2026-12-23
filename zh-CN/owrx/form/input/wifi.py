from owrx.form.input.validator import Validator
from owrx.form.error import ValidationError
import re

import logging

logger = logging.getLogger(__name__)


class WifiSsidValidator(Validator):
    def validate(self, key, value):
        # Allow for empty SSIDs which disable connection entry
        if len(value) > 0 and len(value) not in range(1, 33):
            raise ValidationError(key, 'WiFi SSID 长度必须为 1..32 个字符')
        # Do not allow any characters other than the ones below
        m = re.search(r"[^0-9A-Za-z\040-\057\072-\100\133-\140]", value)
        if m is not None:
            raise ValidationError(key, 'WiFi SSID 不能包含“{0}”字符'.format(m.group(0)))
        pass

class WifiPassValidator(Validator):
    def validate(self, key, value):
        # Allow for empty password which disable connection entry
        if len(value) > 0 and len(value) not in range(8, 64):
            raise ValidationError(key, 'WiFi 密码长度必须为 8..63 个字符')
        # Do not allow any characters other than the ones below
        m = re.search(r"[^\040-\176]", value)
        if m is not None:
            raise ValidationError(key, 'WiFi 密码仅限可打印字符')
        pass

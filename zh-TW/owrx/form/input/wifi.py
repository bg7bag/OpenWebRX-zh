from owrx.form.input.validator import Validator
from owrx.form.error import ValidationError
import re

import logging

logger = logging.getLogger(__name__)


class WifiSsidValidator(Validator):
    def validate(self, key, value):
        # Allow for empty SSIDs which disable connection entry
        if len(value) > 0 and len(value) not in range(1, 33):
            raise ValidationError(key, 'WiFi SSID 長度必須為 1..32 個字符')
        # Do not allow any characters other than the ones below
        m = re.search(r"[^0-9A-Za-z\040-\057\072-\100\133-\140]", value)
        if m is not None:
            raise ValidationError(key, 'WiFi SSID 不能包含「{0}」字符'.format(m.group(0)))
        pass

class WifiPassValidator(Validator):
    def validate(self, key, value):
        # Allow for empty password which disable connection entry
        if len(value) > 0 and len(value) not in range(8, 64):
            raise ValidationError(key, 'WiFi 密碼長度必須為 8..63 個字符')
        # Do not allow any characters other than the ones below
        m = re.search(r"[^\040-\176]", value)
        if m is not None:
            raise ValidationError(key, 'WiFi 密碼僅限可列印字符')
        pass

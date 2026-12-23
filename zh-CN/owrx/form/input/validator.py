from abc import ABC, abstractmethod
from owrx.form.error import ValidationError
from urllib.parse import urlparse
from typing import List

import re

class Validator(ABC):
    @abstractmethod
    def validate(self, key, value) -> None:
        pass


class RequiredValidator(Validator):
    def validate(self, key, value) -> None:
        if value is None or value.strip() == "":
            raise ValidationError(key, '此字段为必填项')


class Range(object):
    def __init__(self, start, end = None):
        self.start = start
        self.end = end if end is not None else start

    def isInRange(self, value):
        return self.start <= value <= self.end

    def __str__(self):
        if self.start == self.end:
            return str(self.start)
        return "{start}...{end}".format(**vars(self))


class RangeValidator(Validator):
    def __init__(self, minValue, maxValue):
        self.range = Range(minValue, maxValue)

    def validate(self, key, value) -> None:
        if value is None or value == "":
            return  # Ignore empty values
        if not self.range.isInRange(float(value)):
            raise ValidationError(
                key, '值必须介于 {min} 和 {max} 之间'.format(min=self.range.start, max=self.range.end)
            )


class RangeListValidator(Validator):
    def __init__(self, rangeList: List[Range]):
        self.rangeList = rangeList

    def validate(self, key, value) -> None:
        if not any(range for range in self.rangeList if range.isInRange(value)):
            raise ValidationError(
                key, '值超出允许范围 {}'.format(self._rangeStr())
            )

    def _rangeStr(self):
        return "[{}]".format(", ".join(str(r) for r in self.rangeList))


class AddressAndOptionalPortValidator(Validator):
    def validate(self, key, value) -> None:
        parts = value.split(":")
        if len(parts) > 2:
            raise ValidationError(key, '值包含过多冒号')

        if len(parts) > 1:
            try:
                port = int(parts[1])
            except ValueError:
                raise ValidationError(key, '端口号必须为数字')
            if not 0 <= port <= 65535:
                raise ValidationError(key, '端口号超出范围')


class UrlValidator(Validator):
    def validate(self, key, value) -> None:
        try:
            # allow empty URLs
            if not value:
                return
            result = urlparse(value)
            if result.scheme not in ["http", "https"] or not result.netloc:
                raise ValueError
        except ValueError:
            raise ValidationError(key, '值不是有效的 URL')


class AlsaDeviceValidator(Validator):
    def validate(self, key, value) -> None:
        if not re.fullmatch(r"\w+(:CARD=\w+(,DEV=\d+)?)?", value):
            raise ValidationError(key, '值不是有效的 ALSA 设备名称')


class RigCtlDeviceValidator(Validator):
    def validate(self, key, value) -> None:
        if not re.fullmatch(r"(/dev(/\w+)+)|(\w+(\.\w+)*(:\d+)?)", value):
            raise ValidationError(key, '值不是有效的设备名称或 IP 地址:端口')

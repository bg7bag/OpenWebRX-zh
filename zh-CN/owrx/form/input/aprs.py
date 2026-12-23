from owrx.form.input import DropdownEnum


class AprsBeaconSymbols(DropdownEnum):
    BEACON_RECEIVE_ONLY = ("R&", '仅接收 IGate')
    BEACON_HF_GATEWAY = ("/&", 'HF 网关')
    BEACON_IGATE_GENERIC = ("I&", '通用 Igate（请使用更具体的叠加符号）')
    BEACON_PSKMAIL = ("P&", 'PSKmail 节点')
    BEACON_TX_1 = ("T&", '路径设为 1 跳的 TX IGate')
    BEACON_WIRES_X = ("W&", "Wires-X")
    BEACON_TX_2 = ("2&", '路径设为 2 跳的 TX IGate')

    def __new__(cls, *args, **kwargs):
        value, description = args
        obj = object.__new__(cls)
        obj._value_ = value
        obj.description = description
        return obj

    def __str__(self):
        return "{description} ({symbol})".format(description=self.description, symbol=self.value)


class AprsAntennaDirections(DropdownEnum):
    DIRECTION_OMNI = None
    DIRECTION_N = "N"
    DIRECTION_NE = "NE"
    DIRECTION_E = "E"
    DIRECTION_SE = "SE"
    DIRECTION_S = "S"
    DIRECTION_SW = "SW"
    DIRECTION_W = "W"
    DIRECTION_NW = "NW"

    def __str__(self):
        return '全向' if self.value is None else self.value

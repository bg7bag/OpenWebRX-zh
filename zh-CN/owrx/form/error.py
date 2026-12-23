class FormError(Exception):
    def __init__(self, key, message):
        super().__init__('处理表单数据出错（{}）：{}'.format(key, message))
        self.key = key
        self.message = message

    def getKey(self):
        return self.key

    def getMessage(self):
        return self.message


class ValidationError(FormError):
    pass

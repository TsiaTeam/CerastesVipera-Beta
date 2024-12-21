"""
判断当前ip是不是cdn
"""
from modules.ip import IP
from config import cdnList

class CDN:
    def __init__(self):
        self.ip = IP()

    def isCdn(self, _ip: str) -> bool:
        if self.ip.isIp(_ip):
            for cdn in cdnList:
                if self.ip.inLan(_ip, cdn):
                    return True
        return False

if __name__ == '__main__':
    ip = "131.0.75.255"
    _cdn = CDN()
    print(_cdn.isCdn(ip))
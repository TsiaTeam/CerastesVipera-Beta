from ipdb import City
from modules.ip import IP

class Qqwry:
    def __init__(self, ipdbPath="data/qqwry.ipdb"):
        self.city = City(ipdbPath)
        self.ispName = ["阿里云", "华为云", "腾讯云", "京东云", "百度智能云", "金山云", "Kingsoft Cloud", "天翼云", "移动云", "联通云", "七牛云", "七彩云", "亚马逊云", "AWS", "抖音云", "Azure", "Microsoft Azure"]
        self.chinaIspName = ["中国移动", "中国电信", "中国联通", "铁通", "中国广电"]
        self._ip = IP()

    def isDirtyIp(self, ip: str) -> bool:
        """
        先采用黑名单的方式过滤云服务供应商, 后续测试白名单过滤效果[因为不知道网络供应商具体有哪些]
        如果是云服务器提供商, 那么就是脏ip, 返回True
        :rtype: bool
        :param ip: str 目前只支持ipv4
        :return: 云服务商返回True, 非云服务商返回False
        """
        if self.city.find(ip, "CN")[1] not in self.ispName:
            return False
        return True

    def filterIpcToIplist(self, ipc: str) -> list:
        """
        筛选出C段中非云服务商的ip
        :param ipc:
        :return:
        """
        ipList = []
        for ip in self._ip.ipcToIplist(ipc):
            if self.isDirtyIp(ip) is not True:
                ipList.append(ip)

        return ipList

    def filterIpcsToIplist(self, ipcs: list) -> list:
        """
        批量筛选出ip段中的非脏ip, 并将他们组合成列表
        :param ipcs: ["1.1.1.1/24", "2.2.2.2/24"]
        :return: ["1.1.1.254", "2.2.2.4", "2.2.2.5", ...]
        """
        ipList = []
        for ipc in ipcs:
            for ip in self.filterIpcToIplist(ipc):
                ipList.append(ip)

        return ipList

if __name__ == '__main__':
    isp = Qqwry()
    # print(isp.isDirtyIp("139.159.138.117"))
    print(isp.filterIpcToIplist("47.9.208.41/24"))
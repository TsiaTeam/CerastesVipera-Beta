from dns.resolver import Resolver, NoAnswer, NXDOMAIN, Timeout
from modules.logger import logger

class Nslookup:
    def __init__(self):
        self.resolver = Resolver()

    def getIp(self, domain: str) -> list:
        ip = ["0.0.0.0"]
        try:
            logger.log('INFOR', f"<nslookup> {domain} -- 开始解析")
            res = self.resolver.query(domain, "A")
            ip = []
            for values in res.response.answer:
                for value in values.items:
                    if value.rdtype == 1:
                        ip.append(value.address)
            logger.log('INFOR', f"<nslookup> {domain} -- 域名解析完成, 正在返回ip列表")
            return ip
        except NoAnswer:
            logger.log('ERROR', f"<nslookup> {domain} -- 域名格式错误, 无法解析")
            return ip
        except NXDOMAIN:
            logger.log('ERROR', f"<nslookup> {domain} -- 域名解析失败")
            return ip
        except Timeout:
            logger.log('ERROR', f"<nslookup> {domain} -- 域名解析超时")
            return ip
        except Exception as e:
            logger.log('ERROR', e)
            return ip

    def getIps(self, domains: list) -> list:
        ipList = []
        for domain in domains:
            ips = self.getIp(domain)
            for ip in ips:
                ipList.append(ip)
        return ipList

if __name__ == '__main__':
    nslookup = Nslookup()
    print(nslookup.getIp("baidu.com"))
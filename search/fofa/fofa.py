from requests import get
from urllib3 import disable_warnings
from ast import literal_eval
from base64 import b64encode
from config import fofaKeyList
from modules.logger import logger
import json

disable_warnings()

class Api:
    def __init__(self):
        self.key = next(iter(fofaKeyList))
        self.baseUrl = "https://fofa.info"
        self.userinfoApi = "/api/v1/info/my"
        self.searchApi = "/api/v1/search/all"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows; U; Windows NT 6.1; en-us) AppleWebKit/534.50 (KHTML, like Gecko) Version/5.1 Safari/534.50",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/png,image/svg+xml,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.8,zh-TW;q=0.7,zh-HK;q=0.5,en-US;q=0.3,en;q=0.2",
            "Accept-Encoding": "gzip, deflate, br, zstd",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "none",
            "Sec-Fetch-User": "?1"
        }
        self.burpsuiteProxy = {
            "http": "127.0.0.1:8888",
            "https": "127.0.0.1:8888"
        }
        self.fields = "ip,port,link,domain,icp,title,city"
        self.full = "full"
        self.searchData = None

    def setKey(self, key: str) -> None:
        self.key = key
        logger.log('INFOR', f"<fofa> fofa key已被修改为<< {key} >>")

    def getUserinfo(self) -> json:
        url = self.baseUrl + self.userinfoApi + "?key=" + self.key
        logger.log('INFOR', f"<fofa> 正在获取<< {self.key} >>的信息")
        jsonData = self.request(url)
        if jsonData["error"] == "false" or jsonData["error"] == "False":
            logger.log('INFOR', "<fofa> 获取完毕正在返回结果")
            return json.loads('{"email":"' + jsonData["email"] + '", "username":"' + jsonData["username"] + '", "fofa_point":"' + str(jsonData["fofa_point"]) + '"}')
        else:
            logger.log('ERROR', "<fofa> 获取失败")
            return json.loads('{"email":"null", "username":"null", "fofa_point":"null"}')

    def getUserinfoForConfigKey(self) -> dict:
        returnDict = {}
        for key in fofaKeyList:
            self.key = key
            returnDict[key] = self.getUserinfo()
        self.key = next(iter(fofaKeyList))
        return returnDict

    def search(self, syntax: str, page=1, pageSize=10000) -> None:
        """
        :param syntax 搜索语法
        :param page 当前页数
        :param pageSize 页面数据量大小
        :url https://fofa.info/api/v1/search/all?key={key}&qbase64={base64(search syntax)}&page=1&size=100&full=full&fields=ip,port,host,domain,icp,title,city
        """
        logger.log('INFOR', f"<fofa> 搜索语法<< {syntax} >>")
        url = self.baseUrl + self.searchApi\
              + "?key=" + self.key\
              + "&qbase64=" + str(b64encode(syntax.encode("utf-8")), encoding="utf-8")\
              + "&page=" + str(page)\
              + "&size=" + str(pageSize)\
              + "&full=full&fields=" + self.fields
        # logger.log('INFOR', "<fofa> 正在获取查询结果")
        jsonData = self.request(url)
        if jsonData["error"] == "false" or jsonData["error"] == "False":
            # logger.log('DEBUG', "<fofa> 正在返回查询结果")
            self.searchData = jsonData["results"]
        else:
            self.searchData = []
            # logger.log('DEBUG', f"<fofa> 资源获取失败, 请检查<< {syntax} >>该语法是否存在错误")
            logger.log('ERROR', f"<fofa> 资源获取失败, 积分不足")

    def getSearchByLen(self, length=100, start=0) -> list:
        returnData = []
        end = length + start
        if len(self.searchData) < end:
            end = len(self.searchData)
        for index in range(start, end, 1):
            returnData.append(self.searchData[index])
        return returnData

    def request(self, url) -> json:
        try:
            res = get(url=url, headers=self.headers)
            logger.log('DEBUG',
                "\n------------++++------------\n" +
                "请求目标: " + url + "\n" +
                "响应状态: " + str(res.status_code) + "\n" +
                # "响应内容: " + str(res.content, encoding="utf-8") + "\n" +
                "------------++++------------\n"
            )
            content = self.jsonReplace(res.content.decode("utf-8"))
            return json.loads(json.dumps(literal_eval(content)))
        except Exception as e:
            logger.log('ERROR', e)
            return json.loads('{"error": "true", "data":"null"}')

    @staticmethod
    def jsonReplace(content: str) -> str:
        return content.replace("false", '"false"').replace("False", '"False"').replace("true", '"true"').replace("True", '"True"').replace("null", '"null"').replace("None", '"None"').replace("\r", "").replace("\n", "")

if __name__ == '__main__':
    from modules.table import Table
    api = Api()
    """ get first userinfo """
    # userinfo = api.getUserinfo()
    # table = Table()
    # table.setHead(["email", "username", "剩余F点"])
    # for _key in userinfo:
    #     table.setColumn(userinfo[_key], 1)
    # table.addRow()
    # print(table.table)
    """ get all userinfo """
    # allUserinfo = api.getUserinfoForConfigKey()
    # table = Table()
    # table.setHead(["key", "email", "username", "剩余F点"])
    # for userinfo in allUserinfo:
    #     table.setColumn(userinfo, 1)
    #     for _key in allUserinfo[userinfo]:
    #         table.setColumn(allUserinfo[userinfo][_key])
    #     table.addRow()
    # print(table.table)
    """ get resource """
    api.search('ip="161.189.17.5"')
    print(api.getSearchByLen(100))
    table = Table()
    table.setHead(["ip", "port", "host", "domain", "icp", "title", "city"])
    # print(api.searchData)
    # api.getSearchByLen(100) = [['120.76.237.224', '6050', 'http://szcea.org.cn:6050', 'szcea.org.cn', '', '错误页面', 'Shenzhen'], ['120.76.237.224', '80', 'http://szcea.org.cn', 'szcea.org.cn', '', 'Apache Tomcat/7.0.82 - Error report']]
    for values in api.getSearchByLen(100):
        values[5] = values[5].replace("\'", "")
        table.setColumns(values, 1)
        table.addRow()
    print(table.table)
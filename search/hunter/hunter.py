import json
from base64 import b64encode
from requests import get
from time import sleep
from tqdm import tqdm
from config import hunterKeyList
from search.fofa.fofa import Api as FofaApi
from modules.logger import logger
from modules.history import History
from datetime import datetime

class Api(FofaApi):
    def __init__(self):
        self.key = next(iter(hunterKeyList))
        self.baseUrl = "https://hunter.qianxin.com"
        self.searchApi = "/openApi/search"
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
        self.searchData = None
        self.history = History()

    def setKey(self, key: str) -> None:
        self.key = key

    """
        :url https://hunter.qianxin.com/openApi/search?api-key={key}&search={base64(search syntax)}&page=1&page_size=10
    """
    def search(self, syntax: str, page=1, pageSize=10) -> None:
        try:
            tempDict = []
            returnDict = []
            datas = self.history.isSearched(syntax, datetime.now().timestamp())
            if datas:
                if json.JSONDecoder().decode(datas[0][0])["data"]["total"] > 0:
                    # 如果有当天搜索记录直接拿来用
                    logger.log('INFOR', f"<hunter> 搜索语法<< {syntax} >>今日已被搜索, 正在查询搜索记录")
                    for data in datas:
                        jsonData = json.JSONDecoder().decode(data[0])
                        if jsonData["data"] is not None:
                            for values in jsonData["data"]["arr"]:
                                tempDict.append(values["ip"])
                                tempDict.append(values["port"])
                                tempDict.append(values["url"])
                                tempDict.append(values["domain"])
                                tempDict.append(values["number"])
                                tempDict.append(values["web_title"])
                                tempDict.append(values["city"])
                                returnDict.append(tempDict)
                                tempDict = []
                    self.searchData = returnDict
                    return

            logger.log('INFOR', f"<hunter> 搜索语法<< {syntax} >>")
            url = self.baseUrl + self.searchApi\
                  + "?api-key=" + self.key\
                  + "&search=" + str(b64encode(syntax.encode("utf-8")), encoding="utf-8").replace("=", "")\
                  + "&page=" + str(page)\
                  + "&page_size=" + str(pageSize)

            # logger.log('INFOR', "<hunter> 稍等一下, 正在获取所有结果")
            jsonData = self.request(url)
            if jsonData["data"] is not None:
                self.history.insertToHistory(syntax, json.dumps(jsonData), datetime.now().strftime("%Y-%m-%d"))
                # logger.log('DEBUG', "<hunter> 正在返回查询结果")
                if jsonData["data"]["total"] != 0:
                    for values in jsonData["data"]["arr"]:
                        tempDict.append(values["ip"])
                        tempDict.append(values["port"])
                        tempDict.append(values["url"])
                        tempDict.append(values["domain"])
                        tempDict.append(values["number"])
                        tempDict.append(values["web_title"])
                        tempDict.append(values["city"])
                        returnDict.append(tempDict)
                        tempDict = []

                    pageTotal = jsonData["data"]["total"] / 100
                    if pageTotal >= 1:
                        # 从第二页开始, +2是防止漏掉最后一页非整数页
                        for pageIndex in tqdm(range(2, int(pageTotal) + 2),
                                              desc='Get Hunter Data',
                                              unit='records',
                                              ncols=80,
                                              bar_format="{l_bar}{bar}| {n_fmt}/{total_fmt} [{rate_fmt}]\n"):
                            url = self.baseUrl + self.searchApi \
                                  + "?api-key=" + self.key \
                                  + "&search=" + str(b64encode(syntax.encode("utf-8")), encoding="utf-8").replace("=", "") \
                                  + "&page=" + str(pageIndex) \
                                  + "&page_size=" + str(pageSize)

                            sleep(3)
                            jsonData = self.request(url)
                            self.history.insertToHistory(syntax, json.dumps(jsonData), datetime.now().strftime("%Y-%m-%d"))
                            if jsonData["data"] is not None:
                                for values in jsonData["data"]["arr"]:
                                    tempDict.append(values["ip"])
                                    tempDict.append(values["port"])
                                    tempDict.append(values["url"])
                                    tempDict.append(values["domain"])
                                    tempDict.append(values["number"])
                                    tempDict.append(values["web_title"])
                                    tempDict.append(values["city"])
                                    returnDict.append(tempDict)
                                    tempDict = []

                self.searchData = returnDict
            else:
                # logger.log('ERROR', f"<hunter> 资源获取失败, 请检查<< {syntax} >>该语法是否存在错误")
                logger.log('ERROR', f"<hunter> 资源获取失败, 积分不足或语法错误! 已跳过hunter搜索")
                self.searchData = []
                return
        except Exception as e:
            logger.log('ERROR', e)
            self.searchData = []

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
            return json.JSONDecoder().decode(content)
        except Exception as e:
            logger.log('ERROR', e)
            return json.loads('{"error": "true", "data":"null"}')

    def jsonReplace(self, content: str) -> str:
        return content.replace("\r", "").replace("\n", "")

if __name__ == '__main__':
    from modules.table import Table
    api = Api()
    api.search('domain="baidu.com"')
    table = Table()
    table.setHead(["ip", "port", "host", "domain", "icp", "title", "city"])
    for _values in api.getSearchByLen(10):
        table.setColumns(_values)
        table.addRow()
    print(table.table)
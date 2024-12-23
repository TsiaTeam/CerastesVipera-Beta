from requests import get, post
from urllib.parse import quote
from search.fofa.fofa import Api
from ast import literal_eval
from config import domainWhiteList
from modules.logger import logger
import json

"""
:param self.domainList [[],[]...] 被companyId划分的列表
:param self.afterFilterDomainList ['',''...] 去重后的self.domainList
:param self.nameAndDomainDict {'companyName':[domainList]...} 根据公司名划分的域名列表
"""
class TYC:
    def __init__(self):
        self.baseUrl = "https://api9.tianyancha.com"
        self.baseCapiUrl = "https://capi.tianyancha.com"
        self.searchCompanyApiUrl = "/services/v3/search/sNorV3/{{payload}}"
        self.headers = {
            "Accept": "*/*",
            "Accept-Encoding": "gzip, deflate",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/127.0.0.0 Safari/537.36 Edg/127.0.0.0",
            "Version": "TYC-XCX-WX",
            "Authorization": "0###oo34J0QgiddoUHQOSw-mT89z9Pjk###1709546034497###5171f75dd91f44a6a8f23b5d31092a39",
            "X-AUTH-TOKEN": "eyJkaXN0aW5jdF9pZCI6IjE3ZDFjNWVhMzZjNGY2LTA5ZjU2NWUwNWViNTZjLTFjMzA2ODUxLTIwNzM2MDAtMTdkMWM1ZWEzNmRiMzYiLCJsaWIiOnsiJGxpYiI6ImpzIiwiJGxpYl9tZXRob2QiOiJjb2RlIiwiJGxpYl92ZXJzaW9uIjoiMS4xNS4yNCJ9LCJwcm9wZXJ0aWVzIjp7IiR0aW1lem9uZV9vZmZzZXQiOi00ODAsIiRzY3JlZW5faGVpZ2h0IjoxMDgwLCIkc2NyZWVuX3dpZHRoIjoxOTIwLCIkbGliIjoianMiLCIkbGliX3ZlcnNpb24iOiIxLjE1LjI0IiwiJGxhdGVzdF90cmFmZmljX3NvdXJjZV90eXBlIjoi6Ieq54S25pCc57Si5rWB6YePIiwiJGxhdGVzdF9zZWFyY2hfa2V5d29yZCI6IuacquWPluWIsOWAvCIsIiRsYXRlc3RfcmVmZXJyZXIiOiJodHRwczovL3d3dy5nb29nbGUuY29tLyIsImN1cnJlbnRfdXJsIjoiaHR0cHM6Ly93d3cudGlhbnlhbmNoYS5jb20vc2VhcmNoP2tleT0lRTYlOUQlQUQlRTUlQjclOUUlRTYlOTklQUUlRTUlODUlQjQlRTQlQkMlODElRTQlQjglOUElRTclQUUlQTElRTclOTAlODYlRTUlOTAlODglRTQlQkMlOTklRTQlQkMlODElRTQlQjglOUEiLCJyZWZlcnJlciI6Imh0dHBzOi8vd3d3LnRpYW55YW5jaGEuY29tL3NlYXJjaD9rZXk9JUU2JTlEJUFEJUU1JUI3JTlFJUU2JTk5JUFFJUU1JTg1JUI0JUU0JUJDJTgxJUU0JUI4JTlBJUU3JUFFJUExJUU3JTkwJTg2JUU1JTkwJTg4JUU0JUJDJTk5JUU0JUJDJTgxJUU0JUI4JTlBIiwidHljaWQiOiI0MmMxZTY1MDQ0ZjYxMWVjYmIxZDY3ZmJiYzEwN2U3NSIsIm5hbWUiOiLmna3lt57mma7lhbTkvIHkuJrnrqHnkIblkIjkvJnkvIHkuJoiLCJtb2R1bGUiOiLkvJjotKjlrp7lkI3orqTor4EiLCIkaXNfZmlyc3RfZGF5IjpmYWxzZX0sImFub255bW91c19pZCI6IjE3ZDFjNWVhMzZjNGY2LTA5ZjU2NWUwNWViNTZjLTFjMzA2ODUxLTIwNzM2MDAtMTdkMWM1ZWEzNmRiMzYiLCJ0eXBlIjoidHJhY2siLCJldmVudCI6InNlYXJjaF9yZXN1bHRfZXhwdXJlIiwiX3RyYWNrX2lkIjo3MjUyNDM3Mjd9",
            "Connection": "close"
        }
        self.searchCompanyIcpApi = "/cloud-intellectual-property/intellectualProperty/icpRecordList"
        self.domainList = []
        self.afterFilterDomainList = []
        self.nameAndDomainDict = {}

    """
    将备案的域名添加到domainList中
    """
    def searchCompanyIcp(self, companyId: int, page=1, pageSize=1000) -> None:
        try:
            url = self.baseCapiUrl + self.searchCompanyIcpApi\
                  + "?id=" + str(companyId)\
                  + "&pageSize" + str(pageSize)\
                  + "&pageNum=" + str(page)
            logger.log('INFOR', f"<tyc> 正在获取天眼查获取公司ID为<< {companyId} >>的备案域名")
            res = get(url, headers=self.headers)
            jsonData = self.bytesToJson(res.content)
            if jsonData["data"]["itemTotal"] == 0:
                self.domainList.append([])
                logger.log('ERROR', f"<tyc> 没有搜索到<< {companyId} >>备案域名")
            else:
                tempList = []
                logger.log('INFOR', "<tyc> 开始整理域名")
                for values in jsonData["data"]["item"]:
                    tempList.append(values["ym"])
                self.domainList.append(tempList)
        except Exception as e:
            logger.log('ERROR', e)

    def searchCompany(self, companyName: str) -> None:
        try:
            url = self.baseUrl + self.searchCompanyApiUrl.replace("{{payload}}", quote(companyName))
            logger.log('INFOR', f"<tyc> 开始搜索关于<< {companyName} >>的资产")
            res = get(url, headers=self.headers)
            jsonData = self.bytesToJson(res.content)
            if jsonData["data"]["companyCount"] == 0:
                logger.log('ERROR', f"<tyc> 没有找到关于<< {companyName} >>的资产")
            else:
                domainListIndex = 0
                logger.log('INFOR', "<tyc> 正在整理资产")
                for values in jsonData["data"]["companyList"]:
                    # 所有域名添加到domainList
                    self.searchCompanyIcp(values["id"])
                    self.addDomainList(values["emailList"], domainListIndex)
                    # domainList按照公司名划分
                    self.nameAndDomainDict[values["name"].replace("<em>", "").replace("</em>", "")] = self.domainList[domainListIndex]
                    domainListIndex = domainListIndex + 1

                # 去除domainList中的重复域名
                self.filterDomainList()
                logger.log('INFOR', f"<tyc> 关于<< {companyName} >>资产检索完毕")
        except Exception as e:
            logger.log('ERROR', e)

    @staticmethod
    def bytesToJson(byteArr: bytes) -> json:
        return json.loads(json.dumps(literal_eval(Api.jsonReplace(byteArr.decode("utf-8")))))

    @staticmethod
    def cutEmailDomain(email: str) -> str:
        return email[email.find('@') + 1:]

    def cutEmailDomainList(self, emailList: list) -> list:
        tempList = []
        for email in emailList:
            tempList.append(self.cutEmailDomain(email))
        return tempList

    """
    筛选emailList中不在白名单, 且不重复的邮箱域名
    筛选后的邮箱域名加入到domainList中
    """
    def addDomainList(self, emailList: list, domainListIndex: int) -> None:
        logger.log('INFOR', "<tyc> 正在筛选并添加邮箱域名")
        for domain in self.cutEmailDomainList(emailList):
            if domain not in domainWhiteList:
                if domain not in self.domainList[domainListIndex]:
                    self.domainList[domainListIndex].append(domain)

    def addDomainDict(self, companyName: str, domainListIndex: int) -> None:
        self.nameAndDomainDict[companyName] = self.domainList[domainListIndex]

    def filterDomainList(self) -> None:
        logger.log('INFOR', "<tyc> 正在将所有搜索到的域名去重")
        for values in self.domainList:
            for value in values:
                if value not in self.afterFilterDomainList:
                    self.afterFilterDomainList.append(value)

"""
tyc.domainList = [['szcaee.cn', 'szcaee.net', 'cn-cde.cn', 'cn-cde.com', 'szcaee.com.cn'], [], ['panox.com', 'labpano.net', 'labpano.com', 'pisofttech.com'], ['luoohu.com', 'sznews.cn', 'sznews.net.cn', 'szed.com', 'sznews.com', 'szmil.com', 'szlilun.com'], ['160mall.com', 'szmall.com', 'eszmall.com', 'shenzhenmall.com.cn'], ['szmetroadcd.com'], ['szmetroad.com'], ['yholink.com', 'yhosz.com'], ['leaguer.com.cn'], ['cuecl.com'], ['asensing.com'], ['ftzinfo.cn'], ['cnci.net.cn', 'cnicif.com', 'artshenzhen.com'], ['aoyadianzi.cn', 'aoyagps.cc', 'aoyagps.com.cn', 'uzuncorp.com'], [], ['sznews.com'], ['bctrip.cn', 'yishouyou.com.cn', 'shenzhenbaoyeguolv.cn'], ['sznews.com'], ['emgstone.com'], ['szplus.com']]
tyc.afterFilterDomainList = ['szcaee.cn', 'szcaee.net', 'cn-cde.cn', 'cn-cde.com', 'szcaee.com.cn', 'panox.com', 'labpano.net', 'labpano.com', 'pisofttech.com', 'luoohu.com', 'sznews.cn', 'sznews.net.cn', 'szed.com', 'sznews.com', 'szmil.com', 'szlilun.com', '160mall.com', 'szmall.com', 'eszmall.com', 'shenzhenmall.com.cn', 'szmetroadcd.com', 'szmetroad.com', 'yholink.com', 'yhosz.com', 'leaguer.com.cn', 'cuecl.com', 'asensing.com', 'ftzinfo.cn', 'cnci.net.cn', 'cnicif.com', 'artshenzhen.com', 'aoyadianzi.cn', 'aoyagps.cc', 'aoyagps.com.cn', 'uzuncorp.com', 'bctrip.cn', 'yishouyou.com.cn', 'shenzhenbaoyeguolv.cn', 'emgstone.com', 'szplus.com']
tyc.nameAndDomainDict = {'深圳文化产权交易所有限公司': ['szcaee.cn', 'szcaee.net', 'cn-cde.cn', 'cn-cde.com', 'szcaee.com.cn'], '北京畅达天下广告有限公司': [], '圆周率科技（常州）有限公司': ['panox.com', 'labpano.net', 'labpano.com', 'pisofttech.com'], '深圳新闻网传媒股份有限公司': ['luoohu.com', 'sznews.cn', 'sznews.net.cn', 'szed.com', 'sznews.com', 'szmil.com', 'szlilun.com'], '深圳报业电子商务有限公司': ['160mall.com', 'szmall.com', 'eszmall.com', 'shenzhenmall.com.cn'], '成都深报地铁传媒有限公司': ['szmetroadcd.com'], '深圳报业地铁传媒有限公司': ['szmetroad.com'], '深圳友浩车联网股份有限公司': ['yholink.com', 'yhosz.com'], '深圳力合报业大数据中心有限公司': ['leaguer.com.cn'], '中联实业股份有限公司': ['cuecl.com'], '广东导远科技有限公司': ['asensing.com'], '中国自贸区信息港（横琴）股份有限公司': ['ftzinfo.cn'], '深圳国际文化产业博览交易会有限公司': ['cnci.net.cn', 'cnicif.com', 'artshenzhen.com'], '深圳市奥亚电子有限公司': ['aoyadianzi.cn', 'aoyagps.cc', 'aoyagps.com.cn', 'uzuncorp.com'], '深圳报业教育传媒集团有限公司': [], '深圳报业集团控股公司': ['sznews.com'], '深圳市报春国际旅游集团有限公司': ['bctrip.cn', 'yishouyou.com.cn', 'shenzhenbaoyeguolv.cn'], '深圳报业集团发行物流有限公司': ['sznews.com'], '深圳未来人居产业创新有限公司': ['emgstone.com'], '深圳晚报发展有限公司': ['szplus.com']}
"""
if __name__ == '__main__':
    tyc = TYC()
    tyc.searchCompany("深圳报业集团")
    print(tyc.domainList)
    print(tyc.afterFilterDomainList)
    print(tyc.nameAndDomainDict)
from os import listdir, remove
# import modules
from modules.project import Project
from modules.database import Database
from modules.color import Color
from modules.cdn import CDN
from modules.banner import banner
from modules.table import Table
from modules.ip import IP
from modules.logger import logger
# import search
from search.fofa.fofa import Api as fofaApi
from search.hunter.hunter import Api as hunterApi
from search.tyc.tyc import TYC as tycApi
from search.nslookup.nslookup import Nslookup as nslookupApi
from search.oneforall.ofa import oneforall
from search.icp.icp import ICP as icpApi
# import config
from config import csvOutputPath, logPath, projectPath

class Main:
    def __init__(self):
        banner()
        # project
        self._pid = "-1"
        self._pname = None
        # other
        self._db = None
        self._color = None
        self._project = Project()
        self._ip = None
        self._cdn = None
        self._console = None
        self._table = None
        # search
        self._fofa = None
        self._hunter = None
        self._tyc = None
        self._icp = None
        self._nslookup = None
        self._ofa = None
        # base
        self._searchSyntax = None
        self._searchType = None
        self._page = 1
        self._fofaSize = 1000
        self._hunterSize = 100
        self._selectSize = 10   # 数据库查询条数
        self._useIpToC = True
        self._clearHistory = True
        self._clearHistoryOLD = True
        self._out = csvOutputPath

    # 设置参数 -- start
    def setTable(self) -> None:
        self._table = Table()

    def setFofa(self) -> None:
        self._fofa = fofaApi()

    def setHunter(self) -> None:
        self._hunter = hunterApi()

    def setTYC(self) -> None:
        self._tyc = tycApi()

    def setIcp(self) -> None:
        self._icp = icpApi()

    def setNslookup(self) -> None:
        self._nslookup = nslookupApi()

    def setCDN(self) -> None:
        self._cdn = CDN()

    def setIp(self) -> None:
        self._ip = IP()

    def setUseIpToC(self, use: bool):
        if use:
            logger.log('DEBUG', "<main> 开启搜索ip段")
        else:
            logger.log('DEBUG', "<main> 关闭搜索ip段")
        self._useIpToC = use

    def setPage(self, page: int) -> None:
        self._page = page

    def setFofaSize(self, size: int) -> None:
        self._fofaSize = size

    def setHunterSize(self, size: int) -> None:
        self._hunterSize = size

    def setSelectSize(self, size: int) -> None:
        self._selectSize = size

    def setOut(self, output: str) -> None:
        self._out = output

    def setClearHistory(self, clear: bool) -> None:
        self._clearHistory = clear

    def setClearHistoryOLD(self, clear: bool) -> None:
        # 标记用户最开始设置的清除状态
        self._clearHistoryOLD = clear

    def setSearchSyntax(self, searchSyntax: str) -> None:
        self._searchSyntax = searchSyntax

    def setSearchType(self, searchType: str) -> None:
        self._searchType = searchType

    def setProjectId(self, pName: str) -> bool:
        pid = self._project.getProjectId(pName)
        if pid != "-1":
            self._pid = pid
            logger.log('DEBUG', f"<main> 切换到<< {pName} >>项目")
            return True
        else:
            logger.log('ERROR', "<main> 项目不存在, 请先创建")
            return False

    def setProjectName(self, pName: str):
        self._pname = pName

    def getProjectName(self) -> str:
        if self._pname is not None:
            return self._pname
        else:
            return "None"

    def getClearHistoryOLD(self) -> bool:
        return self._clearHistoryOLD

    # 设置参数 -- end

    # 项目操作 -- start
    def createProject(self, pName: str) -> bool:
        # 创建项目
        if self._project.create(pName):
            # 使用项目
            self.setProjectId(pName)
            return True
        else:
            return False

    def useProject(self, pName: str) -> bool:
        if self.setProjectId(pName):
            self._pname = pName
            return True
        else:
            return False

    def listProject(self) -> None:
        self.setTable()
        self._table.setHead(["project name"])
        projects = self._project.getAllProject()
        for project in projects:
            self._table.setColumn(project, projects[project])
            self._table.addRow()
        print(self._table.table)

    def dumpProject(self, file=None, title=None) -> bool:
        return self._project.dump(self._pid, self._out + file, title)

    def clearProject(self) -> bool:
        return self._project.clear(self._pid)

    def showProject(self) -> None:
        self.setTable()
        self._table.setHead(["项目id", "项目名称", "搜索类型", "搜索语法", "显示状态"])
        options = self._project.show(self._pid)
        self._table.setColumns(options)
        self._table.addRow()
        print(self._table.table)

    def showConfig(self) -> None:
        self.setTable()
        self._table.setHead(["是否开启C段搜索", "是否保留历史数据", "fofa搜索条数", "hunter搜索条数", "输出路径", "数据库查询条数"])
        datas = [
            str(self._useIpToC),
            str(not self._clearHistory),
            str(self._fofaSize),
            str(self._hunterSize),
            str(self._out),
            str(self._selectSize)
        ]
        self._table.setColumns(datas)
        self._table.addRow()
        print(self._table.table)

    def deleteProject(self) -> bool:
        return self._project.delete(self._pid)

    def selectProject(self) -> None:
        self.setTable()
        print(f"该项目共有<< {self._project.countFusionData(self._pid)} >>条数据")
        self._table.setHead(["项目id", "ip", "端口", "主机", "域名", "icp备案", "网页title", "城市", "显示状态"])
        datas = self._project.selectFusionData(self._pid, self._selectSize, "-2")
        for data in datas:
            self._table.setColumns(data)
            self._table.addRow()
        print(self._table.table)

    def updateProject(self) -> None:
        logger.log('ALERT', "<main> 功能点尚未完善~")

    def loadProject(self) -> None:
        logger.log('ALERT', "<main> 功能点尚未完善~")

    def dropProject(self, pName: str) -> bool:
        self.useProject(pName)
        return self._project.drop(self._pid)

    # 项目操作 -- end

    # 搜索数据 -- start
    def startFromTyc(self, componyName: str) -> None:
        """
        已知公司模糊名称
        1. 天眼查获取域名列表 -> tyc.afterFilterDomainList
        2. 转换成ip, 并将域名与ip对应转换为字典
        3. ip去重（查看是否有重复的ip）
        4. 去掉cdn的ip
        5. 所有ip转为C段后去重 -> ip.ipsToc(ipList)
        6. > oneforall搜索域名资产
        7. > fofa, hunter搜索域名
        8. > fofa, hunter搜索不重复的ip段
        9. > 融合fofa, hunter数据
        10. > fusion精准去重
        :return:
        """
        # 默认清理项目历史数据
        if self._clearHistory:
            self._project.clear(self._pid)

        self.setTYC()
        self.setNslookup()
        self.setCDN()
        self.setIp()
        self._tyc.searchCompany(componyName)
        domainDict = {}     # 域名: ips
        ipList = []         # 不重复的ip
        ofaDomainList = []  # oneforall获取到的子域名列表

        # 获取 根 域名
        domainList = self._tyc.afterFilterDomainList

        if len(domainList) == 0:
            logger.log('ALERT', "<main> 未收集到相关资产")
        else:
            # 直接搜索域名资产
            fofaData = []
            hunterData = []
            for domain in domainList:
                self.setFofa()
                self._fofa.search(f'domain="{domain}"', self._page, self._fofaSize)
                fofaRES = self._fofa.getSearchByLen(100000)
                for res in fofaRES:
                    if res[3] == "":
                        res[3] = domain
                    res[5] = res[5].replace("\'", "").replace(";", "").replace("&", "").replace("#", "").replace(",", "")
                    res[6] = res[6].replace("\'", "").replace(";", "").replace("&", "").replace("#", "").replace(",", "")
                    fofaData.append(res)

                self.setHunter()
                self._hunter.search(f'domain="{domain}"', self._page, self._hunterSize)
                hunterRES = self._hunter.getSearchByLen(100000)
                if hunterRES:
                    for res in hunterRES:
                        if res[3] == "":
                            res[3] = domain
                        res[5] = res[5].replace("\'", "").replace(";", "").replace("&", "").replace("#", "").replace(",", "")
                        res[6] = res[6].replace("\'", "").replace(";", "").replace("&", "").replace("#", "").replace(",", "")
                        hunterData.append(res)

            # 将fofa, hunter数据添加到各自的表中[使用域名搜索]
            self._project.insertToFofaData(fofaData, self._pid)
            self._project.insertToHunterData(hunterData, self._pid)

            # 搜索ip段
            if self._useIpToC:
                # 通过oneforall获取子域名, 将域名资产不重复的、不是根域名的, 加入到ofaDomainList中
                for domain in domainList:
                    res = oneforall(domain)
                    for i in res:
                        if i["subdomain"] not in ofaDomainList and i["subdomain"] not in domainList:
                            ofaDomainList.append(i["subdomain"])

                # 将获取的域名解析成ip, 并将ip + 域名形成对应关系
                for domain in ofaDomainList:
                    domainDict[domain] = []
                    ips = self._nslookup.getIp(domain)
                    """
                    无法解析 + 全是cdn ip的域名不要
                    """
                    for ip in ips:
                        # 去掉解析失败的域名
                        if ip == "0.0.0.0":
                            break
                        else:
                            # 去掉cdn ip
                            if self._cdn.isCdn(ip):
                                pass
                            else:
                                # 1. 将不重复的ip加入到dict(域名, ip)中
                                # 2. 将不重复的ip记录
                                if ip not in ipList and ip != "0.0.0.0":
                                    ipList.append(ip)
                                    domainDict[domain].append(ip)

                # 获取不重复的ip段
                ipSegment = self._ip.ipsToC(ipList)
                # fofa搜索ip段
                fofaData = []
                hunterData = []
                for segment in ipSegment:
                    # 新建fofa查询
                    self.setFofa()
                    self._fofa.search(f'ip="{segment}"', self._page, self._fofaSize)
                    fofaRES = self._fofa.getSearchByLen(100000)
                    for res in fofaRES:
                        res[5] = res[5].replace("\'", "").replace(";", "").replace("&", "").replace("#", "").replace(",","")
                        res[6] = res[6].replace("\'", "").replace(";", "").replace("&", "").replace("#", "").replace(",","")
                        fofaData.append(res)

                    # 新建hunter查询
                    self.setHunter()
                    self._hunter.search(f'ip="{segment}"', self._page, self._hunterSize)
                    hunterRES = self._hunter.getSearchByLen(100000)
                    if hunterRES:
                        for res in hunterRES:
                            res[5] = res[5].replace("\'", "").replace(";", "").replace("&", "").replace("#", "").replace(",","")
                            res[6] = res[6].replace("\'", "").replace(";", "").replace("&", "").replace("#", "").replace(",","")
                            hunterData.append(res)

                # 将fofa, hunter数据添加到各自的表中[使用ip段]
                self._project.insertToFofaData(fofaData, self._pid)
                self._project.insertToHunterData(hunterData, self._pid)

            # 将fofa, hunter数据融合进fusion中
            self._project.merge(self._pid)
            # fusion精准去重
            self._project.filter("fusionData", self._pid, 0)
            # fusion智能去重
            self._project.filter("fusionData", self._pid, 1)
            # fofa, hunter双重去重
            self._project.filter("fofaData", self._pid, 0)
            self._project.filter("fofaData", self._pid, 1)
            self._project.filter("hunterData", self._pid, 0)
            self._project.filter("hunterData", self._pid, 1)

            logger.log('INFOR', "<main> 信息收集已完成, 可以通过dump命令导出结果")

    def startFromIcp(self, componyName: str):
        """
        跟startFromTyc一样只不过开头域名更加精准
        :param componyName:
        :return:
        """
        if self._clearHistory:
            self._project.clear(self._pid)

        self.setNslookup()
        self.setCDN()
        self.setIp()
        self.setIcp()
        self._icp.searchDomainByCompanyName(componyName)
        domainDict = {}     # 域名: ips
        ipList = []         # 不重复的ip
        ofaDomainList = []  # oneforall获取到的子域名列表

        # 获取 根 域名
        domainList = self._icp.domainList

        if len(domainList) == 0:
            logger.log('ALERT', "<main> 未收集到相关资产")
        else:
            # 直接搜索域名资产
            fofaData = []
            hunterData = []
            for domain in domainList:
                self.setFofa()
                self._fofa.search(f'domain="{domain}"', self._page, self._fofaSize)
                fofaRES = self._fofa.getSearchByLen(100000)
                for res in fofaRES:
                    if res[3] == "":
                        res[3] = domain
                    res[5] = res[5].replace("\'", "").replace(";", "").replace("&", "").replace("#", "").replace(",", "")
                    res[6] = res[6].replace("\'", "").replace(";", "").replace("&", "").replace("#", "").replace(",", "")
                    fofaData.append(res)

                self.setHunter()
                self._hunter.search(f'domain="{domain}"', self._page, self._hunterSize)
                hunterRES = self._hunter.getSearchByLen(100000)
                if hunterRES:
                    for res in hunterRES:
                        if res[3] == "":
                            res[3] = domain
                        res[5] = res[5].replace("\'", "").replace(";", "").replace("&", "").replace("#", "").replace(",", "")
                        res[6] = res[6].replace("\'", "").replace(";", "").replace("&", "").replace("#", "").replace(",", "")
                        hunterData.append(res)

            # 将fofa, hunter数据添加到各自的表中[使用域名搜索]
            self._project.insertToFofaData(fofaData, self._pid)
            self._project.insertToHunterData(hunterData, self._pid)

            # 搜索ip段
            if self._useIpToC:
                # oneforall获取子域名
                for domain in domainList:
                    res = oneforall(domain)
                    for i in res:
                        if i["subdomain"] not in ofaDomainList and i["subdomain"] not in domainList:
                            ofaDomainList.append(i["subdomain"])

                # 将获取的域名解析成ip, 并将ip + 域名形成对应关系
                for domain in ofaDomainList:
                    domainDict[domain] = []
                    ips = self._nslookup.getIp(domain)
                    """
                    无法解析 + 全是cdn ip的域名不要
                    """
                    for ip in ips:
                        # 去掉解析失败的域名
                        if ip == "0.0.0.0":
                            break
                        else:
                            # 去掉cdn ip
                            if self._cdn.isCdn(ip):
                                pass
                            else:
                                # 1. 将不重复的ip加入到dict(域名, ip)中
                                # 2. 将不重复的ip记录
                                if ip not in ipList and ip != "0.0.0.0":
                                    ipList.append(ip)
                                    domainDict[domain].append(ip)

                # 获取不重复的ip段
                ipSegment = self._ip.ipsToC(ipList)
                # fofa, hunter搜索ip段
                fofaData = []
                hunterData = []
                for segment in ipSegment:
                    # 新建fofa查询
                    self.setFofa()
                    self._fofa.search(f'ip="{segment}"', self._page, self._fofaSize)
                    fofaRES = self._fofa.getSearchByLen(100000)
                    for res in fofaRES:
                        res[5] = res[5].replace("\'", "").replace(";", "").replace("&", "").replace("#", "").replace(",","")
                        res[6] = res[6].replace("\'", "").replace(";", "").replace("&", "").replace("#", "").replace(",","")
                        fofaData.append(res)

                    # 新建hunter查询
                    self.setHunter()
                    self._hunter.search(f'ip="{segment}"', self._page, self._hunterSize)
                    hunterRES = self._hunter.getSearchByLen(100000)
                    if hunterRES:
                        for res in hunterRES:
                            res[5] = res[5].replace("\'", "").replace(";", "").replace("&", "").replace("#", "").replace(",","")
                            res[6] = res[6].replace("\'", "").replace(";", "").replace("&", "").replace("#", "").replace(",","")
                            hunterData.append(res)

                # 将fofa, hunter数据添加到各自的表中[使用ip段]
                self._project.insertToFofaData(fofaData, self._pid)
                self._project.insertToHunterData(hunterData, self._pid)

            # 将fofa, hunter数据融合进fusion中
            self._project.merge(self._pid)
            # fusion精准去重
            self._project.filter("fusionData", self._pid, 0)
            # fusion智能去重
            self._project.filter("fusionData", self._pid, 1)
            # fofa, hunter双重去重
            self._project.filter("fofaData", self._pid, 0)
            self._project.filter("fofaData", self._pid, 1)
            self._project.filter("hunterData", self._pid, 0)
            self._project.filter("hunterData", self._pid, 1)

            logger.log('INFOR', "<main> 信息收集已完成, 可以通过dump命令导出结果")

    def startFromSE(self, searchSyntax: str, searchType: str):
        self.setNslookup()
        self.setCDN()
        self.setIp()
        self.setFofa()
        self.setHunter()
        # 默认清理项目历史数据
        if self._clearHistory:
            self._project.clear(self._pid)

        fofaData = []
        hunterData = []
        domainDict = {}
        ipList = []
        if searchType == "ip":
            self._fofa.search(f'ip="{searchSyntax}"', self._page, self._fofaSize)
            fofaRES = self._fofa.getSearchByLen(100000)
            self._hunter.search(f'ip="{searchSyntax}"', self._page, self._hunterSize)
            hunterRES = self._hunter.getSearchByLen(100000)
            for res in fofaRES:
                res[5] = res[5].replace("\'", "").replace(";", "").replace("&", "").replace("#", "").replace(",", "")
                res[6] = res[6].replace("\'", "").replace(";", "").replace("&", "").replace("#", "").replace(",", "")
                fofaData.append(res)

            if hunterRES:
                for res in hunterRES:
                    res[5] = res[5].replace("\'", "").replace(";", "").replace("&", "").replace("#", "").replace(",", "")
                    res[6] = res[6].replace("\'", "").replace(";", "").replace("&", "").replace("#", "").replace(",", "")
                    hunterData.append(res)
        else:
            # 直接搜域名资产
            self.setFofa()
            self._fofa.search(f'domain="{searchSyntax}"', self._page, self._fofaSize)
            fofaRES = self._fofa.getSearchByLen(100000)
            for res in fofaRES:
                if res[3] == "":
                    res[3] = searchSyntax
                res[5] = res[5].replace("\'", "").replace(";", "").replace("&", "").replace("#", "").replace(",", "")
                res[6] = res[6].replace("\'", "").replace(";", "").replace("&", "").replace("#", "").replace(",", "")
                fofaData.append(res)
            self.setHunter()
            self._hunter.search(f'domain="{searchSyntax}"', self._page, self._hunterSize)
            hunterRES = self._hunter.getSearchByLen(100000)
            if hunterRES:
                for res in hunterRES:
                    if res[3] == "":
                        res[3] = searchSyntax
                    res[5] = res[5].replace("\'", "").replace(";", "").replace("&", "").replace("#", "").replace(",", "")
                    res[6] = res[6].replace("\'", "").replace(";", "").replace("&", "").replace("#", "").replace(",", "")
                    hunterData.append(res)

        self._project.insertToFofaData(fofaData, self._pid)
        self._project.insertToHunterData(hunterData, self._pid)

        if self._useIpToC:
            fofaData = []
            hunterData = []

            if searchType == "ip":
                ipc = self._ip.ipToC(searchSyntax)
                self.setFofa()
                self._fofa.search(f'ip="{ipc}"', self._page, self._fofaSize)
                fofaRES = self._fofa.getSearchByLen(100000)
                for res in fofaRES:
                    res[5] = res[5].replace("\'", "").replace(";", "").replace("&", "").replace("#", "").replace(",","")
                    res[6] = res[6].replace("\'", "").replace(";", "").replace("&", "").replace("#", "").replace(",","")
                    fofaData.append(res)

                self.setHunter()
                self._hunter.search(f'ip="{ipc}"', self._page, self._hunterSize)
                hunterRES = self._hunter.getSearchByLen(100000)
                if hunterRES:
                    for res in hunterRES:
                        res[5] = res[5].replace("\'", "").replace(";", "").replace("&", "").replace("#", "").replace(",","")
                        res[6] = res[6].replace("\'", "").replace(";", "").replace("&", "").replace("#", "").replace(",","")
                        hunterData.append(res)
            else:
                ofaDomainList = []
                res = oneforall(searchSyntax)
                for i in res:
                    if i["subdomain"] not in ofaDomainList and i["subdomain"] != searchSyntax:
                        ofaDomainList.append(i["subdomain"])

                # 将获取的域名解析成ip, 并将ip + 域名形成对应关系
                for domain in ofaDomainList:
                    domainDict[domain] = []
                    ips = self._nslookup.getIp(domain)
                    """
                    无法解析 + 全是cdn ip的域名不要
                    """
                    for ip in ips:
                        # 去掉解析失败的域名
                        if ip == "0.0.0.0":
                            break
                        else:
                            # 去掉cdn ip
                            if self._cdn.isCdn(ip):
                                pass
                            else:
                                # 1. 将不重复的ip加入到dict(域名, ip)中
                                # 2. 将不重复的ip记录
                                if ip not in ipList and ip != "0.0.0.0":
                                    ipList.append(ip)
                                    domainDict[domain].append(ip)

                ipSegment = self._ip.ipsToC(ipList)
                for segment in ipSegment:
                    # 新建fofa查询
                    self.setFofa()
                    self._fofa.search(f'ip="{segment}"', self._page, self._fofaSize)
                    fofaRES = self._fofa.getSearchByLen(100000)
                    for res in fofaRES:
                        res[5] = res[5].replace("\'", "").replace(";", "").replace("&", "").replace("#", "").replace(",","")
                        res[6] = res[6].replace("\'", "").replace(";", "").replace("&", "").replace("#", "").replace(",","")
                        fofaData.append(res)

                    # 新建hunter查询
                    self.setHunter()
                    self._hunter.search(f'ip="{segment}"', self._page, self._hunterSize)
                    hunterRES = self._hunter.getSearchByLen(100000)
                    if hunterRES:
                        for res in hunterRES:
                            res[5] = res[5].replace("\'", "").replace(";", "").replace("&", "").replace("#", "").replace(",","")
                            res[6] = res[6].replace("\'", "").replace(";", "").replace("&", "").replace("#", "").replace(",","")
                            hunterData.append(res)

            # 插入数据
            self._project.insertToFofaData(fofaData, self._pid)
            self._project.insertToHunterData(hunterData, self._pid)

        # 将fofa, hunter数据融合进fusion中
        self._project.merge(self._pid)
        self._project.filter("fusionData", self._pid, 0)
        self._project.filter("fusionData", self._pid, 1)
        self._project.filter("fofaData", self._pid, 0)
        self._project.filter("fofaData", self._pid, 1)
        self._project.filter("hunterData", self._pid, 0)
        self._project.filter("hunterData", self._pid, 1)

    def startFromCustom(self, searchSyntax: str):
        self.setFofa()
        self.setHunter()
        # 默认清理项目历史数据
        if self._clearHistory:
            self._project.clear(self._pid)

        fofaData = []
        hunterData = []

        self._fofa.search(searchSyntax, self._page, self._fofaSize)
        fofaRES = self._fofa.getSearchByLen(100000)
        self._hunter.search(searchSyntax, self._page, self._hunterSize)
        hunterRES = self._hunter.getSearchByLen(100000)
        for res in fofaRES:
            res[5] = res[5].replace("\'", "").replace(";", "").replace("&", "").replace("#", "").replace(",", "")
            res[6] = res[6].replace("\'", "").replace(";", "").replace("&", "").replace("#", "").replace(",", "")
            fofaData.append(res)

        if hunterRES:
            for res in hunterRES:
                res[5] = res[5].replace("\'", "").replace(";", "").replace("&", "").replace("#", "").replace(",", "")
                res[6] = res[6].replace("\'", "").replace(";", "").replace("&", "").replace("#", "").replace(",", "")
                hunterData.append(res)

        self._project.insertToFofaData(fofaData, self._pid)
        self._project.insertToHunterData(hunterData, self._pid)

        self._project.merge(self._pid)
        self._project.filter("fusionData", self._pid, 0)
        self._project.filter("fusionData", self._pid, 1)
        self._project.filter("fofaData", self._pid, 0)
        self._project.filter("fofaData", self._pid, 1)
        self._project.filter("hunterData", self._pid, 0)
        self._project.filter("hunterData", self._pid, 1)

        logger.log('INFOR', "<main> 信息收集已完成, 可以通过dump命令导出结果")

    # 搜索数据 -- end

    # 日志文件操作 -- start
    @staticmethod
    def createLog():
        fileHandle = open(logPath, "w+")
        fileHandle.write("This is log file, please do not delete, you can change path in config.py")
        fileHandle.close()

    @staticmethod
    def clearLog():
        # 清空运行日志
        logger.log('ALERT', "<main> 正在清理日志文件, 如有bug请不要清除日志文件~")
        fileHandle = open(logPath, "w")
        fileHandle.write("")
        fileHandle.close()
        # 删除oneforall多余文件
        path = projectPath + "/plug/OneForAll/results/"
        files = listdir(path)
        for file in files:
            if file != "temp" and file != "massdns.log" and file != "oneforall.log" and file != "result.sqlite3":
                remove(path + file)
        # 清空temp文件夹
        files = listdir(path + "temp")
        for file in files:
            remove(path + "temp/" + file)
        # 清空oneforall.log
        fileHandle = open(path + "oneforall.log", "w")
        fileHandle.write("")
        fileHandle.close()

    # 日志文件操作 -- end

if __name__ == '__main__':
    pass
    # main = Main()
    # _projectName = "test1"
    # compony = "资本市场学院"
    # main.useProject(_projectName)
    # main.createProject(_projectName)
    # main.setUseIpToC(False)
    # 模糊查询
    # main.startFromTyc(compony)
    # 精准查询
    # main.startFromIcp(compony)
    # 域名 or ip 查询
    # main.startFromSE("153.0.195.208", "ip")
    # main.startFromSE("ccmi.edu.cn", "domain")
    # dump前最好先use
    # main.dumpProject()
    # 清除日志文件
    # main.clearLog()
    # other
    # main.showProject()
    # main.selectProject()
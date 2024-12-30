from typing import Union
from time import sleep, time
from main import Main as Run
from modules.logger import logger
from modules.color import Color
from deprecated import deprecated

class CLI:
    def __init__(self):
        # 项目配置命令
        self._projectGroup = [
            "create",
            "use",
            "drop",
            "list"
        ]
        # 项目使用命令
        self._projectUseGroup = [
            "search",
            "show",
            "select",
            "delete",
            "update",
            "clear",
            "dump",
            "load",
            "list"
        ]
        # 搜索资产命令
        self._projectUseSearchGroup = [
            "ac",
            "vc",
            "domain",
            "ip",
            "acs",
            "vcs",
            "domains",
            "ips",
            "custom",
            "dump",
            "select"
        ]
        # 基础命令
        self._baseGroup = [
            "config",   # 配置
            "project",  # 项目
            "up",
            "options",  # 查看当前命令配置信息
            "cl"        # 清空日志文件
        ]
        # 配置命令
        self._configGroup = [
            "set",
            "show"
        ]
        # 修改配置
        self._configSetGroup = [
            "fipc", # 强制开启C段搜索, 不过滤云服务ip
            "ipc",
            "save",
            "fs",   # fofa查询条数
            "hs",   # hunter查询条数
            "out",  # 设置输出csv路径[保留]
            "ss",
            "show"
        ]
        self._group = {
            0: self._baseGroup,
            1: self._projectGroup,
            2: self._projectUseGroup,
            3: self._projectUseSearchGroup,
            4: self._configGroup,
            5: self._configSetGroup
        }
        self.option = {
            "create": "创建项目",
            "use": "使用项目",
            "drop": "删除项目",
            "search": "切换到搜索",
            "show": "显示配置",
            "select": "查询项目前100条数据",
            "delete": "隐藏数据",
            "update": "更新数据[未完善]",
            "clear": "清除数据",
            "dump": "导出数据",
            "load": "加载数据[未完善]",
            "list": "列出",
            "ac": "精准搜索 [公司名]",
            "vc": "模糊搜索 [公司名]",
            "domain": "搜索域名",
            "ip": "搜索ip",
            "acs": "批量精准搜索 [文件路径] -> 自动导出(批量查询 默认清空 项目历史数据, 请注意备份!!!)",
            "vcs": "批量模糊搜索 [文件路径] -> 自动导出(批量查询 默认清空 项目历史数据, 请注意备份!!!)",
            "domains": "批量搜索域名 [文件路径] -> 自动导出(批量查询 默认清空 项目历史数据, 请注意备份!!!)",
            "ips": "批量搜索ip [文件路径] -> 自动导出(批量查询 默认清空 项目历史数据, 请注意备份!!!)",
            "custom": "自定义搜索语法 [搜索语法]",
            "config": "切换到配置",
            "project": "切换到项目",
            "up": "返回上一级",
            "options": "显示配置",
            "cl": "清空运行日志",
            "set": "切换到设置",
            "fipc": "(true, false) 强制开启C段搜索, 不过滤云服务ip",
            "ipc": "(true, false) 设置是否搜索C段数据[默认搜索C段]",
            "save": "(true, false) 设置是否保存项目历史数据[默认不保存]",
            "fs": "(num) 设置获取fofa数据条数[默认10000]",
            "hs": "(num) 设置获取hunter数据条数[默认10]",
            "out": "(path) 设置导出数据存储文件夹[默认导出在项目的output中]",
            "ss": "(num) 设置数据库查询条数[默认100]"
        }
        # 当前用户所在状态, 基础命令状态
        self._groupState = 0
        # run
        self._run = Run()

    def projectUseSearchIp(self, ip: str) -> None:
        self._run.startFromSE(ip, "ip")

    # FIXME: 完善域名搜索流程
    def projectUseSearchDomain(self, domain: str) -> None:
        self._run.startFromSE(domain, "domain")

    def projectUseSearchVagueCompany(self, company: str) -> None:
        self._run.startFromTyc(company)

    def projectUseSearchAccurateCompany(self, company: str) -> None:
        self._run.startFromIcp(company)

    def projectUseSearchCustom(self, searchSyntax: str) -> None:
        self._run.startFromCustom(searchSyntax)

    def projectUseSearchIps(self, path: str) -> None:
        self.configSetSaveTemp(False)
        try:
            ips = open(path, 'r').read().split("\n")
            for ip in ips:
                if ip != "":
                    self._run.startFromSE(ip, "ip")
                    self.projectUseDump(filepath=ip + ".csv", title=ip)
            self.projectUseClear()
            self.configSetSaveReset()
        except Exception as e:
            logger.log('ERROR', e)
            self.configSetSaveReset()

    def projectUseSearchDomains(self, path: str) -> None:
        self.configSetSaveTemp(False)
        try:
            domains = open(path, 'r').read().split("\n")
            for domain in domains:
                if domain != "":
                    self._run.startFromSE(domain, "domain")
                    self.projectUseDump(filepath=domain + ".csv", title=domain)
            self.projectUseClear()
            self.configSetSaveReset()
        except Exception as e:
            logger.log('ERROR', e)
            self.configSetSaveReset()

    def projectUseSearchVagueCompanys(self, path: str) -> None:
        self.configSetSaveTemp(False)
        try:
            companys = open(path, 'r').read().split("\n")
            for company in companys:
                if company != "":
                    self._run.startFromTyc(company)
                    self.projectUseDump(filepath=company + ".csv", title=company)
            self.projectUseClear()
            self.configSetSaveReset()
        except Exception as e:
            logger.log('ERROR', e)
            self.configSetSaveReset()

    def projectUseSearchAccurateCompanys(self, path: str) -> None:
        self.configSetSaveTemp(False)
        try:
            companys = open(path, 'r').read().split("\n")
            for company in companys:
                if company != "":
                    self._run.startFromIcp(company)
                    self.projectUseDump(filepath=company + ".csv", title=company)
            self.projectUseClear()
            self.configSetSaveReset()
        except Exception as e:
            logger.log('ERROR', e)
            self.configSetSaveReset()

    @deprecated("暂无用处")
    def projectUseSearch(self, action="ac", syntax="百度网讯") -> None:
        if action not in self._projectUseSearchGroup:
            logger.log('ERROR', f"<console> {action}命令不存在")
        else:
            if action == "ip":
                self.projectUseSearchIp(syntax)
            if action == "domain":
                self.projectUseSearchDomain(syntax)
            if action == "vc":
                self.projectUseSearchVagueCompany(syntax)
            if action == "ac":
                self.projectUseSearchAccurateCompany(syntax)

    def projectUseShow(self) -> None:
        self._run.showProject()

    def projectUseSelect(self) -> None:
        self._run.selectProject()

    def projectUseDelete(self) -> bool:
        return self._run.deleteProject()

    def projectUseUpdate(self) -> None:
        self._run.updateProject()

    def projectUseClear(self) -> bool:
        return self._run.clearProject()

    def projectUseDump(self, filepath=None, title=None) -> bool:
        if filepath is None:
            return self._run.dumpProject(str(int(time()))+".csv", title=title)
        else:
            return self._run.dumpProject(filepath, title)

    def projectUseLoad(self) -> None:
        self._run.loadProject()

    def projectUseList(self) -> None:
        self._run.listProject()

    @deprecated("暂无用处")
    def projectUse(self, projectName: str) -> bool:
        return self._run.useProject(projectName)

    def projectCreate(self, projectName: str) -> bool:
        return self._run.createProject(projectName)

    def projectDrop(self, projectName: str) -> bool:
        return self._run.dropProject(projectName)

    def projectList(self) -> None:
        self._run.listProject()

    @deprecated("暂无用处")
    def project(self, action="list", projectName=None) -> None:
        if action not in self._projectGroup:
            logger.log('ERROR', f"<console> {action}命令不存在")
        else:
            if action == "create":
                if projectName is None:
                    self.projectCreate("test")
                else:
                    self.projectCreate(projectName)
            if action == "use":
                self.projectUse(projectName)
            if action == "drop":
                if projectName is None:
                    logger.log('ERROR', "<console> 必须输入项目名称")
                else:
                    self.projectDrop(projectName)
            if action == "list":
                self.projectList()

    # 设置是否强制开启C段搜索 -- 默认不开启
    def configSetFipc(self, use: bool) -> None:
        self._run.setForcedUseIpToC(use)

    # 设置是否搜索C段 -- 默认搜索
    def configSetIpc(self, use: bool) -> None:
        self._run.setUseIpToC(use)

    # 设置是否保存项目历史数据 -- 默认不保留
    def configSetSave(self, save: bool) -> None:
        self._run.setClearHistory(not save)
        self._run.setClearHistoryOLD(not save)

    # 临时修改保存状态
    def configSetSaveTemp(self, save: bool) -> None:
        self._run.setClearHistory(not save)

    # 把保存状态重置回原来的状态
    def configSetSaveReset(self) -> None:
        self._run.setClearHistory(self._run.getClearHistoryOLD())

    # 查询条数不能统一, 因为各个平台收费标准不同, 没钱
    # 设置显示, 搜索数据条数
    # def configSetSize(self, size: int) -> None:
    #     self._run.setSize(size)

    def configSetFS(self, size: int) -> None:
        if size > 10000:
            size = 10000
        self._run.setFofaSize(size)

    def configSetHS(self, size: int) -> None:
        if size > 100:
            size = 100
        self._run.setHunterSize(size)

    def configSetOut(self, output: str) -> None:
        self._run.setOut(output)

    def configSetSelectSize(self, size: int) -> None:
        self._run.setSelectSize(size)

    @deprecated("暂无用处")
    def configSet(self, action: str, cfg: Union[bool, int]) -> None:
        if action not in self._configSetGroup:
            logger.log('ERROR', f"<console> {action}命令不存在")
        else:
            if action == "ipc":
                self.configSetIpc(cfg)
            if action == "save":
                self.configSetSave(cfg)
            if action == "size":
                self.configSetSize(cfg)

    def configShow(self) -> None:
        self._run.showConfig()

    @deprecated("暂无用处")
    def config(self, action="set") -> None:
        if action not in self._configGroup:
            logger.log('ERROR', f"<console> {action}命令不存在")
        else:
            if action == "set":
                # 1. 命令行ui切换
                # 2. 当前所在状态切换
                pass

    def clearLog(self) -> None:
        self._run.clearLog()

    def up(self) -> None:
        if self._groupState == 4:
            self._groupState = 0
        self._groupState = self._groupState - 1
        if self._groupState < 0:
            self._groupState = 0

    # 查看当前状态可用的命令
    def options(self) -> None:
        color = Color()
        tag = ["search", "set", "use", "config", "project"]
        print("command:")
        for cmd in self._group[self._groupState]:
            if cmd not in tag:
                print(f"\t{color.green(cmd)}\t{self.option[cmd]}")
            else:
                print(f"\t{color.blue(cmd)}\t{self.option[cmd]}")

    def console(self) -> None:
        consoleTag = "cmd > "
        projectName = ""
        while 1:
            sleep(0.5)
            cmd = input(consoleTag)
            cmd = cmd.strip()
            cmdArg = ""
            cmdList = cmd.split()
            cmdListLen = len(cmdList)
            if cmdListLen >= 2:
                if cmdList[0] == "custom":
                    syntax = ""
                    for i in range(1, cmdListLen):
                        syntax = syntax + cmdList[i] + " "

                    cmdList = [cmdList[0], syntax[: len(syntax) - 1]]
            cmdListLen = len(cmdList)
            if 0 < cmdListLen <= 2:
                if cmdListLen == 1:
                    cmd = cmdList[0]
                else:
                    cmd, cmdArg = cmdList
                if cmd == "exit":
                    print("Bye~")
                    break
                elif cmd == "options":
                    self.options()
                elif cmd == "up":
                    self.up()
                    if self._groupState == 1:
                        consoleTag = "project > "
                    elif self._groupState == 2:
                        consoleTag = f"project-use[{projectName}] > "
                    elif self._groupState == 4:
                        consoleTag = "config > "
                    elif self._groupState == 0:
                        consoleTag = "cmd > "
                elif cmd == "project":
                    self._groupState = 1
                    consoleTag = "project > "
                elif cmd == "config":
                    self._groupState = 4
                    consoleTag = "config > "
                # 什么状态下都能用
                elif cmd == "cl":
                    self.clearLog()
                elif cmd == "create":
                    if self._groupState == 1:
                        if cmdArg != "":
                            self.projectCreate(cmdArg)
                        else:
                            logger.log('ALERT', "<console> 例子: create test")
                            pass
                    else:
                        logger.log('ALERT', "<console> 请先切换到project命令")
                        pass
                elif cmd == "use":
                    if self._groupState == 1:
                        if cmdArg != "":
                            if self.projectUse(cmdArg):
                                projectName = cmdArg
                                consoleTag = f"project-use[{projectName}] > "
                                self._groupState = 2
                            else:
                                consoleTag = "project-use[none] > "
                        else:
                            logger.log('ALERT', "<console> 例子: use test")
                            pass
                    else:
                        logger.log('ALERT', "<console> 请先切换到project命令")
                        pass
                elif cmd == "search":
                    if self._groupState == 2:
                        self._groupState = 3
                        consoleTag = f"project-use[{projectName}]-search > "
                    else:
                        logger.log('ALERT', "<console> 请先使用use命令选中项目")
                        pass
                elif cmd == "ac":
                    if self._groupState == 3:
                        if cmdArg == "":
                            logger.log('ALERT', "<console> 例子: ac 中国联合网络通信集团有限公司")
                            pass
                        else:
                            self.projectUseSearchAccurateCompany(cmdArg)
                    else:
                        logger.log('ALERT', "<console> 请先切换到search命令")
                        pass
                elif cmd == "vc":
                    if self._groupState == 3:
                        if cmdArg == "":
                            logger.log('ALERT', "<console> 例子: vc 联通")
                            pass
                        else:
                            self.projectUseSearchVagueCompany(cmdArg)
                    else:
                        logger.log('ALERT', "<console> 请先切换到search命令")
                        pass
                elif cmd == "acs":
                    if self._groupState == 3:
                        if cmdArg == "":
                            logger.log('ALERT', "<console> 例子: acs /a/c.txt")
                            pass
                        else:
                            self.projectUseSearchAccurateCompanys(cmdArg)
                    else:
                        logger.log('ALERT', "<console> 请先切换到search命令")
                        pass
                elif cmd == "vcs":
                    if self._groupState == 3:
                        if cmdArg == "":
                            logger.log('ALERT', "<console> 例子: vcs /a/c.txt")
                            pass
                        else:
                            self.projectUseSearchVagueCompanys(cmdArg)
                    else:
                        logger.log('ALERT', "<console> 请先切换到search命令")
                        pass
                elif cmd == "domain":
                    if self._groupState == 3:
                        if cmdArg == "":
                            logger.log('ALERT', "<console> 例子: domain baidu.com")
                            pass
                        else:
                            self.projectUseSearchDomain(cmdArg)
                    else:
                        logger.log('ALERT', "<console> 请先切换到search命令")
                        pass
                elif cmd == "ip":
                    if self._groupState == 3:
                        if cmdArg == "":
                            logger.log('ALERT', "<console> 例子: ip 127.0.0.1")
                            pass
                        else:
                            self.projectUseSearchIp(cmdArg)
                    else:
                        logger.log('ALERT', "<console> 请先切换到search命令")
                        pass
                elif cmd == "domains":
                    if self._groupState == 3:
                        if cmdArg == "":
                            logger.log('ALERT', "<console> 例子: domains /a/b.txt")
                            pass
                        else:
                            self.projectUseSearchDomains(cmdArg)
                    else:
                        logger.log('ALERT', "<console> 请先切换到search命令")
                        pass
                elif cmd == "ips":
                    if self._groupState == 3:
                        if cmdArg == "":
                            logger.log('ALERT', "<console> 例子: ips /a/b.txt")
                            pass
                        else:
                            self.projectUseSearchIps(cmdArg)
                    else:
                        logger.log('ALERT', "<console> 请先切换到search命令")
                        pass
                elif cmd == "custom":
                    if self._groupState == 3:
                        if cmdArg == "":
                            logger.log('ALERT', "<console> 例子: custom app=\"APACHE-Solr\"")
                            pass
                        else:
                            self.projectUseSearchCustom(cmdArg)
                    else:
                        logger.log('ALERT', "<console> 请先切换到search命令")
                        pass
                elif cmd == "show":
                    if self._groupState == 2:
                        self.projectUseShow()
                    elif self._groupState == 4 or self._groupState == 5:
                        self.configShow()
                    else:
                        logger.log('ALERT', "<console> 请先使用use命令选中项目")
                        pass
                elif cmd == "select":
                    if self._groupState == 2 or self._groupState == 3:
                        self.projectUseSelect()
                    else:
                        logger.log('ALERT', "<console> 请先使用use命令选中项目")
                        pass
                elif cmd == "delete":
                    if self._groupState == 2:
                        self.projectUseDelete()
                    else:
                        logger.log('ALERT', "<console> 请先使用use命令选中项目")
                        pass
                elif cmd == "update":
                    if self._groupState == 2:
                        self.projectUseUpdate()
                    else:
                        logger.log('ALERT', "<console> 请先使用use命令选中项目")
                        pass
                elif cmd == "clear":
                    if self._groupState == 2:
                        self.projectUseClear()
                    else:
                        logger.log('ALERT', "<console> 请先使用use命令选中项目")
                        pass
                elif cmd == "dump":
                    if self._groupState == 2 or self._groupState == 3:
                        self.projectUseDump(title=self._run.getProjectName())
                    else:
                        logger.log('ALERT', "<console> 请先使用use命令选中项目")
                        pass
                elif cmd == "load":
                    if self._groupState == 2:
                        self.projectUseLoad()
                    else:
                        logger.log('ALERT', "<console> 请先使用use命令选中项目")
                        pass
                elif cmd == "list":
                    if self._groupState == 2:
                        self.projectUseList()
                    elif self._groupState == 1:
                        self.projectList()
                    else:
                        logger.log('ALERT', "<console> list命令只支持project, use这两条命令")
                        pass
                elif cmd == "drop":
                    if self._groupState == 1:
                        if cmdArg == "":
                            logger.log('ALERT', "<console> 例子: drop 项目名")
                        else:
                            self.projectDrop(cmdArg)
                    else:
                        logger.log('ALERT', "<console> 请先切换到project命令")
                        pass
                elif cmd == "set":
                    if self._groupState == 4:
                        self._groupState = 5
                        consoleTag = "config-set > "
                    else:
                        logger.log('ALERT', "<console> 请先切换到config命令")
                        pass
                elif cmd == "ipc":
                    if self._groupState == 5:
                        if cmdArg == "":
                            logger.log('ALERT', "<console> 例子: ipc true")
                        elif cmdArg == "true":
                            self.configSetIpc(True)
                            logger.log('ALERT', "<console> 已开启C段搜索")
                        elif cmdArg == "false":
                            self.configSetIpc(False)
                            logger.log('ALERT', "<console> 已关闭C段搜索")
                        else:
                            logger.log('ALERT', "<console> 例子: ipc true or ipc false")
                    else:
                        logger.log('ALERT', "<console> 请先切换到set命令")
                        pass
                elif cmd == "fipc":
                    if self._groupState == 5:
                        if cmdArg == "":
                            logger.log('ALERT', "<console> 例子: fipc false")
                        elif cmdArg == "true":
                            self.configSetFipc(True)
                            logger.log('ALERT', "<console> 已开启<强制>C段搜索")
                        elif cmdArg == "false":
                            self.configSetFipc(False)
                            logger.log('ALERT', "<console> 已关闭<强制>C段搜索")
                        else:
                            logger.log('ALERT', "<console> 例子: fipc true or fipc false")
                    else:
                        logger.log('ALERT', "<console> 请先切换到set命令")
                        pass
                elif cmd == "save":
                    if self._groupState == 5:
                        if cmdArg == "":
                            logger.log('ALERT', "<console> 例子: save true")
                        elif cmdArg == "true":
                            self.configSetSave(True)
                            logger.log('ALERT', "<console> 后续将保留项目历史数据")
                        elif cmdArg == "false":
                            self.configSetSave(False)
                            logger.log('ALERT', "<console> 后续将不会保留项目历史数据")
                        else:
                            logger.log('ALERT', "<console> 例子: save true or save false")
                    else:
                        logger.log('ALERT', "<console> 请先切换到set命令")
                        pass
                elif cmd == "fs":
                    if self._groupState == 5:
                        if cmdArg == "":
                            logger.log('ALERT', "<console> 例子: size 100")
                        else:
                            try:
                                self.configSetFS(int(cmdArg))
                                logger.log('ALERT', f"<console> 已将 fofa 搜索条数修改为{int(cmdArg)}")
                            except Exception:
                                logger.log('ALERT', "<console> 只能输入数字")
                    else:
                        logger.log('ALERT', "<console> 请先切换到set命令")
                        pass
                elif cmd == "hs":
                    if self._groupState == 5:
                        if cmdArg == "":
                            logger.log('ALERT', "<console> 例子: size 100")
                        else:
                            try:
                                self.configSetHS(int(cmdArg))
                                logger.log('ALERT', f"<console> 已将 hunter 搜索条数修改为{int(cmdArg)}")
                            except Exception:
                                logger.log('ALERT', "<console> 只能输入数字")
                    else:
                        logger.log('ALERT', "<console> 请先切换到set命令")
                        pass
                elif cmd == "ss":
                    if self._groupState == 5:
                        if cmdArg == "":
                            logger.log('ALERT', "<console> 例子: ss 10")
                        else:
                            try:
                                self.configSetSelectSize(int(cmdArg))
                                logger.log('ALERT', f"<console> 已将数据库查询条数修改为{int(cmdArg)}")
                            except Exception:
                                logger.log('ALERT', "<console> 只能输入数字")
                    else:
                        logger.log('ALERT', "<console> 请先切换到set命令")
                        pass
                elif cmd == "out":
                    if self._groupState == 5:
                        if cmdArg == "":
                            logger.log('ALERT', "<console> 例子: out /a")
                        else:
                            if cmdArg[len(cmdArg) - 1] != "\\" or cmdArg[len(cmdArg) - 1] != "/":
                                if cmdArg.find("/") != -1:
                                    cmdArg = cmdArg + "/"
                                else:
                                    cmdArg = cmdArg + "\\"
                            self.configSetOut(cmdArg)
                            logger.log('ALERT', f"<console> 已将数据导出路径修改为{cmdArg}")
                    else:
                        logger.log('ALERT', "<console> 请先切换到set命令")
                        pass
                else:
                    logger.log('ALERT', "<console> 可以先使用options查看当前支持的命令")
                    pass
            else:
                logger.log('ALERT', "<console> 请输入正确的命令")

if __name__ == '__main__':
    cli = CLI()
    cli.console()
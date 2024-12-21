from config import initDatabaseSql, mergeTableSql, filterTableSql, insertTableSql
from modules.database import Database
from modules.logger import logger

class Project:
    def __init__(self):
        self.db = Database()
        self.filterType = {
            # 去除完全重复项
            0: "projectId, ip, port, host, domain, icp, title, city, state",
            # 智能去除重复项
            1: "ip, port, host, domain"
        }
        self.projectId = None

    def init(self) -> None:
        """
        初次运行项目初始化数据库
        """
        logger.log('INFOR', "<project> 正在初始化项目数据库<< 请不要随意初始化项目, 会导致数据丢失 >>")
        self.db.execScript(initDatabaseSql)
        logger.log('INFOR', "<project> 初始化完成")

    def show(self, projectId: str) -> list:
        if projectId == "-1":
            return []
        else:
            sql = "select * from project where projectId=" + projectId
            res = self.db.getOne(sql)
            return list(res)

    def select(self, tableName: str, projectId: str, num=100, state="-1") -> list:
        """
        为了不影响查看，默认显示前100条
        """
        if projectId == "-1":
            return []
        else:
            sql = "select * from {{tname}} where projectId=" + projectId + " and state>" + state
            res = self.db.getMany(sql.replace("{{tname}}", tableName), num)
            return list(map(list, res))

    def selectFofaData(self, projectId: str, num=100, state="-1") -> list:
        """
        :param projectId:
        :param num:
        :param state: enum(-2, -1, 0) -2代表显示隐藏项目, -1正常显示, 0只显示重点项目
        :return:
        """
        return self.select("fofaData", projectId, num, state)

    def selectHunterData(self, projectId: str, num=100, state="-1") -> list:
        """
        :param projectId:
        :param num:
        :param state: enum(-2, -1, 0) -2代表显示隐藏项目, -1正常显示, 0只显示重点项目
        :return:
        """
        return self.select("hunterData", projectId, num, state)

    def selectFusionData(self, projectId: str, num=100, state="-1") -> list:
        """
        :param projectId:
        :param num:
        :param state: enum(-2, -1, 0) -2代表显示隐藏项目, -1正常显示, 0只显示重点项目
        :return:
        """
        return self.select("fusionData", projectId, num, state)

    def countFusionData(self, projectId: str) -> int:
        sql = "select count(projectId) from fusionData where projectId=" + projectId
        res = self.db.getOne(sql)
        if res is not None:
            return int(res[0])
        else:
            return 0

    def create(self, projectName: str) -> bool:
        sql = "insert into project values ({{pid}}, '{{pname}}', null, null, 0)"
        try:
            pid = self.getProjectId(projectName)
            lastPid = self.getLastProjectId()
            if lastPid == "-1":
                self.db.execSql(sql
                                .replace("{{pid}}", "0")
                                .replace("{{pname}}", projectName)
                                )
                return True
            else:
                # 不存在项目, 创建
                if pid == "-1":
                    self.db.execSql(sql
                                    .replace("{{pid}}", str(int(lastPid) + 1))
                                    .replace("{{pname}}", projectName)
                                    )
                    logger.log('INFOR', f"<project> 项目<< {projectName} >>创建成功")
                    return True
                else:
                    logger.log('INFOR', f"<project> 项目<< {projectName} >>已存在")
                    return False
        except Exception as e:
            logger.log('ERROR', e)
            return False

    def insert(self, tableName: str, datas: list, projectId: str, state="0") -> bool:
        if projectId != "-1":
            sqlData = ""
            for data in datas:
                tempSql = "(" + projectId + ","
                count = 1
                for value in data:
                    if count != 2:
                        tempSql = tempSql + "'" + value + "',"
                    else:   # 数据库中port是int所以不能加引号
                        tempSql = tempSql + str(value) + ","
                    count = count + 1
                sqlData = sqlData + tempSql + state + "),"
            sqlData = sqlData[0: len(sqlData) - 1]
            self.db.execScript(insertTableSql.replace("{{table}}", tableName).replace("{{datas}}", sqlData))
            logger.log('INFOR', f"<project> {tableName}成功新增<< {len(datas)} >>条数据")
            return True
        else:
            logger.log('ERROR', "<project> 新增数据失败")
            return False

    def insertToFofaData(self, datas: list, projectId: str, state="0") -> None:
        """
        调用fofa查询, 把查询数据添加到fofaData表中
        :param datas: fofa数据列表
        :param projectId:
        :param state:
        :return:
        """
        self.insert("fofaData", datas, projectId, state)

    def insertToHunterData(self, datas: list, projectId: str, state="0") -> None:
        self.insert("hunterData", datas, projectId, state)

    def clear(self, projectId: str) -> bool:
        if projectId == "-1":
            return False
        else:
            sql = "delete from {{p}} where projectId={{pid}}"
            logger.log('ALERT', "<project> 正在删除数据")
            self.db.execSql(sql.replace("{{p}}", "fofaData").replace("{{pid}}", projectId))
            self.db.execSql(sql.replace("{{p}}", "hunterData").replace("{{pid}}", projectId))
            self.db.execSql(sql.replace("{{p}}", "fusionData").replace("{{pid}}", projectId))
            return True

    def drop(self, projectId: str) -> bool:
        if projectId == "-1":
            return False
        else:
            sql = "delete from {{p}} where projectId={{pid}}"
            logger.log('ALERT', "<project> 正在删除项目")
            self.db.execSql(sql.replace("{{p}}", "project").replace("{{pid}}", projectId))
            self.db.execSql(sql.replace("{{p}}", "fofaData").replace("{{pid}}", projectId))
            self.db.execSql(sql.replace("{{p}}", "hunterData").replace("{{pid}}", projectId))
            self.db.execSql(sql.replace("{{p}}", "fusionData").replace("{{pid}}", projectId))
            return True

    def delete(self, projectId: str) -> bool:
        if projectId == "-1":
            return False
        else:
            sql = "update {{p}} set state=-1 where projectId={{pid}}"
            logger.log('ALERT', "<project> delete方法不会删除项目数据, 想删除项目数据请使用clear")
            self.db.execSql(sql.replace("{{p}}", "project").replace("{{pid}}", projectId))
            self.db.execSql(sql.replace("{{p}}", "fofaData").replace("{{pid}}", projectId))
            self.db.execSql(sql.replace("{{p}}", "hunterData").replace("{{pid}}", projectId))
            self.db.execSql(sql.replace("{{p}}", "fusionData").replace("{{pid}}", projectId))
            return True

    def update(self, projectId: str):
        """
        更新项目数据其实就是在执行一遍信息收集流程, 所以增改同用一个
        :return:
        """
        sql = "select searchType,searchSyntax from project where projectId=" + projectId
        res = self.db.getOne(sql)
        if res is not None:
            logger.log('ERROR', "<project> 该功能尚未完善")
            # FIXME 等完成信息收集流程之后填充这块代码
            if res[0] == "1":
                # 使用res[1]搜索[从天眼查出发]
                pass
            elif res[0] == "2":
                # 使用res[1]搜索[从icp备案出发]
                pass
            elif res[0] == "3":
                # 使用res[1]搜索[从fofa, hunter出发]
                pass
            else:
                logger.log('ERROR', "<project> 非预期搜索方式, 请手动更新搜索方式以及搜索语法")
        else:
            logger.log('ERROR', "<project> 更新失败")

    def updateProjectSearchType(self, searchType: str, projectId: str) -> None:
        sql = "update project set searchType={{type}} where projectId=" + projectId
        if projectId != -1:
            self.db.execSql(sql.replace("{{type}}", searchType))
        else:
            logger.log('ERROR', "<project> 更新失败")

    def updateProjectSearchSyntax(self, searchSyntax: str, projectId: str) -> None:
        sql = "update project set searchSyntax={{syntax}} where projectId=" + projectId
        if projectId != -1:
            self.db.execSql(sql.replace("{{syntax}}", searchSyntax))
        else:
            logger.log('ERROR', "<project> 更新失败")

    def load(self, path: str):
        """
        导入csv的数据
        :param path: csv路径
        :return:
        """
        pass

    def dump(self, projectId: str, file: str, title=None) -> bool:
        """
        导出fusion表数据
        :param projectId:
        :param file:
        :param title:
        :return:
        """
        if projectId != "-1":
            sql = "select ip, port, host, domain, icp, title, city from fusionData where projectId=" + projectId
            fileHandle = open(file, "w+")
            if title is not None:
                fileHandle.write(f"\n资产 -> {title}\n\n")
            fileHandle.write("ip,端口,host,域名,icp备案,网页title,城市\n")
            datas = self.db.getAll(sql)
            logger.log('INFOR', f"<project> 已检索到<< {len(datas)} >>条数据, 正在导出")
            for data in datas:
                temp = ""
                for i in data:
                    temp = temp + str(i) + ","
                temp = temp[: len(temp) - 1] + "\n"
                fileHandle.write(temp)
            fileHandle.close()
            logger.log('INFOR', f"<project> 已将数据导出到<< {file} >>")
            return True
        else:
            logger.log('ERROR', "<project> 项目不存在无法导出")
            return False

    def merge(self, projectId: str) -> None:
        """
        合并fofa, hunter数据到fusion中
        """
        sqlScript = mergeTableSql
        logger.log('INFOR', "<project> 正在合并fofa, hunter资产")
        self.db.execScript(sqlScript.replace("{{pid}}", projectId))

    def filter(self, tableName: str, projectId: str, _type=0) -> None:
        """
        过滤fusion中的重复项
        :param tableName: 表名
        :param projectId: 项目id
        :param _type: 筛选类型智能为[0,1], 意外输入按照1处理
        """
        sqlScript = filterTableSql
        # logger.log('INFOR', "<project> " + ("正在精准去除" if _type == 0 else "正在智能去除") + f"{tableName}资产中的重复项")
        if _type not in [0, 1]:
            _type = 1
        self.db.execScript(sqlScript.replace("{{table}}", tableName).replace("{{syntax}}", self.filterType[_type]).replace("{{pid}}", projectId))

    def setProjectId(self, projectId: str) -> None:
        self.projectId = projectId

    def getProjectId(self, projectName: str) -> str:
        sql = "select projectId from project where projectName='" + projectName + "'"
        res = self.db.getOne(sql)
        if res is not None:
            logger.log('DEBUG', f"<project> 项目ID<< {str(res[0])} >>")
            return str(res[0])
        else:
            logger.log('ERROR', f"<project> 未搜索到<< {projectName} >>该项目")
            return "-1"

    def getLastProjectId(self) -> str:
        sql = "select projectId from project order by projectId desc limit 1"
        res = self.db.getOne(sql)
        if res is not None:
            return str(res[0])
        else:
            return "-1"

    def getAllProject(self) -> dict:
        allProject = {}
        sql = "select projectName, state from project"
        res = self.db.getAll(sql)
        if res is not None:
            for i in res:
                allProject[i[0]] = i[1]
        return allProject

if __name__ == '__main__':
    from modules.table import Table
    table = Table()
    table.setHead(["projectId", "ip", "port", "host", "domain", "icp", "title", "city", "state"])
    table2 = Table()
    table2.setHead(["projectId", "ip", "port", "host", "domain", "icp", "title", "city", "state"])
    pjHandel = Project()
    # 初始化项目
    pjHandel.init()

    # 获取所有项目
    # pjHandel.getAllProject()

    # 创建项目
    # pjHandel.create('test1')

    # 搜索项目名
    # pName = "test1"

    # 融合数据
    # pjHandel.merge(pName)

    # 精准去除fusion重复数据
    # pjHandel.filter("fusionData", pName, 0)
    # 精准去除fofa重复数据
    # pjHandel.filter("fofaData", pName, 0)
    # 精准去除hunter重复数据
    # pjHandel.filter("hunterData", pName, 0)

    # 智能去除fusion重复数据
    # pjHandel.filter("fusionData", pName, 1)
    # 智能去除fofa重复数据
    # pjHandel.filter("fofaData", pName, 1)
    # 智能去除hunter重复数据
    # pjHandel.filter("hunterData", pName, 1)

    # 查询数据
    # datas1 = pjHandel.selectFofaData(pName, 100)
    # datas1 = pjHandel.selectHunterData(pName, 100)
    # datas1 = pjHandel.selectFusionData(pName, 100)

    # 查询数据
    # for values in datas1:
    #     table.setColumns(list(values))
    #     table.addRow()
    # print(table.table)

    # 删除数据
    # pjHandel.delete(pName)
    # datas2 = pjHandel.selectHunterData(pName, 100)
    # for values in datas2:
    #     table2.setColumns(list(values))
    #     table2.addRow()
    # print(table2.table)

    # 测试将fofa查询数据添加到数据库中
    # from search.fofa.fofa import Api as fofaApi
    # fofa = fofaApi()
    # fofa.search('domain="szcea.org.cn"')
    # datas = fofa.getSearchByLen(100)
    # pjHandel.insertToFofaData(datas, "test", "0")

    # 测试将hunter查询数据添加到数据库中
    # from search.hunter.hunter import Api as hunterApi
    # hunter = hunterApi()
    # hunter.search('domain="szcea.org.cn"')
    # datas = hunter.getSearchByLen(100)
    # pjHandel.insertToHunterData(datas, "test", "0")
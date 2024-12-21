"""
Description: 这个功能更多是为了防止hunter重复查询浪费钱
Tips: 为了防止程序运行错误、网络错误等原因造成数据插入问题, 没有查询到数据的语句需要重新查询.
      会造成一定的积分浪费, 但是基本都控制在百, 在批量查询中可以控制在千内.
"""
from typing import Union
from config import historyDatabasePath
from modules.database import Database
from modules.logger import logger
from datetime import datetime

class History:
    def __init__(self):
        self.hdb = Database(historyDatabasePath)

    # 判断语法是否已经被记录
    def isFindSearchSyntax(self, searchSyntax: str) -> bool:
        sql = "select count(searchSyntax) from history where searchSyntax='" + searchSyntax + "'"
        res = self.hdb.getOne(sql)
        if res is not None:
            if int(res[0]) > 0:
                return True
            else:
                return False
        else:
            return False

    # 判断语法被记录的时候是否为：空 or "null"
    def responseDataIsNull(self, searchSyntax: str, searchTime: Union[int, float]) -> Union[list, bool]:
        searchTime = int(searchTime)
        requestTime = datetime.fromtimestamp(int(searchTime)).strftime("%Y-%m-%d")
        sql = "select responseData from history where searchSyntax='" + searchSyntax + "'" + " and requestTime='" + requestTime + "'"
        res = self.hdb.getAll(sql)
        if res is not None:
            if res[0][0] != "null" and res[0][0] != '':
                return res
            return True
        else:
            return True

    # 判断历史记录是不是今天的, 是今天的就不需要重复查询
    def isToday(self, searchSyntax: str, searchTime: Union[int, float]) -> bool:
        searchTime = int(searchTime)
        sql = "select requestTime from history where searchSyntax='" + searchSyntax + "'"
        historyTime = self.hdb.getOne(sql)[0]
        historyTime = int(datetime.strptime(historyTime, '%Y-%m-%d').timestamp()) + 86400
        if searchTime < historyTime:
            return True
        return False

    def insertToHistory(self, searchSyntax: str, responseData: str, requestTime: str) -> None:
        responseData = responseData.replace("'", "").replace('\n', "").replace('\r', "")
        sql = "insert into history values ('{{ss}}','{{rd}}','{{rt}}')"
        self.hdb.execSql(sql.replace("{{ss}}", searchSyntax).replace("{{rd}}", responseData).replace("{{rt}}", requestTime))
        # logger.log('INFOR', f"<history> <<{searchSyntax}>>已记录, 数据量:<<{len(responseData)}bit>>")

    # 如果查询到了返回查询到的数据, 如果没查询到返回假, 说明没有被搜索过
    def isSearched(self, searchSyntax: str, searchTime: Union[int, float]) -> Union[list, bool]:
        if not self.isFindSearchSyntax(searchSyntax):
            # 如果没有历史查询记录直接返回假, 代表需要进行搜索
            return False
        else:
            # 有找到但不是今天的数据那么就需要进行搜索
            if not self.isToday(searchSyntax, searchTime):
                return False
            datas = self.responseDataIsNull(searchSyntax, searchTime)
            # 如果数据为空 or "null"返回假, 代表需要进行搜索
            if datas is True:
                return False
            else:
                # 如果已经查询到数据, 则直接返回数据
                return datas

    def clearHistory(self) -> None:
        sql = "delete from history"
        self.hdb.execSql(sql)

if __name__ == '__main__':
    history = History()
    history.clearHistory()
    # history.insertToHistory('ip="127.0.0.1"', '123', '2024-12-11')
    # history.insertToHistory('ip="127.0.0.1"', '1234', '2024-12-11')
    # history.insertToHistory('ip="127.0.0.1"', '12345', '2024-12-11')
    # history.insertToHistory('ip="127.0.0.1"', '123456', '2024-12-11')
    # history.insertToHistory('ip="127.0.0.2"', '', '2024-12-11')
    # history.insertToHistory('ip="127.0.0.1"', '456', '2024-12-10')
    # history.insertToHistory('ip="127.0.0.1"', '789', '2024-12-01')
    print(history.isSearched('ip="127.0.0.1"', datetime.now().timestamp()))
    print(history.isSearched('ip="127.0.0.2"', datetime.now().timestamp()))
    print(history.isSearched('ip="127.0.0.3"', datetime.now().timestamp()))
import sqlite3
from config import databasePath
from modules.logger import logger

class Database:
    def __init__(self, dbpath=databasePath):
        self.dbHandle = sqlite3.connect(dbpath)
        self.execHandle = self.dbHandle.cursor()

    def getOne(self, sql: str) -> tuple:
        try:
            return self.execSql(sql).fetchone()
        except Exception as e:
            logger.log('ERROR', e)
            return ()

    def getAll(self, sql: str) -> list:
        try:
            return self.execSql(sql).fetchall()
        except Exception as e:
            logger.log('ERROR', e)
            return []

    def getMany(self, sql: str, num=10) -> list:
        try:
            return self.execSql(sql).fetchmany(num)
        except Exception as e:
            logger.log('ERROR', e)
            return []

    def getScriptOne(self, sqlScript: str) -> tuple:
        try:
            return self.execScript(sqlScript).fetchone()
        except Exception as e:
            logger.log('ERROR', e)
            return ()

    def getScriptAll(self, sqlScript: str) -> list:
        try:
            return self.execScript(sqlScript).fetchall()
        except Exception as e:
            logger.log('ERROR', e)
            return []

    def getScriptMany(self, sqlScript: str, num=10) -> list:
        try:
            return self.execScript(sqlScript).fetchmany(num)
        except Exception as e:
            logger.log('ERROR', e)
            return []

    def execScript(self, sqlScript: str):
        try:
            # logger.log('DEBUG', f'<sql> 正在执行<< {sqlScript} >>')
            logger.log('DEBUG', f'<sql> 正在执行sql脚本, 请稍后')
            handle = self.execHandle.executescript(sqlScript)
            self.dbHandle.commit()
            return handle
        except Exception as e:
            logger.log('ERROR', e)

    def execSql(self, sql: str):
        try:
            # logger.log('DEBUG', f"<sql> 正在执行<< {sql} >>")
            logger.log('DEBUG', f'<sql> 正在执行sql语句, 请稍后')
            handle = self.execHandle.execute(sql)
            self.dbHandle.commit()
            return handle
        except Exception as e:
            logger.log('ERROR', e)

    def closeSql(self) -> None:
        self.execHandle.close()

    def closeDb(self) -> None:
        self.dbHandle.close()

if __name__ == '__main__':
    pass
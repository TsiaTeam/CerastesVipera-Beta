"""
配置文件
"""
from os import path

projectPath = path.dirname(__file__)

fofaKeyList = open(projectPath + "/config/fofaKey.cfg").read().split("\n")
hunterKeyList = open(projectPath + "/config/hunterKey.cfg").read().split("\n")

domainWhiteList = open(projectPath + "/config/domainWhiteList.cfg").read().split("\n")

icpSiamesePath = projectPath + "/config/ai_icp_siamese.onnx"
icpYoloV8Path = projectPath + "/config/ai_icp_yolov8.onnx"

cerastesViperaLogPath = projectPath + "/log/CerastesVipera.log"

databasePath = projectPath + "/data/CerastesVipera.db"
historyDatabasePath = projectPath + "/data/History.db"
initDatabaseSql = open(projectPath + "/config/init.sql").read()
mergeTableSql = open(projectPath + "/config/merge.sql").read()
filterTableSql = open(projectPath + "/config/filter.sql").read()
insertTableSql = open(projectPath + "/config/insert.sql").read()

cdnList = open(projectPath + "/config/cdn.txt").read().split("\n")

# 默认csv输出
csvOutputPath = projectPath + "/output/"

# 日志文件
logPath = projectPath + "/log/CerastesVipera.log"
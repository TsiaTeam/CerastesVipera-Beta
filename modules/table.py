from prettytable import PrettyTable
from modules.color import Color

class Table:
    def __init__(self):
        self.table = PrettyTable()
        self.rowData = []
        self.color = Color()

    def setHead(self, fieldNames: list) -> None:
        self.table.field_names = fieldNames

    """
        :param flag enum(-1, 0, 1) 分别代表:隐藏, 未分类, 重要
    """
    def setColumn(self, value: str, flag=0) -> None:
        if value is None:
            value = ""
        if flag == 0:
            self.rowData.append(value)
        elif flag == 1:
            self.rowData.append(self.color.red(value))
        else:
            self.rowData.append(self.color.cyan(value))

    def setColumns(self, values: list, flag=0) -> None:
        for value in values:
            self.setColumn(value, flag)

    def addRow(self) -> None:
        self.table.add_row(self.rowData)
        self.rowData = []

if __name__ == '__main__':
    table = Table()
    table.setHead(["projectId", "projectName", "ip", "port", "host", "domain", "icp", "title", "city", "state"])
    datas = ["md5(projectName)", "深圳报业集团", "127.0.0.1", "80", "localhost", "", "111", "hello world", "shenzhen", "0:未分化, 1:重要, -1:隐藏"]
    # 一列一列添加数据
    for data in datas:
        table.setColumn(data, 1)
    table.addRow()
    # 直接填充一行中所有列的数据
    table.setColumns(datas, -1)
    table.addRow()
    print(table.table)
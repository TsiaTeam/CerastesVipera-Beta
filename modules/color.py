class Color:
    def __init__(self):
        self.redColor = "\033[91m"
        self.greenColor = "\033[92m"
        self.yellowColor = "\033[93m"
        self.blueColor = "\033[94m"
        self.magentaColor = "\033[95m"
        self.cyanColor = "\033[96m"
        self.whiteColor = "\033[97m"
        self.endColor = "\033[0m"

    def red(self, msg: str) -> str:
        return self.redColor + msg + self.endColor

    def green(self, msg: str) -> str:
        return self.greenColor + msg + self.endColor

    def yellow(self, msg: str) -> str:
        return self.yellowColor + msg + self.endColor

    def blue(self, msg: str) -> str:
        return self.blueColor + msg + self.endColor

    def magenta(self, msg: str) -> str:
        return self.magentaColor + msg + self.endColor

    def cyan(self, msg: str) -> str:
        return self.cyanColor + msg + self.endColor

    def white(self, msg: str) -> str:
        return self.whiteColor + msg + self.endColor

if __name__ == '__main__':
    color = Color()
    print(color.red("你好"))
    print(color.green("你好"))
    print(color.yellow("你好"))
    print(color.blue("你好"))
    print(color.magenta("你好"))
    print(color.cyan("你好"))
    print(color.white("你好"))
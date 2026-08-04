"""宝可梦属性相性查询 - 桌面封装启动器。

打包为 exe 后，程序会把项目文件解压到临时目录 (sys._MEIPASS)，
启动一个仅监听 127.0.0.1 的本地 HTTP 服务，并通过 pywebview
打开原生窗口加载页面。若系统缺少 WebView2 运行时，则自动回退到
系统默认浏览器打开。
"""

import functools
import http.server
import os
import socketserver
import socket
import sys
import threading
import webbrowser

try:
    import webview
except Exception:  # pragma: no cover - webview 缺失时走浏览器回退
    webview = None


def resource_path(relative_path: str) -> str:
    """返回打包后实际资源所在路径。"""
    if getattr(sys, "_MEIPASS", None):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), relative_path)


def start_server(directory: str):
    """在 127.0.0.1 的空闲端口启动本地静态服务，返回 (httpd, port)。

    可通过环境变量 PK_PORT 指定固定端口（用于测试）。
    """
    handler = functools.partial(
        http.server.SimpleHTTPRequestHandler, directory=directory
    )
    fixed_port = os.environ.get("PK_PORT")
    if fixed_port:
        port = int(fixed_port)
        httpd = socketserver.TCPServer(("127.0.0.1", port), handler)
    else:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        sock.close()
        httpd = socketserver.TCPServer(("127.0.0.1", port), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, port


def main():
    base = resource_path("")
    httpd, port = start_server(base)
    url = f"http://127.0.0.1:{port}/index.html"

    try:
        if webview is None:
            raise RuntimeError("pywebview 未安装")
        webview.create_window(
            "宝可梦属性相性查询",
            url=url,
            width=520,
            height=880,
            resizable=True,
        )
        webview.start()
    except Exception:
        # 无 WebView2 / pywebview 时的回退方案：用默认浏览器打开
        if not os.environ.get("PK_NO_BROWSER"):
            webbrowser.open(url)
        print(f"已通过浏览器打开: {url}")
        print("按 Ctrl+C 退出。")
        try:
            while True:
                threading.Event().wait(1)
        except KeyboardInterrupt:
            pass
    finally:
        httpd.shutdown()


if __name__ == "__main__":
    main()

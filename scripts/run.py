import uvicorn
import os

def main():
    """
    启动FastAPI应用服务器。
    """
    # 将项目根目录添加到Python路径，以便能正确找到app模块
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    import sys
    if project_root not in sys.path:
        sys.path.insert(0, project_root)

    # 我们传递一个字符串 "app.main:app" 而不是app对象，这是启用reload功能的推荐方式。
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)

if __name__ == "__main__":
    main()

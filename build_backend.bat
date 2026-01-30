@echo off
cd /d "%~dp0"

:: 进入后端目录
cd backend

:: 打包 Flask 应用（隐藏控制台窗口）
pyinstaller ^
  --onefile ^
  --windowed ^
  --name backend ^
  --add-data "model;model" ^
  --hidden-import flask_socketio ^
  --hidden-import engineio ^
  --hidden-import eventlet ^
  app.py

:: 复制生成的 exe 到项目根目录
copy /Y "dist\backend.exe" "..\backend.exe"

echo 打包完成：backend.exe 已生成
pause
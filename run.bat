@echo off
echo ========================================
echo Запуск тренажёра по алгебре
echo ========================================
echo.

echo Проверка установки Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo Ошибка: Python не установлен или не добавлен в PATH
    echo Установите Python с сайта https://python.org
    pause
    exit /b 1
)

echo Проверка установки зависимостей...
if not exist "requirements.txt" (
    echo Файл requirements.txt не найден
    pause
    exit /b 1
)

echo Установка/проверка зависимостей...
pip install -r requirements.txt

echo.
echo Запуск приложения...
echo Приложение будет доступно по адресу: http://localhost:8501
echo Для остановки нажмите Ctrl+C в этом окне
echo.

streamlit run app.py

pause
@echo off
echo.
echo ================================================
echo   Obsidian-Skills 安装助手
echo ================================================
echo.
echo [Step 1] 检查Obsidian安装状态...
echo.

REM 检查Obsidian是否安装
where obsidian >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] Obsidian is installed
    echo.
) else (
    echo [WARN] Obsidian not found
    echo Please install Obsidian first from: https://obsidian.md/
    echo.
    pause
    exit /b
)

echo [Step 2] 准备GPU Calculator项目...
echo.

if not exist "src\gpu_calculator" (
    echo [WARN] GPU Calculator source directory not found
    echo Current directory structure may differ.
    echo.
) else (
    echo [OK] GPU Calculator source directory found
)

echo.
echo ================================================
echo   安装方法选择
echo ================================================
echo.
echo [Method 1] Obsidian Marketplace (Recommended for Claude Code)
echo [Method 2] Claude Code - Manual Installation
echo [Method 3] Cursor - Manual Installation
echo [Method 4] Cursor - Manual Installation
echo.
set /p choice=1
echo Please select installation method (1-4): 
set /p choice=
set /p choice=1
set /p choice=1
set /p choice=
echo.

if %choice%==1 (
    echo.
    echo [Method 1] Obsidian Marketplace Installation
    echo ================================================
    echo.
    echo Steps for Claude Code:
    echo   1. Open Claude Code in Obsidian (Cmd/Ctrl + J)
    echo   2. Click "+" in the bottom right corner
    echo   3. Select "Marketplace"
    echo   4. Search for: obsidian-skills
    echo   5. Click "Install"
    echo   6. Restart Claude Code
    echo.
    echo Steps for Obsidian Native:
    echo   1. Open Settings -^> Community Plugins
    echo   2. Click "Browse" or "Search"
    echo   3. Search for: obsidian-skills
    echo   4. Click "Install" or "Use"
    echo   5. Enable the plugin
    echo   6. Restart Obsidian
    echo.
    echo After installation, you can verify by running:
    echo   /skills list
    echo.
) else if %choice%==2 (
    echo.
    echo [Method 2] Claude Code Manual Installation
    echo ================================================
    echo.
    echo Steps:
    echo   1. Clone or download obsidian-skills repository
    echo      git clone https://github.com/kepano/obsidian-skills.git
    echo.
    echo   2. Copy the "skills/" directory to your vault root
    echo      Or copy to: /.claude/ folder (if it exists)
    echo.
    echo   3. Restart Claude Code
    echo.
    echo   4. Verify installation:
    echo      Open Claude Code and type: /skills list
    echo.
    echo Would you like to clone the repository now? (Y/N)
    set /p clone_choice=
    set /p clone_choice=
    if /i "%clone_choice%"=="Y" (
        echo.
        echo Cloning obsidian-skills repository...
        git clone https://github.com/kepano/obsidian-skills.git obsidian-skills
        if %errorlevel% equ 0 (
            echo [OK] Repository cloned successfully
            echo.
            echo Next steps:
            echo   1. Copy obsidian-skills\skills\ directory to your vault root
            echo   2. Restart Claude Code
            echo   3. Type "/skills list" to verify
        ) else (
            echo [FAIL] Failed to clone repository
        )
    )
    echo.
) else if %choice%==3 (
    echo.
    echo [Method 3] Cursor Manual Installation
    echo ================================================
    echo.
    echo Steps:
    echo   1. Clone or download obsidian-skills repository
    echo      git clone https://github.com/kepano/obsidian-skills.git
    echo.
    echo   2. Copy the "skills/" directory to:
    echo      C:\Users\%%USERNAME%%\.cursor\skills\
    echo.
    echo   3. Restart Cursor
    echo.
    echo   4. Verify installation:
    echo      Open Cursor and go to AI Assistant
    echo      Click "List all available skills"
    echo.
    echo Would you like to clone the repository now? (Y/N)
    set /p clone_choice=
    set /p clone_choice=
    if /i "%clone_choice%"=="Y" (
        echo.
        echo Cloning obsidian-skills repository...
        git clone https://github.com/kepano/obsidian-skills.git obsidian-skills
        if %errorlevel% equ 0 (
            echo [OK] Repository cloned successfully
            echo.
            echo Next steps:
            echo   1. Copy obsidian-skills\skills\ to: C:\Users\%%USERNAME%%\.cursor\skills\
            echo   2. Restart Cursor
            echo   3. Verify in AI Assistant
        ) else (
            echo [FAIL] Failed to clone repository
        )
    )
    echo.
) else if %choice%==4 (
    echo.
    echo [Method 4] Cursor Manual Installation
    echo ================================================
    echo.
    echo Steps:
    echo   1. Clone or download obsidian-skills repository
    echo      git clone https://github.com/kepano/obsidian-skills.git
    echo.
    echo   2. Copy the "skills/" directory to:
    echo      C:\Users\%%USERNAME%%\.cursor\skills\
    echo.
    echo   3. Restart Cursor
    echo.
    echo   4. Verify installation:
    echo      Open Cursor and go to AI Panel
    echo      Check installed skills
    echo.
    echo Would you like to clone the repository now? (Y/N)
    set /p clone_choice=
    set /p clone_choice=
    if /i "%clone_choice%"=="Y" (
        echo.
        echo Cloning obsidian-skills repository...
        git clone https://github.com/kepano/obsidian-skills.git obsidian-skills
        if %errorlevel% equ 0 (
            echo [OK] Repository cloned successfully
            echo.
            echo Next steps:
            echo   1. Copy obsidian-skills\skills\ to: C:\Users\%%USERNAME%%\.cursor\skills\
            echo   2. Restart Cursor
            echo   3. Verify in AI Panel
        ) else (
            echo [FAIL] Failed to clone repository
        )
    )
    echo.
) else (
    echo.
    echo [WARN] Invalid selection
    echo.
)

echo.
echo ================================================
echo   快速参考
echo ================================================
echo.
echo Claude Code Commands:
echo   /skills list                    - List all available skills
echo   /skills show ^<skill-name^>       - Show skill details
echo   /skills file-operations:list-files src/
echo   /skills code-search:find "import" src/
echo.
echo.
echo Cursor Commands:
echo   Click AI Assistant -^> List available skills
echo.
echo.
echo Detailed installation guide: docs\OBSIDIAN_SKILLS_INSTALLATION.md
echo.
echo ================================================
echo.
pause

@echo off
REM Run this AFTER restarting MySQL in XAMPP (so skip-grant-tables is active).
REM Then remove skip-grant-tables from my.ini and restart MySQL again.

echo Fixing MySQL root authentication...
"C:\xampp\mysql\bin\mysql.exe" -u root -e "ALTER USER 'root'@'localhost' IDENTIFIED WITH mysql_native_password BY ''; FLUSH PRIVILEGES;"
if %ERRORLEVEL% EQU 0 (
    echo.
    echo SUCCESS. Now:
    echo 1. Open C:\xampp\mysql\bin\my.ini
    echo 2. Delete the line: skip-grant-tables
    echo 3. Save the file
    echo 4. In XAMPP Control Panel: Stop MySQL, then Start MySQL
    echo 5. Open http://localhost/phpmyadmin - log in as root with no password
) else (
    echo Failed. Make sure MySQL is running in XAMPP and you restarted it after skip-grant-tables was added to my.ini
)
pause

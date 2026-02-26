-- Fix "auth_gssapi_client" / authentication method errors
-- Your root user is set to use a plugin that is not installed. Run this to switch to classic auth.

-- OPTION 1: If you can open phpMyAdmin or MySQL Workbench (e.g. after fixing pma):
-- Paste and run this in the SQL tab:
ALTER USER 'root'@'localhost' IDENTIFIED WITH mysql_native_password BY '';
FLUSH PRIVILEGES;

-- OPTION 2: If you cannot connect at all, use XAMPP MySQL with skip-grant-tables:
-- 1. Stop MySQL in XAMPP Control Panel.
-- 2. Open C:\xampp\mysql\bin\my.ini in Notepad.
-- 3. Under [mysqld], add a new line:   skip-grant-tables
-- 4. Save and start MySQL in XAMPP.
-- 5. Open Command Prompt and run:
--    C:\xampp\mysql\bin\mysql.exe -u root
-- 6. In the mysql> prompt, paste:
--    ALTER USER 'root'@'localhost' IDENTIFIED WITH mysql_native_password BY '';
--    FLUSH PRIVILEGES;
--    EXIT;
-- 7. Remove the line "skip-grant-tables" from my.ini, save.
-- 8. Stop and start MySQL again in XAMPP.

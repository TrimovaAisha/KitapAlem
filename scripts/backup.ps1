<# 
PowerShell-скрипт резервного копирования базы данных PostgreSQL
Проект: KitapAlem

Назначение:
Данный скрипт предназначен для автоматического создания полной
резервной копии базы данных PostgreSQL с использованием утилиты pg_dump.

Скрипт может быть запущен вручную либо автоматически по расписанию
с помощью Планировщика задач Windows.
#>

$ErrorActionPreference = "Stop"

# Параметры подключения к базе данных
$DatabaseName = "kitapalem"
$DatabaseUser = "postgres"
$DatabaseHost = "127.0.0.1"
$DatabasePort = "5432"

# Каталог для хранения резервных копий
$BackupDirectory = "C:\Users\Aisha\Downloads\KitapAlem\backups"

# Создание каталога резервных копий при отсутствии
if (-not (Test-Path $BackupDirectory)) {
    New-Item -ItemType Directory -Path $BackupDirectory | Out-Null
}

# Формирование имени файла резервной копии
$BackupFile = Join-Path $BackupDirectory "backup.backup"

Write-Host "Запуск резервного копирования базы данных..."

$env:PGPASSWORD = "25893010"

# Выполнение резервного копирования
pg_dump `
    -U $DatabaseUser `
    -h $DatabaseHost `
    -p $DatabasePort `
    -F c `
    -b `
    -v `
    -f $BackupFile `
    $DatabaseName

Write-Host "Резервное копирование завершено."

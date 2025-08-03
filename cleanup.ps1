# Cleanup unnecessary files script for PowerShell
$files = @(
    'youtube_tab_old.py',
    'mapping_tab_simple.py',
    'mapping_tab_backup.py',
    'youtube_tab_new.py',
    'test_youtube.py',
    'debug_main.py'
)
foreach ($file in $files) {
    $path = Join-Path (Get-Location) $file
    if (Test-Path $path) {
        Remove-Item $path -Force
        Write-Host "Deleted $file"
    }
}
Write-Host "Cleanup completed."

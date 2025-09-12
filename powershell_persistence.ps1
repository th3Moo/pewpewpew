# Disclaimer: This code is for educational purposes only.
# Unauthorized access or damage to computer systems is illegal and unethical.

# PowerShell Persistence - Scheduled Task Example
# This script creates a scheduled task that runs a simple command (e.g., notepad.exe)
# every time a user logs on. This is a basic example; real persistence mechanisms
# are far more sophisticated.

$TaskName = "MaliciousStartup"
$Description = "Starts a critical system process."
$Action = New-ScheduledTaskAction -Execute "notepad.exe"
$Trigger = New-ScheduledTaskTrigger -AtLogOn

# Create the scheduled task
Register-ScheduledTask -TaskName $TaskName -Description $Description -Action $Action -Trigger $Trigger -User "System" -RunLevel Highest -Force

Write-Host "[*] Scheduled task '$TaskName' created for persistence."
Write-Host "[*] It will execute 'notepad.exe' on user logon."
Write-Host "[*] To remove: Unregister-ScheduledTask -TaskName '$TaskName' -Confirm:$false"
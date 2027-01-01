# 056: runbook of the Azure Automation account that starts the pilot VM at 08:00 and stops
# (deallocates) it at 23:00, Ecuador time. It signs in with the account's system-assigned managed
# identity, which holds the role "Virtual Machine Contributor" on this VM only: no password, key
# or certificate is stored. THEMIS starts by itself at boot (themis-pilot.service, up.sh start);
# the withdrawal (22:00) and backup (22:15) crons and the copy to the owner's computer (22:40)
# run before the stop. Runtime: PowerShell 7.2 with the Az modules. README section 11.
param(
    [Parameter(Mandatory)][ValidateSet('Start', 'Stop')][string]$Action,
    [Parameter(Mandatory)][string]$ResourceGroup,
    [Parameter(Mandatory)][string]$VMName,
    [string]$SubscriptionId = ''
)
$ErrorActionPreference = 'Stop'
Connect-AzAccount -Identity | Out-Null
if ($SubscriptionId) { Set-AzContext -SubscriptionId $SubscriptionId | Out-Null }
if ($Action -eq 'Start') {
    Start-AzVM -ResourceGroupName $ResourceGroup -Name $VMName | Out-Null
} else {
    # Stop-AzVM deallocates by default: the VM stops accruing compute charges.
    Stop-AzVM -ResourceGroupName $ResourceGroup -Name $VMName -Force | Out-Null
}
$status = (Get-AzVM -ResourceGroupName $ResourceGroup -Name $VMName -Status).Statuses |
    Where-Object Code -like 'PowerState/*'
Write-Output "$Action $VMName -> $($status.Code)"

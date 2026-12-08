$ErrorActionPreference = 'Stop'

$PSVersionTable.PSVersion
Install-Module Pester -RequiredVersion 5.7.1 -Scope CurrentUser -Force -SkipPublisherCheck
Import-Module Pester -RequiredVersion 5.7.1
Update-FormatData -PrependPath ./PowerShell/Formats/sysinfo.format.ps1xml
Invoke-Pester -Path ./tests/PowerShell -CI

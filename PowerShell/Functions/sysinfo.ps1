function sysinfo {
    $OS = Get-CimInstance Win32_OperatingSystem
    $Computer = Get-CimInstance Win32_ComputerSystem
    $CPU = Get-CimInstance Win32_Processor

    [PSCustomObject]@{
        PSTypeName     = 'SysAdmin.SystemInfo'
        Hostname       = $env:COMPUTERNAME
        Manufacturer   = $Computer.Manufacturer
        Model          = $Computer.Model
        OS             = $OS.Caption
        Version        = $OS.Version
        Build          = $OS.BuildNumber
        Architecture   = $OS.OSArchitecture
        CPU            = ($CPU.Name -join '; ')
        PhysicalCores  = ($CPU |
            Measure-Object NumberOfCores -Sum).Sum
        LogicalCores   = ($CPU |
            Measure-Object NumberOfLogicalProcessors -Sum).Sum
        RAMGiB         = [math]::Round(
            $Computer.TotalPhysicalMemory / 1GB, 2
        )
        LastBoot       = $OS.LastBootUpTime
        Uptime         = (Get-Date) - $OS.LastBootUpTime
        PowerShell     = $PSVersionTable.PSVersion.ToString()
    }
}

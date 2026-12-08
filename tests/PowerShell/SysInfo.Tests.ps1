Describe 'sysinfo' {
    BeforeAll {
        $root = Join-Path $PSScriptRoot '../..'
        . (Join-Path $root 'PowerShell/Functions/sysinfo.ps1')
    }

    It 'reports the Windows build, total RAM, and combined processor counts' {
        Mock Get-CimInstance {
            [pscustomobject]@{
                Caption        = 'Example Windows'
                Version        = '10.0.26100'
                BuildNumber    = '26100'
                OSArchitecture = '64-bit'
                LastBootUpTime = [datetime]'2026-01-01T10:00:00'
            }
        } -ParameterFilter { $ClassName -eq 'Win32_OperatingSystem' }

        Mock Get-CimInstance {
            [pscustomobject]@{
                Manufacturer = 'Example'
                Model = 'Fixture'
                TotalPhysicalMemory = 16GB
            }
        } -ParameterFilter { $ClassName -eq 'Win32_ComputerSystem' }

        Mock Get-CimInstance {
            [pscustomobject]@{ Name = 'CPU 1'; NumberOfCores = 4; NumberOfLogicalProcessors = 8 }
            [pscustomobject]@{ Name = 'CPU 2'; NumberOfCores = 6; NumberOfLogicalProcessors = 12 }
        } -ParameterFilter { $ClassName -eq 'Win32_Processor' }

        Mock Get-Date { [datetime]'2026-01-01T12:00:00' }

        $result = sysinfo

        @($result).Count | Should -Be 1
        $result.PSTypeNames[0] | Should -Be 'SysAdmin.SystemInfo'
        $result.Build | Should -Be '26100'
        $result.RAMGiB | Should -Be 16
        $result.PhysicalCores | Should -Be 10
        $result.LogicalCores | Should -Be 20
        $result.Uptime.TotalHours | Should -Be 2
    }
}

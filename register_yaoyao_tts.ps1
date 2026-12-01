# 以管理员身份把 Microsoft Yaoyao 中文女声注册到桌面 TTS 列表
# 右键本脚本 -> 使用 PowerShell 运行（需同意 UAC 提权），或在管理员 PowerShell 中执行：
#     Set-ExecutionPolicy Bypass -Scope Process -Force; .\register_yaoyao_tts.ps1

$ErrorActionPreference = "Stop"

$token = "HKLM:\SOFTWARE\Microsoft\Speech\Voices\Tokens\MSTTS_V110_zhCN_YaoyaoM"
$attr  = "$token\Attributes"

New-Item -Path $token -Force | Out-Null
New-Item -Path $attr  -Force | Out-Null

Set-ItemProperty $token '(default)' "Microsoft Yaoyao Desktop - Chinese (Simplified)"
Set-ItemProperty $token '804'      "Microsoft Yaoyao Desktop - Chinese (Simplified)"
Set-ItemProperty $token CLSID       "{179F3D56-1B0B-42B2-A962-59B7EF59FE1B}"
Set-ItemProperty $token LangDataPath "C:\WINDOWS\Speech_OneCore\Engines\TTS\zh-CN\MSTTSLoczhCN.dat"
Set-ItemProperty $token VoicePath    "C:\WINDOWS\Speech_OneCore\Engines\TTS\zh-CN\M2052Yaoyao"

Set-ItemProperty $attr Age       "Adult"
Set-ItemProperty $attr Gender    "Female"
Set-ItemProperty $attr Language  "804"
Set-ItemProperty $attr Name      "Microsoft Yaoyao"
Set-ItemProperty $attr Vendor    "Microsoft"
Set-ItemProperty $attr Version   "11.0"

Write-Host "已注册 Microsoft Yaoyao 桌面语音。当前桌面 TTS 列表：" -ForegroundColor Green
Get-ChildItem "HKLM:\SOFTWARE\Microsoft\Speech\Voices\Tokens" | ForEach-Object {
    (Get-ItemProperty $_.PSPath).'(default)'
}

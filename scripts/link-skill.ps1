# 在新电脑上把仓库里的 Skill 接回本地技能目录
# 用法（在仓库根目录）：powershell -ExecutionPolicy Bypass -File scripts\link-skill.ps1
# 作用：为 skills\<name> 在 .user_skills 下建目录联接（junction），
#       之后 git pull 更新即可让技能生效，无需手工复制。

param(
    [string]$RepoRoot = (Split-Path -Parent $PSScriptRoot),
    [string]$UserSkills = (Join-Path $env:LOCALAPPDATA 'Doubao\User Data\Default\.doubao\agent_mode\workspace\.user_skills')
)

if (-not (Test-Path -LiteralPath $UserSkills)) {
    New-Item -ItemType Directory -Force -Path $UserSkills | Out-Null
    Write-Host "已创建技能目录：$UserSkills"
}

$src = Join-Path $RepoRoot 'skills'
Get-ChildItem -LiteralPath $src -Directory | ForEach-Object {
    $name = $_.Name
    $target = $_.FullName
    $link = Join-Path $UserSkills $name
    $item = Get-Item -LiteralPath $link -ErrorAction SilentlyContinue

    if ($null -eq $item) {
        New-Item -ItemType Junction -Path $link -Target $target | Out-Null
        Write-Host "已链接：$name -> $target"
    }
    elseif ($item.LinkType -eq 'Junction') {
        if ($item.Target -ne $target) {
            Remove-Item -LiteralPath $link -Force
            New-Item -ItemType Junction -Path $link -Target $target | Out-Null
            Write-Host "已改指：$name -> $target"
        }
        else {
            Write-Host "已存在且指向本仓库：$name"
        }
    }
    else {
        Write-Warning "$link 已存在且不是联接（可能是旧的手工副本），请先自行备份/删除后再运行本脚本。"
    }
}
Write-Host '完成。重启对话后技能即可用。'

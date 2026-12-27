<#!
.SYNOPSIS
Installs EvalX dependencies (when requested) and launches the local dashboard.

.EXAMPLE
.\run_evalx.ps1
.\run_evalx.ps1 -Install
#>
param([switch]$Install)

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSCommandPath
Set-Location $projectRoot

if ($Install) {
    py -3.11 -m pip install --upgrade pip
    py -3.11 -m pip install -r requirements.txt
}

py -3.11 -m streamlit run src/dashboard/app.py

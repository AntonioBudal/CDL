<#
Agenda o coletor da biblioteca (spec 131): todo dia às 2h, com prioridade baixa. A meta é da semana: cumprida, ele sai na hora.

  .\agendar-coletor.ps1            mostra a tarefa
  .\agendar-coletor.ps1 -Criar     cria ou atualiza (pede uma janela de administrador)
  .\agendar-coletor.ps1 -Remover   apaga a tarefa; os livros e o catálogo ficam

Criar a tarefa não começa a coleta: antes, ligue "Coletar livros toda semana" em Administrar biblioteca > Coletor.
#>
[CmdletBinding(DefaultParameterSetName = 'Ver')]
param(
    [Parameter(ParameterSetName = 'Criar', Mandatory)][switch]$Criar,
    [Parameter(ParameterSetName = 'Remover', Mandatory)][switch]$Remover,
    [Parameter(ParameterSetName = 'Criar')][ValidateRange(0, 23)][int]$Hora = 2,
    [Parameter(ParameterSetName = 'Criar')][ValidateRange(1, 12)][int]$Duracao = 4
)
$ErrorActionPreference = 'Stop'
$nome = 'Leitorum - coletor da biblioteca'
$backend = (Resolve-Path (Join-Path $PSScriptRoot '..\backend')).Path
$python = Join-Path $backend '.venv\Scripts\pythonw.exe'
$tarefa = Get-ScheduledTask -TaskName $nome -ErrorAction SilentlyContinue

if ($PSCmdlet.ParameterSetName -eq 'Ver') {
    if (-not $tarefa) { Write-Output 'O coletor não está agendado.'; return }
    $info = $tarefa | Get-ScheduledTaskInfo
    Write-Output "Estado: $($tarefa.State). Última execução: $($info.LastRunTime) (código $($info.LastTaskResult)). Próxima: $($info.NextRunTime)."
    return
}

$eu = [Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()
if (-not $eu.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    throw 'Abra o PowerShell como administrador e rode de novo.'
}

if ($Remover) {
    if ($tarefa) { Unregister-ScheduledTask -TaskName $nome -Confirm:$false; Write-Output 'Tarefa apagada.' }
    else { Write-Output 'O coletor não estava agendado.' }
    return
}

if (-not (Test-Path -LiteralPath $python)) { throw "Não achei o Python do Leitorum em $python." }
$acao = New-ScheduledTaskAction -Execute $python -Argument '-m app.library.collector rodar --agendado' -WorkingDirectory $backend
$gatilho = New-ScheduledTaskTrigger -Daily -At ([datetime]::Today.AddHours($Hora))
$ajustes = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -StartWhenAvailable:$false -Priority 8 `
    -ExecutionTimeLimit (New-TimeSpan -Hours $Duracao) -AllowStartIfOnBatteries:$false
# Mesma conta de quem agenda, com a sessão aberta ou não, sem guardar a senha e sem privilégio de administrador.
$conta = New-ScheduledTaskPrincipal -UserId ([Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType S4U -RunLevel Limited
Register-ScheduledTask -TaskName $nome -Action $acao -Trigger $gatilho -Settings $ajustes -Principal $conta -Force `
    -Description 'Traz livros livres para a biblioteca do Leitorum, dentro da meta semanal.' | Out-Null
Write-Output "Agendado para todo dia às ${Hora}h, por até $Duracao horas."

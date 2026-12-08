param(
    [Parameter(Mandatory)][string]$ScriptFile,
    [Parameter(Mandatory)][string]$OutputFile
)

$ErrorActionPreference = 'Stop'
$scriptPath = (Resolve-Path -LiteralPath $ScriptFile).Path
$outputPath = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputFile)
if ([System.IO.File]::Exists($outputPath)) {
    throw '새 출력 파일명을 지정해 주세요.'
}

Add-Type -AssemblyName System.Speech
$speech = [System.Speech.Synthesis.SpeechSynthesizer]::new()
try {
    $voice = $speech.GetInstalledVoices() |
        Where-Object { $_.Enabled -and $_.VoiceInfo.Culture.Name -eq 'ko-KR' } |
        Select-Object -First 1
    if (-not $voice) { throw 'Windows에서 한국어 음성을 설치한 뒤 다시 실행하세요.' }

    $speech.SelectVoice($voice.VoiceInfo.Name)
    $format = [System.Speech.AudioFormat.SpeechAudioFormatInfo]::new(
        16000,
        [System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen,
        [System.Speech.AudioFormat.AudioChannel]::Mono
    )
    $speech.SetOutputToWaveFile($outputPath, $format)
    $speech.Speak([System.IO.File]::ReadAllText($scriptPath, [System.Text.Encoding]::UTF8))
}
finally {
    $speech.Dispose()
}
Write-Output $outputPath

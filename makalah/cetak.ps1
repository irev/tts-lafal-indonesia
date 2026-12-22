# Cetak semua dokumen ke makalah/pdf dengan Microsoft Edge. pakai: pwsh makalah/cetak.ps1
$Profil = Join-Path ([IO.Path]::GetTempPath()) "cetak-makalah-$PID"
$e = "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
$d = Join-Path $PSScriptRoot "sumber"; $k = Join-Path $PSScriptRoot "pdf"; New-Item -ItemType Directory -Force $k | Out-Null
"makalah","teknis","ringkasan","protokol","lisensi","lampiran" | ForEach-Object -ThrottleLimit 3 -Parallel {
  $n = $_; $e = $using:e; $Profil = $using:Profil; $d = $using:d; $k = $using:k
  $p = Start-Process $e -PassThru -Wait -ArgumentList "--headless=new","--disable-gpu","--no-first-run","--no-pdf-header-footer","--user-data-dir=`"$Profil-$n`"","--print-to-pdf=`"$k\$n.pdf`"","`"file:///$($d -replace '\\','/')/$n.html`""
  "$n $($p.ExitCode) $(Test-Path "$k\$n.pdf")"
}

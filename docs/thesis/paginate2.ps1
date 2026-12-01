$docx = "C:\Users\q2669\Doubao\chats\2026-10-06\new-chat\finger-motion-replay\docs\thesis\deliverables\基于单目视觉的手部动作采集与多目标机械手映射系统设计与实现.docx"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$doc = $word.Documents.Open($docx, $false, $true)
$doc.Repaginate()
Write-Output ("TOTAL=" + $doc.ComputeStatistics(2))

$i = 0
foreach ($t in $doc.Tables) {
  $i++
  $p1 = $t.Range.Information(3)
  $first = $t.Cell(1,1).Range.Text
  Write-Output ("TABLE" + $i + " page=" + $p1 + " cell1=" + $first.Replace("`r", ""))
}

$rng = $doc.Content
$f = $rng.Find
$f.ClearFormatting()
$f.Text = "注：验收要点"
$f.Execute() | Out-Null
if ($f.Found) {
  Write-Output ("NOTE page=" + $rng.Information(3) + " y=" + $rng.Information(6))
}

$rng2 = $doc.Content
$f2 = $rng2.Find
$f2.ClearFormatting()
$f2.Text = "3.3 非功能需求"
$f2.Execute() | Out-Null
if ($f2.Found) { Write-Output ("H33 page=" + $rng2.Information(3) + " y=" + $rng2.Information(6)) }

$doc.Close($false)
$word.Quit()

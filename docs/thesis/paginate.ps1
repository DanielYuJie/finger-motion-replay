$docx = "C:\Users\q2669\Doubao\chats\2026-10-06\new-chat\finger-motion-replay\docs\thesis\deliverables\基于单目视觉的手部动作采集与多目标机械手映射系统设计与实现.docx"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$doc = $word.Documents.Open($docx, $false, $false)
$doc.Fields.Update() | Out-Null
if ($doc.TablesOfContents.Count -gt 0) { $doc.TablesOfContents.Item(1).Update() }
$doc.Repaginate()
Write-Output ("TOTAL=" + $doc.ComputeStatistics(2))
Write-Output ("CHARS=" + $doc.ComputeStatistics(3))

$keys = @("表 3-1", "注：验收要点", "表 4-1", "表 4-2", "表 5-1", "表 6-1", "表 6-2", "表 6-3", "表 A-1", "图 4-1", "图 5-1", "图 5-2", "图 5-3", "参考文献", "致谢", "附录 A")
foreach ($k in $keys) {
  $rng = $doc.Content
  $f = $rng.Find
  $f.ClearFormatting()
  $f.Text = $k
  $f.Execute() | Out-Null
  if ($f.Found) { Write-Output ("PAGE[" + $k + "]=" + $rng.Information(3)) } else { Write-Output ("PAGE[" + $k + "]=NOTFOUND") }
}

$doc.Close($true)
$word.Quit()

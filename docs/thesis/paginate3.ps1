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
  $rows = $t.Rows.Count
  $p1 = $t.Rows.Item(1).Range.Information(3)
  $p2 = $t.Rows.Item($rows).Range.Information(3)
  $flag = "OK"
  if ($p1 -ne $p2) { $flag = "SPLIT" }
  Write-Output ("T" + $i + " rows=" + $rows + " first=" + $p1 + " last=" + $p2 + " " + $flag)
}

foreach ($p in $doc.Paragraphs) {
  $txt = $p.Range.Text.Trim()
  if ($txt -match "^图\s?\d-\d" -or $txt -match "^表\s?\d-\d" -or $txt -match "^附录") {
    Write-Output ("CAP " + $p.Range.Information(3) + " | " + $txt.Substring(0, [Math]::Min(24, $txt.Length)))
  }
}

$doc.Close($false)
$word.Quit()

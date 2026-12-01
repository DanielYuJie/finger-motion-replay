$docx = "C:\Users\q2669\Doubao\chats\2026-10-06\new-chat\finger-motion-replay\docs\thesis\deliverables\基于单目视觉的手部动作采集与多目标机械手映射系统设计与实现.docx"
$pdf = [System.IO.Path]::ChangeExtension($docx, ".pdf")
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$doc = $word.Documents.Open($docx, $false, $false)
$doc.Fields.Update() | Out-Null
if ($doc.TablesOfContents.Count -gt 0) { $doc.TablesOfContents.Item(1).Update() }

# 目录条目统一压紧：固定行距 15 磅、段前段后 0
foreach ($p in $doc.Paragraphs) {
  $styleName = $p.Style.NameLocal
  if ($styleName -like "toc*" -or $styleName -like "目录*") {
    if ($styleName -notlike "*Heading*") {
      $p.Format.LineSpacingRule = 4
      $p.Format.LineSpacing = 15
      $p.Format.SpaceBefore = 0
      $p.Format.SpaceAfter = 0
    }
  }
}

$doc.Repaginate()
Write-Output ("pages=" + $doc.ComputeStatistics(2))
$doc.UpdateFieldsOnOpen = $false
$doc.ExportAsFixedFormat($pdf, 17)
$doc.Close($true)
$word.Quit()
Get-Item $pdf | Select-Object Length, LastWriteTime | Format-List

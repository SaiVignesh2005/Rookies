param([Parameter(Mandatory)][string]$Repo)
function git2 { git -C $Repo -c core.fsmonitor=false -c core.pager=cat @args }
$p1 = git2 rev-list --all | ForEach-Object {
  $t = (git2 show "$($_):msg.txt") -join "`n"
  $m = [regex]::Match($t, 'flag for you:\s*(\S+)')
  if ($m.Success) { $m.Groups[1].Value }
} | Select-Object -Unique
$p2 = git2 log --all --reverse -S2nd --format=%an | Select-Object -First 1
$t3 = (git2 show "side:flag.txt") -join "`n"
$p3 = [regex]::Match($t3, 'last part:\s*(\S+)').Groups[1].Value
"part1=[$p1]"; "part2=[$p2]"; "part3=[$p3]"
"FLAG=" + $p1 + $p2 + $p3

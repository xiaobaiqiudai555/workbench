param(
  [string]$Repo = 'xiaobaiqiudai555/workbench',
  [string]$Branch = 'main'
)

# Push the current local git commit to GitHub via the Git Data API.
# Use after committing local changes. Handles additions, edits, deletions and moves.
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

$status = git status --porcelain
if ($status) { throw 'Working tree is not clean. Commit first.' }

$changes = git diff-tree --no-commit-id --name-status -r --no-renames HEAD
if (-not $changes) { Write-Host 'No changed paths in HEAD.'; exit 0 }

$message = ((git log -1 --pretty=%B) -join "`n").Trim()
if (-not $message) { $message = 'sync' }

$enc = New-Object System.Text.UTF8Encoding($false)
$parent = gh api "repos/$Repo/git/ref/heads/$Branch" --jq '.object.sha'
$remoteCommit = gh api "repos/$Repo/git/commits/$parent" | ConvertFrom-Json
$baseTree = $remoteCommit.tree.sha
Write-Host "Remote parent: $parent"

$treeItems = @()
$i = 0
foreach ($line in $changes) {
  $i++
  $parts = $line -split "`t"
  $statusCode = $parts[0]
  $path = $parts[1]
  $full = Join-Path $root $path
  if ($statusCode -eq 'D' -or -not (Test-Path $full)) {
    Write-Host "delete $path"
    $treeItems += @{ path = $path; mode = '100644'; type = 'blob'; sha = $null }
    continue
  }
  $bytes = [System.IO.File]::ReadAllBytes($full)
  if ($path -notmatch '\.(png|apk|jpg|jpeg|ico|webp|gif)$') {
    $txt = [System.Text.Encoding]::UTF8.GetString($bytes).Replace("`r`n", "`n")
    $bytes = [System.Text.Encoding]::UTF8.GetBytes($txt)
  }
  $b64 = [Convert]::ToBase64String($bytes)
  $body = @{ content = $b64; encoding = 'base64' } | ConvertTo-Json -Compress
  $tmp = Join-Path $env:TEMP "ghpush-blob-$i.json"
  [System.IO.File]::WriteAllText($tmp, $body, $enc)
  $blob = gh api "repos/$Repo/git/blobs" -X POST --input $tmp | ConvertFrom-Json
  Write-Host "put $path -> $($blob.sha)"
  $treeItems += @{ path = $path; mode = '100644'; type = 'blob'; sha = $blob.sha }
}

$treeBody = @{ base_tree = $baseTree; tree = $treeItems } | ConvertTo-Json -Depth 8 -Compress
$treeTmp = Join-Path $env:TEMP 'ghpush-tree.json'
[System.IO.File]::WriteAllText($treeTmp, $treeBody, $enc)
$newTree = gh api "repos/$Repo/git/trees" -X POST --input $treeTmp | ConvertFrom-Json

$commitBody = @{ message = $message; tree = $newTree.sha; parents = @($parent) } | ConvertTo-Json -Compress
$commitTmp = Join-Path $env:TEMP 'ghpush-commit.json'
[System.IO.File]::WriteAllText($commitTmp, $commitBody, $enc)
$newCommit = gh api "repos/$Repo/git/commits" -X POST --input $commitTmp | ConvertFrom-Json

$refBody = @{ sha = $newCommit.sha; force = $false } | ConvertTo-Json -Compress
$refTmp = Join-Path $env:TEMP 'ghpush-ref.json'
[System.IO.File]::WriteAllText($refTmp, $refBody, $enc)
$ref = gh api "repos/$Repo/git/refs/heads/$Branch" -X PATCH --input $refTmp | ConvertFrom-Json
Write-Host "Pushed: $($ref.object.sha)"

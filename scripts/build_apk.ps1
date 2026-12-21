param(
  [string]$Sdk = $env:ANDROID_HOME,
  [string]$Jdk = $env:JAVA_HOME
)

$ErrorActionPreference = 'Stop'
if (-not $Sdk) { throw 'ANDROID_HOME not set' }
if (-not $Jdk) { throw 'JAVA_HOME not set' }

$bt = Join-Path $Sdk 'build-tools\34.0.0'
$androidJar = Join-Path $Sdk 'platforms\android-34\android.jar'
if (-not (Test-Path $androidJar)) { throw "missing $androidJar" }

$root = Split-Path -Parent $PSScriptRoot
$srcAndroid = Join-Path $root 'android'
$android = Join-Path $env:TEMP 'wb-apk-build'
$dist = Join-Path $root 'dist'
$env:Path = (Join-Path $Jdk 'bin') + ';' + $env:Path

if (Test-Path $android) { Remove-Item $android -Recurse -Force }
Copy-Item $srcAndroid $android -Recurse
$build = Join-Path $android 'build'
if (Test-Path $build) { Remove-Item $build -Recurse -Force }
New-Item -ItemType Directory -Force $build, $dist | Out-Null
New-Item -ItemType Directory -Force (Join-Path $build 'classes'), (Join-Path $build 'dex') | Out-Null

Write-Host '== bundle web assets'
# 把网页本体、图标、词库、热搜快照全部打进 APK 的 assets/www，App 离线可用
$www = Join-Path $android 'assets\www'
if (Test-Path $www) { Remove-Item $www -Recurse -Force }
New-Item -ItemType Directory -Force $www | Out-Null
foreach ($f in @('index.html', 'manifest.webmanifest', 'sw.js', 'hot.json')) {
  Copy-Item (Join-Path $root $f) $www
}
foreach ($d in @('icons', 'data')) {
  Copy-Item (Join-Path $root $d) $www -Recurse
}
$bundleSize = (Get-ChildItem $www -Recurse -File | Measure-Object Length -Sum).Sum
Write-Host ("bundled {0:N0} bytes -> assets/www" -f $bundleSize)

Write-Host '== compile resources'
& (Join-Path $bt 'aapt2.exe') compile --dir (Join-Path $android 'res') -o (Join-Path $build 'res.zip')
if ($LASTEXITCODE -ne 0) { throw 'aapt2 compile failed' }

Write-Host '== link resources'
& (Join-Path $bt 'aapt2.exe') link -o (Join-Path $build 'unsigned.apk') `
  -I $androidJar --manifest (Join-Path $android 'AndroidManifest.xml') `
  -R (Join-Path $build 'res.zip') --java (Join-Path $build 'gen') `
  -A (Join-Path $android 'assets') --auto-add-overlay `
  --min-sdk-version 24 --target-sdk-version 34 --version-code 9 --version-name '1.7.0'
if ($LASTEXITCODE -ne 0) { throw 'aapt2 link failed' }

Write-Host '== compile java'
$javaSrc = Join-Path $android 'src\com\xiaobaiqiudai555\workbench\MainActivity.java'
& (Join-Path $Jdk 'bin\javac.exe') -encoding UTF-8 -source 8 -target 8 -classpath $androidJar -d (Join-Path $build 'classes') $javaSrc
if ($LASTEXITCODE -ne 0) { throw 'javac failed' }

Write-Host '== dex'
$classes = Get-ChildItem (Join-Path $build 'classes') -Recurse -Filter '*.class' | ForEach-Object { $_.FullName }
& (Join-Path $bt 'd8.bat') --lib $androidJar --min-api 24 --output (Join-Path $build 'dex') @classes
if ($LASTEXITCODE -ne 0) { throw 'd8 failed' }

Write-Host '== package dex'
$python = "$env:USERPROFILE\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"
if (-not (Test-Path $python)) { $python = 'python' }
& $python (Join-Path $root 'scripts\add_dex.py') (Join-Path $build 'unsigned.apk') (Join-Path $build 'dex\classes.dex') (Join-Path $build 'withdex.apk')
if ($LASTEXITCODE -ne 0) { throw 'add dex failed' }

Write-Host '== align'
& (Join-Path $bt 'zipalign.exe') -f -p 4 (Join-Path $build 'withdex.apk') (Join-Path $build 'aligned.apk')
if ($LASTEXITCODE -ne 0) { throw 'zipalign failed' }

$ks = Join-Path $android 'debug.keystore'
if (-not (Test-Path $ks)) {
  Write-Host '== create debug keystore'
  & (Join-Path $Jdk 'bin\keytool.exe') -genkeypair -v -keystore $ks -storepass android -alias androiddebugkey -keypass android -keyalg RSA -keysize 2048 -validity 10000 -dname 'CN=Android Debug,O=Android,C=US' | Out-Null
  if ($LASTEXITCODE -ne 0) { throw 'keytool failed' }
}

Write-Host '== sign'
$apk = Join-Path $dist 'workbench.apk'
& (Join-Path $bt 'apksigner.bat') sign --ks $ks --ks-pass pass:android --key-pass pass:android --out $apk (Join-Path $build 'aligned.apk')
if ($LASTEXITCODE -ne 0) { throw 'apksigner failed' }

Write-Host '== verify'
& (Join-Path $bt 'apksigner.bat') verify --print-certs $apk
& (Join-Path $bt 'aapt2.exe') dump badging $apk | Select-Object -First 8
if (Test-Path (Join-Path $srcAndroid 'debug.keystore')) { Copy-Item (Join-Path $srcAndroid 'debug.keystore') (Join-Path $android 'debug.keystore') -Force }
Write-Host "APK: $apk"









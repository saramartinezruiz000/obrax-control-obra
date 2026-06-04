Add-Type -AssemblyName System.Drawing

$inputPath = "c:\Users\smart\OneDrive\Desktop\antigravity\software constructora\logo_obrax.png"
$outputPath = "c:\Users\smart\OneDrive\Desktop\antigravity\software constructora\logo_obrax_transparent.png"

if (-Not (Test-Path $inputPath)) {
    Write-Error "Input logo file not found."
    exit 1
}

$bmp = [System.Drawing.Image]::FromFile($inputPath)
$width = $bmp.Width
$height = $bmp.Height
$newBmp = New-Object System.Drawing.Bitmap($width, $height)
$g = [System.Drawing.Graphics]::FromImage($newBmp)
$g.DrawImage($bmp, 0, 0, $width, $height)
$g.Dispose()

Write-Host "Processing pixels ($width x $height)..."

for ($x = 0; $x -lt $width; $x++) {
    for ($y = 0; $y -lt $height; $y++) {
        $c = $newBmp.GetPixel($x, $y)
        $r = $c.R
        $gColor = $c.G
        $b = $c.B
        
        # Calculate max, min and difference to detect neutral grey/white
        $max = [Math]::Max($r, [Math]::Max($gColor, $b))
        $min = [Math]::Min($r, [Math]::Min($gColor, $b))
        $diff = $max - $min
        
        # If it's a light neutral grey/white pixel, make it transparent
        if ($r -gt 155 -and $gColor -gt 155 -and $b -gt 155 -and $diff -lt 40) {
            $newBmp.SetPixel($x, $y, [System.Drawing.Color]::FromArgb(0, 0, 0, 0))
        }
    }
}

Write-Host "Saving transparent logo to $outputPath..."
$newBmp.Save($outputPath, [System.Drawing.Imaging.ImageFormat]::Png)
$newBmp.Dispose()
$bmp.Dispose()
Write-Host "Done!"

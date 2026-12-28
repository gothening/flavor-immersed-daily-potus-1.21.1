$ErrorActionPreference="Stop"
Add-Type -AssemblyName System.Drawing
# Shadow, midtone and reflected light. Keep every source pixel in place.
$palette=@(
 '851e46 e45b80 ffc1cd',
 'b86018 ffb32c ffeb95',
 '90898e cdc8c5 f5f1eb',
 '372839 665647 b6a187',
 '481f34 904456 e19587',
 '417b15 92cf32 e2f681',
 '75251f bc4429 ff9961',
 '771033 c42e53 ff8daf'
)
function Blend-Pixel($a,$b,$weight) {
 $v=foreach($s in 16,8,0){[int](((($a -shr $s) -band 255)*(100-$weight)+(($b -shr $s) -band 255)*$weight)/100)}
 return ($v[0]*65536+$v[1]*256+$v[2])
}
$jobs=Get-Content build/flavors.json -Raw|ConvertFrom-Json
$sheet=[Drawing.Bitmap]::new(13*16,8*16)
$order='popsicle ice_cream soda milk_drink yogurt fried_yogurt rice fruit_tea jelly hard_candy gummy_candy preserved_fruit sorbet'.Split(' ')
foreach($job in $jobs){
 $id=$job[0];$i=[int]$job[2]
 $cat=$id -replace '^(rose|honey_pomelo|black_sesame|grass_jelly|smoked_plum|green_apple|red_date|bayberry)_',''
 $idx=[array]::IndexOf($order,$cat)

 $stream=[IO.MemoryStream]::new([Convert]::FromBase64String($job[3]))
 $src=[Drawing.Bitmap]::new($stream)
 $im=[Drawing.Bitmap]::new(16,16)
 if($i -lt 0){
  $ref=[Drawing.Bitmap]::new([IO.MemoryStream]::new([Convert]::FromBase64String($job[4])))
  for($y=0;$y -lt 16;$y++){for($x=0;$x -lt 16;$x++){
   $p=$src.GetPixel($x,$y);$q=$ref.GetPixel($x,$y)
   if($i -eq -2){
    $margin=if($y -eq 6){4}elseif($y -le 10){5}else{6}
    if($y -lt 6 -or $y -gt 12 -or $x -lt $margin -or $x -ge 16-$margin -or $q.R -eq 240){$p=$q}
   }elseif($p.ToArgb() -ne $q.ToArgb()){
    $tone=[convert]::ToInt32($job[1],16)
    $v=[int]$p.G
    $c=if($v -gt 185){Blend-Pixel $tone 0xfff8c8 (($v-185)*0.85)}else{Blend-Pixel $tone 0x361a18 ((185-$v)*0.39)}
    $p=[Drawing.Color]::FromArgb(-16777216 -bor $c)
   }
   $im.SetPixel($x,$y,$p)
  }}
  $im.Save((Join-Path $PWD "src/main/resources/assets/flavor_immersed_daily_potus/textures/item/$id.png"),[Drawing.Imaging.ImageFormat]::Png)
  $ref.Dispose();$im.Dispose();$src.Dispose();$stream.Dispose();continue
 }
 $tones=$palette[$i].Split(' ')|ForEach-Object {[Convert]::ToInt32($_,16)}
 $milk=switch($cat){milk_drink {46} yogurt {36} fried_yogurt {32} ice_cream {24} default {0}}
 for($y=0;$y -lt 16;$y++){
  for($x=0;$x -lt 16;$x++){
   $p=$src.GetPixel($x,$y)
   $im.SetPixel($x,$y,$p)
   if(!$p.A){continue}
   $r=[int]$p.R;$g=[int]$p.G;$b=[int]$p.B
   if($cat -eq 'fruit_tea'){
    $soup=($y -in 4,6 -and $x -in 5..10) -or ($y -eq 5 -and $x -in 3..12)
    if(!$soup -and !($x -ge 9 -and $y -le 4)){continue}
   }
   if($cat -eq 'sorbet' -and $y -ge 11){continue}
   if($i -eq 2 -and $cat -in 'popsicle','ice_cream' -and $r+$g+$b -gt 525){
    $p=if((($x*3+$y*5)%11) -eq 1){[Drawing.Color]::FromArgb(88,79,84)}else{[Drawing.Color]::FromArgb(225,220,213)}
    $im.SetPixel($x,$y,$p);continue
   }
   if($cat -eq 'popsicle' -and $x -le 5 -and $y -ge 10){continue}
   if($cat -eq 'ice_cream' -and $x -le 7 -and $y -ge 9){continue}
   if($cat -eq 'soda' -and $y -lt 4){continue}
   if($cat -eq 'sorbet' -and $b -gt $r+24 -and $y -gt 7){continue}
   if($cat -eq 'rice' -and $y -gt 8){continue}
   if($cat -eq 'fried_yogurt' -and $x -le 4 -and $y -lt 4){continue}
   if($g -gt $r+20 -and $g -gt $b+20 -and $i -ne 5){continue}
   $green=$true
   $range=[math]::Max($r,[math]::Max($g,$b))-[math]::Min($r,[math]::Min($g,$b))
   if($range -lt 29 -and $cat -ne 'popsicle' -and $i -ne 2){continue}
   if($r+$g+$b -lt 55 -or $r+$g+$b -gt 730){continue}
   if($cat -in 'yogurt','fried_yogurt','milk_drink','jelly' -and $b -gt $r -and $g -gt $r -and $range -lt 55){continue}
   $v=[math]::Min(255,($r+2*$g+$b)/4)
   if($v -lt 130){$color=Blend-Pixel $tones[0] $tones[1] ($v*100/130)}
   else{$color=Blend-Pixel $tones[1] $tones[2] (($v-130)*0.8)}
   if($v -lt 70){$color=Blend-Pixel $color 0x402b35 (60-$v*0.75)}
   if($milk){$color=Blend-Pixel $color 0xfff6e6 ($milk*$v/210)}
   if($i -eq 2 -and $green -and $v -gt 78 -and $v -lt 187 -and (($x*5+$y*3)%13 -eq 1)){$color=0x645b62}
   $im.SetPixel($x,$y,[Drawing.Color]::FromArgb(([int]$p.A -shl 24) -bor $color))
  }
 }
 $src.Dispose();$stream.Dispose()
 $im.Save((Join-Path $PWD "src/main/resources/assets/flavor_immersed_daily_potus/textures/item/$id.png"),[Drawing.Imaging.ImageFormat]::Png)
 for($x=0;$x -lt 16;$x++){for($y=0;$y -lt 16;$y++){$sheet.SetPixel(16*$idx+$x,16*$i+$y,$im.GetPixel($x,$y))}}
 $im.Dispose()
}
$view=[Drawing.Bitmap]::new(1248,768)
$canvas=[Drawing.Graphics]::FromImage($view)
$canvas.Clear([Drawing.Color]::FromArgb(242,237,225))
$canvas.InterpolationMode=[Drawing.Drawing2D.InterpolationMode]::NearestNeighbor
$canvas.PixelOffsetMode=[Drawing.Drawing2D.PixelOffsetMode]::Half
$canvas.DrawImage($sheet,0,0,1248,768)
$view.Save((Join-Path $PWD 'build/flavor-view.png'),[Drawing.Imaging.ImageFormat]::Png)
$canvas.Dispose();$sheet.Dispose();$view.Dispose()


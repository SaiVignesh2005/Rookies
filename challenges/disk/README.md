# Disk forensics (diskkkk.img)

100MB ext4 disk image, single partition at offset 1048576 (sector 2048).
Mounted read-only: `sudo mount -o ro,loop,offset=1048576 diskkkk.img mnt`

Most files were decoys (hello-world ELF, MinGW calculator .exe, motivational
.sh script, diary/recipe/speech .txt files, a normal D&B mp3 — checked its
spectrogram too, nothing hidden there).

Pictures/flag and Pictures/window.png are both HEIC despite their names/extension
(confirmed with `file`). Decoded with pillow-heif:

- Pictures/flag: a phone photo of handwriting reading "_the_fl@g}"
- Pictures/window.png: a decoy photo of a window screen, BUT its raw bytes
  contain an extra trailing ISOBMFF box (a second "mdat", 1109 bytes) not
  present in the other HEIC file. At the end of that box, after the normal
  OnePlus camera EXIF fields, there's a token that is base64 encoded five
  times over:

  Vm14U1MySXlSa2RpUm14VllXdEtjVmxzVmxwTk1WcHlXa2MxYUZJd01UUlVNR2h2WVcxU05rMUVhejA9
  -> VmxSS2IyRkdiRmxVYWtKcVlsVlpNMVpyWkc1aFIwMTRUMGhvYW1SNk1Eaz0=
  -> VlRKb2FGbFlUakJqYlVZM1ZrZG5hR014T0hoamR6MDk=
  -> VTJoaFlYTjBjbUY3VkdnaGMxOHhjdz09
  -> U2hhYXN0cmF7VGghc18xcw==
  -> Shaastra{Th!s_1s

Concatenating the two pieces: "Shaastra{Th!s_1s" + "_the_fl@g}"
= Shaastra{Th!s_1s_the_fl@g}  ("This is the flag")

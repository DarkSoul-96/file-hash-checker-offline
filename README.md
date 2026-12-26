# file-hash-checker-offline — is this download really the file the publisher shipped?

**Verify any file's checksum (MD5 / SHA-1 / SHA-256 / SHA-512) locally — 100% offline, no dependencies, EN/AR. Built for learners who download tools and ISOs and want proof the file was not corrupted or tampered with.**
**اتأكد من بصمة أي ملف (MD5 / SHA-1 / SHA-256 / SHA-512) على جهازك — أوفلاين بالكامل ومن غير مكتبات، بالعربي والإنجليزي. معمول للمتعلمين اللي بينزّلوا أدوات وملفات ISO وعايزين دليل إن الملف سليم ومش مُتلاعب به.**

## Try it | جرّبها

```bash
python3 file_hash_checker.py app.zip
# sha256  b94d27b9934d3e08a52e52d7da7dabfac484efe37a5380ee9088f7ace2efcde9  app.zip

python3 file_hash_checker.py app.zip --expected b94d27b9934d3e08a52e52d7da7dabfac484efe37a5380ee9088f7ace2efcde9
# sha256  b94d27b9...  app.zip
# MATCH — the hash is exactly the expected one. The file is unchanged.

python3 file_hash_checker.py app.zip --expected <hash-from-download-page> --lang ar   # النتيجة بالعربي
python3 file_hash_checker.py --text "hello world" -a md5
```

Exit code is `0` on match, `1` on mismatch, `2` if the file is missing — so scripts and CI can gate on it.

## Details | التفاصيل

The algorithm is guessed from the length of the expected hash, and pasted hashes are forgiven: uppercase, spaces, colons and `0x` prefixes all work. Large files are hashed in 1 MiB chunks, so a multi-gigabyte ISO never loads into memory. MD5 and SHA-1 are supported for old checksums, with a clear warning: they are weak against deliberate tampering, so prefer SHA-256 when the publisher offers it.

الخوارزمية بتتخمّن من طول البصمة المتوقعة، والبصمة الملصوقة بتتسامح مع الحروف الكبيرة والمسافات والنقطتين و`0x`. الملفات الكبيرة بتتحسب على دفعات 1 ميجا، فملف ISO بعدة جيجا ما بيتحمّلش في الذاكرة. MD5 وSHA-1 مدعومين للبصمات القديمة مع تحذير واضح: ضعيفان أمام التلاعب المتعمّد، ففضّل SHA-256 متى وفّره الناشر.

Why offline? Checking a checksum on a website means uploading the very file you do not trust yet. This tool never opens a connection.

ليه أوفلاين؟ فحص البصمة على موقع معناه رفع نفس الملف اللي لسه مش واثق فيه. الأداة دي ما بتفتحش أي اتصال.

Python 3.10+ standard library only.

## Tests | الاختبارات

```bash
python3 -m pytest tests/ -q
```

## Transparency | الشفافية

Built with AI assistance and published under Mohamed's (Dark Soul) supervision and review — not hand-written by him, and never claimed otherwise.
اتعملت بمساعدة الذكاء الاصطناعي واتنشرت تحت إشراف محمد (Dark Soul) ومراجعته — مش مكتوبة بإيده ومش بندّعي غير كده.

MIT License. ⭐ If it helped you, a star helps other learners find it.

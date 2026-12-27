<div dir="rtl">

<p align="center"><img src="media/hero.webp" width="100%" alt="سيارة لعبة زرقاء قبل، ونفس السيارة بعد في مشهد بركان واقعي، ويوسف يأشر عليها"></p>

<h1 align="center">بركان يوسف 🌋 Yusef Volcano</h1>

<p align="center"><b>١٠ كلمات تحوّل سيارة لعبة لمشهد واقعي.<br>مهارة Claude مجانية + المشهد كامل + ٣ نماذج سيارات.</b></p>

<p align="center">
<a href="#ثبت-المهارة"><b>ثبّت المهارة</b></a> &nbsp;·&nbsp;
<a href="https://github.com/laitarx/yusef-volcano/archive/refs/heads/main.zip"><b>نزّل كل شي</b></a> &nbsp;·&nbsp;
<a href="https://yusefai.com/articles/volcano-rally"><b>الشرح كامل على الموقع</b></a> &nbsp;·&nbsp;
<a href="https://www.instagram.com/reel/Dhc0ifPIe7A/"><b>شوف الريل</b></a>
</p>

## نفس السيارة، نفس الطريق، نفس الثانية

<p align="center"><img src="media/split.webp" width="45%" alt="نص الصورة سيارة لعبة، والنص الثاني نفس اللقطة واقعية"></p>

«خلّه واقعي» كلمة عامة، والذكاء الاصطناعي ما يعرف وش تقصد فيها. لكن لما تسمّي التحسين بالضبط، يعرف وش يسوي. كل كلمة من العشر تغيّر شي واحد تشوفه بعينك.

## الكلمات العشر

<p align="center"><img src="media/ten-words.webp" width="100%" alt="الكلمات العشر مقسمة على ثلاث مراحل: السطوح والشكل، الضوء، الحركة واللقطة"></p>

| # | الكلمة | بالإنجليزي | وش تغيّر |
|---|---|---|---|
| 1 | التصوير المساحي الضوئي | Photogrammetry | صخور وأرض ممسوحة من أماكن حقيقية |
| 2 | نماذج عالية التفاصيل | High-poly models | حواف مشطوفة، ألواح منفصلة، نقشة كفرات |
| 3 | ضجيج مُضلّع | Ridged noise | المخروط يصير بركان فيه أخاديد |
| 4 | إضاءة HDRI | HDRI lighting | صورة سماء حقيقية تنوّر كل شي |
| 5 | خرائط الظل | Shadow maps | السيارة تلامس الأرض |
| 6 | تآكل الحواف | Edge wear | صدأ وصبغ متقشر وغبار |
| 7 | دخان حجمي | Volumetric smoke | البركان يثور |
| 8 | آثار الانزلاق | Skid decals | كل تفحيطة تترك أثر |
| 9 | جسيمات مكررة | Instanced particles | تراب يطير من الكفرات |
| 10 | ضبابية الحركة + تدرج الألوان | Motion blur + color grade | الطريق يتغبّش والسيارة واضحة |

الصقها في Claude وحدة وحدة، وشوف الصورة بعد كل وحدة. البرومبت الجاهز لكل كلمة في [`ten-words.md`](skills/yusef-volcano/references/ten-words.md).

## ثبّت المهارة

**في Claude Code، سطر واحد:**

```bash
npx skills add laitarx/yusef-volcano
```

بعدها افتح مشروع three.js حقك واكتب:

```
استخدم مهارة yusef-volcano على هالمشهد، وحط سيارتي في عالم البركان
```

**بيدك:** [نزّل الملف المضغوط](https://github.com/laitarx/yusef-volcano/archive/refs/heads/main.zip) وحط مجلد `skills/yusef-volcano` داخل `~/.claude/skills/`.

## شغّل المشهد على جهازك

من المجلد اللي نزّلته:

```bash
python3 skills/yusef-volcano/scripts/get_assets.py volcano example/assets
python3 -m http.server 8000 --directory example
```

افتح http://localhost:8000 في Chrome. (على ويندوز اكتب `python` بدل `python3` لو ما اشتغل.)

الأمر الأول ينزّل تقريبًا 120 ميقا من مجسمات Poly Haven المجانية. المشهد مصمم لتصوير فيديو، فهو ثقيل على اللعب المباشر، والسيارة تمشي لحالها.

## وش داخل المستودع

| | |
|---|---|
| `skills/yusef-volcano` | مهارة Claude: تحط نموذجك في عالم البركان بسطر واحد |
| `example` | المشهد كامل من الريل، مع نماذج السيارات الثلاث |
| `example/blender` | سكربتات Blender اللي تبني السيارات الثلاث |

## زين تعرف

- المهارة فيها عالمين: البركان والوادي. لأي شي ثاني، استخدم الكلمات العشر كخطة.
- تعطي نموذجك سطوح وضوء حقيقية، بس ما تقدر تصلح نموذج مسوّى من مربعات.
- توقّع كم جولة على مشهدك، مو برومبت واحد ويخلص.
- مجرّبة مع three.js r186 في Chrome. الجوالات ما جربناها.
- صوت الريل والمونتاج مو داخل المستودع.
- مهارة مستقلة، مو من Anthropic ولا معتمدة منهم.

## تابع يوسف

جديد الأدوات يطلع أول على [إنستقرام @yusefai26](https://www.instagram.com/yusefai26/) وعلى [yusefai.com](https://yusefai.com).

## الرخصة والشكر

[MIT](LICENSE). المهارة والمشهد مبنية على مهارة `make-3d-look-real-v2` من AIUNIQreate (رخصة MIT)، وأعاد يوسف AI كتابتها وبناء السيارات باسمه. التفاصيل في [THIRD-PARTY.txt](THIRD-PARTY.txt).

</div>

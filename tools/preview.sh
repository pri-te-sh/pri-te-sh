#!/bin/sh
# Renders README.md through GitHub's markdown API into preview.html (git-ignored)
# so it can be checked locally in light and dark before pushing.
cd "$(dirname "$0")/.." || exit 1
body=$(gh api markdown -f text="$(cat README.md)" -f mode=markdown) || exit 1
cat > preview.html <<HTML
<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Profile preview</title>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/github-markdown-css/5.5.1/github-markdown.min.css">
<style>body{margin:0;background:#fff}@media (prefers-color-scheme:dark){body{background:#0d1117}}
.markdown-body{box-sizing:border-box;max-width:880px;margin:24px auto;padding:24px;border:1px solid #d0d7de;border-radius:6px}
@media (prefers-color-scheme:dark){.markdown-body{border-color:#30363d}[href\$="#gh-light-mode-only"],[src\$="#gh-light-mode-only"]{display:none}}@media (prefers-color-scheme:light){[href\$="#gh-dark-mode-only"],[src\$="#gh-dark-mode-only"]{display:none}}</style></head>
<body><article class="markdown-body">$body</article>
<script>
function themed(){document.querySelectorAll('picture').forEach(function(p){var img=p.querySelector('img');if(!img)return;
if(!img.dataset.light)img.dataset.light=img.getAttribute('src');var src=img.dataset.light;
p.querySelectorAll('source').forEach(function(s){if(matchMedia(s.media).matches)src=s.getAttribute('srcset');});
if(img.getAttribute('src')!==src)img.setAttribute('src',src);});}
themed();matchMedia('(prefers-color-scheme: dark)').addEventListener('change',themed);
</script></body></html>
HTML
echo "wrote preview.html"

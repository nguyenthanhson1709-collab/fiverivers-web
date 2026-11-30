set -u
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"
mkdir -p gentle/html gentle/media gentle/pdf
for p in "" menus contact-3 online-ordering services-4 contact-9 gift-card impressum datenschutz blank about; do
  n=${p:-home}
  curl -sSL -A "$UA" -o "gentle/html/$n.html" -w "$n %{http_code}\n" "https://www.gentle.berlin/$p" || true
done
curl -sSL -A "$UA" -o gentle/html/sitemap.xml https://www.gentle.berlin/sitemap.xml || true
# follow sub-sitemaps and fetch every page URL listed
for sm in $(grep -o 'https://www.gentle.berlin/[^<]*sitemap[^<]*\.xml' gentle/html/sitemap.xml | sort -u); do
  curl -sSL -A "$UA" "$sm" >> gentle/html/sitemap-all.xml
done
for u in $(grep -oh '<loc>https://www.gentle.berlin[^<]*</loc>' gentle/html/sitemap*.xml 2>/dev/null | sed 's/<[^>]*>//g' | sort -u); do
  n=$(echo "${u#https://www.gentle.berlin}" | tr '/' '_' | sed 's/^_//'); n=${n:-home}
  [ -f "gentle/html/$n.html" ] || curl -sSL -A "$UA" -o "gentle/html/$n.html" -w "$n %{http_code}\n" "$u" || true
done
# media ids (originals)
grep -ohE '[0-9a-f]{6}_[0-9a-f]{32}~mv2\.(jpg|jpeg|png|webp|gif)|[0-9a-f]{6}_[0-9a-f]{32}f[0-9]{3}\.(jpg|png)|[0-9a-f]{32}\.(jpg|jpeg|png)' gentle/html/*.html | sort -u > gentle/media-ids.txt
while read id; do
  case "$id" in 11062b_*) continue;; esac
  curl -sSL -A "$UA" -o "gentle/media/$id" "https://static.wixstatic.com/media/$id" || true
done < gentle/media-ids.txt
# PDFs (wix ugd)
grep -ohE '[0-9a-f]{6}_[0-9a-f]{32}\.pdf' gentle/html/*.html | sort -u > gentle/pdf-ids.txt
while read id; do
  curl -sSL -A "$UA" -o "gentle/pdf/$id" "https://www.gentle.berlin/_files/ugd/$id" || true
done < gentle/pdf-ids.txt
ls -la gentle/media gentle/pdf

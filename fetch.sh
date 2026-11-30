mkdir -p gentle
{ for u in http://gentle.berlin/ https://gentle.berlin/ http://www.gentle.berlin/ https://gentle.berlin/impressum.html https://gentle.berlin/img/gastraum-abend-bar.jpg https://gentle.berlin/pdf/speisekarte-de.pdf; do curl -s -o /tmp/o -w "$u %{http_code} %{redirect_url}\n" "$u"; done; curl -s https://gentle.berlin/ | grep -o '<title>[^<]*'; } > gentle/dns.txt 2>&1
true

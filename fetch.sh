mkdir -p gentle
{ curl -s https://gentle.berlin/ | grep -c 'data-gentle-booking'; curl -s https://gentle.berlin/datenschutz.html | grep -o 'reservierung.gentle.berlin' | head -1; curl -s -o /dev/null -w "https %{http_code}\n" https://gentle.berlin/; curl -s -o /dev/null -w "http %{http_code} %{redirect_url}\n" http://gentle.berlin/; } > gentle/dns.txt 2>&1
true

mkdir -p gentle
{ for t in A AAAA NS MX; do echo "== $t"; dig +short gentle.berlin $t; done; echo "== www"; dig +short www.gentle.berlin; echo "== @ns1063"; dig +short gentle.berlin A @ns1063.ui-dns.de; echo "== http"; curl -sI http://gentle.berlin | head -5; curl -s https://nguyenthanhson1709-collab.github.io/gentle-web/ -o /dev/null -w "%{http_code}\n"; } > gentle/dns.txt 2>&1

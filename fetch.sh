mkdir -p gentle
{ for t in A AAAA NS MX TXT SOA; do echo "== $t"; dig +short gentle.berlin $t; done; echo "== www"; dig +short www.gentle.berlin; echo "== whois"; whois gentle.berlin 2>&1 | grep -iv '^%' | head -40; } > gentle/dns.txt 2>&1
cat gentle/dns.txt
# recheck

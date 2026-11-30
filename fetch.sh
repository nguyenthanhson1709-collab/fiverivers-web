set -u
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"
mkdir -p gentle/media gentle/pdf
for id in 7d02bb81ea274bf38ca0f9b50192b76d.jpg 717e7f_b6e5e65b53124dc6868685974c6a2629~mv2.jpg 717e7f_18b597876bad49d09bfbf0b8048c8aeef003.jpg 717e7f_150ee4a7f2f7408e99da32a2ca25e3bc~mv2.jpg 717e7f_134d9d33bdd04af68e7368b007858580~mv2.jpg 717e7f_514de4215d5c4818a08699623309e1f6~mv2.jpg 717e7f_ec0f3e7882d5457cbe203e5b43776c95~mv2.jpg 717e7f_4756d1fc893b48d3a42b4d3e31c1b917~mv2.jpg 717e7f_2a79ad0a1c184a9bb2a9a463d8302f95~mv2.jpg 717e7f_d76a383c24924315a94feb0b6157324c~mv2.jpg 717e7f_4a67d57ac10348b0939fb248fd410ecc~mv2.jpg 717e7f_518b466e511648e799ec971907bce242~mv2.jpg e90a2a_c3de803545f340df9dd4aa88a72e0718~mv2.png 11062b_ad35ec84d321413d89d428df36d9518d~mv2.jpg; do
  curl -sSL -A "$UA" -o "gentle/media/$id" -w "$id %{http_code} %{content_type} %{size_download}\n" "https://static.wixstatic.com/media/$id" | tee -a gentle/log.txt
done
for id in 717e7f_135926dfff1d43f898f79186bec875e8.pdf 717e7f_b4daf2dc4ced4a17b5793c55c5e15786.pdf; do
  curl -sSL -A "$UA" -o "gentle/pdf/$id" -w "$id %{http_code} %{content_type}\n" "https://www.gentle.berlin/_files/ugd/$id" | tee -a gentle/log.txt
  head -c 4 "gentle/pdf/$id" | grep -q '%PDF' || curl -sSL -A "$UA" -o "gentle/pdf/$id" -w "alt $id %{http_code} %{content_type}\n" "https://docs.wixstatic.com/ugd/$id" | tee -a gentle/log.txt
done

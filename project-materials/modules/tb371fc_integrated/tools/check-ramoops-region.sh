#!/system/bin/sh
# The DTB will reserve this interval before Linux starts allocating RAM.
# Reject an upgrade if the running board does not expose it as unreserved RAM.
awk '
function hex(s,   n,i,d) {
  n=0
  for (i=1;i<=length(s);i++) {
    d=index("0123456789abcdef",substr(tolower(s),i,1))-1
    if (d<0) return -1
    n=n*16+d
  }
  return n
}
BEGIN { first=hex("aee00000"); last=hex("aeffffff") }
$1 ~ /^[[:xdigit:]]+-[[:xdigit:]]+$/ {
  split($1, range, "-")
  start=hex(range[1]); end=hex(range[2])
  if (start>last || end<first) next
  if ($0 ~ /: System RAM$/ && start<=first && end>=last) covered=1
  else occupied=1
}
END { exit !(covered && !occupied) }
' "${1:-/proc/iomem}"

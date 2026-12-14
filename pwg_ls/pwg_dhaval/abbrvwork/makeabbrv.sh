# 14-12-2026 (bughunt N3): this 2017 driver is unwireable under Python 3 -
# every step is dead: abbrv.py and transcoder/as_roman.py survive only as
# py2 copies (SyntaxError under py3; the py2 tree is preserved in
# abbrvwork_v0/), and displayhtml.php is not in the repository at all.
# The current 0->3 chain is abbrv.sh beside this file; the documented
# modern steps live in docs/ROADMAP_abbreviations_2026-12-09.md.
# Steps kept below, commented, for the record.
PWG=../../../../pwgxml/pwg.xml
if [ ! -e "$PWG" ]
 then
  echo "path to PWG does not exist: $PWG"
  echo "See pwg_dhaval/readme.md for where to get pwg.xml"
  exit 1
fi

# python3 abbrv.py "$PWG"
# echo "Converting the Anglicized Sanskrit to IAST"
# echo
# python3 transcoder/as_roman.py abbrvoutput/sortedcrefs.txt abbrvoutput/sortedcrefsiast.txt as roman
# echo "Preparing dislpay.html for viewing."
# php displayhtml.php abbrvoutput/sortedcrefsiast.txt abbrvoutput/display.html 1

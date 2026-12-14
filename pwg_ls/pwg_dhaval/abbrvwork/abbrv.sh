python3 abbrv0.py ../../../../pwgxml/pwg.xml abbrvoutput/abbrvlist.txt
python3 abbrv1.py abbrvoutput/abbrvlist.txt abbrvoutput/improperrefs.txt abbrvoutput/properrefs.txt
python3 abbrv2.py abbrvoutput/properrefs.txt abbrvoutput/cleanrefs.txt
python3 abbrv3.py abbrvoutput/properrefs.txt abbrvoutput/sortedcrefs.txt

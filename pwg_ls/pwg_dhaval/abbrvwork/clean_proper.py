# coding=utf-8
""" clean_proper.py (ejf) Feb 16, 2016
 Moved from abbrv.py, so this logic is available separately.
 The clean_one_properref function cleans the literary source abbreviation
 which is first field of the four-field (@-separated) records of properref.txt
 02-28-2017. Revised for PWG
"""
import re
def clean_special(a,clean):
 """  a = original abbreviation
      clean = 'standard' cleaned abbreviation
      Return an 'adjusted' cleaned abbreviation, which in a few
      cases differs from 'clean'
 """
 cleanadj = clean # usual case
 # 14-12-2026 (bughunt N4): the curated 22-entry starts table was dead
 # weight - built by the 02-28-2017 original, then immediately overwritten
 # here ("We'll adjust this later, perhaps"). It lives in git history;
 # revive by restoring it above this line.
 starts = []
 for start in starts:
  try:
   if a.startswith(start):
    cleanadj = start
    return cleanadj
  except:
   print("ERROR", start)
   exit(1)

 #return cleanadj
 # 2nd method (start,cleanadj) tuples
 # 14-12-2026 (bughunt N4): same story as starts above - the ~160-entry
 # curated startpairs table (02-28-2017-disabled) was built and then
 # overwritten here. Git history has it; restore above this line to revive.
 startpairs = []
 for (start,cleanadjman) in startpairs:
  if a.startswith(start):
   return cleanadjman
 # default
 return cleanadj

# Feb 16, 2016 (ejf).  Refactor, so that all the 'cleaning' logic
# for one element (a,b,c,d) of properrefs is done in this function.
# The reason is so that another program can re-use these details.
_CLEAN_CACHE = {}
def clean_one_properref(a,b,d):
 # Memoised on `a` only: b and d are unused, and the body (re.sub chain +
 # clean_special table lookup) is pure in `a`. Callers invoke this per
 # citation instance (~344k) for ~9.3k unique abbreviations.
 if a in _CLEAN_CACHE:
  return _CLEAN_CACHE[a]
 # Nov 28, 2015. ejf first remove (...)  and [...]
 clean = a
 clean = re.sub(r'(.)\(.*?\)',r'\1',clean)
 clean = re.sub(r'(.)\[.*?\]',r'\1',clean)  
 clean = re.sub(u'¨',u'$',clean) # Some unicode issues sorted. Not converted them back as of now.
 clean = re.sub(u'›',u'$$',clean)
 clean = re.sub(u'²',u'^2',clean)
 #clean = re.sub(r'[.]([0-9,.a-z();\^\$]+)$','',clean) # Removed the trailing numbers of cantos / shlokas etc.
 # Removed the trailing numbers of cantos / shlokas etc.
 clean = re.sub(r'[.]([0-9,.a-z();\^\$]+)$','',clean) 
 # ejf.  Replace '.'+digit+<rest> with .
 clean = re.sub(r'[.][0-9].*$','.',clean)
 clean = clean.strip('.') # Removed trailing period after the numbers are removed (if any).
 # Remove  space + number to end
 clean = re.sub(r' +[0-9].*$','',clean)
 # Remove trailing spaces
 clean = re.sub(r' +$','',clean)
 # Dec 13, 2015. Special cleaning
 clean = clean_special(a,clean)
 _CLEAN_CACHE[a] = clean
 return clean

# coding=utf-8
#!/usr/bin/env python
# This Python file uses the following encoding: utf-8
# abbrv3.py
import os
import re
import io
import codecs
import datetime
import sys

from clean_proper import clean_one_properref  # Feb 16, 2016

ALIAS_FILE = 'abbrvaliases.tsv'
_ALIASES = None  # (exact dict, prefix list) loaded lazily from ALIAS_FILE
NORM_INDEX = {}  # normalized bibliography code -> Bibrec, rebuilt by match()


def aliases():
    """Load (exact, prefix) aliases from abbrvaliases.tsv beside this script.

    kind `exact` maps one cleaned abbreviation to a bibliography code;
    kind `prefix` rows are tried in file order and the first prefix wins.
    """
    global _ALIASES
    if _ALIASES is not None:
        return _ALIASES
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ALIAS_FILE)
    exact = {}
    prefix = []
    with io.open(path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.rstrip('\r\n')
            if not line or line.startswith('#'):
                continue
            fields = line.split('\t')
            if len(fields) < 3:
                raise ValueError('malformed alias line in %s: %r' % (path, line))
            kind, source, target = fields[0], fields[1], fields[2]
            if kind == 'exact':
                exact[source] = target
            elif kind == 'prefix':
                prefix.append((source, target))
            else:
                raise ValueError('unknown alias kind %r in %s' % (kind, path))
    _ALIASES = (exact, prefix)
    return _ALIASES


def normalize_abbrv(s):
    """Case- and spacing-insensitive form used only as a matching fallback.

    Also folds the old-PWG nasal notation m̃ / ṁ onto ṃ: the print
    bibliography writes e.g. ŚAM̃K., the live v1e text has ŚAṂK.
    """
    s = s.strip()
    s = re.sub(r'\s+', ' ', s)
    s = re.sub(r'\.\s+', '.', s)
    s = s.lower()
    s = s.replace('m̃', 'ṃ').replace('ṁ', 'ṃ')
    return s


def build_norm_index():
    """Index bibliography codes by normalize_abbrv; ambiguous keys are dropped."""
    global NORM_INDEX
    idx = {}
    collisions = set()
    for code, rec in Bibrec.d.items():
        key = normalize_abbrv(code)
        if key in idx and idx[key] is not rec:
            collisions.add(key)
        idx.setdefault(key, rec)
    for key in collisions:
        del idx[key]
    NORM_INDEX = idx
    return collisions


class Authrec(object):
    """One authority-registry record (csl-pywork pwgbib_input.txt)."""

    def __init__(self, lineid, code, text):
        self.lineid = lineid
        self.code = code
        self.text = text
        self.used = False


AUTH_INDEX = {}  # normalized authority code -> Authrec, filled by load_authority


def authority_body(text):
    """The expansion part of an authority line, without the code and marker."""
    body = text.split('=', 1)[1].strip() if '=' in text else text.strip()
    body = re.sub(r'\[Cologne Addition\]\s*$', '', body, flags=re.I).strip()
    return body


def authority_class(text):
    """Bucket an authority expansion: `real`, `tentative` or `none`.

    `none` covers bare `?` placeholders and parenthetical notes that are not
    work titles at all (e.g. `No. = (A different Number of previous
    reference)`); `tentative` is a proposed title ending in `?`.
    """
    body = authority_body(text)
    core = body.rstrip('?').strip()
    if core in ('', '?'):
        return 'none'
    if re.match(r'^\(.*\)$', core):
        return 'none'
    if body.endswith('?'):
        return 'tentative'
    return 'real'


def load_authority(path, verified_only=False):
    """Index the authority registry by normalize_abbrv; ambiguous keys dropped.

    With verified_only, entries whose expansion is not a real title
    (authority_class != 'real') are skipped. Returns (collisions, skipped).
    """
    global AUTH_INDEX
    idx = {}
    collisions = set()
    skipped = 0
    with io.open(path, 'r', encoding='utf-8') as f:
        for line in f:
            fields = line.rstrip('\r\n').split('\t')
            if len(fields) < 4:
                continue
            code = fields[1].strip()
            text = fields[3].strip()
            if verified_only and authority_class(text) != 'real':
                skipped += 1
                continue
            key = normalize_abbrv(code)
            if key in idx and idx[key].code != code:
                collisions.add(key)
            idx.setdefault(key, Authrec(fields[0], code, text))
    for key in collisions:
        del idx[key]
    AUTH_INDEX = idx
    return len(collisions), skipped


def printtimestamp():
 return datetime.datetime.now()

class Bibrec(object):
 d = {}  # dictionary with key = code
 def __init__(self,line):
  line = line.rstrip('\r\n')
  self.line = line
  m = re.search(r'^(.*?) (.*)$',line)
  lineid = m.group(1)
  body = m.group(2)
  self.lineid=lineid
  # entryflag indicates to caller that this record is/is-not an entry record
  self.entryflag=False 
  if lineid == '1.000':
   return
  m = re.search(r'<HI code="(.*?)">(.*)$',body)
  if not m:
   # [Page...],
   # [Volume...]
   return 
  self.code = m.group(1)
  self.text = m.group(2)
  if self.code == 'None':
   print("Bibrec skipping None code:")
   print(self.line.encode('utf-8'))
   return
  self.code_orig=self.code # save original in case we need it elsewhere
  if self.code.startswith('*'):
   # leading asterisk has some meaning in Bibliography
   # but is not needed for matching
   #print "Bibrec: removing asterisk from",self.code.encode('utf-8')
   self.code = self.code[1:] 
  # some codes are of form A oder B. Replace these with A
  m = re.search(r'^(.*?) oder (.*?)$',self.code)
  if m:
   self.code = m.group(1)
  # update dictionary
  if self.code in Bibrec.d:
   print("Bibrec skip duplicate code:",self.code.encode('utf-8'),self.lineid)
   print("Previous lineid with this code is",Bibrec.d[self.code].lineid)
   return
  Bibrec.d[self.code] = self
  self.entryflag = True
  self.used = False  # do any references match to this one?

def init_bibrecs(filein):
 with io.open(filein,"r",encoding="utf-8") as f:
  recs=[]
  for x in f:
   rec = Bibrec(x)
   if rec.entryflag:
    recs.append(rec)
 return recs

class Match(object):
 def __init__(self,cref):
  (self.a,self.b,self.c) = cref
  self.type=None
  self.bibrec = None
  self.authrec = None

 def match_special_exact(self,bibrecs):
  exact, _ = aliases()
  abbrv = self.a
  if abbrv not in exact:
   return
  abbrv1 = exact[abbrv]
  if abbrv1 not in Bibrec.d:
   out = "match_special_exact error 1:%s" %abbrv1
   print(out)
   sys.exit(1)
  self.type = '=!'
  self.bibrec = Bibrec.d[abbrv1]

 def match_special_startswith(self,bibrecs):
  _, prefix = aliases()
  abbrv = self.a
  abbrv1 = None
  for old,new in prefix:
   if abbrv.startswith(old):
    abbrv1 = new
    break
  if abbrv1 == None:
   return
  if abbrv1 not in Bibrec.d:
   out = "match_special_startswith error 1:%s" %abbrv1
   print(out)
   sys.exit(1)
  self.type = '~!'
  self.bibrec = Bibrec.d[abbrv1]

 def match_one(self,bibrecs):
  # Exact match
  abbrv = self.a
  if abbrv in Bibrec.d:
   self.type='='
   self.bibrec = Bibrec.d[abbrv]
   return
  # Special, adhoc matches
  self.match_special_exact(bibrecs)
  if self.type != None:
   return
  # Special, startswith
  self.match_special_startswith(bibrecs)
  if self.type != None:
   return
  # Case- and spacing-insensitive exact match against bibliography codes
  abbrv1 = normalize_abbrv(abbrv)
  if abbrv1 in NORM_INDEX:
   self.type='=N'
   self.bibrec = NORM_INDEX[abbrv1]
   return
  # Approximate match, differing only by a period
  if (not abbrv.endswith('.')):
   abbrv1 = abbrv + '.'
   if abbrv1 in Bibrec.d:
    self.type='~'
    self.bibrec = Bibrec.d[abbrv1]
    return
   # same, but case/nasal/spacing-insensitive (old PWG m̃ vs live ṃ)
   norm1 = normalize_abbrv(abbrv1)
   if norm1 in NORM_INDEX:
    self.type='~N'
    self.bibrec = NORM_INDEX[norm1]
    return
  # remove roman-numerals to end
  abbrv1 = re.sub(r'[ IXVL,]+$','',abbrv)
  if abbrv1 in Bibrec.d:
   self.type='=RN'
   self.bibrec = Bibrec.d[abbrv1]
   return

  # Longest bibliography code that prefixes the ref at a token boundary
  # (e.g. 'AIT. BR. a. a. O.' -> 'AIT. BR.').  Longest first, so a more
  # specific code always wins over a shorter prefix of it.
  tokens = abbrv.split(' ')
  for end in range(len(tokens), 0, -1):
   cand = ' '.join(tokens[:end]).rstrip(',')
   if cand in Bibrec.d:
    self.type='~P'
    self.bibrec = Bibrec.d[cand]
    return

  # Match on first word only
  aparts = re.split(r' +',self.a)
  abbrv = aparts[0] # first word
  if abbrv in Bibrec.d:
   self.type='=1'
   self.bibrec = Bibrec.d[abbrv]
   return
  # Look for a few 'embedded forms'.  The target code must exist in the
  # input bibliography; a subset run without it falls through to the
  # remaining paths (and finally a normal miss) instead of raising
  # KeyError (bughunt 14-12-2026 N1).
  abbrv = self.a
  if u' im ŚKDR' in abbrv and u'ŚKDR.' in Bibrec.d:
   self.type='~2'
   self.bibrec = Bibrec.d[u'ŚKDR.']
   return
  if abbrv.startswith('BENFEY') and u'BENF. Chr.' in Bibrec.d:
   # assume it is this collection of stories
   self.type='~2'
   self.bibrec = Bibrec.d[u'BENF. Chr.']
   return
  # Authority registry: opt-in secondary source; print matches always win
  if AUTH_INDEX:
   abbrv1 = normalize_abbrv(self.a)
   if abbrv1 in AUTH_INDEX:
    self.type='=A'
    self.authrec = AUTH_INDEX[abbrv1]
    return
   # Authority codes usually carry a final period that short refs drop.
   if not abbrv1.endswith('.'):
    abbrv2 = abbrv1 + '.'
    if abbrv2 in AUTH_INDEX:
     self.type='~A'
     self.authrec = AUTH_INDEX[abbrv2]
     return
   # Ref opens with a complete authority code at a token boundary
   # (e.g. 'PAÑCAT. I,' -> PAÑCAT.). Longest candidate first.
   tokens = self.a.split(' ')
   for end in range(len(tokens), 0, -1):
    cand = normalize_abbrv(' '.join(tokens[:end]).rstrip(','))
    if cand in AUTH_INDEX:
     self.type='~AP'
     self.authrec = AUTH_INDEX[cand]
     return
def match(crefs,bibrecs):
 recs=[] # returned list of Match objects
 collisions = build_norm_index()
 if collisions:
  print("normalized-code collisions (dropped):", len(collisions))
 for cref in crefs:
  # fields: 
  #   cleaned abbreviation in roman
  #   cleaned abbreviation in AS
  #   count
  mrec = Match(cref)
  mrec.match_one(bibrecs)
  if mrec.bibrec != None:
   mrec.bibrec.used = True
  if mrec.authrec != None:
   mrec.authrec.used = True
  recs.append(mrec)
 return recs

def stats(matchrecs):
 cmatch=0
 nmatch=0
 nnomatch=0
 cnomatch=0
 nauth=0
 cauth=0
 cauth_class={'real':0,'tentative':0,'none':0}
 for mrec in matchrecs:
  #(bibrec,authrec,a,b,c)
  bibrec = mrec.bibrec
  authrec = mrec.authrec
  c = mrec.c
  ic = int(c)
  if bibrec == None and authrec == None:
   nnomatch = nnomatch+1
   cnomatch = cnomatch +  ic
  else:
   nmatch = nmatch+1
   cmatch = cmatch +  ic
   if authrec != None:
    nauth = nauth+1
    cauth = cauth + ic
    cauth_class[authority_class(authrec.text)] += ic
 print("stats")
 print("matches: %4d records, %6d instances" %(nmatch,cmatch))
 print("  of which authority: %4d records, %6d instances" %(nauth,cauth))
 if nauth:
  print("    authority expansions: real %6d, tentative %6d, none %6d (instances)"
        %(cauth_class['real'],cauth_class['tentative'],cauth_class['none']))
 print(" misses: %4d records, %6d instances" %(nnomatch,cnomatch))

def stats_bibrec(bibrecs):
 fileout = "abbrvoutput/pwgbib14_usage.txt"
 f = codecs.open(fileout,"w","utf-8")
 nused = 0
 for bibrec in bibrecs:
  if bibrec.used:
   status = 'USED  '
   nused = nused+1
  else:
   status = 'UNUSED'
  out = status + ' ' + bibrec.line
  f.write(out+'\n')
 print(len(bibrecs),"records written to",fileout)
 print(nused,"of these records used in matching")

def flagval(argv, i, flag):
    """Bughunt 14-12-2026 N2: a flag without its value is a usage error (exit 2),
    not an IndexError traceback."""
    if (i + 1) >= len(argv):
        print("usage error: %s requires a value" % flag)
        sys.exit(2)
    return argv[i + 1]


if __name__ == "__main__":
 argv = sys.argv[1:]
 authority = None
 authority_mode = 'all'
 if '--authority-mode' in argv:
  i = argv.index('--authority-mode')
  authority_mode = flagval(argv, i, '--authority-mode')
  del argv[i:i+2]
  if authority_mode not in ('all','verified'):
   print("--authority-mode must be 'all' or 'verified'")
   sys.exit(2)
 if '--authority' in argv:
  i = argv.index('--authority')
  authority = flagval(argv, i, '--authority')
  del argv[i:i+2]
 if len(argv) != 3:
  print("usage: abbrv4.py [--authority FILE] [--authority-mode all|verified] sortedcrefs.txt pwgbib14_roman.txt matchout.txt")
  sys.exit(2)
 filein = argv[0]  # abbrvoutput/sortedcrefs.txt
 filein1 = argv[1] # pwgbib14_roman.txt
 filematch = argv[2] # abbrvoutpu/matchcrefs.txt
 # read and parse filein
 # 14-12-2026 (bughunt N6): malformed @-rows die here with file+line
 # context, not as a bare unpack ValueError inside Match.
 crefs=[]
 with io.open(filein,"r",encoding="utf-8") as f:
  # fields: 
  #   cleaned abbreviation in roman
  #   cleaned abbreviation in AS
  #   count
  for ln,line in enumerate(f,1):
   row = line.rstrip('\r\n').split('@')
   if len(row) != 3:
    print("%s line %d: expected 3 @-fields, got %d: %r" %(filein,ln,len(row),line.rstrip('\r\n')))
    sys.exit(1)
   crefs.append(row)
 print(len(crefs))
 # read pwgbib14
 bibrecs = init_bibrecs(filein1)
 print(len(bibrecs),"records from",filein1)
 if authority:
  ncoll, nskip = load_authority(authority, verified_only=(authority_mode == 'verified'))
  print(len(AUTH_INDEX),"authority codes from",authority,
        "(mode %s; collisions dropped: %d; non-verified skipped: %d)"%(authority_mode,ncoll,nskip))
 # match crefs to bibrecs
 matchrecs = match(crefs,bibrecs)
 stats(matchrecs)
 stats_bibrec(bibrecs)
 with codecs.open(filematch,"w","utf-8") as f:
  for mrec in matchrecs:
   if mrec.type == None:
    x = "No Match"
   else:
    rec = mrec.bibrec if mrec.bibrec != None else mrec.authrec
    x = "Match %s %s %s" %(mrec.type,rec.lineid, rec.code)
   ic = int(mrec.c)
   cs = "%5d"%ic
   y = (cs,x,mrec.a,mrec.b)
   #y = (proman,p,str(c)) # c is an int
   out = '@'.join(y)
   f.write(out+'\n')

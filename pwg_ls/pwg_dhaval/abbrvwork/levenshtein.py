"""Levenshtein distance between 2 strings.
    Source: http://en.wikibooks.org/wiki/Algorithm_Implementation/Strings/Levenshtein_distance#Python, first version
 Jan 5, 2015. This file copied from TM2013/vcpte/ejf/vac-vcp-cmp1/ folder.
"""
def levenshtein1(s1, s2,m):
 # returns levenshtein distance, but returns m if
 # the distance would be greater than or equal to m.
 # this is done for efficiency in tests such as
 # if levenshtein1(s1, s2,m) < m:
 # returns -1 if distance is > m
 dbg=False
 if dbg:
  print("s1=%s (%s), and s2=%s (%s)" % (s1,len(s1),s2,len(s2)))
 if len(s1) < len(s2):
  s1, s2 = s2, s1

 # len(s1) >= len(s2)
 if len(s2) == 0:
  return len(s1)
 if (len(s1) - len(s2))> m: # first optimization. Corrected Jan 5, 2015
  return -1
 # Banded DP (Ukkonen): only cells with |i-j| <= m can lie on an alignment
 # path of cost <= m (each edit moves |i-j| by at most its cost), so cells
 # outside the band are treated as infinity (m+1) and values are capped
 # there. The result is exact whenever the true distance is <= m and -1
 # otherwise -- the same contract as the full-matrix version below.
 # The row-min early exit replaces the 2015 attempt that checked the LAST
 # cell (previous_row[-1] >= m), which indeed changed results: the last
 # cell is not the row minimum. If every cell of a row exceeds m, any
 # alignment crosses that row at cost > m (costs are non-negative).
 INF = m + 1
 n2 = len(s2)
 previous_row = {}
 for j in range(0, min(n2, m) + 1):
  previous_row[j] = j
 for i, c1 in enumerate(s1):
  i1 = i + 1
  current_row = {}
  jlo = i1 - m
  if jlo < 0:
   jlo = 0
  jhi = i1 + m
  if jhi > n2:
   jhi = n2
  rowmin = INF
  for j in range(jlo, jhi + 1):
   if j == 0:
    v = i1 if i1 <= m else INF
   else:
    v = min(previous_row.get(j, INF) + 1,
            current_row.get(j - 1, INF) + 1,
            previous_row.get(j - 1, INF) + (c1 != s2[j - 1]))
    if v > INF:
     v = INF
   current_row[j] = v
   if v < rowmin:
    rowmin = v
  if rowmin > m:
   return -1
  previous_row = current_row
 ans = previous_row.get(n2, INF)
 if ans > m:
  ans = -1
 return ans

def levenshtein(s1, s2):
 if len(s1) < len(s2):
  return levenshtein(s2, s1)
 
 # len(s1) >= len(s2)
 if len(s2) == 0:
  return len(s1)
 
 previous_row = range(len(s2) + 1)
 for i, c1 in enumerate(s1):
  current_row = [i + 1]
  for j, c2 in enumerate(s2):
   insertions = previous_row[j + 1] + 1 # j+1 instead of j since previous_row and current_row are one character longer
   deletions = current_row[j] + 1    # than s2
   substitutions = previous_row[j] + (c1 != c2)
   current_row.append(min(insertions, deletions, substitutions))
  previous_row = current_row
 
 return previous_row[-1]

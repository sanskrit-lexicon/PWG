"""Vārttika composite split (W4, issue160).

The splitter is only allowed to rewrite a tag when the Vārttika reference is
the single <is> in it and the trailing text is a bare number sequence; every
ambiguous shape must stay untouched and be reported.
"""
from conftest import REPO, load_module

IS = '<is n="Vārttika">Vārtt.</is>'


def load():
    return load_module("varttika_split", "pwgissues/issue160/varttika_split.py")


def test_split_with_number():
    v = load()
    new, sites = v.process_line("<ls>P. 7,4,60, %s 1</ls>" % IS)
    assert new == "<ls>P. 7,4,60</ls>, <ls>Vārtt. 1</ls>"
    assert [s[0] for s in sites] == ["split"]


def test_attrs_stay_on_the_first_tag():
    v = load()
    new, _ = v.process_line('<ls n="P.">6,1,171, %s</ls>' % IS)
    assert new == '<ls n="P.">6,1,171</ls>, <ls>Vārtt.</ls>'


def test_unwrap_bare_tag():
    v = load()
    new, sites = v.process_line("<ls>%s</ls>" % IS)
    assert new == "<ls>Vārtt.</ls>"
    assert [s[0] for s in sites] == ["unwrap"]


def test_bare_crossref_unwraps():
    v = load()
    new, _ = v.process_line("<ls>%s 2 zu 4,1,177</ls>" % IS)
    assert new == "<ls>Vārtt. 2 zu 4,1,177</ls>"


def test_multi_is_is_manual():
    v = load()
    line = "<ls>P. 7,4,93, %s 3. 1,2,48, %s</ls>" % (IS, IS)
    new, sites = v.process_line(line)
    assert new == line
    assert [s[0] for s in sites] == ["multi-is"]


def test_trailing_other_with_prefix_is_manual():
    v = load()
    line = "<ls>P. (ed. Calc.) 1,4,65, %s 3,3,106</ls>" % IS
    new, sites = v.process_line(line)
    assert new == line
    assert [s[0] for s in sites] == ["post-other"]


def test_plain_tag_untouched():
    v = load()
    line = "<ls>P. 1,2,3</ls>"
    assert v.process_line(line) == (line, [])

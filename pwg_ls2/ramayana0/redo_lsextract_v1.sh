#!/bin/sh
python3 lsextract_v1.py 'R.' temp_pwg_6.txt temp_pwgbib_input.txt lsextract_v1_r.txt temp_changes_abnormal_r.txt
python3 lsextract_v1.py 'GORR.' temp_pwg_6.txt temp_pwgbib_input.txt lsextract_v1_gorr.txt temp_changes_abnormal_gorr.txt
python3 lsextract_v1.py 'SCHL.' temp_pwg_6.txt temp_pwgbib_input.txt lsextract_v1_schl.txt temp_changes_abnormal_schl.txt
python3 lsextract_v1.py 'R. GORR.' temp_pwg_6.txt temp_pwgbib_input.txt lsextract_v1_rgorr.txt temp_changes_abnormal_rgorr.txt
python3 lsextract_v1.py 'R. SCHL.' temp_pwg_6.txt temp_pwgbib_input.txt lsextract_v1_rschl.txt temp_changes_abnormal_rschl.txt
python3 lsextract_v1.py 'R. ed. Bomb.' temp_pwg_6.txt temp_pwgbib_input.txt lsextract_v1_redbomb.txt temp_changes_abnormal_redbomb.txt

#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Script to check esgvoc variables vs AR7 DR variables.
"""

from __future__ import print_function, division, absolute_import, unicode_literals

import sys
import copy
import json
import os

from esgvoc.core import service
from data_request_api.query.vocabulary_server import ConstantValueObj
from data_request_api.query.data_request import DataRequest as CMIP7DataRequest
from data_request_api.content.dump_transformation import get_transformed_content

dr2xml_path = "/home/ltroussellier/Bureau/dev/WCRP/dr2xml"

sys.path.append(dr2xml_path)

from dr2xml.vocabulary.esgvoc_configuration import setup_esgvoc_config

#
# setup_esgvoc_config(
#     config_name="dr2xml_default",
#     project="cmip7",
#     config_file="chemin vers fichier config esgvoc",
# )

import esgvoc.api as ev


content = get_transformed_content(version="v1.2.2.3", force_retrieve=False)
# content = get_transformed_content()
data_request = CMIP7DataRequest.from_separated_inputs(**content)

list_issues_esgvoc = list()
list_ok = list()
for variable in data_request.get_variables():
    branded_name = str(variable.branded_variable_name)
    if branded_name.startswith("areacell"):
        branded_name = "areacell" + branded_name.replace("areacell", "")[1:]
    esgvoc_variable = ev.get_term_in_collection(
        "cmip7", "branded_variable", branded_name
    )
    if esgvoc_variable is None:
        list_issues_esgvoc.append(branded_name)
    else:
        list_ok.append(branded_name)

list_issues_esgvoc = sorted(list(set(list_issues_esgvoc)))
list_ok = sorted(list(set(list_ok)))
print(f"Issues: {len(list_issues_esgvoc)} / ok: {len(list_ok)}")
print(list_issues_esgvoc)

with open("list_branded_names_issues", "w") as f:
    f.write(os.linesep.join(list_issues_esgvoc))

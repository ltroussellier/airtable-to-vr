import os
from pathlib import Path
from data_request_api.query.data_request import DataRequest as CMIP7DataRequest
from data_request_api.content.dump_transformation import get_transformed_content


content = get_transformed_content(version="v1.2.2.3", force_retrieve=False)
data_request = CMIP7DataRequest.from_separated_inputs(**content)
variables = data_request.get_variables()
# print(len(variables))

cnt_OK = 0
cnt_NOT_OK = 0
list_NOT_OK = []
jsons_path = Path("./V5_output/branded_variable_json")
for variable in data_request.get_variables():
    branded_name = str(variable.branded_variable_name)
    json_file_name = branded_name + ".json"
    if Path(jsons_path / json_file_name).exists():
        cnt_OK += 1
    else:
        cnt_NOT_OK += 1
        print(json_file_name)
        list_NOT_OK.append(variable)

#
# print(list_NOT_OK[0])
# print(list_NOT_OK[0].__dict__["attributes"].keys())
#
# print(list_NOT_OK)
print(cnt_OK, cnt_NOT_OK)

# # lets Explore 1
# from pprint import pprint
#
# pprint(list_NOT_OK[0].__dict__["attributes"])

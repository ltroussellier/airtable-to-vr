import json

def transform_api_data(api_row):
    """
    Transform API row data into the desired JSON structure.
    """
    fields = api_row.get('fields', {})
    
    # Extract standard name from CF Standard Name field
    cf_standard_name = fields.get('CF Standard Name (from Physical Parameter)', [''])[0] if fields.get('CF Standard Name (from Physical Parameter)') else ''
    
    # Extract units
    units = fields.get('Units (from Physical Parameter)', [''])[0] if fields.get('Units (from Physical Parameter)') else ''
    
    # Extract variable root name from CMIP6 Compound Name
    cmip6_compound = fields.get('CMIP6 Compound Name', '')
    variable_root = cmip6_compound.split('.')[-1] if cmip6_compound else ''
    
    # Extract branding suffix from Branded Variable Name
    branded_name = fields.get('Branded Variable Name', '')
    branding_suffix = branded_name.split('_')[-1] if '_' in branded_name else ''
    
    # Extract dimensions
    dimensions_str = fields.get('Dimensions', '')
    dimensions = [dim.strip() for dim in dimensions_str.split(',')] if dimensions_str else []
    
    # Extract cell methods and measures
    cell_methods = fields.get('Cell Methods', [''])[0] if fields.get('Cell Methods') else ''
    cell_measures = fields.get('Cell Measures', [''])[0] if fields.get('Cell Measures') else ''
    
    # Build the nested structure
    result = {
        "standard_name": {
            cf_standard_name: {
                "units": units,
                "sn_status": "approved",  # Default value
                "variable_root_name": {
                    variable_root: {
                        "var_def_qualifier": "",
                        "cell_methods": cell_methods,
                        "branding_suffix": {
                            branding_suffix: {
                                "brand_description": fields.get('Description', ''),
                                "bn_status": "accepted",  # Default value
                                "dimensions": dimensions,
                                "cell_methods": cell_methods,
                                "cell_measures": cell_measures,
                                "history": f"{fields.get('createdTime', '')}: registered",
                                "temporal_label": branding_suffix.split('-')[0] if '-' in branding_suffix else '',
                                "vertical_label": branding_suffix.split('-')[1] if len(branding_suffix.split('-')) > 1 else '',
                                "horizontal_label": branding_suffix.split('-')[2] if len(branding_suffix.split('-')) > 2 else '',
                                "area_label": branding_suffix.split('-')[3] if len(branding_suffix.split('-')) > 3 else ''
                            }
                        }
                    }
                }
            }
        }
    }
    
    return result

# Example usage with your data
api_data = {'id': 'rec0389BWSXvIGBGa', 'createdTime': '2025-04-25T11:55:11.000Z', 'fields': {'CMIP6 Compound Name': 'AERmon.od550ss', 'Link to Ranking': ['reci3w2S7Ov5BW06x'], 'Physical Parameter': ['recFcF50PRxehLjCG'], 'Title': 'Sea-Salt Aerosol Optical Depth at 550nm', 'Description': 'Total aerosol AOD due to sea salt aerosol at a wavelength of 550 nanometres.\n', 'Spatial Shape': ['rec3vONWn7P1CnmzD'], 'Coordinates': ['rectLUFJjHe9Y7Sg3'], 'Type': 'real', 'CMIP6 Table (legacy)': ['recV16skWyC9yjIcF'], 'CMIP6 Frequency (legacy)': ['recZJU86wcXdqZRsM'], 'UID': '19bec380-81b1-11e6-92de-ac72891c3257', 'Processing Note': 'CHANGE SINCE CMIP6 in Dimensions - CMIP6:longitude latitude time lambda550nm CMIP7:longitude latitude time  lambda550nm,\n Changes since reverted/fixed. Variable now matches CMIP6 definition.\n', 'Table Section (CMIP6)': 'AERmon-oth', 'Provenance': 'AERmon ((isd.003))', 'Temporal Shape': ['recSB2o8CFnYvmz3P'], 'Cell Methods': ['recPkdkXDwBzf0DS4'], 'Cell Measures': ['recdBwnCcXotiBfpX'], 'CMIP7 Variable Groups': ['recQS90yGIyokMjXm', 'rece8mjJrUixed2G6'], 'Temporal Sampling Rate': 120, 'Horizontal Mesh': 68400, 'Vertical Dimension': 1, 'Size': 8.208, 'CF Standard Name (from Coordinates)': ['radiation_wavelength'], 'Modelling Realm - Primary': ['recGgxfgkwvaQoyro'], 'Min Rank in CMIP6 download statistics': [312], 'CF Standard Name (from Physical Parameter)': ['recTd81vroLrmUKIb'], 'Physical Parameter Status': ['Existing physical parameter'], 'Opportunity (from CMIP7 Variable Groups)': ['recfnBdnHCtjUDqSg', 'recLU7XodWnZzGAAf'], 'CMIP7 Frequency': ['recVO6Y2KhSYcMyn8'], 'Experiment Groups (from Opportunity)': ['recoO9MyZyOPk3vT8', 'rec2bttx8QyJR1bOC', 'rec2ZdtcLrT5CqSeX', 'rec35UPGFy5CEzsGK', 'reckpVQitN1RJq1vO', 'rec2ZdtcLrT5CqSeX', 'reckpVQitN1RJq1vO', 'rec35UPGFy5CEzsGK'], 'Variable Status': 'CMIP6 CMOR variable', 'Units (from Physical Parameter)': ['1'], 'List of Experiments': ['recwueJeFhhCbdk4u', 'rec6TCxsFpFazCMi7', 'reco21US1rR8Na16E', 'recCyD7szAYD6K8BT', 'rechPHt28EovWSZ1A', 'reck1JerMSdPJsjPw', 'reciS1XA4fNBTyYwk', 'recgAWWMANnXIPjZw', 'reck2y2IEf12IMw76', 'recF3DCG4R8snbZB3', 'rece5BXAMyAecvQ3Q', 'recTrQhoNXCJo7c4W', 'reckyttPVobSxEOcv', 'recfNAXLDgQjU79NW', 'recIrv9AWfTc8FAfy', 'rechhoOdy6FTRYhSN', 'recCOFxrigPKNw6IH', 'recYIKwPXy28RI0Sm', 'recVsh4gFfGY3iJDV', 'reckZOdi51pd8FMH3', 'recHso8lpZBXxxce5', 'recg41XRjGaoRQong', 'recixNj3P46BURPuZ', 'recneeglnOfEBbcEx', 'rechFw8CPTcXDLjAs', 'recBkIg2QoNPRgoyt', 'recvZiBrJxzve52C5', 'recpoOt4CoEP3LDRu', 'recNa3QqOYLxQGJpv', 'recmDVFKKY6QA1zgL', 'recdgEO7RTB0oZpZY', 'recufttlbtrFO621Q', 'recm5z2AQBFUz3KGb', 'recSbx8xhtsLoZ7eu', 'recDm5f9haRRwvH1Y', 'recVGmI4EegTUm3hV', 'recDcKFju6I6iEzcf', 'recOeF3Ac3jOkdt3S', 'recYdW8WxvA4tuWLQ', 'recBl38sIXE3wAI3M', 'reco8hRl7ZPMzUx14', 'recA9dS373yxJMg73', 'recC4Yg10hlFHhWs6', 'recsIYKesJEYeAjG3', 'recX1h4cJFpESOUYk', 'rec5t5Ltu53ikzSK5', 'recNKMC34ENdJOyLQ', 'rec9b2LirbXsE0FOT', 'recKla8fYlWsDnBJP', 'recAWXufdKC343bDO', 'recVyFosAoGF50Y7s', 'recBQG193V5gH7nF4'], 'CMIP7 Compound Name': 'aerosol.mon.od550ss_tavg-u-hxy-u', 'Branded Variable Name': 'od550ss_tavg-u-hxy-u', 'Dimensions': 'longitude, latitude, time, lambda550nm'}}

if __name__ == "__main__":
    # Transform the data
    transformed_data = transform_api_data(api_data)
    
    # Print the result as formatted JSON
    print(json.dumps(transformed_data, indent=2))
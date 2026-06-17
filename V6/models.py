"""
Pydantic models for V6 Variable data descriptors.

This module defines the Variable model for generating data descriptors
based on Physical Parameter information from Airtable.
"""

from typing import Optional
from pydantic import BaseModel, Field


class Variable(BaseModel):
    """
    Variable data descriptor containing physical parameter information.

    Each Variable represents a distinct physical quantity with its
    CF Standard Name metadata.
    """
    # ESGVoc required fields
    id: str = Field(description="Unique identifier, same as variable_root_name (e.g., 'acabf')")
    type: str = Field(default="variable", description="ESGVoc type identifier")
    drs_name: str = Field(description="DRS name, same as id")

    # Variable metadata from Physical Parameter and CF Standard Name
    description: str = Field(description="Description from CF Standard Name table")
    long_name: Optional[str] = Field(default=None, description="Title from Physical Parameter table")
    standard_name: str = Field(description="Name from CF Standard Name table")
    units: str = Field(description="Canonical Units from CF Standard Name table")

    @classmethod
    def from_physical_parameter(
        cls,
        variable_root_name: str,
        physical_param_title: Optional[str],
        cf_standard_name: str,
        cf_description: str,
        cf_units: str,
    ) -> 'Variable':
        """
        Create a Variable from Physical Parameter and CF Standard Name data.

        Args:
            variable_root_name: The variable root name (e.g., 'acabf', 'cVeg')
            physical_param_title: Title from Physical Parameter table
            cf_standard_name: Name from CF Standard Name table
            cf_description: Description from CF Standard Name table
            cf_units: Canonical Units from CF Standard Name table

        Note:
            - id is lowercase (e.g., 'cveg')
            - drs_name keeps original case (e.g., 'cVeg')
        """
        return cls(
            id=variable_root_name.lower(),  # lowercase for id
            drs_name=variable_root_name,     # original case for drs_name
            description=cf_description,
            long_name=physical_param_title if physical_param_title else None,
            standard_name=cf_standard_name,
            units=cf_units,
        )

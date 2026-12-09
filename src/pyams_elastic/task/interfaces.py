#
# Copyright (c) 2015-2021 Thierry Florac <tflorac AT ulthar.net>
# All Rights Reserved.
#
# This software is subject to the provisions of the Zope Public License,
# Version 2.1 (ZPL).  A copy of the ZPL should accompany this distribution.
# THIS SOFTWARE IS PROVIDED "AS IS" AND ANY AND ALL EXPRESS OR IMPLIED
# WARRANTIES ARE DISCLAIMED, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED
# WARRANTIES OF TITLE, MERCHANTABILITY, AGAINST INFRINGEMENT, AND FITNESS
# FOR A PARTICULAR PURPOSE.
#

"""PyAMS_elastic.task.interfaces module

This module defines interface of PyAMS_elastic scheduler task,
which can be used to handle Elasticsearch regular queries.
"""

from zope.interface import Interface, Invalid, invariant
from zope.schema import Bool, Int, Object, Text, TextLine

from pyams_elastic.interfaces import IElasticClientInfo
from pyams_scheduler.interfaces import ITask
from pyams_utils.schema import TextLineListField

__docformat__ = 'restructuredtext'

from pyams_elastic import _  # pylint: disable=ungrouped-imports


#
# Base Elasticsearch task
#

ELASTIC_TASK_ICON_CLASS = 'fab fa-searchengin'


class IElasticTaskInfo(Interface):
    """Elasticsearch scheduler task interface

    This kind of task is used to launch an Elasticsearch query. Task execution status is
    based on the number of query results, compared with a number or range of expected results.
    """

    connection = Object(title=_("Elasticsearch connection"),
                        schema=IElasticClientInfo,
                        required=True)

    query = Text(title=_("Query"),
                 description=_("Complete Elasticsearch query, in JSON format; you can include "
                               "dynamic fragments into your JSON code using PyAMS "
                               "text renderers rules (see documentation)"),
                 required=True)

    expected_results = TextLine(title=_("Expected results count"),
                                description=_("Number of expected results; you can enter a "
                                              "single number, or a range by entering two "
                                              "numbers separated by a dash; an error status "
                                              "will be returned if the number of results is "
                                              "not in the given range; if the input is left "
                                              "empty, all queries will return an error"),
                                required=False)

    @invariant
    def check_expected_results(self):
        """Check format of expected results entry"""
        expected = self.expected_results
        if expected:
            try:
                if '-' in expected:  # pylint: disable=unsupported-membership-test
                    mini, maxi = map(int, expected.split('-'))  # pylint: disable=no-member
                    if mini > maxi:
                        raise ValueError("Minimum value must be lower or equal to maximum value")
                else:
                    _value = int(expected)
            except ValueError as exc:
                raise Invalid(_("Expected results must be a single positive number, or two "
                                "positive numbers separated by a dash")) from exc

    output_fields = TextLineListField(title=_("Output fields"),
                                      description=_("If this task in run into a pipeline, this is the list of "
                                                    "fields which will be provided to the next task as input "
                                                    "instead of the raw Elasticsearch query results; you can "
                                                    "redefine fields names using a syntax like "
                                                    "\"new.name=some.field.name\""),
                                      required=False)
    
    log_fields = TextLineListField(title=_("Log output fields"),
                                   description=_("List of results fields to include in task "
                                                 "log output report"),
                                   required=False)


class IElasticTask(ITask, IElasticTaskInfo):
    """Elasticsearch task interface"""


#
# Elasticsearch reindex task
#

ELASTIC_REINDEX_TASK_ICON_CLASS = 'fab fa-code-merge'


class IElasticReindexTaskInfo(Interface):
    """Elasticsearch reindex scheduler task interface

    This kind of task is used to launch an Elasticsearch query from which we can extract
    a set of fields which will be parsed (as JSON) and reinserted into another index.
    """

    source_connection = Object(title=_("Source connection"),
                               schema=IElasticClientInfo,
                               required=True)

    source_query = Text(title=_("Source query"),
                        description=_("Complete Elasticsearch query, in JSON format; you can "
                                      "include dynamic fragments into your JSON code using PyAMS "
                                      "text renderers rules (see documentation)"),
                        required=True)

    source_fields = TextLineListField(title=_("Source fields"),
                                      description=_("List of fields extracted from source query "
                                                    "results which will be parsed and inserted "
                                                    "into target index"),
                                      required=True)

    page_size = Int(title=_("Page size"),
                    description=_("Maximum number of hits returned in a single query"),
                    default=1000,
                    min=1,
                    max=10000)

    target_connection = Object(title=_("Target connection"),
                               schema=IElasticClientInfo,
                               required=True)


class IElasticReindexTask(ITask, IElasticReindexTaskInfo):
    """Elasticsearch parser task interface"""

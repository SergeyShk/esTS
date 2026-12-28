"""An option can be added or moved without breaking a call"""

from anyts.testing import positional_options

import ests

# Parameters with a default that are data, not options: they stay positional
DATA = {"ests.readability_stats.ReadabilityStats.describe_level": {"stat"}}


def test_options_are_keyword_only():
    assert positional_options(ests, data=DATA) == {}

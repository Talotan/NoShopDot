# SPDX-License-Identifier: GPL-3.0-or-later
"""SavedVariables: a fresh save hides only the Shop's dot; the player's choices and bad values on load."""

from helpers import alpha
from kitharness import standard


def test_fresh_save(addon):
    db = standard.sv_upgrade(addon, {})
    assert db["schema"] == 1 and db["hide"] == {"StoreMicroButton": True}


def test_an_unticked_shop_stays_unticked(addon):
    db = standard.sv_upgrade(addon, {"schema": 1, "hide": {"StoreMicroButton": False, "GuildMicroButton": True}})
    assert db["hide"] == {"StoreMicroButton": False, "GuildMicroButton": True}
    assert alpha(addon, "StoreMicroButton") == 1 and alpha(addon, "GuildMicroButton") == 0
    assert addon.errors == []


def test_a_broken_hide_table_falls_back_to_the_default(addon):
    db = standard.sv_upgrade(addon, {"schema": 1, "hide": "oops"})
    assert db["hide"] == {"StoreMicroButton": True}
    assert alpha(addon, "StoreMicroButton") == 0
    assert addon.errors == []

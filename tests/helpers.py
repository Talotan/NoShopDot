# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared helpers for NoShopDot's tests."""

DOTS = [
    "CharacterMicroButton",
    "QuestLogMicroButton",
    "GuildMicroButton",
    "LFDMicroButton",
    "PVPMicroButton",
    "CollectionsMicroButton",
    "StoreMicroButton",
    "MainMenuMicroButton",
    "ProbeExtraMicroButton",
]

# Counts SetAlpha calls per overlay in WRITES[name], so a test can prove a dot was never written.
SPY = """
WRITES = {}
for _, name in ipairs({ %s }) do
    local o = _G[name].NotificationOverlay
    local set = o.SetAlpha
    o.SetAlpha = function(self, a)
        WRITES[name] = (WRITES[name] or 0) + 1
        return set(self, a)
    end
end
""" % ", ".join(f'"{n}"' for n in DOTS)


def alpha(addon, name):
    return addon.run(f"return {name}.NotificationOverlay:GetAlpha()")


def alphas(addon):
    return [alpha(addon, n) for n in DOTS]


def writes(addon, name):
    return addon.run(f"return WRITES[{name!r}] or 0")


def rows(addon):
    """The options page's tickboxes as {label: row}, in strip order (empty until the page first shows)."""
    cells = addon.ns.cells
    return {} if cells is None else {c.label: c.row for c in addon.list(cells)}

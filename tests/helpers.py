# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared helpers for NoShopDot's tests."""

DOTS = [
    "CharacterMicroButton",
    "GuildMicroButton",
    "EJMicroButton",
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
    """The options window's tickbox rows as {label: row}."""
    out = {}
    for child in addon.list(addon.run("return ns.page and { ns.page:GetChildren() } or {}")):
        if child.box is not None:
            out[child.label.GetText(child.label)] = child
    return out

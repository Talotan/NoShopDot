-- SPDX-License-Identifier: GPL-3.0-or-later
-- Test layer: Forever's micro menu. Each button carries a NotificationOverlay frame (the blue dot), except the
-- Help button here, which tests a button without one. ProbeExtraMicroButton is only reachable as a MicroMenu child.
local menu = CreateFrame("Frame", "MicroMenu", UIParent)
local function button(name, overlay)
    local b = CreateFrame("Button", name, menu)
    if overlay then
        b.NotificationOverlay = CreateFrame("Frame", nil, b)
    end
    return b
end
for _, name in ipairs({ "CharacterMicroButton", "GuildMicroButton", "EJMicroButton", "StoreMicroButton" }) do
    button(name, true)
end
button("MainMenuMicroButton", true)
button("HelpMicroButton", false)
button("ProbeExtraMicroButton", true)

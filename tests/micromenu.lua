-- SPDX-License-Identifier: GPL-3.0-or-later
-- Test layer: Forever's micro menu. Each button carries a NotificationOverlay frame (the blue dot), its Background
-- and its icon (normal atlas), and a layoutIndex. Help has no dot; Housing has one but the client hides the button;
-- ProbeExtraMicroButton is only reachable as a MicroMenu child and has no art (the page falls back to an icon).
-- The Character button has a Portrait (SetPortraitTexture, recorded in PORTRAITS) and the Guild icon is tinted.
for _, atlas in ipairs({ "UI-HUD-MicroMenu-ButtonBG-Up", "UI-HUD-ActionBar-Frame", "UI-HUD-MicroMenu-Portrait-Mask" }) do
    STUB.atlases[atlas] = { width = 32, height = 41, file = 0 }
end
local menu = CreateFrame("Frame", "MicroMenu", UIParent)
menu.BorderArt = menu:CreateTexture()
menu.BorderArt:SetAtlas("UI-HUD-ActionBar-Frame")

PORTRAITS = 0
function SetPortraitTexture(texture, unit)
    PORTRAITS = PORTRAITS + 1
    texture:SetTexture("portrait:" .. unit)
end

local index = 0
local function button(name, icon, overlay)
    local b = CreateFrame("Button", name, menu)
    index = index + 1
    b.layoutIndex = index
    b.Background = b:CreateTexture()
    b.Background:SetAtlas("UI-HUD-MicroMenu-ButtonBG-Up")
    if icon then
        local atlas = "UI-HUD-MicroMenu-" .. icon .. "-Up"
        STUB.atlases[atlas] = { width = 32, height = 40, file = 0 }
        b:SetNormalAtlas(atlas)
        local glow = "UI-HUD-MicroMenu-" .. icon .. "-Mouseover"
        STUB.atlases[glow] = { width = 32, height = 40, file = 0 }
        b:SetHighlightAtlas(glow)
    end
    if overlay then
        b.NotificationOverlay = CreateFrame("Frame", nil, b)
    end
    return b
end
local character = button("CharacterMicroButton", nil, true)
character.Portrait = character:CreateTexture()
button("GuildMicroButton", "GuildCommunities-GuildColor", true):GetNormalTexture():SetVertexColor(0.2, 0.4, 0.9)
button("HousingMicroButton", "Housing", true):Hide()
button("EJMicroButton", "AdventureGuide", true)
button("StoreMicroButton", "Shop", true)
button("MainMenuMicroButton", "GameMenu", true)
button("HelpMicroButton", "Help", false)
local probe = CreateFrame("Button", "ProbeExtraMicroButton", menu)
probe.NotificationOverlay = CreateFrame("Frame", nil, probe)

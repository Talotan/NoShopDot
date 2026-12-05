-- SPDX-License-Identifier: GPL-3.0-or-later
-- Test layer: Forever's micro menu. Each button carries a NotificationOverlay frame (the blue dot), its Background,
-- a layoutIndex and a mouseover atlas, and its icon from a different source, as the page must cope with each:
--   Character: a Portrait (SetPortraitTexture, counted in PORTRAITS); Guild, Shop, Game menu: a readable normal
--   atlas (Guild tinted); Quest log: no normal texture, only textureName; Collections: only its mouseover atlas, with
--   a matching -Up atlas; Group finder: only its mouseover atlas; ProbeExtra (a MicroMenu child only): no art at all.
-- PVP has a dot but the client hides the button; Help has no dot; EJ is a Mainline button Forever never shows.
for _, atlas in ipairs({ "UI-HUD-MicroMenu-ButtonBG-Up", "UI-HUD-ActionBar-Frame", "UI-HUD-MicroMenu-Portrait-Mask" }) do
    STUB.atlases[atlas] = { width = 32, height = 41, file = 0 }
end
local function atlas(name)
    STUB.atlases[name] = { width = 32, height = 40, file = 0 }
    return name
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
local function button(name, art, overlay)
    local b = CreateFrame("Button", name, menu)
    index = index + 1
    b.layoutIndex = index
    b.Background = b:CreateTexture()
    b.Background:SetAtlas("UI-HUD-MicroMenu-ButtonBG-Up")
    art = art or {}
    if art.normal then
        b:SetNormalAtlas(atlas("UI-HUD-MicroMenu-" .. art.normal .. "-Up"))
    end
    if art.textureName then
        b.textureName = art.textureName
        atlas("UI-HUD-MicroMenu-" .. art.textureName .. "-Up")
    end
    if art.glow then
        b:SetHighlightAtlas(atlas("UI-HUD-MicroMenu-" .. art.glow .. "-Mouseover"))
    end
    if overlay ~= false then
        b.NotificationOverlay = CreateFrame("Frame", nil, b)
    end
    return b
end
button("CharacterMicroButton").Portrait = CharacterMicroButton:CreateTexture()
button("QuestLogMicroButton", { textureName = "Questlog", glow = "Questlog" })
button("GuildMicroButton", { normal = "GuildCommunities-GuildColor", glow = "GuildCommunities" })
GuildMicroButton:GetNormalTexture():SetVertexColor(0.2, 0.4, 0.9)
button("LFDMicroButton", { glow = "Groupfinder" })
button("PVPMicroButton", { normal = "PVP" }):Hide()
button("CollectionsMicroButton", { glow = "Collections" })
atlas("UI-HUD-MicroMenu-Collections-Up")
button("StoreMicroButton", { normal = "Shop", glow = "Shop" })
button("MainMenuMicroButton", { normal = "GameMenu", glow = "GameMenu" })
-- Game menu's MainMenuBarPerformanceBar: a file texture tinted by latency (red here)
MainMenuMicroButton.MainMenuBarPerformanceBar = MainMenuMicroButton:CreateTexture()
MainMenuMicroButton.MainMenuBarPerformanceBar:SetTexture("Interface\\MainMenuBar\\UI-MainMenuBar-PerformanceBar")
MainMenuMicroButton.MainMenuBarPerformanceBar:SetSize(19, 39)
MainMenuMicroButton.MainMenuBarPerformanceBar:SetVertexColor(1, 0, 0)
button("HelpMicroButton", { normal = "Help" }, false)
button("EJMicroButton", { normal = "AdventureGuide" })
local probe = CreateFrame("Button", "ProbeExtraMicroButton", menu)
probe.NotificationOverlay = CreateFrame("Frame", nil, probe)

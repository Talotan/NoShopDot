-- SPDX-License-Identifier: GPL-3.0-or-later
-- The options page in the game's Settings (Esc > Options > AddOns > NoShopDot): a copy of the micro menu, one tickbox
-- above each button, ticked = its dot is shown. The page is registered at load; the strip is built the first time the
-- panel shows it (the buttons and the NoDots check are known by then). A failed build records one error and leaves
-- the page without a strip.
--
-- The icons are the micro buttons' own resting art, read (never written) from each button, shown or not: its
-- Background, the Character button's Shadow and portrait, and its normal texture, by atlas or by file and tex coords,
-- with their vertex colour (the guild button is tinted to the tabard). The strip behind them copies MicroMenu's own
-- art the same way. Buttons the client hides are left out, and the order is MicroMenu's layout order. Anything
-- unreadable falls back.
local ADDON, ns = ...
local kit = ns.kit

local PAD, WIDTH = 16, 600
local PITCH, BUTTON_W, BUTTON_H, BOX_W, BOX_H, GAP = 32, 32, 40, 30, 29, 12
local FALLBACK_ICON = "Interface\\Icons\\INV_Misc_QuestionMark"
local PREFIX = "UI-HUD-MicroMenu-"
local PORTRAIT_MASK = PREFIX .. "Portrait-Mask"

local page, caption, built

local function call(obj, method, ...)
    local fn = type(obj) == "table" and obj[method]
    if type(fn) ~= "function" then
        return false
    end
    return pcall(fn, obj, ...)
end

local function str(v)
    if type(v) == "string" and not kit.IsSecret(v) and v ~= "" then
        return v
    end
end

local function shown(region)
    local ok, on = call(region, "IsShown")
    return ok and on == true
end

local function atlasSize(atlas)
    local ok, info = pcall(C_Texture.GetAtlasInfo, atlas)
    if ok and type(info) == "table" then
        return kit.Num(info.width, nil), kit.Num(info.height, nil)
    end
end

-- Draws src's picture into dst: its atlas, else its file and tex coords; then its vertex colour. dst is sized w x h
-- (a nil size keeps the atlas's own). Returns whether there was anything to copy.
local function copyTexture(dst, src, w, h)
    local _, atlas = call(src, "GetAtlas")
    atlas = str(atlas)
    if atlas then
        local ok, set = call(dst, "SetAtlas", atlas)
        if not ok or set == false then
            return false
        end
        local aw, ah = atlasSize(atlas)
        w, h = w or aw, h or ah
    else
        local _, file = call(src, "GetTexture")
        if not (str(file) or kit.Num(file, 0) > 0) then
            return false
        end
        dst:SetTexture(file)
        local ok, a, b, c, d, e, f, g, hh = call(src, "GetTexCoord")
        if ok and kit.Num(a, nil) and kit.Num(hh, nil) then
            dst:SetTexCoord(a, b, c, d, e, f, g, hh)
        end
    end
    local ok, r, g, b = call(src, "GetVertexColor")
    if ok and kit.Num(r, nil) and kit.Num(g, nil) and kit.Num(b, nil) then
        dst:SetVertexColor(r, g, b)
    end
    if w and h then
        dst:SetSize(w, h)
    end
    return true
end

-- Copies src whether or not it is shown right now: the strip is built while the Settings panel is open, when
-- Blizzard shows the Game menu button pushed (its Background and normal texture hidden, MainMenuBarMicroButtons.lua)
-- and other buttons may be disabled. We want each button's resting look (probe, 2026-12-05).
local function layer(art, src, drawLayer, sub, w, h)
    if type(src) ~= "table" then
        return nil
    end
    local t = art:CreateTexture(nil, drawLayer, nil, sub)
    t:SetPoint("CENTER")
    if copyTexture(t, src, w, h) then
        return t
    end
    t:Hide()
    return nil
end

-- The Character button's portrait: the player's own, cropped and masked as Blizzard's button does it.
local function portrait(art, button)
    if not (type(button.Portrait) == "table" and type(SetPortraitTexture) == "function") then
        return nil
    end
    local t = art:CreateTexture(nil, "ARTWORK")
    t:SetPoint("TOPLEFT", art, "TOPLEFT", 7, -7)
    t:SetPoint("BOTTOMRIGHT", art, "BOTTOMRIGHT", -7, 7)
    t:SetTexCoord(0.2, 0.8, 0.0666, 0.9)
    if not pcall(SetPortraitTexture, t, "player") then
        t:Hide()
        return nil
    end
    if atlasSize(PORTRAIT_MASK) and type(art.CreateMaskTexture) == "function" then
        pcall(function()
            local mask = art:CreateMaskTexture()
            mask:SetAtlas(PORTRAIT_MASK)
            mask:SetSize(35, 65)
            mask:SetPoint("CENTER")
            t:AddMaskTexture(mask)
        end)
    end
    return t
end

-- An icon atlas named after the button's art, for when its normal texture can't be read (in game on Forever most
-- buttons gave none, while their mouseover atlas read fine): LoadMicroButtonTextures' textureName + "-Up", then the
-- highlight atlas with -Mouseover swapped for -Up, then the highlight atlas itself. Only atlases the client has.
local SOURCES = { "textureName", "highlight", "mouseover" }

local function upAtlas(button, glow)
    local name = str(button.textureName)
    local candidates = {
        name and (PREFIX .. name .. "-Up"),
        glow and (glow:gsub("%-Mouseover$", "-Up")),
        glow,
    }
    for i = 1, 3 do
        if candidates[i] and atlasSize(candidates[i]) then
            return candidates[i], SOURCES[i]
        end
    end
end

local function atlasIcon(art, atlas, tint)
    local t = art:CreateTexture(nil, "ARTWORK", nil, 1)
    t:SetPoint("CENTER")
    local ok, set = call(t, "SetAtlas", atlas)
    if not ok or set == false then
        t:Hide()
        return nil
    end
    t:SetSize(BUTTON_W, BUTTON_H)
    local got, r, g, b = call(tint, "GetVertexColor")
    if got and kit.Num(r, nil) and kit.Num(g, nil) and kit.Num(b, nil) then
        t:SetVertexColor(r, g, b)
    end
    return t
end

-- The Game menu button's MainMenuBarPerformanceBar (its frame and the latency bar on Forever's button): an OVERLAY
-- file texture, 19x39 at BOTTOM y=-2 in Blizzard's XML, tinted green/yellow/red by latency. Copied with its size and
-- tint; the tint is re-read each time the page shows (tintPerf).
local function performanceBar(art, button)
    local bar = button.MainMenuBarPerformanceBar
    if type(bar) ~= "table" then
        return nil
    end
    local t = art:CreateTexture(nil, "OVERLAY")
    local _, w, h = call(bar, "GetSize")
    if not copyTexture(t, bar, kit.Num(w, 19), kit.Num(h, 39)) then
        t:Hide()
        return nil
    end
    t:SetPoint("BOTTOM", art, "BOTTOM", 0, -2)
    t.source = bar
    kit.Log("PERF copied=1")
    return t
end

local function tintPerf(t)
    local ok, r, g, b = call(t.source, "GetVertexColor")
    if ok and kit.Num(r, nil) and kit.Num(g, nil) and kit.Num(b, nil) then
        t:SetVertexColor(r, g, b)
    end
end

-- The button's resting mouseover glow. While it shows pushed (the Game menu, whenever Settings is open) Blizzard swaps
-- its highlight for the pressed "-Down" art, which sits a pixel off (MainMenuBarMicroButtons.lua, OnMouseDown /
-- UpdateMicroButton): so textureName + "-Mouseover" first, then the live highlight with -Down swapped back.
local function restingGlow(button)
    local name = str(button.textureName)
    local resting = name and (PREFIX .. name .. "-Mouseover")
    if resting and atlasSize(resting) then
        return resting
    end
    local _, highlight = call(button, "GetHighlightTexture")
    local _, glow = call(highlight, "GetAtlas")
    glow = str(glow)
    local swapped = glow and (glow:gsub("%-Down$", "-Mouseover"))
    if swapped and swapped ~= glow and atlasSize(swapped) then
        return swapped
    end
    return glow
end

-- art.icon is the button's own icon, or the fallback when nothing could be read. The debug log says which source
-- each icon came from (ICON button=<frame name> source=normal|textureName|highlight|mouseover|portrait|fallback).
local function buildArt(art, name, button)
    art.background = layer(art, button.Background, "BACKGROUND", 0)
    layer(art, button.Shadow, "BORDER", 0)
    art.portrait = portrait(art, button)
    local glow = restingGlow(button)
    local _, normal = call(button, "GetNormalTexture")
    local source = "normal"
    art.icon = layer(art, normal, "ARTWORK", 1, BUTTON_W, BUTTON_H)
    if not (art.icon or art.portrait) then
        local atlas
        atlas, source = upAtlas(button, glow)
        art.icon = atlas and atlasIcon(art, atlas, normal)
    end
    if art.portrait and not art.icon then
        source = "portrait"
    elseif not art.icon then
        source = "fallback"
        local t = art:CreateTexture(nil, "ARTWORK")
        t:SetTexture(FALLBACK_ICON)
        t:SetSize(BUTTON_W - 8, BUTTON_W - 8)
        t:SetPoint("CENTER")
        art.icon = t
    end
    kit.Log("ICON button=%s source=%s", name, source)
    art.perf = performanceBar(art, button)
    if glow then
        pcall(art.SetHighlightAtlas, art, glow, "BLEND")
    end
end

-- The buttons the client shows, in MicroMenu's layout order (all of them if none reads as shown).
local function layoutList()
    local all, visible = ns.Buttons(), {}
    for i, entry in ipairs(all) do
        entry.order = kit.Num(entry[3].layoutIndex, 1000 + i)
        if shown(entry[3]) then
            visible[#visible + 1] = entry
        end
    end
    local list = #visible > 0 and visible or all
    table.sort(list, function(a, b)
        return a.order < b.order
    end)
    return list
end

-- MicroMenu's own frame art behind the icon strip, where the client shows it.
local function stripArt(strip)
    local menu = _G.MicroMenu
    if type(menu) ~= "table" then
        return
    end
    local bg = strip:CreateTexture(nil, "BACKGROUND", nil, -8)
    if shown(menu.BackgroundArt) and copyTexture(bg, menu.BackgroundArt) then
        bg:ClearAllPoints()
        bg:SetPoint("TOPLEFT", strip, "TOPLEFT", -21, 8)
        bg:SetPoint("BOTTOMRIGHT", strip, "BOTTOMRIGHT", 22, -4)
    else
        bg:Hide()
    end
    local border = strip:CreateTexture(nil, "BACKGROUND", nil, -7)
    if shown(menu.BorderArt) and copyTexture(border, menu.BorderArt) then
        border:ClearAllPoints()
        border:SetPoint("TOPLEFT", strip, "TOPLEFT", -8, 8)
        border:SetPoint("BOTTOMRIGHT", strip, "BOTTOMRIGHT", 8, -8)
    else
        border:Hide()
    end
end

local function buildStrip()
    local UI = kit.UI
    local list = layoutList()
    local holder = CreateFrame("Frame", nil, page)
    holder:SetPoint("TOPLEFT", caption, "BOTTOMLEFT", 8, -10) -- the strip's frame art reaches 8 px left of it
    holder:SetSize(math.max(#list, 1) * PITCH, BOX_H + GAP + BUTTON_H)
    local strip = CreateFrame("Frame", nil, holder)
    strip:SetPoint("BOTTOMLEFT", holder, "BOTTOMLEFT", 0, 0)
    strip:SetSize(math.max(#list, 1) * PITCH, BUTTON_H)
    stripArt(strip)

    local cells = {}
    for i, entry in ipairs(list) do
        local name, label, x = entry[1], entry[2], (i - 1) * PITCH
        local row = UI.Checkbox(holder, {
            label = label,
            tooltip = {},
            rowWidth = 100,
            get = function()
                return not ns.IsHidden(name)
            end,
            set = function(on)
                ns.SetHidden(name, not on)
            end,
        })
        row.label:Hide()
        row.hit:Hide()
        row:SetSize(BOX_W, BOX_H)
        row:SetPoint("TOPLEFT", holder, "TOPLEFT", x + (PITCH - BOX_W) / 2, 0)

        local art = CreateFrame("Button", nil, strip) -- the icon toggles its tickbox too
        art:SetSize(BUTTON_W, BUTTON_H)
        art:SetPoint("BOTTOMLEFT", strip, "BOTTOMLEFT", x, 0)
        buildArt(art, name, entry[3])
        art:SetScript("OnClick", function()
            row.box:Click()
        end)
        UI.Bind(art, label, {})
        cells[#cells + 1] = { name = name, label = label, row = row, art = art }
    end
    ns.cells = cells -- for the tests
end

local function onShow()
    caption:SetText(ns.overridden and "NoDots is on and hides every dot." or "Which notification dots should be shown?")
    if not built then
        built = true -- set before building: a throw records one error and is never retried with half a strip
        buildStrip()
    end
    for _, cell in ipairs(ns.cells or {}) do
        cell.row:Refresh()
        cell.row:SetEnabled(not ns.overridden) -- with NoDots on, the choices are kept but do nothing
        cell.art:SetEnabled(not ns.overridden)
        if cell.art.portrait then
            pcall(SetPortraitTexture, cell.art.portrait, "player")
        end
        if cell.art.perf then
            tintPerf(cell.art.perf)
        end
    end
end

local function build()
    local UI = kit.UI
    page = CreateFrame("Frame", nil, UIParent)
    page:Hide() -- the Settings panel shows it
    ns.page = page -- for the tests

    local title = UI.Heading(page, kit.title)
    pcall(title.SetFontObject, title, "GameFontHighlightHuge")
    title:SetPoint("TOPLEFT", page, "TOPLEFT", PAD, -PAD)

    local note = UI.Note(page, "Untick a button to hide its blue notification dot.", WIDTH - 2 * PAD)
    note:SetPoint("TOPLEFT", title, "BOTTOMLEFT", 0, -10)

    caption = page:CreateFontString(nil, "ARTWORK", "GameFontNormal")
    caption:SetPoint("TOPLEFT", note, "BOTTOMLEFT", 0, -16)

    -- Below the strip (built later, 10 px under the caption, BOX_H + GAP + BUTTON_H tall, frame art 8 px past it).
    local minimap = UI.Checkbox(page, {
        label = "Show minimap button",
        tooltip = "Shift + right-click the button also hides it.",
        rowWidth = WIDTH - 2 * PAD,
        get = kit.MinimapShown,
        set = kit.SetMinimapShown,
    })
    minimap:SetPoint("TOPLEFT", caption, "BOTTOMLEFT", 0, -(10 + BOX_H + GAP + BUTTON_H + 24))
    ns.minimapBox = minimap -- for the tests

    page:HookScript("OnShow", function()
        minimap:Refresh() -- shift + right-click or /nsd minimap may have changed it
        minimap:SetEnabled(kit.minimapError == nil)
    end)
    page:HookScript("OnShow", kit.Safe("options page", onShow))
    UI.RegisterSettings(page, kit.title)
end

kit.OnLoad(function()
    kit.Call("options page", build)
end)

-- SPDX-License-Identifier: GPL-3.0-or-later
-- The options window: one tickbox per micro button, ticked = its dot is hidden. Built on first open, in Talotip's
-- style (ButtonFrameTemplate without portrait or button bar, the Settings panel's tickbox).
local _, ns = ...

local PAD, TOP, PITCH, W = 16, 34, 30, 250
local BOX = { normal = "checkbox-minimal", tick = "checkmark-minimal" }
local f
local rows = {}

local function sound(key)
    local id = SOUNDKIT and SOUNDKIT[key]
    if id and PlaySound then
        pcall(PlaySound, id)
    end
end

-- The Settings panel's tickbox; else its art on a plain CheckButton; else the old Classic box.
local function atlasBox(parent)
    for _, atlas in pairs(BOX) do
        local ok, info = pcall(C_Texture.GetAtlasInfo, atlas)
        if not (ok and info) then
            return nil
        end
    end
    local cb = CreateFrame("CheckButton", nil, parent)
    cb:SetNormalAtlas(BOX.normal)
    cb:SetPushedAtlas(BOX.normal)
    local t = cb:CreateTexture(nil, "ARTWORK")
    t:SetAtlas(BOX.tick)
    t:SetAllPoints(cb)
    cb:SetCheckedTexture(t)
    return cb
end

local function newBox(parent)
    local ok, cb = pcall(CreateFrame, "CheckButton", nil, parent, "SettingsCheckboxTemplate")
    if ok and cb then
        -- its hover scripts belong to a Settings row (an empty tooltip and a row band)
        cb:SetScript("OnEnter", nil)
        cb:SetScript("OnLeave", nil)
        cb:SetSize(30, 29)
        return cb
    end
    local made
    made, cb = pcall(atlasBox, parent)
    if made and cb then
        cb:SetSize(30, 29)
        return cb
    end
    cb = CreateFrame("CheckButton", nil, parent, "UICheckButtonTemplate")
    cb:SetSize(24, 24)
    for _, k in ipairs({ "Text", "text" }) do
        if type(cb[k]) == "table" and cb[k].Hide then
            cb[k]:Hide()
        end
    end
    return cb
end

local function addRow(i, name, text)
    local y = -(TOP + 18 + (i - 1) * PITCH)
    local cb = newBox(f)
    cb:SetPoint("CENTER", f, "TOPLEFT", PAD + 15, y)
    local fs = f:CreateFontString(nil, "ARTWORK", "GameFontHighlight")
    fs:SetPoint("LEFT", f, "TOPLEFT", PAD + 34, y)
    fs:SetText(text)
    cb:SetScript("OnClick", function(self)
        local on = self:GetChecked() and true or false
        sound(on and "IG_MAINMENU_OPTION_CHECKBOX_ON" or "IG_MAINMENU_OPTION_CHECKBOX_OFF")
        ns.SetHidden(name, on)
    end)
    rows[#rows + 1] = { name, cb }
end

local function refresh()
    for _, row in ipairs(rows) do
        row[2]:SetChecked(ns.IsHidden(row[1]))
    end
end

local function build()
    local ok
    ok, f = pcall(CreateFrame, "Frame", "NoDotsCustomOptions", UIParent, "ButtonFrameTemplate")
    if not ok then
        f = CreateFrame("Frame", "NoDotsCustomOptions", UIParent, "BasicFrameTemplateWithInset")
    end
    f:Hide() -- new frames start shown
    if ButtonFrameTemplate_HidePortrait then
        pcall(ButtonFrameTemplate_HidePortrait, f)
    end
    if ButtonFrameTemplate_HideButtonBar then
        pcall(ButtonFrameTemplate_HideButtonBar, f)
    end
    if f.SetTitle then
        f:SetTitle("NoDots")
    elseif f.TitleText then
        f.TitleText:SetText("NoDots")
    end

    local caption = f:CreateFontString(nil, "ARTWORK", "GameFontNormal")
    caption:SetPoint("TOPLEFT", f, "TOPLEFT", PAD, -TOP)
    caption:SetText("Hide the dot on:")
    local buttons = ns.Buttons()
    for i, entry in ipairs(buttons) do
        addRow(i, entry[1], entry[2])
    end
    f:SetSize(W, TOP + 18 + math.max(#buttons, 1) * PITCH + 4)

    f:SetPoint("CENTER", UIParent, "CENTER", 0, 0)
    f:SetFrameStrata("DIALOG")
    f:SetToplevel(true)
    f:SetMovable(true)
    f:SetClampedToScreen(true)
    f:EnableMouse(true)
    f:SetScript("OnShow", function()
        refresh()
        sound("IG_CHARACTER_INFO_TAB")
    end)
    f:SetScript("OnHide", function()
        f:StopMovingOrSizing()
        sound("IG_CHARACTER_INFO_TAB")
    end)
    tinsert(UISpecialFrames, "NoDotsCustomOptions") -- Esc closes it
    -- the template's X calls HideUIPanel, which the client refuses addon code in combat
    if f.CloseButton then
        f.CloseButton:SetScript("OnClick", function()
            f:Hide()
        end)
    end
    -- drag by the title only
    local bar = CreateFrame("Frame", nil, f)
    bar:SetPoint("TOPLEFT", f, "TOPLEFT", 0, 0)
    bar:SetPoint("TOPRIGHT", f, "TOPRIGHT", -28, 0) -- leave the close button alone
    bar:SetHeight(22)
    bar:EnableMouse(true)
    bar:RegisterForDrag("LeftButton")
    bar:SetScript("OnDragStart", function()
        f:StartMoving()
    end)
    bar:SetScript("OnDragStop", function()
        f:StopMovingOrSizing()
    end)
end

function ns.ToggleOptions()
    if not f then
        build()
    end
    f:SetShown(not f:IsShown())
end


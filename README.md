# NoShopDot

A World of Warcraft addon for the Forever client that hides the blue notification dot on the micro menu's Shop button.
Any other button's dot can be hidden too.

![The NoShopDot options: a copy of the micro menu with a tickbox above each button, the Shop's unticked](docs/images/hero.png)

## Use

- Install it and the Shop's dot is gone. Nothing to set up.
- To hide other dots, open the options: Esc > Options > AddOns > NoShopDot, `/nsd` (or `/noshopdot`), or the addon
  compartment. Untick a button to hide its dot; tick it to bring the dot back. Hover a tickbox or icon to see which
  button it is.
- Prefer a minimap button? It's off by default: tick **Show minimap button** in the options, or type
  `/nsd minimap on`. Shift + right-click it to hide it again.
- `/nsd status` shows a report you can copy into a bug report; `/nsd help` lists the commands.

It only hides the dot. The buttons, and whatever the dot was pointing at, work as before, and nothing else on the
micro menu is moved or changed.

## Install

1. Download `NoShopDot-v<version>-forever.zip` from the [latest release](https://github.com/Talotan/NoShopDot/releases/latest).
2. Unpack it into `World of Warcraft\_forever_\Interface\AddOns\`, which gives you a `NoShopDot` folder there.
3. Restart the game.

Made for WoW Forever (`## Interface: 16001`). It has not been tested on Retail or the Classic clients.

## Licence

GPL-3.0-or-later; see `LICENSE`.

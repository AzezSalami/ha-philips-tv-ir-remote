# Philips TV IR Remote

Controls a Philips TV (RC-6 remote codes) through any infrared emitter in Home Assistant.
Adds 47 buttons and a media player. Needs Home Assistant 2026.12 or newer.

## Install
1. Copy `custom_components/philips_tv_ir_remote` into `/config/custom_components/`.
2. Restart Home Assistant.
3. Go to Settings > Devices & services > Add integration > Philips TV IR Remote.
4. Choose your infrared emitter.

## Add the remote to a dashboard

The integration includes a card that looks like a Philips remote, with every button on it.

1. Edit your dashboard and choose **Add card**.
2. Search for **Philips TV IR Remote** and add it.

If the card is not in the list, reload the page (Ctrl+F5) or restart the Home Assistant app.
Hold volume, channel or an arrow to repeat it. If you have more than one TV, choose the TV in the card settings.

The remote is as wide as its section. To make it smaller, edit the card and lower the width on the **Layout** tab.

In YAML, both options can be left out:

    type: custom:philips-tv-ir-remote-card
    title: Living room
    device_id: <device ID>

If you prefer plain Home Assistant buttons, paste `card-generator.txt` into Developer tools > Template, then copy the result into a Manual card.

## Edit the code behind a button

1. Go to **Settings > Devices & services > Philips TV IR Remote** and open its settings (the gear icon).
2. Choose a button, such as **Netflix**.
3. Enter the new code and submit. It works straight away, without a restart.

To find a code, point your TV remote at an infrared receiver and read its log. For `Received RC6: mode=0x0, address=0x00, command=0x76`, the code is `0x76`, the protocol is RC-6 and the address is `0x00`. Only RC-6 mode 0 and RC-5 codes work.

To undo a change, open the same button and turn on **Reset to the original code**. Updates keep your changes.

## Add a button
Add a line to `KEYS` in `custom_components/philips_tv_ir_remote/const.py`, then restart:

    TvKey("youtube", "YouTube", 0x79, "mdi:youtube"),

The new button also appears at the bottom of the remote card.

**Search** and **Multiview** are dimmed on the card because their codes are not known yet. Find them with an infrared receiver as described above, then add these lines with your codes in place of `0x00`. The card then turns them on in their own places.

    TvKey("search", "Search", 0x00, "mdi:magnify"),
    TvKey("multiview", "Multiview", 0x00, "mdi:picture-in-picture-bottom-right-outline"),

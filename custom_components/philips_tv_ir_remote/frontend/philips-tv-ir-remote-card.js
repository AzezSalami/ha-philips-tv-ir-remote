// Dashboard card that looks like a Philips TV remote.
// The integration loads this file by itself. No dashboard resource is needed.

const DOMAIN = "philips_tv_ir_remote";
const CARD_TYPE = "philips-tv-ir-remote-card";

// Keys that repeat while held down, as on a real remote.
const REPEATING = new Set([
  "volume_up", "volume_down", "channel_up", "channel_down",
  "up", "down", "left", "right",
]);
const HOLD_DELAY_MS = 450;
const REPEAT_GAP_MS = 150;

// The layout follows the Philips remote with the Netflix button. Each key has:
//   id: key ID from const.py       label: name for tooltips and screen readers
//   icon or text: what is printed  cls: CSS classes
//   caption: small print next to the key
//   letters: small letters on a number key
// A key without an entity is dimmed. It starts to work once the
// user adds a button with that name in the settings of the integration.
const key = (id, label, icon, more) => ({ id, label, icon, ...more });
const num = (n, letters) => ({
  id: `num_${n}`, label: String(n), text: String(n), letters,
  cls: n && n % 3 === 0 ? "num letters-first" : "num",
});
const LAYOUT = [
  { cls: "power-row", keys: [key("power", "Power", "mdi:power", { cls: "round power" })] },
  { cls: "three", keys: [
    key("stop", "Stop", "mdi:stop"),
    key("pause", "Pause", "mdi:pause"),
    key("record", "Record", "mdi:record", { cls: "record" }),
    key("rewind", "Rewind", "mdi:rewind"),
    key("play", "Play", "mdi:play"),
    key("fast_forward", "Fast forward", "mdi:fast-forward"),
    key("picture_format", "Picture format", "mdi:aspect-ratio"),
    key("search", "Search", "mdi:magnify"),
    key("settings", "Settings", "mdi:cog"),
    key("guide", "TV guide", "mdi:format-list-bulleted", { caption: "TV GUIDE" }),
    key("list", "List", "mdi:menu", { caption: "LIST" }),
    key("source", "Source", "mdi:import", { caption: "SOURCES" }),
  ] },
  { cls: "circles", keys: [
    key("smart_tv", "Smart TV", "mdi:view-grid", { cls: "round smart", caption: "SMART TV" }),
    key("home", "Home", "mdi:home", { cls: "round home" }),
    key("exit", "Exit", null, { cls: "round exit", text: "TV", caption: "EXIT" }),
  ] },
  { cls: "colors", keys: ["Red", "Green", "Yellow", "Blue"].map((name) =>
    key(name.toLowerCase(), name, null, { cls: `color ${name.toLowerCase()}` })
  ) },
  { cls: "pad", keys: [
    key("info", "Info", "mdi:information", { cls: "corner nw", caption: "INFO" }),
    key("options", "Options", "mdi:tune", { cls: "corner ne", caption: "OPTIONS" }),
    key("back", "Back", "mdi:arrow-left", { cls: "corner sw", caption: "BACK" }),
    key("multiview", "Multiview", "mdi:picture-in-picture-bottom-right-outline", { cls: "corner se", caption: "MULTIVIEW" }),
    key("ok", "OK", null, { cls: "ok", text: "OK" }),
  ], diamond: [
    // Quarters of a square that is turned 45 degrees, in grid order.
    key("up", "Up"), key("right", "Right"), key("left", "Left"), key("down", "Down"),
  ] },
  { cls: "middle", keys: [
    key("volume_up", "Volume up", "mdi:plus", { cls: "vol top" }),
    key("volume_down", "Volume down", "mdi:minus", { cls: "vol bottom" }),
    key("netflix", "Netflix", null, { cls: "netflix", text: "NETFLIX" }),
    key("mute", "Mute", "mdi:volume-mute", { cls: "mute" }),
    key("channel_up", "Channel up", "mdi:plus", { cls: "ch top" }),
    key("channel_down", "Channel down", "mdi:minus", { cls: "ch bottom" }),
  ], icons: [["vol", "mdi:volume-high"], ["ch", "mdi:menu"]] },
  { cls: "three numbers", keys: [
    num(1, ". @"), num(2, "ABC"), num(3, "DEF"),
    num(4, "GHI"), num(5, "JKL"), num(6, "MNO"),
    num(7, "PQRS"), num(8, "TUV"), num(9, "WXYZ"),
    key("subtitle", "Subtitle", null, { text: "SUBTITLE" }),
    num(0, "\u2423"),
    key("text", "Text", null, { text: "TEXT" }),
  ] },
];
const KNOWN_KEYS = new Set(
  LAYOUT.flatMap((row) => [...row.keys, ...(row.diamond ?? [])].map(({ id }) => id))
);

// The remote is 250 units wide. "12u" below means 12 units, so that the whole remote
// scales evenly with the card, up to the width of a dashboard section (500px).
const STYLE = `
  :host { display: block; }
  ha-card { background: none; border: none; box-shadow: none; }
  .title { text-align: center; font-size: 1.2em; padding-bottom: 12px; color: var(--primary-text-color); }
  .message { padding: 8px; color: var(--primary-text-color); }
  .wrap { container-type: inline-size; }
  .remote {
    --u: calc(min(100cqw, 500px) / 250);
    position: relative; box-sizing: border-box; width: 250u; margin: 0 auto; padding: 23u 20u 34u;
    border-radius: 42u 42u 52u 52u / 20u 20u 46u 46u;
    background:
      linear-gradient(90deg, rgba(0,0,0,.55), transparent 5%, transparent 95%, rgba(0,0,0,.55)),
      linear-gradient(#5a5b58, #4a4b49 25%, #323434 52%, #151819 78%, #060809);
    box-shadow: 0 8u 20u rgba(0,0,0,.45), inset 0 1u 1u rgba(255,255,255,.3);
    color: #dfe1e1; font-family: Arial, Helvetica, sans-serif;
    user-select: none; -webkit-user-select: none;
  }
  .led {
    position: absolute; top: 7u; left: 50%; width: 6u; height: 6u; margin-left: -3u;
    border-radius: 50%; background: transparent; transition: background .25s, box-shadow .25s;
  }
  .led.on { background: #ff3b30; box-shadow: 0 0 9u 3u rgba(255,59,48,.8); transition: none; }
  button {
    position: relative; box-sizing: border-box; min-width: 0; height: 26u; margin: 0; padding: 0;
    display: flex; align-items: center; justify-content: center; gap: 4u;
    border: 0; border-radius: 8u;
    background: linear-gradient(#15181a, #0a0c0d); color: inherit;
    box-shadow: 0 0 0 1u rgba(0,0,0,.45), 0 1u 0 1u rgba(255,255,255,.1), inset 0 1u 0 rgba(255,255,255,.12);
    font: 10u Arial, Helvetica, sans-serif; cursor: pointer;
    touch-action: manipulation; -webkit-touch-callout: none; -webkit-tap-highlight-color: transparent;
    --mdc-icon-size: 19u;
  }
  ha-icon { pointer-events: none; display: flex; }
  button:hover:not(:disabled) { filter: brightness(1.3); }
  button:active:not(:disabled) { filter: brightness(.7); }
  button:focus-visible { outline: 2px solid #6db3ff; outline-offset: 1px; }
  button:disabled { cursor: not-allowed; }
  button:disabled > * { opacity: .3; }
  button[data-caption]::after {
    content: attr(data-caption); position: absolute; top: calc(100% + 2u); left: 50%; transform: translateX(-50%);
    color: #a3a6a6; font-size: 8u; line-height: 9u; white-space: nowrap; pointer-events: none;
  }
  .round { border-radius: 50%; }
  .three { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12u 7u; }
  .power-row { display: flex; justify-content: center; margin-bottom: 25u; }
  .power { width: 44u; height: 44u; color: #e8474f; --mdc-icon-size: 24u; }
  .record { color: #e8474f; }
  .circles { display: flex; justify-content: space-between; align-items: center; margin: 12u 9u 0; }
  .circles button { width: 46u; height: 46u; }
  .circles .home { width: 64u; height: 64u; --mdc-icon-size: 38u; }
  .smart { --mdc-icon-size: 23u; }
  .smart ha-icon { transform: rotate(12deg); }
  .exit span { padding: 1u 4u; border-radius: 3u; background: #dfe1e1; color: #0d0f10; font-size: 11u; font-weight: 700; }
  .colors { display: grid; grid-template-columns: repeat(4, 1fr); gap: 6u; margin-top: 15u; }
  .color { height: 28u; }
  .color span { width: 29u; height: 5u; border-radius: 3u; background: currentColor; }
  .red { color: #e2455a; } .green { color: #5cc46a; } .yellow { color: #e6c229; } .blue { color: #4aa8e0; }
  .pad { position: relative; height: 210u; margin-top: 17u; border-radius: 26u; background: linear-gradient(#15181a, #0a0c0d); box-shadow: 0 0 0 1u rgba(0,0,0,.5), 0 0 0 2u rgba(255,255,255,.08); }
  .pad button { position: absolute; background: none; box-shadow: none; }
  .pad .corner { width: 54u; height: 54u; --mdc-icon-size: 21u; }
  .pad .nw { top: 0; left: 4u; } .pad .ne { top: 0; right: 4u; }
  .pad .sw { bottom: 0; left: 4u; } .pad .se { bottom: 0; right: 4u; }
  .pad .nw::after, .pad .ne::after { top: -12u; }
  .diamond {
    position: absolute; top: 35u; left: 35u; width: 140u; height: 140u; transform: rotate(45deg);
    display: grid; grid-template-columns: 1fr 1fr; overflow: hidden; border-radius: 30u; background: #55585a;
  }
  .pad .diamond button { position: relative; height: 70u; border-radius: 0; background: #55585a; }
  .pad .diamond button:focus-visible { outline: none; background: #2f5f94; }
  .diamond span { position: absolute; width: 4u; height: 4u; border-radius: 50%; background: #dfe1e1; }
  .diamond [data-key=up] span { top: 18u; left: 18u; }
  .diamond [data-key=right] span { top: 18u; right: 18u; }
  .diamond [data-key=left] span { bottom: 18u; left: 18u; }
  .diamond [data-key=down] span { bottom: 18u; right: 18u; }
  .pad .ok { z-index: 1; top: 71u; left: 71u; width: 68u; height: 68u; border-radius: 50%; background: #55585a; box-shadow: 0 0 0 1.5u #2b2e30; font-size: 15u; }
  .middle { display: grid; grid-template-columns: 36u 1fr 36u; grid-template-rows: 38u 32u 38u; column-gap: 16u; margin: 18u 14u 0; }
  .middle .top { grid-row: 1; height: 100%; border-radius: 9u 9u 0 0; background: #101314; box-shadow: none; }
  .middle .bottom { grid-row: 3; height: 100%; border-radius: 0 0 9u 9u; background: #0c0e0f; box-shadow: none; }
  .middle .vol { grid-column: 1; } .middle .ch { grid-column: 3; }
  .middle div { grid-row: 2; display: flex; align-items: center; justify-content: center; background: #0e1112; --mdc-icon-size: 20u; }
  .middle .netflix, .middle .mute { grid-column: 2; height: 33u; }
  .middle .netflix { grid-row: 1 / 3; margin-top: 8u; background: #f4f4f4; color: #d81f26; font: 700 18u "Arial Narrow", Impact, Arial, sans-serif; }
  .middle .netflix span { transform: scaleX(.88); }
  .middle .mute { grid-row: 2 / 4; align-self: end; margin-bottom: 6u; --mdc-icon-size: 23u; }
  .numbers { margin-top: 18u; }
  .num b { font-size: 15u; }
  .num span { font-size: 9.5u; }
  .letters-first { flex-direction: row-reverse; }
  .extra { margin-top: 12u; }
  .extra button { overflow: hidden; }
  .logo { padding-top: 26u; text-align: center; font-size: 20u; font-weight: 700; color: #b9bcbc; }
`.replace(/(-?[\d.]+)u\b/g, "calc($1 * var(--u))");

const element = (tag, className, text) => {
  const el = document.createElement(tag);
  if (className) el.className = className;
  if (text !== undefined) el.textContent = text;
  return el;
};

const haIcon = (icon) => {
  const el = element("ha-icon");
  el.setAttribute("icon", icon);
  return el;
};

class PhilipsTvIrRemoteCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._buttons = new Map();
  }

  static getStubConfig() {
    return {};
  }

  static getConfigForm() {
    return {
      schema: [
        { name: "device_id", selector: { device: { integration: DOMAIN } } },
        { name: "title", selector: { text: {} } },
      ],
      computeLabel: (schema) =>
        schema.name === "device_id" ? "TV (the first one if empty)" : "Title",
    };
  }

  setConfig(config) {
    if (!config) throw new Error("Invalid configuration");
    this._config = config;
    this._signature = undefined;
    if (this._hass) this._update();
  }

  set hass(hass) {
    this._hass = hass;
    if (this._config) this._update();
  }

  getCardSize() {
    return 40;
  }

  getGridOptions() {
    return { columns: 12, min_columns: 4, rows: "auto" };
  }

  disconnectedCallback() {
    this._stopHold();
  }

  // Map key IDs to entity IDs. This uses the translation key that the integration
  // sets, so it still works after the user renames an entity.
  _findEntities() {
    const all = Object.values(this._hass.entities ?? {}).filter(
      (e) =>
        e.platform === DOMAIN && e.translation_key && e.entity_id.startsWith("button.")
    );
    const deviceId = this._config.device_id || all[0]?.device_id;
    return Object.fromEntries(
      all
        .filter((e) => e.device_id === deviceId)
        .map((e) => [e.translation_key, e.entity_id])
    );
  }

  _update() {
    if (this._hass.entities !== this._lastEntities || this._signature === undefined) {
      this._lastEntities = this._hass.entities;
      const entities = this._findEntities();
      const signature = JSON.stringify(entities);
      if (signature !== this._signature) {
        this._signature = signature;
        this._entities = entities;
        this._render();
      }
    }
    for (const [id, button] of this._buttons) {
      const state = this._hass.states[this._entities[id]];
      button.disabled = !state || state.state === "unavailable";
    }
  }

  _render() {
    this._stopHold();
    this._buttons.clear();
    const card = element("ha-card");
    if (this._config.title) card.append(element("div", "title", this._config.title));

    if (Object.keys(this._entities).length === 0) {
      card.append(
        element("div", "message", "No buttons found. Set up the Philips TV IR Remote integration first.")
      );
    } else {
      card.append(this._renderRemote());
    }
    this.shadowRoot.replaceChildren(element("style", "", STYLE), card);
  }

  _renderRemote() {
    const remote = element("div", "remote");
    this._led = element("div", "led");
    remote.append(this._led);

    for (const { cls, keys, diamond, icons } of LAYOUT) {
      const row = element("div", cls);
      row.append(...keys.map((k) => this._renderKey(k)));
      if (diamond) {
        const box = element("div", "diamond");
        box.append(...diamond.map((k) => this._renderKey(k)));
        row.append(box);
      }
      for (const [iconCls, icon] of icons ?? []) {
        const box = element("div", iconCls);
        box.append(haIcon(icon));
        row.append(box);
      }
      remote.append(row);
    }

    // Keys that are not on the real remote, such as those the user added.
    const extra = Object.keys(this._entities).filter((id) => !KNOWN_KEYS.has(id));
    if (extra.length) {
      const row = element("div", "three extra");
      row.append(
        ...extra.map((id) => {
          const label =
            this._hass.entities[this._entities[id]]?.name || id.replaceAll("_", " ");
          return this._renderKey({ id, label, text: label });
        })
      );
      remote.append(row);
    }

    remote.append(element("div", "logo", "PHILIPS"));
    const wrap = element("div", "wrap");
    wrap.append(remote);
    return wrap;
  }

  _renderKey({ id, label, icon, text, letters, cls, caption }) {
    const button = element("button", cls);
    if (icon) button.append(haIcon(icon));
    else if (letters) button.append(element("b", "", text), element("span", "", letters));
    else button.append(element("span", "", text));
    if (caption) button.dataset.caption = caption;
    button.type = "button";
    button.dataset.key = id;
    button.title = label;
    button.setAttribute("aria-label", label);

    let held = false;
    button.addEventListener("click", (ev) => {
      // The click that ends a hold was already sent. Keyboard clicks have detail 0.
      if (!held || ev.detail === 0) this._press(id);
      held = false;
    });
    button.addEventListener("contextmenu", (ev) => ev.preventDefault());
    if (REPEATING.has(id)) {
      button.addEventListener("pointerdown", (ev) => {
        if (ev.button !== 0) return;
        held = false;
        this._startHold(id, () => (held = true));
      });
      for (const type of ["pointerup", "pointerleave", "pointercancel"]) {
        button.addEventListener(type, () => this._stopHold());
      }
    }
    this._buttons.set(id, button);
    return button;
  }

  _startHold(id, onHeld) {
    this._stopHold();
    const hold = {};
    this._hold = hold;
    // Wait for each press to be sent before the next one, so that presses never
    // queue up and continue after the finger is lifted.
    const repeat = async () => {
      onHeld();
      const sent = await this._press(id);
      if (sent && this._hold === hold) hold.timer = setTimeout(repeat, REPEAT_GAP_MS);
    };
    hold.timer = setTimeout(repeat, HOLD_DELAY_MS);
  }

  _stopHold() {
    clearTimeout(this._hold?.timer);
    this._hold = undefined;
  }

  async _press(id) {
    this._led.classList.add("on");
    clearTimeout(this._ledTimer);
    this._ledTimer = setTimeout(() => this._led.classList.remove("on"), 150);
    this.dispatchEvent(
      new CustomEvent("haptic", { detail: "light", bubbles: true, composed: true })
    );
    try {
      await this._hass.callService("button", "press", {}, { entity_id: this._entities[id] });
      return true;
    } catch (err) {
      // Home Assistant already shows the error to the user.
      console.error(`${CARD_TYPE}: could not send ${id}`, err);
      return false;
    }
  }
}

if (!customElements.get(CARD_TYPE)) {
  customElements.define(CARD_TYPE, PhilipsTvIrRemoteCard);
  window.customCards = window.customCards || [];
  window.customCards.push({
    type: CARD_TYPE,
    name: "Philips TV IR Remote",
    description: "A remote control with every button of your Philips TV.",
    preview: true,
  });
}

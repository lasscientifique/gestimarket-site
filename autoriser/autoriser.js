// GestiMarket — page d'accord de l'assistant IA (0.41) : https://gestimarket.shop/autoriser/?authorization_id=…
//
// Supabase Auth (serveur OAuth 2.1) envoie ici la propriétaire quand Claude, ChatGPT… demandent à lire sa boutique.
// 1. Connexion avec le compte GestiMarket (e-mail ou numéro WhatsApp + mot de passe, ou code reçu sur WhatsApp).
// 2. Détails de la demande : GET /auth/v1/oauth/authorizations/{id} (ou renvoi direct si déjà accordée).
// 3. « Autoriser » / « Refuser » : POST …/consent { action } → retour vers l'assistant (redirect_url).
// Session gardée dans l'onglet seulement (sessionStorage), effacée au retour vers l'assistant. Sans bibliothèque externe.
"use strict";

(() => {
  // Jamais dans un cadre : un site tiers ne doit pas pouvoir faire cliquer « Autoriser » à l'insu de la personne.
  if (window.top !== window.self) {
    try {
      window.top.location = window.self.location.href;
    } catch {
      // cadre d'une autre origine : la page reste cachée
    }
    return;
  }
  document.documentElement.classList.add("visible");

  const SB = "https://wpuchfnyuyujdflbmqpn.supabase.co";
  const KEY = "sb_publishable_cbsxEz9jKifmGN8ahIIYcg_M14lFLv3"; // clé publique (la même que l'application)
  const STORE = "gm-autoriser";
  const params = new URLSearchParams(location.search);
  const authId = (params.get("authorization_id") || "").trim();
  const en = (params.get("lang") || navigator.language || "fr").toLowerCase().startsWith("en");
  document.documentElement.lang = en ? "en" : "fr";

  const T = en ? {
    title: "Connect GestiMarket to your AI assistant",
    noId: "This page opens from your AI assistant (Claude, ChatGPT…) when you add the GestiMarket connector.",
    guide: "How to set it up",
    guideUrl: "/en/ai-assistant/",
    signin: "Sign in with the shop's GestiMarket account.",
    login: "E-mail or WhatsApp number",
    password: "Password",
    signinBtn: "Sign in",
    codeLink: "No password? Get a code on WhatsApp",
    codeNeedsPhone: "The WhatsApp code needs the account's number: type it instead of the e-mail.",
    codeSent: "Code sent on WhatsApp to {0}.",
    code: "Code received (6 digits)",
    verifyBtn: "Confirm the code",
    back: "Back",
    asks: "{0} asks to read your GestiMarket shop",
    yourAssistant: "Your assistant",
    account: "Account: {0}",
    shops: "Shops of this account: {0}",
    noShop: "No shop on this account: the assistant will have nothing to read. Sign in with the account that owns the shop.",
    f1: "It reads only what you allowed in GestiMarket (Settings → Network & mobile → AI assistant).",
    f2: "It cannot sell, change or delete anything.",
    f3: "It never sees your customers' phone numbers or addresses.",
    f4: "You can cut access at any time: untick the box in GestiMarket and save.",
    back_to: "You will then go back to {0}.",
    allow: "Allow",
    deny: "Deny",
    other: "Use another account",
    privacy: "Privacy policy",
    privacyUrl: "/en/privacy/",
    other_lang: "Français",
    wait: "Please wait…",
    network: "Cannot reach the GestiMarket account: check the Internet connection and try again.",
    wrong: "Wrong e-mail, number or password.",
    wrongCode: "Wrong or expired code.",
    noAccount: "No account with this WhatsApp number.",
    phoneInvalid: "Invalid WhatsApp number: type it with the country code (e.g. +223 70 00 00 00).",
    emailInvalid: "Invalid e-mail address.",
    expired: "This request has expired or was already used: start the connection again from your assistant.",
    tooMany: "Too many tries: wait a few minutes, then try again.",
    done: "Done: going back to your assistant…",
  } : {
    title: "Relier GestiMarket à votre assistant IA",
    noId: "Cette page s'ouvre depuis votre assistant IA (Claude, ChatGPT…), quand vous ajoutez le connecteur GestiMarket.",
    guide: "Mode d'emploi",
    guideUrl: "/assistant-ia/",
    signin: "Connectez-vous avec le compte GestiMarket de la boutique.",
    login: "E-mail ou numéro WhatsApp",
    password: "Mot de passe",
    signinBtn: "Se connecter",
    codeLink: "Pas de mot de passe ? Recevoir un code sur WhatsApp",
    codeNeedsPhone: "Le code sur WhatsApp demande le numéro du compte : tapez-le à la place de l'e-mail.",
    codeSent: "Code envoyé sur WhatsApp au {0}.",
    code: "Code reçu (6 chiffres)",
    verifyBtn: "Valider le code",
    back: "Retour",
    asks: "{0} demande à lire votre boutique GestiMarket",
    yourAssistant: "Votre assistant",
    account: "Compte : {0}",
    shops: "Boutiques de ce compte : {0}",
    noShop: "Aucune boutique sur ce compte : l'assistant n'aura rien à lire. Connectez-vous avec le compte propriétaire de la boutique.",
    f1: "Il lit seulement ce que vous avez autorisé dans GestiMarket (Paramètres → Réseau & mobile → Assistant IA).",
    f2: "Il ne peut rien vendre, rien modifier, rien effacer.",
    f3: "Il ne voit jamais le téléphone ni l'adresse de vos clients.",
    f4: "Vous pouvez couper l'accès à tout moment : décochez la case dans GestiMarket et enregistrez.",
    back_to: "Vous reviendrez ensuite sur {0}.",
    allow: "Autoriser",
    deny: "Refuser",
    other: "Changer de compte",
    privacy: "Données personnelles",
    privacyUrl: "/confidentialite/",
    other_lang: "English",
    wait: "Un instant…",
    network: "Impossible de joindre le compte GestiMarket : vérifiez Internet et réessayez.",
    wrong: "E-mail, numéro ou mot de passe incorrect.",
    wrongCode: "Code faux ou expiré.",
    noAccount: "Aucun compte avec ce numéro WhatsApp.",
    phoneInvalid: "Numéro WhatsApp invalide : tapez-le avec l'indicatif du pays (ex. +223 70 00 00 00).",
    emailInvalid: "Adresse e-mail invalide.",
    expired: "Cette demande a expiré ou a déjà servi : relancez la connexion depuis votre assistant.",
    tooMany: "Trop d'essais : attendez quelques minutes, puis réessayez.",
    done: "C'est fait : retour vers votre assistant…",
  };
  const fmt = (s, ...a) => s.replace(/\{(\d)\}/g, (_, i) => a[Number(i)] ?? "");

  // ───────────── affichage (textContent seulement : rien venant du réseau n'est lu comme du HTML) ─────────────
  const app = document.getElementById("app");
  function h(tag, attrs, ...children) {
    const el = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (k === "on") for (const [ev, fn] of Object.entries(v)) el.addEventListener(ev, fn);
      else if (v !== false && v != null) el.setAttribute(k, v === true ? "" : String(v));
    }
    for (const c of children.flat()) if (c != null && c !== false) el.append(c instanceof Node ? c : String(c));
    return el;
  }
  function show(...nodes) {
    const other = new URLSearchParams(location.search);
    other.set("lang", en ? "fr" : "en");
    app.replaceChildren(
      h("a", { class: "lang", href: "?" + other.toString(), lang: en ? "fr" : "en" }, T.other_lang),
      h("h1", {}, T.title),
      ...nodes,
      h("p", { class: "small" }, h("a", { href: T.guideUrl }, T.guide), " · ", h("a", { href: T.privacyUrl }, T.privacy)),
    );
  }
  const errorBox = () => h("p", { class: "msg msg-warn", role: "alert", hidden: true });
  function fail(box, message) {
    box.textContent = message;
    box.hidden = false;
  }
  function busy(button, on) {
    button.disabled = on;
    if (on) {
      button.dataset.label = button.textContent;
      button.textContent = T.wait;
    } else if (button.dataset.label) {
      button.textContent = button.dataset.label;
    }
  }

  // ───────────── Supabase Auth ─────────────
  async function api(path, { method = "GET", token, body } = {}) {
    const headers = { apikey: KEY, "X-Supabase-Api-Version": "2024-01-01" };
    if (token) headers.Authorization = "Bearer " + token;
    if (body) headers["Content-Type"] = "application/json";
    let r;
    try {
      r = await fetch(SB + path, { method, headers, body: body ? JSON.stringify(body) : undefined });
    } catch {
      throw Object.assign(new Error(T.network), { status: 0 });
    }
    const data = await r.json().catch(() => ({}));
    if (!r.ok) {
      const e = new Error(data.msg || data.message || data.error_description || data.error || "HTTP " + r.status);
      e.status = r.status;
      e.code = data.error_code || data.code || data.error || "";
      throw e;
    }
    return data;
  }

  function validPhone(s) {
    const t = s.replace(/[\s\-.()]/g, "");
    let intl = false;
    let d = t;
    if (t.startsWith("+")) [intl, d] = [true, t.slice(1)];
    else if (t.startsWith("00")) [intl, d] = [true, t.slice(2)];
    if (!/^\d+$/.test(d)) return null;
    const full = intl || d.length >= 11 ? d : d.length === 8 ? "223" + d : null;
    if (!full || full.length < 8 || full.length > 15 || full.startsWith("0")) return null;
    return "+" + full;
  }
  /** { email } ou { phone }, ou un message d'erreur. */
  function parseLogin(s) {
    const v = s.trim();
    if (v.includes("@")) return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v) ? { email: v.toLowerCase() } : T.emailInvalid;
    const phone = validPhone(v);
    return phone ? { phone } : T.phoneInvalid;
  }
  function authMessage(e, codeStep) {
    if (e.status === 0) return T.network;
    if (e.status === 429 || e.code === "over_request_rate_limit" || e.code === "over_sms_send_rate_limit") return T.tooMany;
    if (codeStep) return e.code === "otp_disabled" || e.code === "user_not_found" ? T.noAccount : T.wrongCode;
    if (e.code === "invalid_credentials" || e.status === 400) return T.wrong;
    return e.message || T.network;
  }

  function save(session, label) {
    const s = {
      access_token: session.access_token,
      refresh_token: session.refresh_token,
      expires_at: Math.floor(Date.now() / 1000) + Number(session.expires_in || 3600),
      label,
    };
    sessionStorage.setItem(STORE, JSON.stringify(s));
    return s;
  }
  async function loadSession() {
    let s;
    try {
      s = JSON.parse(sessionStorage.getItem(STORE) || "null");
    } catch {
      s = null;
    }
    if (!s || !s.access_token) return null;
    if (s.expires_at - 60 > Date.now() / 1000) return s;
    try {
      const fresh = await api("/auth/v1/token?grant_type=refresh_token", { method: "POST", body: { refresh_token: s.refresh_token } });
      return save(fresh, s.label);
    } catch {
      sessionStorage.removeItem(STORE);
      return null;
    }
  }
  function go(url) {
    sessionStorage.removeItem(STORE);
    show(h("p", { class: "msg msg-ok" }, T.done));
    location.assign(url);
  }

  // ───────────── étapes ─────────────
  function signinForm(prefill = "") {
    const box = errorBox();
    const login = h("input", { name: "login", autocomplete: "username", required: true, value: prefill, inputmode: "email" });
    const password = h("input", { name: "password", type: "password", autocomplete: "current-password" });
    const submit = h("button", { class: "btn btn-green", type: "submit" }, T.signinBtn);
    const form = h("form", { class: "form", on: { submit: async (ev) => {
      ev.preventDefault();
      box.hidden = true;
      const who = parseLogin(login.value);
      if (typeof who === "string") return fail(box, who);
      if (!password.value) return password.focus();
      busy(submit, true);
      try {
        const session = await api("/auth/v1/token?grant_type=password", { method: "POST", body: { ...who, password: password.value } });
        consent(save(session, who.email || who.phone));
      } catch (e) {
        busy(submit, false);
        fail(box, authMessage(e, false));
      }
    } } },
    h("label", {}, T.login, login), h("label", {}, T.password, password), box, h("div", { class: "btns" }, submit));
    const code = h("button", { class: "linkbtn", type: "button", on: { click: async () => {
      box.hidden = true;
      const who = parseLogin(login.value);
      if (typeof who === "string") return fail(box, who);
      if (!who.phone) return fail(box, T.codeNeedsPhone);
      busy(code, true);
      try {
        await api("/auth/v1/otp", { method: "POST", body: { phone: who.phone, create_user: false } });
        codeForm(who.phone);
      } catch (e) {
        busy(code, false);
        fail(box, authMessage(e, true));
      }
    } } }, T.codeLink);
    show(h("p", { class: "muted" }, T.signin), form, h("p", {}, code));
    login.focus();
  }

  function codeForm(phone) {
    const box = errorBox();
    const input = h("input", { name: "code", inputmode: "numeric", autocomplete: "one-time-code", maxlength: "8", required: true });
    const submit = h("button", { class: "btn btn-green", type: "submit" }, T.verifyBtn);
    const form = h("form", { class: "form", on: { submit: async (ev) => {
      ev.preventDefault();
      box.hidden = true;
      const token = input.value.replace(/\D/g, "");
      if (token.length < 6) return input.focus();
      busy(submit, true);
      try {
        const session = await api("/auth/v1/verify", { method: "POST", body: { type: "sms", phone, token } });
        consent(save(session, phone));
      } catch (e) {
        busy(submit, false);
        fail(box, authMessage(e, true));
      }
    } } },
    h("label", {}, T.code, input), box,
    h("div", { class: "btns" }, submit, h("button", { class: "btn btn-light", type: "button", on: { click: () => signinForm(phone) } }, T.back)));
    show(h("p", { class: "msg msg-ok" }, fmt(T.codeSent, phone)), form);
    input.focus();
  }

  async function consent(session) {
    show(h("div", { class: "spinner", role: "status", "aria-label": T.wait }));
    let details;
    try {
      details = await api("/auth/v1/oauth/authorizations/" + encodeURIComponent(authId), { token: session.access_token });
    } catch (e) {
      if (e.status === 401 || e.status === 403) {
        sessionStorage.removeItem(STORE);
        return signinForm(session.label || "");
      }
      return show(h("p", { class: "msg msg-warn", role: "alert" }, e.status === 0 ? T.network : T.expired));
    }
    if (details.redirect_url && !details.authorization_id) return go(details.redirect_url); // déjà accordée

    let shops = null;
    try {
      const list = await api("/rest/v1/rpc/gm_my_stores", { method: "POST", token: session.access_token, body: {} });
      shops = (Array.isArray(list) ? list : []).map((s) => (s && (s.name || s.code)) || "").filter(Boolean);
    } catch {
      shops = null; // la liste est une aide : son absence n'empêche pas l'accord
    }
    let host = "";
    try {
      host = new URL(details.redirect_uri).host;
    } catch {
      host = "";
    }
    const client = (details.client && details.client.name) || T.yourAssistant;
    const box = errorBox();
    const decide = (action, button) => async () => {
      box.hidden = true;
      busy(button, true);
      try {
        const r = await api("/auth/v1/oauth/authorizations/" + encodeURIComponent(authId) + "/consent",
          { method: "POST", token: session.access_token, body: { action } });
        go(r.redirect_url);
      } catch (e) {
        busy(button, false);
        fail(box, e.status === 0 ? T.network : T.expired);
      }
    };
    const allow = h("button", { class: "btn btn-green", type: "button" }, T.allow);
    const deny = h("button", { class: "btn btn-light", type: "button" }, T.deny);
    allow.addEventListener("click", decide("approve", allow));
    deny.addEventListener("click", decide("deny", deny));
    show(
      h("h2", {}, fmt(T.asks, client)),
      h("p", { class: "muted" }, fmt(T.account, (details.user && details.user.email) || session.label || "")),
      shops === null ? null : shops.length
        ? h("p", {}, fmt(T.shops, shops.join(", ")))
        : h("p", { class: "msg msg-warn" }, T.noShop),
      h("ul", { class: "facts" }, h("li", {}, T.f1), h("li", {}, T.f2), h("li", {}, T.f3), h("li", {}, T.f4)),
      host ? h("p", { class: "small" }, fmt(T.back_to, host)) : null,
      box,
      h("div", { class: "btns" }, allow, deny),
      h("p", {}, h("button", { class: "linkbtn", type: "button", on: { click: () => {
        sessionStorage.removeItem(STORE);
        signinForm("");
      } } }, T.other)),
    );
    allow.focus();
  }

  // ───────────── départ ─────────────
  if (!authId) {
    show(h("p", { class: "msg msg-warn" }, T.noId));
    return;
  }
  loadSession().then((s) => (s ? consent(s) : signinForm()));
})();

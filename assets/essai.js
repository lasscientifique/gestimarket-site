// GestiMarket — demande d'essai gratuit et questionnaire : https://gestimarket.shop/essai/ (et /en/trial/).
//
// La page est écrite par outils/generer_site.py (contenu : outils/essai.py). Ce script :
// 1. montre le formulaire en 4 étapes, avec seulement les questions du métier coché ;
// 2. garde les réponses sur l'appareil pendant la saisie (localStorage), effacées après l'envoi ;
// 3. envoie la demande à la base d'Eden Dev (fonction gm_essai_envoyer, clé publique seulement) ;
// 4. affiche le numéro de la demande et un récapitulatif à imprimer ou à enregistrer en PDF.
// La fiche envoyée garde les libellés français (data-fr, value) : la Console Eden Dev la lit toujours en français.
// Sans bibliothèque externe.
"use strict";

(() => {
  const SB = "https://wpuchfnyuyujdflbmqpn.supabase.co";
  const KEY = "sb_publishable_cbsxEz9jKifmGN8ahIIYcg_M14lFLv3"; // clé publique (la même que l'application)
  const STORE = "gm-essai-v1";
  const ETAPES = 4;

  const form = document.getElementById("essai");
  if (!form) return;
  const fin = document.getElementById("essai-fin");
  const progression = document.querySelector(".progression");
  const M = JSON.parse(form.dataset.messages || "{}");
  const langue = form.dataset.langue === "en" ? "en" : "fr";
  const globalMsg = form.querySelector(".msg.global");
  const btn = (a) => form.querySelector(`[data-action="${a}"]`);
  const t0 = Date.now();
  let etape = 1;
  let envoi = false;

  form.hidden = false;

  // ───────────── champs « Autre : … » et questions du métier ─────────────
  function majAutres() {
    form.querySelectorAll("input[data-autre]").forEach((c) => {
      const champ = form.querySelector(`input.autre[name="${c.name}__autre"]`);
      if (champ) champ.hidden = !c.checked;
    });
  }

  function majMetiers() {
    const blocs = new Set([...form.querySelectorAll('input[name="types"]:checked')].map((c) => c.dataset.bloc).filter(Boolean));
    let un = false;
    form.querySelectorAll(".bloc.metier").forEach((b) => {
      b.hidden = !blocs.has(b.dataset.bloc);
      un = un || !b.hidden;
    });
    const aucun = form.querySelector(".metier-aucun");
    if (aucun) aucun.hidden = un;
  }

  // ───────────── brouillon gardé sur l'appareil ─────────────
  // Jamais les cases d'accord ni la signature : l'accord se donne au moment de l'envoi.
  const horsBrouillon = (n) => !n || n === "gm_site_web" || n === "signature" || n.startsWith("accord_");

  function lireForm() {
    const v = {};
    form.querySelectorAll("input, textarea").forEach((c) => {
      if (horsBrouillon(c.name)) return;
      if (c.type === "checkbox" || c.type === "radio") {
        if (!c.checked) return;
        if (c.type === "checkbox") (v[c.name] = v[c.name] || []).push(c.value);
        else v[c.name] = c.value;
      } else if (c.value) {
        v[c.name] = c.value;
      }
    });
    return v;
  }

  function garder() {
    try {
      localStorage.setItem(STORE, JSON.stringify({ v: lireForm(), at: Date.now() }));
    } catch {
      /* stockage indisponible : pas de brouillon */
    }
  }

  function reprendre() {
    let d = null;
    try {
      d = JSON.parse(localStorage.getItem(STORE) || "null");
    } catch {
      d = null;
    }
    if (!d || !d.v || Date.now() - (d.at || 0) > 30 * 86400000) return;
    form.querySelectorAll("input, textarea").forEach((c) => {
      const x = d.v[c.name];
      if (x === undefined || horsBrouillon(c.name)) return;
      if (c.type === "checkbox") c.checked = Array.isArray(x) && x.includes(c.value);
      else if (c.type === "radio") c.checked = x === c.value;
      else c.value = String(x);
    });
  }

  function effacerBrouillon() {
    try {
      localStorage.removeItem(STORE);
    } catch {
      /* rien à effacer */
    }
  }

  // ───────────── étapes ─────────────
  function montrer(n, focus) {
    etape = n;
    form.querySelectorAll(".etape").forEach((s) => (s.hidden = Number(s.dataset.etape) !== n));
    progression?.querySelectorAll("li").forEach((li) => {
      const k = Number(li.dataset.etape);
      li.classList.toggle("fait", k < n);
      if (k === n) li.setAttribute("aria-current", "step");
      else li.removeAttribute("aria-current");
    });
    btn("retour").hidden = n === 1;
    btn("suivant").hidden = n === ETAPES;
    btn("envoyer").hidden = n !== ETAPES;
    globalMsg.hidden = true;
    if (focus) {
      const h = form.querySelector(`.etape[data-etape="${n}"] h2`);
      (progression || h)?.scrollIntoView({ behavior: "smooth", block: "start" });
      h?.focus({ preventScroll: true });
    }
  }

  function erreur(q, texte) {
    const p = q.querySelector(".err");
    if (p) {
      p.textContent = texte;
      p.hidden = !texte;
    }
    q.classList.toggle("invalide", !!texte);
  }

  const chiffres = (s) => (s || "").replace(/\D/g, "");

  /** Vrai si l'étape est bien remplie ; sinon montre les erreurs et va au premier champ faux. */
  function valider(n) {
    const s = form.querySelector(`.etape[data-etape="${n}"]`);
    let premier = null;
    const faux = (q, texte) => {
      erreur(q, texte);
      if (!premier) premier = q;
    };
    s.querySelectorAll(".q").forEach((q) => erreur(q, ""));
    s.querySelectorAll(".q[data-req]").forEach((q) => {
      if (q.closest("[hidden]")) return;
      if (q.dataset.kind) {
        if (!q.querySelector("input:checked")) faux(q, q.dataset.id === "types" ? M.types : M.champs);
      } else {
        const c = q.querySelector("input, textarea");
        if (c && c.value.trim().length < 2) faux(q, M.champs);
      }
    });
    const wa = s.querySelector('.q[data-id="whatsapp"]');
    if (wa && !wa.classList.contains("invalide")) {
      const n8 = chiffres(wa.querySelector("input").value).length;
      if (n8 < 8 || n8 > 15) faux(wa, M.telephone);
    }
    const mail = s.querySelector('.q[data-id="email"]');
    if (mail) {
      const v = mail.querySelector("input").value.trim();
      if (v && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v)) faux(mail, M.email);
    }
    if (n === ETAPES) {
      const acc = s.querySelector(".accords");
      const ok = [...acc.querySelectorAll('input[type="checkbox"]')].every((c) => c.checked);
      const p = acc.querySelector(".err");
      p.textContent = ok ? "" : M.accords;
      p.hidden = ok;
      if (!ok && !premier) premier = acc;
    }
    if (premier) {
      globalMsg.textContent = M.champs;
      globalMsg.hidden = false;
      premier.scrollIntoView({ behavior: "smooth", block: "center" });
      premier.querySelector("input, textarea")?.focus({ preventScroll: true });
      return false;
    }
    globalMsg.hidden = true;
    return true;
  }

  // ───────────── réponses ─────────────
  function reponse(q) {
    const autre = (c) => {
      const x = form.querySelector(`input.autre[name="${c.name}__autre"]`);
      const v = x && !x.hidden ? x.value.trim() : "";
      return v ? `${c.value} : ${v}` : c.value;
    };
    if (q.dataset.kind) {
      return [...q.querySelectorAll('input[type="radio"]:checked, input[type="checkbox"]:checked')]
        .map((c) => (c.hasAttribute("data-autre") ? autre(c) : c.value))
        .join(", ");
    }
    const c = q.querySelector("input, textarea");
    return c ? c.value.trim() : "";
  }

  const val = (id) => {
    const q = form.querySelector(`.q[data-id="${id}"]`);
    return q ? reponse(q) : "";
  };

  /** [{titre, lignes: [{q, r}]}] : sections visibles des étapes 1 à 3, réponses données seulement. */
  function fiche() {
    const out = [];
    form.querySelectorAll('.etape:not([data-etape="4"]) .bloc').forEach((b) => {
      if (b.hidden) return;
      const lignes = [];
      b.querySelectorAll(".q").forEach((q) => {
        if (q.closest(".bloc") !== b) return;
        const r = reponse(q);
        if (r) lignes.push({ q: q.dataset.fr, r: r.slice(0, 1500) });
      });
      if (lignes.length) out.push({ titre: b.dataset.fr, lignes });
    });
    return out;
  }

  function demande() {
    const types = [...form.querySelectorAll('input[name="types"]:checked')].map((c) => {
      if (!c.hasAttribute("data-autre")) return c.value;
      const x = form.querySelector('input[name="types__autre"]').value.trim();
      return x ? `Autre : ${x}` : c.value;
    });
    return {
      langue,
      nom: val("nom"),
      fonction: val("fonction"),
      whatsapp: val("whatsapp"),
      telephone: val("telephone"),
      email: val("email"),
      boutique: val("boutique"),
      pays: val("pays"),
      ville: val("ville"),
      quartier: val("quartier"),
      types,
      formule: val("formule"),
      demarrage: val("demarrage"),
      date_souhaitee: val("date_souhaitee"),
      fiche: fiche(),
      accords: {
        essai: form.querySelector('input[name="accord_essai"]').checked,
        conditions: form.querySelector('input[name="accord_conditions"]').checked,
        contact: form.querySelector('input[name="accord_contact"]').checked,
        signature: val("signature"),
      },
      duree: Math.round((Date.now() - t0) / 1000),
      hp: form.querySelector('input[name="gm_site_web"]').value,
    };
  }

  function messageErreur(texte) {
    const code = /essai:([a-z]+)/.exec(texte || "");
    return (code && M[code[1]]) || M.autre;
  }

  async function envoyer() {
    if (envoi) return;
    if (!valider(ETAPES)) return;
    envoi = true;
    const b = btn("envoyer");
    b.disabled = true;
    b.textContent = M.envoi;
    const d = demande();
    try {
      let r;
      try {
        r = await fetch(SB + "/rest/v1/rpc/gm_essai_envoyer", {
          method: "POST",
          headers: { apikey: KEY, "Content-Type": "application/json", "X-Supabase-Api-Version": "2024-01-01" },
          body: JSON.stringify({ p_demande: d }),
        });
      } catch {
        throw new Error(M.reseau);
      }
      const j = await r.json().catch(() => ({}));
      if (!r.ok || !j || !j.numero) throw new Error(messageErreur(j && j.message));
      effacerBrouillon();
      terminer(j.numero, d);
    } catch (err) {
      globalMsg.textContent = err instanceof Error ? err.message : M.autre;
      globalMsg.hidden = false;
      globalMsg.scrollIntoView({ behavior: "smooth", block: "center" });
    } finally {
      envoi = false;
      b.disabled = false;
      b.textContent = M.envoyer;
    }
  }

  // ───────────── fin : numéro et récapitulatif ─────────────
  function el(tag, texte, cls) {
    const x = document.createElement(tag);
    if (texte !== undefined) x.textContent = texte;
    if (cls) x.className = cls;
    return x;
  }

  function terminer(numero, d) {
    form.hidden = true;
    if (progression) progression.hidden = true;
    fin.hidden = false;
    fin.querySelector(".numero").textContent = numero;
    const wa = fin.querySelector("a.wa");
    wa.href = "https://wa.me/22397126202?text=" + encodeURIComponent(M.wa.replace("{numero}", numero).replace("{boutique}", d.boutique));
    const recap = fin.querySelector(".recap");
    recap.textContent = "";
    const tete = el("p", "", "recap-tete");
    tete.append(el("strong", numero), document.createTextNode(` · ${d.boutique} · ${d.ville} (${d.pays})`));
    recap.append(tete);
    const rows = [{ titre: "", lignes: [{ q: "Type de commerce", r: d.types.join(", ") }] }, ...d.fiche];
    rows.forEach((s) => {
      if (s.titre) recap.append(el("h3", s.titre));
      const dl = el("dl");
      s.lignes.forEach((l) => dl.append(el("dt", l.q), el("dd", l.r)));
      recap.append(dl);
    });
    const date = new Date().toLocaleString(langue === "en" ? "en-GB" : "fr-FR");
    recap.append(el("p", `${M.accepte_le} ${date} · ${d.accords.signature}`, "recap-accord"));
    window.scrollTo({ top: 0, behavior: "smooth" });
    fin.querySelector("h2")?.setAttribute("tabindex", "-1");
    fin.querySelector("h2")?.focus({ preventScroll: true });
  }

  /** Une réponse corrigée : son message d'erreur s'efface, et le message général quand tout est corrigé. */
  function nettoyer(c) {
    if (!(c instanceof Element)) return;
    const q = c.closest(".q");
    if (q && q.classList.contains("invalide")) erreur(q, "");
    const acc = c.closest(".accords");
    if (acc && [...acc.querySelectorAll('input[type="checkbox"]')].every((x) => x.checked)) acc.querySelector(".err").hidden = true;
    const s = form.querySelector(`.etape[data-etape="${etape}"]`);
    const reste = s.querySelector(".q.invalide") || [...s.querySelectorAll(".accords .err")].some((p) => !p.hidden);
    if (!reste) globalMsg.hidden = true;
  }

  // ───────────── événements ─────────────
  form.addEventListener("change", (ev) => {
    const c = ev.target;
    if (c instanceof HTMLInputElement && c.name === "types") majMetiers();
    majAutres();
    nettoyer(c);
    garder();
  });
  form.addEventListener("input", (ev) => {
    nettoyer(ev.target);
    garder();
  });
  form.addEventListener("submit", (ev) => {
    ev.preventDefault();
    void envoyer();
  });
  btn("suivant").addEventListener("click", () => {
    if (valider(etape)) montrer(Math.min(ETAPES, etape + 1), true);
  });
  btn("retour").addEventListener("click", () => montrer(Math.max(1, etape - 1), true));
  btn("effacer").addEventListener("click", () => {
    if (!window.confirm(M.effacer_ok)) return;
    effacerBrouillon();
    form.reset();
    majAutres();
    majMetiers();
    montrer(1, true);
  });
  fin.querySelector('[data-action="imprimer"]').addEventListener("click", () => window.print());

  reprendre();
  majAutres();
  majMetiers();
  montrer(1, false);
})();

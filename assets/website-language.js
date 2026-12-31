/* Only an intentional language control selection is saved. Old auto-written keys are ignored. */
(() => {
    const routes = {"zh": "/", "en": "/en/", "de": "/de/", "es": "/es/", "fr": "/fr/", "it": "/it/", "ja": "/ja/", "ko": "/ko/"};
    const key = "browsync-language-manual-v2";
    const normalize = value => {
        const tag = String(value || "").trim().toLowerCase().replace(/_/g, "-");

        const primary = tag.split("-")[0];
        return Object.hasOwn(routes, primary) ? primary : null;
    };
    document.addEventListener("click", event => {
        if (!event.isTrusted || event.defaultPrevented || event.metaKey || event.ctrlKey ||
            event.altKey || event.shiftKey || event.button !== 0) return;
        const link = event.target.closest?.('details.website-languages a[hreflang], details.locale-menu a[hreflang], .story-language a[hreflang]');
        if (!link) return;
        const chosen = normalize(link.getAttribute("hreflang") || link.getAttribute("lang"));
        if (chosen) try { localStorage.setItem(key, chosen); } catch {}
    });
    const dismissLanguageMenu = event => {
        document.querySelectorAll('details.website-languages[open],details.locale-menu[open]').forEach(menu => {
            if (!menu.contains(event.target)) menu.open = false;
        });
    };
    document.addEventListener("pointerdown", dismissLanguageMenu, true);
    document.addEventListener("click", dismissLanguageMenu, true);
    document.addEventListener("keydown", event => {
        if (event.key !== "Escape") return;
        document.querySelectorAll('details.website-languages[open],details.locale-menu[open]').forEach(menu => {
            menu.open = false;
            menu.querySelector("summary")?.focus();
        });
    });
    // Explicit localized URLs are fixed documents. Root static content, canonical
    // links and hreflang remain independent of browser language.
    if (location.pathname !== "/" && location.pathname !== "/index.html") return;
    const url = new URL(location.href);
    const explicit = normalize(url.searchParams.get("lang"));
    let manual = null;
    try { manual = normalize(localStorage.getItem(key)); } catch {}
    const system = [...(navigator.languages || []), navigator.language].map(normalize).find(Boolean);
    const chosen = explicit || manual || system || "zh";
    // A query is a one-time override, not a remembered user choice.
    url.pathname = routes[chosen];
    if (explicit) url.searchParams.delete("lang");
    if (url.pathname !== location.pathname || url.search !== location.search) location.replace(url.href);
})();

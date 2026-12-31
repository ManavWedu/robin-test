(function () {
  "use strict";

  var AGE_KEY = "oakEmberAgeVerified";
  var REVEAL_GAP_MS = 180;
  var root = document.documentElement;

  function isVerified() {
    try {
      return localStorage.getItem(AGE_KEY) === "yes";
    } catch (error) {
      return false;
    }
  }

  function rememberVerified() {
    try {
      localStorage.setItem(AGE_KEY, "yes");
    } catch (error) {
      // Storage can be blocked; the visitor is simply asked again next time.
    }
  }

  root.classList.add("js");
  if (isVerified()) {
    root.classList.add("age-ok");
  }

  function setUpAgeGate() {
    if (root.classList.contains("age-ok")) {
      return;
    }
    var page = document.getElementById("page");
    var yes = document.getElementById("age-yes");

    page.inert = true;
    yes.focus();

    yes.addEventListener("click", function () {
      rememberVerified();
      page.inert = false;
      root.classList.add("age-ok");
      // The focused button is now hidden, which would drop keyboard users nowhere.
      document.getElementById("main").focus({ preventScroll: true });
      setUpReveal();
    });

    document.getElementById("age-no").addEventListener("click", function () {
      var denied = document.getElementById("age-denied");
      document.getElementById("age-question").hidden = true;
      denied.hidden = false;
      document.getElementById("age-gate").setAttribute("aria-labelledby", "age-denied");
      denied.focus();
    });
  }

  function setUpMenu() {
    var toggle = document.getElementById("menu-toggle");
    var menu = document.getElementById("menu");

    function setOpen(open) {
      menu.classList.toggle("is-open", open);
      toggle.setAttribute("aria-expanded", String(open));
    }

    toggle.addEventListener("click", function () {
      setOpen(toggle.getAttribute("aria-expanded") !== "true");
    });

    menu.addEventListener("click", function (event) {
      if (event.target.closest("a")) {
        setOpen(false);
      }
    });

    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && toggle.getAttribute("aria-expanded") === "true") {
        setOpen(false);
        toggle.focus();
      }
    });

    window.matchMedia("(min-width: 48rem)").addEventListener("change", function () {
      setOpen(false);
    });
  }

  function setUpBottleSearch() {
    var input = document.getElementById("bottle-search");
    var cardsRoot = document.getElementById("bottles-cards");
    var empty = document.getElementById("bottle-search-empty");
    if (!input || !cardsRoot) {
      return;
    }

    var cards = cardsRoot.querySelectorAll(".card");

    function cardText(card) {
      var heading = card.querySelector("h3");
      var blurb = card.querySelector("p:not(.price)");
      return ((heading && heading.textContent) || "") + " " + ((blurb && blurb.textContent) || "");
    }

    function applyFilter() {
      var query = input.value.trim().toLowerCase();
      var visible = 0;

      cards.forEach(function (card) {
        var matches = !query || cardText(card).toLowerCase().indexOf(query) !== -1;
        card.hidden = !matches;
        if (matches) {
          visible += 1;
        }
      });

      if (empty) {
        empty.hidden = visible > 0 || !query;
      }
    }

    input.addEventListener("input", applyFilter);
    input.addEventListener("search", applyFilter);
  }

  function setUpReveal() {
    var items = document.querySelectorAll(".reveal");

    if (!("IntersectionObserver" in window)) {
      items.forEach(function (item) {
        item.classList.add("is-visible");
      });
      return;
    }

    var nextRevealAt = 0;

    function revealInTurn(item) {
      var now = Date.now();
      var revealAt = Math.max(now, nextRevealAt);
      nextRevealAt = revealAt + REVEAL_GAP_MS;
      setTimeout(function () {
        item.classList.add("is-visible");
      }, revealAt - now);
    }

    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          revealInTurn(entry.target);
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.2 });

    items.forEach(function (item) {
      observer.observe(item);
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    setUpAgeGate();
    setUpMenu();
    setUpBottleSearch();
    // Otherwise cards on tall screens would appear unseen, behind the age check.
    if (root.classList.contains("age-ok")) {
      setUpReveal();
    }
  });
})();

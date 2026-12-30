(function () {
  "use strict";

  var AGE_KEY = "oakEmberAgeVerified";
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

  function setUpReveal() {
    var items = document.querySelectorAll(".reveal");

    if (!("IntersectionObserver" in window)) {
      items.forEach(function (item) {
        item.classList.add("is-visible");
      });
      return;
    }

    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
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
    setUpReveal();
  });
})();

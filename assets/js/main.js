// Small enhancements: mobile menu, publication filters, copy-to-clipboard.
(function () {
  "use strict";

  // Mobile navigation
  var header = document.querySelector(".site-header");
  var toggle = document.querySelector(".nav-toggle");
  if (header && toggle) {
    toggle.addEventListener("click", function () {
      var open = header.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", String(open));
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && header.classList.contains("is-open")) {
        header.classList.remove("is-open");
        toggle.setAttribute("aria-expanded", "false");
        toggle.focus();
      }
    });
  }

  // Publication filters (?theme=<id> is kept in the URL so filtered views can be linked)
  var chips = Array.prototype.slice.call(document.querySelectorAll(".chip[data-filter]"));
  if (chips.length) {
    var pubs = document.querySelectorAll(".pub");
    var years = document.querySelectorAll(".pub-year");
    var apply = function (filter, updateUrl) {
      chips.forEach(function (chip) {
        chip.setAttribute("aria-pressed", String(chip.dataset.filter === filter));
      });
      pubs.forEach(function (pub) {
        var themes = (pub.dataset.themes || "").split(" ");
        pub.hidden = !(filter === "all" || themes.indexOf(filter) !== -1);
      });
      years.forEach(function (year) {
        year.hidden = !year.querySelector(".pub:not([hidden])");
      });
      if (updateUrl && window.history && window.URL) {
        var url = new URL(window.location.href);
        if (filter === "all") url.searchParams.delete("theme");
        else url.searchParams.set("theme", filter);
        window.history.replaceState(null, "", url);
      }
    };
    chips.forEach(function (chip) {
      chip.addEventListener("click", function () { apply(chip.dataset.filter, true); });
    });
    var initial = new URLSearchParams(window.location.search).get("theme");
    if (initial && chips.some(function (c) { return c.dataset.filter === initial; })) {
      apply(initial, false);
    }
  }

  // Looping demo videos play while they are on screen, unless the visitor prefers reduced
  // motion. A video the visitor paused stays paused.
  var videos = document.querySelectorAll("video[data-autoplay]");
  var reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (videos.length && !reduceMotion && "IntersectionObserver" in window) {
    var watcher = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        var video = entry.target;
        if (entry.isIntersecting && !video.dataset.held) {
          video.preload = "auto";
          var playing = video.play();
          if (playing && playing.catch) playing.catch(function () {});
        } else if (!entry.isIntersecting && !video.paused) {
          video.dataset.autoPaused = "1";
          video.pause();
        }
      });
    }, { threshold: 0.35 });
    videos.forEach(function (video) {
      video.addEventListener("pause", function () {
        if (video.dataset.autoPaused) delete video.dataset.autoPaused;
        else video.dataset.held = "1";
      });
      video.addEventListener("play", function () { delete video.dataset.held; });
      watcher.observe(video);
    });
  }

  // Talks are split into upcoming and past when the site is built. Talks that have ended since
  // then are moved to the top of the past list, so the split is right without a rebuild.
  var upcomingTalks = document.querySelector('[data-talks="upcoming"]');
  var pastTalks = document.querySelector('[data-talks="past"]');
  if (upcomingTalks && pastTalks) {
    var today = new Date();
    today.setHours(0, 0, 0, 0);
    var anchor = pastTalks.querySelector(".talk");
    Array.prototype.slice.call(upcomingTalks.querySelectorAll(".talk[data-end]"))
      .filter(function (talk) { return new Date(talk.dataset.end + "T00:00:00") < today; })
      .reverse()
      .forEach(function (talk) { pastTalks.insertBefore(talk, anchor); });
    if (!upcomingTalks.querySelector(".talk")) {
      upcomingTalks.hidden = true;
      var pastHead = pastTalks.querySelector("[data-talks-head]");
      if (pastHead) pastHead.hidden = true;
    }
  }

  // Print button (CV)
  document.querySelectorAll("[data-print]").forEach(function (btn) {
    btn.addEventListener("click", function () { window.print(); });
  });

  // Copy buttons, e.g. for BibTeX
  document.querySelectorAll("[data-copy]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var target = document.getElementById(btn.dataset.copy);
      if (!target || !navigator.clipboard) return;
      navigator.clipboard.writeText(target.textContent.trim()).then(function () {
        var label = btn.querySelector("[data-label]") || btn;
        var old = label.textContent;
        label.textContent = "Copied";
        setTimeout(function () { label.textContent = old; }, 1600);
      });
    });
  });
})();

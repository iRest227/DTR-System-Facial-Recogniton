(function () {
  const reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const selectors = [
    ".hero-copy",
    ".hero-panel",
    ".feature-card",
    ".problem-band > span",
    ".problem-band > h2",
    ".problem-band > p",
    ".problem-card",
    ".section-heading",
    ".solution-card",
    ".capability-card",
  ];

  const items = document.querySelectorAll(selectors.join(","));
  if (!items.length) return;

  items.forEach((item, index) => {
    item.classList.add("reveal-on-scroll");
    item.style.setProperty("--reveal-delay", `${Math.min(index % 6, 5) * 70}ms`);
  });

  if (reduceMotion || !("IntersectionObserver" in window)) {
    items.forEach((item) => item.classList.add("is-visible"));
    return;
  }

  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          observer.unobserve(entry.target);
        }
      });
    },
    {
      threshold: 0.18,
      rootMargin: "0px 0px -8% 0px",
    }
  );

  items.forEach((item) => observer.observe(item));
})();

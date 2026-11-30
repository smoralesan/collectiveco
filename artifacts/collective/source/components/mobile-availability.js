(() => {
  // The mobile version opens on December 5 at midnight in Colombia (UTC−5).
  const releaseAt = Date.parse('2026-12-05T00:00:00-05:00');
  let timer;
  function updateAvailability() {
    clearTimeout(timer);
    const remaining = releaseAt - Date.now();
    document.documentElement.toggleAttribute('data-mobile-restricted', remaining > 0);
    if (remaining > 0) {
      timer = setTimeout(updateAvailability, Math.min(remaining, 2147483647));
    }
  }
  updateAvailability();
  document.addEventListener('visibilitychange', updateAvailability);
  window.addEventListener('pageshow', updateAvailability);
})();

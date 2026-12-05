// Page views only. Keep the tag off pages opened with search or filter text
// and leave enhanced measurement off in the StaleToast web stream.
(function () {
  "use strict";
  var location = window.location;
  var referrer = document.referrer;
  // These pages also change the URL in place after loading.
  var changesUrlInPlace = /\/(?:research|repositories|charts|claims)(?:\.html)?\/?$/.test(location.pathname);
  if (changesUrlInPlace || location.search || location.hash || /[?#]/.test(referrer)) {
    return;
  }
  var pageLocation = location.origin + location.pathname;
  var MEASUREMENT_ID = "G-7S406508PK";
  var tag = document.createElement("script");
  tag.async = true;
  tag.src = "https://www.googletagmanager.com/gtag/js?id=" + MEASUREMENT_ID;
  document.head.appendChild(tag);
  window.dataLayer = window.dataLayer || [];
  window.gtag = function () { window.dataLayer.push(arguments); };
  window.gtag("js", new Date());
  window.gtag("config", MEASUREMENT_ID, {
    send_page_view: false,
    page_location: pageLocation,
    page_referrer: referrer,
    allow_google_signals: false,
    allow_ad_personalization_signals: false
  });
  window.gtag("event", "page_view", {
    page_location: pageLocation,
    page_referrer: referrer
  });
})();

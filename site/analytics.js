// Page views only, for the StaleToast GA4 web stream. The location sent drops the
// query string and fragment. This holds only while enhanced measurement stays off
// on the stream: its history-change page views and site search (the q parameter)
// would send the live URL and search text.
(function () {
  "use strict";
  var MEASUREMENT_ID = "G-7S406508PK";
  var tag = document.createElement("script");
  tag.async = true;
  tag.src = "https://www.googletagmanager.com/gtag/js?id=" + MEASUREMENT_ID;
  document.head.appendChild(tag);
  window.dataLayer = window.dataLayer || [];
  window.gtag = function () { window.dataLayer.push(arguments); };
  window.gtag("js", new Date());
  window.gtag("config", MEASUREMENT_ID, {
    page_location: window.location.origin + window.location.pathname,
    page_referrer: document.referrer ? document.referrer.split(/[?#]/)[0] : "",
    allow_google_signals: false,
    allow_ad_personalization_signals: false
  });
})();

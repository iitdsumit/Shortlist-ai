const localHosts = ["localhost", "127.0.0.1"];
const defaultApi = localHosts.includes(window.location.hostname)
    ? `http://${window.location.hostname}:8000`
    : window.location.origin;
window.SHORTLIST_API_URL = window.SHORTLIST_API_URL || defaultApi;

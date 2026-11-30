// Hands links opened from the WhatsApp Web window to the system's default browser.
// It only sees the address of newly opened tabs; it has no access to page content.
const HOST = "whatsapp_web_wrapper.open_link";

chrome.webNavigation.onCreatedNavigationTarget.addListener(({ tabId, url }) => {
  let target;
  try { target = new URL(url); } catch { return; }
  if (!["http:", "https:"].includes(target.protocol)) return;
  if (target.hostname === "web.whatsapp.com") return;
  chrome.runtime.sendNativeMessage(HOST, { url: target.href }, (reply) => {
    // If the hand-over fails, leave the link open here instead of losing it.
    if (chrome.runtime.lastError || !reply || !reply.ok) {
      console.error("link hand-over failed", chrome.runtime.lastError);
      return;
    }
    chrome.tabs.remove(tabId, () => void chrome.runtime.lastError);
  });
});

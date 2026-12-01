class SiteOldAddress extends HTMLElement {
  connectedCallback() {
    const hash = decodeURIComponent(location.hash.slice(1));
    const target = [...this.querySelectorAll('a[data-hash]')]
      .map((link) => this.target(link, hash))
      .find(Boolean);
    if (target) {
      location.replace(target);
    }
  }

  target(link, hash) {
    const key = link.dataset.hash;
    if (hash === key) {
      return link.href;
    }
    if (key.endsWith('/') && hash.startsWith(key) && hash.length > key.length) {
      return `${link.href}${encodeURIComponent(hash.slice(key.length))}/`;
    }
    return '';
  }
}

customElements.define('site-old-address', SiteOldAddress);

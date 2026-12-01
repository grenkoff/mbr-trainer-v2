const FOLD = new Set(['f', 'а']);
const PLAY = new Set(['a', 'c', 'ф', 'с']);
const NEXT = new Set([' ', 'enter']);
const UNITS = 'trainer-units';
const FIELDS = 'input, select, textarea, button, a';

class SiteTrainer extends HTMLElement {
  connectedCallback() {
    document.addEventListener('keydown', this);
    this.addEventListener('contextmenu', this);
    this.addEventListener('click', this);
    this.show(localStorage.getItem(UNITS) ?? 'bb');
  }

  disconnectedCallback() {
    document.removeEventListener('keydown', this);
  }

  handleEvent(event) {
    const reactions = {
      keydown: () => this.press(event),
      contextmenu: () => this.shove(event),
      click: () => this.toggle(event),
    };
    reactions[event.type]();
  }

  press(event) {
    const held = event.ctrlKey || event.altKey || event.metaKey;
    if (held || event.target.closest(FIELDS)) {
      return;
    }
    const key = event.key.toLowerCase();
    if (FOLD.has(key)) {
      this.choose('fold');
    } else if (PLAY.has(key)) {
      this.choose('play');
    } else if (NEXT.has(key)) {
      this.next(event);
    }
  }

  choose(choice) {
    this.querySelector(`button[name="choice"][value="${choice}"]`)?.click();
  }

  next(event) {
    const link = this.querySelector('[data-next]');
    if (link) {
      event.preventDefault();
      link.click();
    }
  }

  shove(event) {
    const play = this.querySelector('button[name="choice"][value="play"]');
    if (play && event.target.closest('[data-felt]')) {
      event.preventDefault();
      play.click();
    }
  }

  toggle(event) {
    if (event.target.closest('[data-chips]')) {
      const units = localStorage.getItem(UNITS) === 'chips' ? 'bb' : 'chips';
      localStorage.setItem(UNITS, units);
      this.show(units);
    }
  }

  show(units) {
    for (const amount of this.querySelectorAll('[data-chips]')) {
      amount.textContent = amount.dataset[units];
    }
  }
}

customElements.define('site-trainer', SiteTrainer);

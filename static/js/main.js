const nav = document.querySelector('#nav');
const toggle = document.querySelector('.nav-toggle');

toggle?.addEventListener('click', () => {
    const open = nav.classList.toggle('open');
    toggle.setAttribute('aria-expanded', String(open));
});

document.querySelector('[data-run]')?.addEventListener('submit', e => {
    const b = e.currentTarget.querySelector('button');
    b.disabled = true;
    b.textContent = 'Generating research outputs…';
});
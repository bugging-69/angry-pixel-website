// The angry face on the home page. Poke it and it loses its temper.
{
const face = document.getElementById('poke'), hero = document.querySelector('.face');
if (face) {
  const say = document.getElementById('say'), bars = [...document.querySelectorAll('.meter i')];
  const lines = ['Ow.', 'Stop that.', 'I said stop.', 'I am counting.', 'Do you mind?', 'Last warning.', 'LAST. WARNING.', 'AAAAARGH!'];
  const still = matchMedia('(prefers-reduced-motion: reduce)');
  let rage = 0, back = 0, cool = 0;
  const mood = m => { face.dataset.mood = m; };
  const show = () => bars.forEach((b, i) => b.classList.toggle('on', i < rage));
  const burst = n => {
    if (still.matches || !hero.animate) return;
    const h = hero.getBoundingClientRect(), f = face.getBoundingClientRect();
    for (let i = 0; i < n; i++) {
      const b = document.createElement('span'), a = Math.random() * 6.28, d = 120 + Math.random() * 380;
      b.className = 'bit';
      b.style.setProperty('--s', 8 + Math.round(Math.random() * 3) * 6 + 'px');
      b.style.left = f.left - h.left + f.width / 2 + 'px';
      b.style.top = f.top - h.top + f.height / 2 + 'px';
      hero.append(b);
      b.animate([{ transform: 'none' }, { transform: `translate(${Math.cos(a) * d}px,${Math.sin(a) * d}px)`, opacity: 1, offset: .8 }, { transform: `translate(${Math.cos(a) * d}px,${Math.sin(a) * d + 60}px)`, opacity: 0 }],
        { duration: 700 + Math.random() * 400, easing: 'cubic-bezier(.1,.7,.3,1)' }).onfinish = () => b.remove();
    }
  };
  const calmDown = () => { if (rage > 0 && face.dataset.mood !== 'calm') { rage--; show(); } };
  face.addEventListener('click', () => {
    if (face.dataset.mood === 'calm') return;
    clearTimeout(back); clearInterval(cool);
    say.textContent = lines[rage]; rage++; show(); mood('shout');
    face.classList.remove('shake'); void face.offsetWidth; face.classList.add('shake');
    if (rage >= lines.length) {
      burst(70);
      back = setTimeout(() => {
        mood('calm'); rage = 0; show(); say.textContent = 'Okay. I feel better.';
        back = setTimeout(() => { mood('cross'); say.textContent = 'No, I don’t.'; }, 3200);
      }, 900);
    } else {
      burst(4 + rage * 3);
      back = setTimeout(() => mood('cross'), 420);
      cool = setInterval(calmDown, 2500);
    }
  });
}
}
// Close the games menu with Escape or a click next to it.
{
const menus = [...document.querySelectorAll('details.menu')];
document.addEventListener('click', e => menus.forEach(m => { if (!m.contains(e.target)) m.open = false; }));
document.addEventListener('keydown', e => {
  const m = e.key === 'Escape' && menus.find(d => d.open);
  if (m) { m.open = false; m.querySelector('summary').focus(); }
});
}

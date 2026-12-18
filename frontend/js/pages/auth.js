// Shared by login.html and register.html.
import { session } from '../api.js';
import { initLayout, setLoading, showFormError, safeNext, toast } from '../ui.js';

initLayout();

const form = document.getElementById('auth-form');
const errorBox = document.getElementById('auth-error');
const mode = form.dataset.mode; // "login" or "register"
const next = safeNext('/');

// Keep the ?next= redirect when switching between sign in and sign up.
const switchLink = document.getElementById('switch-link');
if (next !== '/') switchLink.href += `?next=${encodeURIComponent(next)}`;

// Already signed in? Skip this page.
if (session.user) {
  session.refresh().then((user) => {
    if (user) location.replace(next);
  });
}

form.querySelector('[data-toggle-password]').addEventListener('click', (e) => {
  const input = form.password;
  const show = input.type === 'password';
  input.type = show ? 'text' : 'password';
  e.currentTarget.textContent = show ? 'Hide' : 'Show';
});

function validate() {
  const email = form.email.value.trim();
  if (mode === 'register' && !form.elements.namedItem('name').value.trim()) return 'Please enter your name.';
  if (!email) return 'Please enter your email.';
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) return 'Please enter a valid email address.';
  if (!form.password.value) return 'Please enter your password.';
  if (mode === 'register' && form.password.value.length < 8) return 'Password must be at least 8 characters.';
  return '';
}

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  const problem = validate();
  showFormError(errorBox, problem);
  if (problem) return;

  const button = form.querySelector('button[type="submit"]');
  setLoading(button, true);
  try {
    const email = form.email.value.trim();
    const user = mode === 'login'
      ? await session.login(email, form.password.value)
      : await session.register(form.elements.namedItem('name').value.trim(), email, form.password.value);
    toast(mode === 'login' ? `Welcome back, ${user.name.split(' ')[0]}!` : 'Your account is ready.', { type: 'success' });
    location.replace(user.isAdmin && next === '/' ? '/admin.html' : next);
  } catch (err) {
    showFormError(errorBox, err.message);
    setLoading(button, false);
  }
});

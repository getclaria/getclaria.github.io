document.querySelectorAll('.compare input').forEach(input => {
  input.addEventListener('input', () => input.parentElement.style.setProperty('--split', input.value + '%'));
});

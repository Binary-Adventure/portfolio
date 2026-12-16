// Close the mobile menu after choosing a section link.
const menu = document.querySelector('.menu-mobile');
if (menu) {
  menu.querySelectorAll('a').forEach((link) => {
    link.addEventListener('click', () => { menu.open = false; });
  });
}

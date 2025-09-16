document.addEventListener("DOMContentLoaded", () => {
    const aside = document.getElementById('aside');
    const contentWrapper = document.getElementById('contentWrapper');
    const menuButton = document.getElementById('menusidebar');
    const options = document.querySelectorAll('.option');
    const submenus = document.querySelectorAll('.submenu');

    // Contraer el sidebar por defecto
    aside.classList.add('active'); // Aplica la clase 'active' para contraerlo
    // contentWrapper.style.marginLeft = '-180px'; // Ajusta el margen según el estado colapsado

    // Ocultar todos los submenús por defecto
    submenus.forEach(submenu => {
        submenu.style.display = 'none';
    });

    // Manejar el clic en el botón de hamburguesa para alternar el sidebar
    menuButton.onclick = () => {
        aside.classList.toggle('active');

        if (aside.classList.contains('active')) {
            // Contraer sidebar: ocultar todos los submenús
            // contentWrapper.style.marginLeft = '-180px'; // Ajusta según el ancho del sidebar colapsado
            submenus.forEach(submenu => {
                submenu.style.display = 'none'; // Cerrar todos los submenús
            });
        } else {
            // Expandir sidebar
            contentWrapper.style.marginLeft = '0';
        }
    };

    // Manejar el clic en las opciones principales para alternar submenús
    options.forEach(option => {
        option.addEventListener('click', () => {
            const submenu = option.querySelector('.submenu');
            if (submenu) {
                // Si el sidebar está contraído, expandirlo primero
                if (aside.classList.contains('active')) {
                    aside.classList.remove('active');
                    contentWrapper.style.marginLeft = '0'; // Ajustar el margen
                }

                // Alternar solo el submenú actual
                const isCurrentlyVisible = submenu.style.display === 'flex';
                submenus.forEach(menu => (menu.style.display = 'none')); // Ocultar todos los submenús
                submenu.style.display = isCurrentlyVisible ? 'none' : 'flex'; // Mostrar el actual si estaba oculto
            }
        });
    });
});

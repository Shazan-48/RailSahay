//
// Thane Admin Terminal
// UI Controller
//


// SIDEBAR MOBILE CONTROL

function toggleSidebarMenu(show) {

    const sidebar = document.getElementById('mainNavigation');

    if (!sidebar) return;

    if (show) {
        sidebar.classList.add('sidebar-active');
    } else {
        sidebar.classList.remove('sidebar-active');
    }

}



// THEME SWITCHER

function handleThemeToggle() {

    const body = document.body;

    const currentTheme = body.getAttribute('data-theme');

    const icon = document.getElementById('themeIcon');
    const text = document.getElementById('themeText');


    if (currentTheme === "light") {

        body.removeAttribute('data-theme');

        if (icon)
            icon.textContent = "☀️";

        if (text)
            text.textContent = "Light Mode";


        localStorage.setItem(
            "thane-theme",
            "dark"
        );

    }

    else {

        body.setAttribute(
            "data-theme",
            "light"
        );


        if (icon)
            icon.textContent = "🌙";

        if (text)
            text.textContent = "Dark Mode";


        localStorage.setItem(
            "thane-theme",
            "light"
        );

    }

}



// RESTORE SAVED THEME

window.addEventListener(
"DOMContentLoaded",
()=>{

    const savedTheme =
        localStorage.getItem("thane-theme");


    const icon =
        document.getElementById('themeIcon');

    const text =
        document.getElementById('themeText');


    if(savedTheme === "light") {

        document.body.setAttribute(
            "data-theme",
            "light"
        );


        if(icon)
            icon.textContent = "🌙";


        if(text)
            text.textContent = "Dark Mode";

    }

});

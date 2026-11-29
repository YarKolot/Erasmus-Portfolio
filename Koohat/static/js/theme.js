document.addEventListener('DOMContentLoaded', () => {
    const html = document.documentElement;
    const logo = document.getElementById('logo');
    const button = document.getElementById('checkbox');
    const img = document.getElementById('sw-img');
    
    const savedTheme = localStorage.getItem('theme') || 'light';
    html.setAttribute('data-theme', savedTheme);
    logo.src = savedTheme === 'light' ? '/static/img/logo_light.png' : '/static/img/logo_dark.png';
    img.src = savedTheme === 'light' ? '/static/img/light-mode.png' : '/static/img/dark-mode.png';
    
    button.addEventListener('change', () => {
        const currentTheme = html.getAttribute('data-theme');
        const newTheme = currentTheme === 'light' ? 'dark' : 'light';

        html.setAttribute('data-theme', newTheme);
        localStorage.setItem('theme', newTheme);
        logo.src = newTheme === 'light' ? '/static/img/logo_light.png' : '/static/img/logo_dark.png';
        img.src = newTheme === 'light' ? '/static/img/light-mode.png' : '/static/img/dark-mode.png';
    });
});
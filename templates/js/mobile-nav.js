function toggleMobileNav(shouldOpen) {
    if (shouldOpen) {
        $("header #hamburger-open").addClass("hidden")
        $("header #hamburger-close").removeClass("hidden")
        $("header .nav-container").addClass("active")
    } else {
        $("header #hamburger-open").removeClass("hidden")
        $("header #hamburger-close").addClass("hidden")
        $("header .nav-container").removeClass("active")
    }
}
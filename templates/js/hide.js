function hideEnlistmentButtons()
{
    fetch("/batch/information")
    .then(information => information.json())
    .then(jsonFile => {
        const enlistmentButtons = document.querySelectorAll("a[href*='/enlist']");
        for (const button of enlistmentButtons)
        {
            const buttonText = button.textContent.trim();
            if (buttonText === "Enlistment Summary")
            {
            continue;
            }

            if (jsonFile.is_allowed)
            {
            button.style.display = "block";
            } else
            {
            button.style.display = "none";
            }
        }
    });
}
document.addEventListener("DOMContentLoaded", hideEnlistmentButtons);
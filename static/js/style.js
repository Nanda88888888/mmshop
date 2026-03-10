
document.addEventListener("click", function (e) {

    if (e.target.classList.contains("plus")) {
        const box = e.target.closest(".qty-box");
        const input = box.querySelector(".qty-value");

        let value = parseInt(input.value);
        input.value = value + 1;
    }

    if (e.target.classList.contains("minus")) {
        const box = e.target.closest(".qty-box");
        const input = box.querySelector(".qty-value");

        let value = parseInt(input.value);
        if (value > 1) {
            input.value = value - 1;
        }
    }

});


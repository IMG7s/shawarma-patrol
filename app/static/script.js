const form = document.getElementById("filters");
const grid = document.getElementById("shops-grid");
const statusText = document.getElementById("search-status");

let controller;

function renderShops(shops) {
    grid.replaceChildren();

    for (const shop of shops) {
        const card = document.createElement("article");
        card.className = "shop-card";

        const title = document.createElement("h2");
        title.textContent = shop.name;

        const address = document.createElement("p");
        address.textContent = shop.address;

        const price = document.createElement("p");
        price.textContent = `${shop.price} ₽`;

        const rating = document.createElement("p");

        rating.textContent = shop.avg_rating === null
            ? "Нет оценок"
            : `★ ${shop.avg_rating} (${shop.reviews_count})`;

        const link = document.createElement("a");
        link.href = `/shops/${shop.id}`;
        link.textContent = "Подробнее";

        card.append(title, address, price, rating, link);

        grid.append(card);
    }

    statusText.textContent = shops.length
        ? `Найдено заведений: ${shops.length}`
        : "Заведения не найдены";
}

async function loadShops() {
    const params = new URLSearchParams();

    for (const [key, value] of new FormData(form)) {
        if (value !== "") {
            params.set(key, value);
        }
    }

    if (controller) {
        controller.abort();
    }

    controller = new AbortController();

    statusText.textContent = "Загрузка...";

    try {
        const response = await fetch(
            `/shops/search?${params.toString()}`,
            { signal: controller.signal }
        );

        if (!response.ok) {
            throw new Error("Ошибка запроса");
        }

        const data = await response.json();

        renderShops(data.shops);

    } catch (error) {
        if (error.name !== "AbortError") {
            statusText.textContent =
                "Не удалось загрузить заведения";
        }
    }
}

if (form) {
    form.addEventListener("submit", (event) => {
        event.preventDefault();
        loadShops();
    });

    document.getElementById("reset-filters")
        .addEventListener("click", () => {
            form.reset();
            loadShops();
        });
}
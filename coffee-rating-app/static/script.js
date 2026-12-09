
const coffeeList = document.getElementById("coffee-list");
const searchInput = document.getElementById("search");
const sortSelect = document.getElementById("sort");

let coffees = [];

async function loadCoffees() {
    try {
        const response = await fetch("/items");

        if (!response.ok) {
            throw new Error("Unable to load coffee menu");
        }

        coffees = await response.json();
        displayCoffees();
    } catch (error) {
        coffeeList.innerHTML = "<p>Unable to load coffees. Please refresh the page.</p>";
        console.error(error);
    }
}

function displayCoffees() {
    const searchText = searchInput.value.toLowerCase();
    const sortValue = sortSelect.value;

    let filteredCoffees = coffees.filter(coffee =>
        coffee.name.toLowerCase().includes(searchText)
    );

    if (sortValue === "popular") {
        filteredCoffees.sort((a, b) => b.votes - a.votes);
    } else if (sortValue === "price-low") {
        filteredCoffees.sort((a, b) => a.price - b.price);
    } else if (sortValue === "price-high") {
        filteredCoffees.sort((a, b) => b.price - a.price);
    } else if (sortValue === "name") {
        filteredCoffees.sort((a, b) => a.name.localeCompare(b.name));
    }

    coffeeList.innerHTML = "";

    if (filteredCoffees.length === 0) {
        coffeeList.innerHTML = "<p>No coffee found. Try another name!</p>";
        return;
    }

    const highestVotes = Math.max(...coffees.map(coffee => coffee.votes));

    filteredCoffees.forEach(coffee => {
        const card = document.createElement("article");
        card.className = "coffee-card";

        const image = document.createElement("img");
        image.src = coffee.image;
        image.alt = coffee.name;
        image.onerror = () => {
            image.onerror = null;
            image.src = "https://placehold.co/600x400/eee3d6/603b27?text=Coffee";
        };

        const info = document.createElement("div");
        info.className = "coffee-info";

        const badge = document.createElement("span");
        badge.className = "top-badge";

        if (coffee.votes > 0 && coffee.votes === highestVotes) {
            badge.textContent = "★ CUSTOMER FAVOURITE";
        } else {
            badge.textContent = "FRESHLY BREWED";
        }

        const name = document.createElement("h3");
        name.textContent = coffee.name;

        const description = document.createElement("p");
        description.className = "coffee-description";
        description.textContent = coffee.description;

        const bottom = document.createElement("div");
        bottom.className = "coffee-bottom";

        const price = document.createElement("span");
        price.className = "price";
        price.textContent = `₹${Number(coffee.price).toFixed(0)}`;

        const voteButton = document.createElement("button");
        voteButton.className = "vote-btn";
        voteButton.textContent = "Vote ☕";
        voteButton.addEventListener("click", () => voteCoffee(coffee.id, voteButton));

        const voteCount = document.createElement("p");
        voteCount.className = "vote-count";
        voteCount.textContent = `❤️ ${coffee.votes} votes`;

        bottom.append(price, voteButton);
        info.append(badge, name, description, bottom, voteCount);
        card.append(image, info);
        coffeeList.appendChild(card);
    });
}

async function voteCoffee(id, button) {
    button.disabled = true;
    button.textContent = "Voting...";

    try {
        const response = await fetch(`/items/${id}/vote`, {
            method: "POST"
        });

        if (!response.ok) {
            throw new Error("Vote could not be saved");
        }

        await loadCoffees();
    } catch (error) {
        alert("Unable to save your vote. Please try again.");
        console.error(error);
        button.disabled = false;
        button.textContent = "Vote ☕";
    }
}

searchInput.addEventListener("input", displayCoffees);
sortSelect.addEventListener("change", displayCoffees);

loadCoffees();

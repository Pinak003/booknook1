const books = [
  { title: "The Great Gatsby", category: "fiction", img: "https://via.placeholder.com/200x250?text=Gatsby" },
  { title: "A Brief History of Time", category: "science", img: "https://via.placeholder.com/200x250?text=Time" },
  { title: "Sapiens", category: "history", img: "https://via.placeholder.com/200x250?text=Sapiens" },
  { title: "1984", category: "fiction", img: "https://via.placeholder.com/200x250?text=1984" },
  { title: "The Selfish Gene", category: "science", img: "https://via.placeholder.com/200x250?text=Gene" },
];

const productsContainer = document.getElementById('products');
const categoryDropdown = document.querySelector('.category-dropdown');

function renderBooks(filter = "all") {
  productsContainer.innerHTML = "";
  books
    .filter(book => filter === "all" || book.category === filter)
    .forEach(book => {
      const card = document.createElement('div');
      card.className = "product-card";
      card.innerHTML = `
        <img src="${book.img}" alt="${book.title}" />
        <h3>${book.title}</h3>
      `;
      productsContainer.appendChild(card);
    });
}

categoryDropdown.addEventListener("change", (e) => {
  renderBooks(e.target.value);
});

renderBooks();

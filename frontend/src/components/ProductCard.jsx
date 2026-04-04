export default function ProductCard({ product }) {
  return (
    <div className="min-w-[260px] max-w-[300px] bg-white/70 backdrop-blur-xl border border-gray-200 rounded-2xl shadow-xl p-5 flex flex-col items-center">
      
      <div className="w-full h-44 flex justify-center items-center overflow-hidden rounded-xl bg-gray-100">
        <img
          src={product.image}
          alt={product.name}
          className="h-full object-contain transition-transform hover:scale-105 duration-300"
        />
      </div>

      <h2 className="font-semibold text-lg text-center mt-4 line-clamp-2">
        {product.name || "No Name Available"}
      </h2>

      <p className="text-2xl font-bold mt-2 text-green-600">
        {product.price ? `₹${product.price}` : "Price N/A"}
      </p>

      <div className="flex items-center gap-2 text-yellow-500 text-sm mt-1">
        ⭐ <span className="text-gray-800">{product.rating || "No Rating"}</span>
      </div>

      <a
        href={product.url}
        target="_blank"
        rel="noopener noreferrer"
        className="mt-5 w-full text-center py-2 rounded-xl bg-gradient-to-r from-blue-600 to-blue-500 text-white font-medium hover:opacity-90 transition"
      >
        View Product
      </a>
    </div>
  );
}

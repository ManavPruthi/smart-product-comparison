import ProductCard from "./ProductCard";

export default function ComparisonGrid({ products }) {
  return (
    <div className="flex gap-6 overflow-x-auto py-6">
      {products.map((p, idx) => (
        <ProductCard key={idx} product={p} />
      ))}
    </div>
  );
}

import { categoryColor } from "@/lib/colors";
import { brl, integer, quantity } from "@/lib/format";
import type { ProductPoint } from "@/lib/types";

export function SalesTable({ products }: { products: ProductPoint[] }) {
  return (
    <section className="flex h-full flex-col rounded-2xl border border-line bg-paper p-4">
      <div className="mb-3">
        <h2 className="font-display text-lg text-moss">Produtos em destaque</h2>
        <p className="text-xs text-ink/60">Oito maiores receitas no recorte</p>
      </div>
      {products.length === 0 ? (
        <p className="m-auto text-sm text-ink/60">Sem vendas neste recorte.</p>
      ) : (
        <div>
          <table className="w-full text-left text-sm">
            <thead className="sticky top-0 bg-paper text-xs uppercase tracking-wide text-ink/50">
              <tr>
                <th scope="col" className="pb-2 pr-2 font-medium">
                  #
                </th>
                <th scope="col" className="pb-2 pr-2 font-medium">
                  Produto
                </th>
                <th scope="col" className="pb-2 pr-2 font-medium">
                  Categoria
                </th>
                <th scope="col" className="pb-2 pr-2 text-right font-medium">
                  Qtde
                </th>
                <th scope="col" className="pb-2 text-right font-medium">
                  Receita
                </th>
              </tr>
            </thead>
            <tbody>
              {products.map((product, index) => (
                <tr key={product.product_id} className="border-t border-line/80">
                  <td className="py-2 pr-2 tabular-nums text-ink/50">{index + 1}</td>
                  <td className="py-2 pr-2 font-medium text-ink">{product.product_name}</td>
                  <td className="py-2 pr-2">
                    <span className="inline-flex items-center gap-2 text-ink/80">
                      <span
                        className="h-2 w-2 rounded-full"
                        style={{ backgroundColor: categoryColor(product.category) }}
                        aria-hidden
                      />
                      {product.category}
                    </span>
                  </td>
                  <td className="py-2 pr-2 text-right tabular-nums">
                    {quantity.format(product.units)}
                  </td>
                  <td className="py-2 text-right tabular-nums">{brl.format(product.revenue)}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <p className="sr-only">
            Cupons do primeiro produto: {integer.format(products[0]?.tickets ?? 0)}
          </p>
        </div>
      )}
    </section>
  );
}
